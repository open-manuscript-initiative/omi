/** Offline CSL processor reference, separate from the website runtime. */
import CSL from 'citeproc';
import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {openSync, fstatSync, readSync, closeSync, mkdirSync, writeFileSync} from 'node:fs';
import {join, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';

const HERE=fileURLToPath(new URL('.',import.meta.url));
const PROFILE='urn:omi:profile:reference-csl-style-rendering:0.1.0';
const ENGINE_VERSION='2.4.63';
const MAX=4*1024*1024, XML_MAX=512*1024, OUTPUT_MAX=4*1024*1024;
const NAMES=['items.json','citations.json','context.json'];
const STYLES=['apa','chicago-author-date','modern-language-association'];
const LANGS=['en-US','hu-HU','de-DE'];
const clone=structuredClone;
const digest=bytes=>'sha256:'+createHash('sha256').update(bytes).digest('hex');
function fail(code){throw new Error(code);}
function bounded(raw,max=MAX){
  if(!Buffer.isBuffer(raw)||raw.length===0||raw.length>max)fail('RESOURCE_LIMIT');
  return raw;
}
function read(path,max=MAX){
  const fd=openSync(path,'r');
  try{
    const stat=fstatSync(fd);
    if(!stat.isFile()||stat.size>max)fail('RESOURCE_LIMIT');
    const buf=Buffer.alloc(max+1);
    let offset=0,n;
    while(offset<buf.length&&(n=readSync(fd,buf,offset,buf.length-offset,null))>0)offset+=n;
    return bounded(buf.subarray(0,offset),max);
  }finally{closeSync(fd);}
}
function xml(raw,kind){
  const text=new TextDecoder('utf-8',{fatal:true}).decode(bounded(raw,XML_MAX));
  if(/<!\s*(?:DOCTYPE|ENTITY)\b/i.test(text)||text.includes('\0'))fail('UNSAFE_CSL_XML');
  const clean=text.replace(/<!--[\s\S]*?-->/g,'').trim().replace(/^<\?xml\s+[^?]*\?>\s*/,'');
  if(clean.includes('<?')||clean.includes('<!'))fail('UNSAFE_CSL_XML');
  if(kind==='style'){
    const root=clean.match(/^<style\b[^>]*>/);
    if(!root||!/\bclass\s*=\s*["']in-text["']/.test(root[0])||
       /\brel\s*=\s*["']independent-parent["']/.test(clean)||!/<bibliography(?:\s|>)/.test(clean))
      fail('UNSUPPORTED_CSL_STYLE');
  }else if(!/^<locale\b/.test(clean))fail('UNSUPPORTED_CSL_LOCALE');
  return text;
}
function verifyBridge(files){
  if(!files||Object.keys(files).length!==NAMES.length||NAMES.some(k=>!Object.hasOwn(files,k)))
    fail('INVALID_CSL_ARTIFACT_INVENTORY');
  const envelope=JSON.stringify(Object.fromEntries(NAMES.map(k=>[k,bounded(files[k]).toString('base64')])));
  const p=spawnSync('python3',['-B',join(HERE,'verify-bridge.py')],{
    input:envelope,encoding:'utf8',timeout:15000,maxBuffer:16384
  });
  if(p.error||p.status!==0||p.stdout.trim()!=='OK')fail('INVALID_CSL_BRIDGE');
}
function parse(raw){return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(raw));}
function builtinLocales(){
  return Object.fromEntries(LANGS.map(lang=>[lang,read(join(HERE,'assets','locales-'+lang+'.xml'),XML_MAX)]));
}
export function builtinStyle(name){
  if(!STYLES.includes(name))fail('UNKNOWN_BUILTIN_STYLE');
  return read(join(HERE,'assets',name+'.csl'),XML_MAX);
}
export function render({files,style,locales=builtinLocales(),language='en-US',includeUncited=false}){
  if(!LANGS.includes(language)||typeof includeUncited!=='boolean')fail('INVALID_CSL_OPTIONS');
  verifyBridge(files);
  const items=parse(files['items.json']), clusters=parse(files['citations.json']);
  const context=parse(files['context.json']);
  const styleText=xml(style,'style');
  if(!locales||Object.keys(locales).length!==LANGS.length||LANGS.some(k=>!Object.hasOwn(locales,k)))fail('INVALID_CSL_LOCALES');
  const localeTexts=new Map(LANGS.map(k=>[k,xml(locales[k],'locale')]));
  const byId=new Map(items.map(item=>[item.id,item]));
  const cited=[...new Set(clusters.flatMap(c=>c.citationItems.map(i=>i.id)))];
  const uncited=items.map(i=>i.id).filter(id=>!cited.includes(id));
  const expectedIds=new Set(includeUncited?[...cited,...uncited]:cited);
  const used=new Set(),missing=new Set();
  const sys={
    retrieveLocale(tag){
      if(localeTexts.has(tag)){used.add(tag);return localeTexts.get(tag);}
      missing.add(String(tag));return false;
    },
    retrieveItem(id){
      if(!byId.has(id))fail('UNKNOWN_CSL_ITEM');
      return clone(byId.get(id));
    }
  };
  const engine=new CSL.Engine(sys,styleText,language,true);
  engine.setOutputFormat('text');
  // Do not call makeCitationCluster: it lacks stateful disambiguation/sorting.
  engine.updateItems(cited);
  if(includeUncited&&uncited.length)engine.updateUncitedItems(uncited);
  const prior=[], rendered=new Map();
  for(let i=0;i<clusters.length;i++){
    const c=clusters[i];
    const [meta,updates]=engine.processCitationCluster(clone(c),clone(prior),[]);
    if(meta?.citation_errors?.length||!Array.isArray(updates))fail('CSL_CITATION_ERROR');
    for(const update of updates){
      const [index,text]=update;
      if(!Number.isInteger(index)||index<0||index>i||typeof text!=='string'||!text.trim()||text.length>65536)
        fail('INVALID_CSL_CITATION_OUTPUT');
      rendered.set(index,text);
    }
    prior.push([c.citationID,0]);
  }
  if(rendered.size!==clusters.length)fail('INCOMPLETE_CSL_CITATION_OUTPUT');
  const citations=clusters.map((c,i)=>({
    citationID:c.citationID,owner:context.anchors[i].owner,offset:context.anchors[i].offset,
    originalLabel:context.anchors[i].originalLabel,text:rendered.get(i)
  }));
  let bibliography=[];
  if(expectedIds.size){
    const result=engine.makeBibliography();
    if(!Array.isArray(result)||result.length!==2)fail('INVALID_CSL_BIBLIOGRAPHY');
    const [meta,entries]=result;
    if(meta?.bibliography_errors?.length||!Array.isArray(meta?.entry_ids)||!Array.isArray(entries)||meta.entry_ids.length!==entries.length)
      fail('INVALID_CSL_BIBLIOGRAPHY');
    const seen=new Set();
    bibliography=entries.map((text,i)=>{
      const ids=Array.isArray(meta.entry_ids[i])?meta.entry_ids[i]:[meta.entry_ids[i]];
      if(!ids.length||typeof text!=='string'||!text.trim()||text.length>65536)fail('INVALID_CSL_BIBLIOGRAPHY');
      for(const id of ids){
        if(!expectedIds.has(id)||seen.has(id))fail('CSL_BIBLIOGRAPHY_ID_MISMATCH');
        seen.add(id);
      }
      return {ids,text};
    });
    if(seen.size!==expectedIds.size)fail('INCOMPLETE_CSL_BIBLIOGRAPHY');
  }
  const output={profile:PROFILE,engine:{package:'citeproc',version:ENGINE_VERSION},language,
    coverage:'incomplete',outcome:'indeterminate',fixtureOutcome:'pass',
    includeUncited,outputFormat:'text',citations,bibliography,
    locales:{used:[...used].sort(),unavailable:[...missing].sort()},
    artifacts:{...Object.fromEntries(NAMES.map(k=>[k,digest(files[k])])),style:digest(style),
      locales:Object.fromEntries(LANGS.map(k=>[k,digest(locales[k])]))},
    diagnostics:['IN_TEXT_REFERENCE_PROFILE_ONLY','CSL_STYLE_SCHEMA_VALIDATION_NOT_RUN',
      'NOTE_LOCATORS_AND_AFFIXES_NOT_ASSESSED','OUTPUT_NOT_PUBLICATION_LAYOUT',
      'STUDIO_ADAPTER_NOT_TESTED','NO_GENERAL_CSL_CONFORMANCE_CLAIM']};
  if(Buffer.byteLength(JSON.stringify(output))>OUTPUT_MAX)fail('RESOURCE_LIMIT');
  return output;
}
export function main(args){
  if(args.length!==4&&args.length!==5)fail('USAGE');
  const [bridgeDir,styleArg,language,dest,option]=args;
  if(option!==undefined&&option!=='--include-uncited')fail('USAGE');
  const files=Object.fromEntries(NAMES.map(k=>[k,read(join(bridgeDir,k))]));
  const style=STYLES.includes(styleArg)?builtinStyle(styleArg):read(styleArg,XML_MAX);
  const output=render({files,style,language,includeUncited:option!==undefined});
  mkdirSync(dest);
  writeFileSync(join(dest,'rendered.json'),JSON.stringify(output,null,2)+'\n',{flag:'wx'});
  return output;
}
if(process.argv[1]&&resolve(process.argv[1])===fileURLToPath(import.meta.url)){
  try{console.log(JSON.stringify(main(process.argv.slice(2))));}
  catch(error){
    const code=typeof error?.message==='string'&&/^[A-Z_]{3,80}$/.test(error.message)?error.message:'CSL_RENDER_UNAVAILABLE';
    console.log(JSON.stringify({code}));process.exitCode=1;
  }
}
