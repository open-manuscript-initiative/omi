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
const STYLES=['apa','chicago-author-date','modern-language-association','chicago-notes-bibliography'];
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
  const p=spawnSync('python3',['-B',join(HERE,'validate-xml.py'),kind],{
    input:bounded(raw,XML_MAX),encoding:'utf8',timeout:15000,maxBuffer:XML_MAX*4
  });
  if(p.error||p.status!==0){
    const code=p.stderr?.trim();
    fail(['UNSAFE_CSL_XML','UNSUPPORTED_CSL_STYLE','UNSUPPORTED_CSL_LOCALE','RESOURCE_LIMIT'].includes(code)?code:'UNSAFE_CSL_XML');
  }
  if(!p.stdout)fail('UNSAFE_CSL_XML');
  return p.stdout;
}
function verifyBridge(files,notes,citationOptions){
  if(!files||Object.keys(files).length!==NAMES.length||NAMES.some(k=>!Object.hasOwn(files,k)))
    fail('INVALID_CSL_ARTIFACT_INVENTORY');
  const entries=NAMES.map(k=>[k,bounded(files[k]).toString('base64')]);
  if(notes!==undefined)entries.push(['notes.json',bounded(notes,65536).toString('base64')]);
  if(citationOptions!==undefined)entries.push(['citation-options.json',bounded(citationOptions,512*1024).toString('base64')]);
  const envelope=JSON.stringify(Object.fromEntries(entries));
  const p=spawnSync('python3',['-B',join(HERE,'verify-bridge.py')],{
    input:envelope,encoding:'utf8',timeout:15000,maxBuffer:2*1024*1024
  });
  if(p.error||p.status!==0){
    const code=p.stderr?.trim();
    fail(['INVALID_NOTE_CONTEXT','INVALID_CITATION_OPTIONS'].includes(code)?code:'INVALID_CSL_BRIDGE');
  }
  if(citationOptions!==undefined){
    try{
      const result=JSON.parse(p.stdout);
      if(!Array.isArray(result.citationOptions)||
         (notes===undefined?result.noteIndexes!==null:!Array.isArray(result.noteIndexes)))fail('INVALID_CITATION_OPTIONS');
      return result;
    }catch{fail('INVALID_CITATION_OPTIONS');}
  }
  if(notes===undefined){
    if(p.stdout.trim()!=='OK')fail('INVALID_CSL_BRIDGE');
    return {noteIndexes:null,citationOptions:null};
  }
  try{
    const indexes=JSON.parse(p.stdout);
    if(!Array.isArray(indexes)||indexes.some(n=>!Number.isSafeInteger(n)||n<1||n>1000000))fail('INVALID_NOTE_CONTEXT');
    return {noteIndexes:indexes,citationOptions:null};
  }catch{fail('INVALID_NOTE_CONTEXT');}
}
function parse(raw){return JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(raw));}
function builtinLocales(){
  return Object.fromEntries(LANGS.map(lang=>[lang,read(join(HERE,'assets','locales-'+lang+'.xml'),XML_MAX)]));
}
export function builtinStyle(name){
  if(!STYLES.includes(name))fail('UNKNOWN_BUILTIN_STYLE');
  return read(join(HERE,'assets',name+'.csl'),XML_MAX);
}
export function render({files,style,locales=builtinLocales(),language='en-US',includeUncited=false,notes,citationOptions}){
  if(!LANGS.includes(language)||typeof includeUncited!=='boolean')fail('INVALID_CSL_OPTIONS');
  const {noteIndexes:indexes,citationOptions:options}=verifyBridge(files,notes,citationOptions);
  const items=parse(files['items.json']), clusters=parse(files['citations.json']);
  const context=parse(files['context.json']);
  const styleText=xml(style,indexes===null?'style':'note-style');
  if(indexes!==null){
    if(indexes.length!==clusters.length)fail('INVALID_NOTE_CONTEXT');
    clusters.forEach((c,i)=>{c.properties.noteIndex=indexes[i];});
  }
  if(options!==null){
    if(options.length!==clusters.length)fail('INVALID_CITATION_OPTIONS');
    clusters.forEach((c,i)=>{
      if(!Array.isArray(options[i])||options[i].length!==c.citationItems.length)fail('INVALID_CITATION_OPTIONS');
      c.citationItems.forEach((item,j)=>{
        const fields=options[i][j];
        for(const key of ['locator','label','prefix','suffix']){
          if(Object.hasOwn(fields,key))item[key]=fields[key];
        }
      });
    });
  }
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
    prior.push([c.citationID,c.properties.noteIndex]);
  }
  if(rendered.size!==clusters.length)fail('INCOMPLETE_CSL_CITATION_OUTPUT');
  const citations=clusters.map((c,i)=>({
    citationID:c.citationID,owner:context.anchors[i].owner,offset:context.anchors[i].offset,
    originalLabel:context.anchors[i].originalLabel,text:rendered.get(i),
    ...(indexes===null?{}:{noteIndex:indexes[i]}),
    ...(options===null?{}:{citationItems:clone(c.citationItems)})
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
  const output={profile:options!==null?'urn:omi:profile:reference-csl-citation-options-rendering:0.1.0':indexes===null?PROFILE:'urn:omi:profile:reference-csl-note-rendering:0.1.0',engine:{package:'citeproc',version:ENGINE_VERSION},language,
    coverage:'incomplete',outcome:'indeterminate',fixtureOutcome:'pass',
    includeUncited,outputFormat:'text',citations,bibliography,
    locales:{used:[...used].sort(),unavailable:[...missing].sort()},
    artifacts:{...Object.fromEntries(NAMES.map(k=>[k,digest(files[k])])),style:digest(style),...(notes===undefined?{}:{notes:digest(notes)}),
      ...(citationOptions===undefined?{}:{citationOptions:digest(citationOptions)}),
      locales:Object.fromEntries(LANGS.map(k=>[k,digest(locales[k])]))},
    diagnostics:[indexes===null?'IN_TEXT_REFERENCE_PROFILE_ONLY':'EXPLICIT_NOTE_INDEX_CONTEXT_REQUIRED','CSL_STYLE_SCHEMA_VALIDATION_NOT_RUN',
      ...(indexes===null?[]:['NOTE_PLACEMENT_AND_NUMBERING_NOT_GENERATED','NATIVE_NOTE_IMPORT_NOT_ASSESSED']),
      ...(options===null?['NOTE_LOCATORS_AND_AFFIXES_NOT_ASSESSED']:['EXPLICIT_CITATION_ITEM_OPTIONS','LOCATOR_AND_AFFIX_RENDERING_STYLE_DEPENDENT','ARCHIVAL_LOCATORS_LITERAL_ONLY']),
      'OUTPUT_NOT_PUBLICATION_LAYOUT',
      'STUDIO_ADAPTER_NOT_TESTED','NO_GENERAL_CSL_CONFORMANCE_CLAIM']};
  if(Buffer.byteLength(JSON.stringify(output))>OUTPUT_MAX)fail('RESOURCE_LIMIT');
  return output;
}
export function main(args){
  if(args.length<4||args.length>9)fail('USAGE');
  const [bridgeDir,styleArg,language,dest,...options]=args;
  let includeUncited=false,notes,citationOptions;
  for(let i=0;i<options.length;i++){
    if(options[i]==='--include-uncited'&&!includeUncited)includeUncited=true;
    else if(options[i]==='--notes'&&notes===undefined&&i+1<options.length){
      notes=read(options[++i],65536);
    }else if(options[i]==='--citation-options'&&citationOptions===undefined&&i+1<options.length){
      citationOptions=read(options[++i],512*1024);
    }else fail('USAGE');
  }
  const files=Object.fromEntries(NAMES.map(k=>[k,read(join(bridgeDir,k))]));
  const style=STYLES.includes(styleArg)?builtinStyle(styleArg):read(styleArg,XML_MAX);
  const output=render({files,style,language,includeUncited,notes,citationOptions});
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
