import assert from 'node:assert/strict';
import {test} from 'node:test';
import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {mkdtempSync,writeFileSync,mkdirSync,readFileSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {builtinStyle,render,main} from './render.mjs';

const ROOT=fileURLToPath(new URL('../../',import.meta.url));
const python=String.raw`
import sys,json,base64,copy
sys.path.insert(0,"tests")
import exchange_native_web_grouped_citation_roundtrip_test as previous
import importlib.util
spec=importlib.util.spec_from_file_location("bridge","scripts/run-exchange-csl-bibliography-bridge.py")
bridge=importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)
model=copy.deepcopy(previous.EXPECTED)
if sys.argv[1]=="disambiguation":
    record=copy.deepcopy(model["bibliography"][0])
    record["id"]="r4"
    record["fields"]["title"]="Another chapter"
    model["bibliography"].append(record)
    model["citations"]=[
        dict(owner="p1",offset=2,targets=["r1"],label="first"),
        dict(owner="p1",offset=9,targets=["r4"],label="second"),
        dict(owner="p2",offset=0,targets=["r1"],label="repeat")]
elif sys.argv[1]=="notes":
    model["citations"]=[
        dict(owner="p1",offset=2,targets=["r1"],label="first"),
        dict(owner="p1",offset=2,targets=["r1"],label="immediate"),
        dict(owner="p1",offset=9,targets=["r2","r3"],label="group"),
        dict(owner="p2",offset=0,targets=["r1"],label="repeat")]
elif sys.argv[1]=="uncited":
    model["citations"]=[dict(owner="p1",offset=2,targets=["r1"],label="first")]
elif sys.argv[1]=="empty":
    model["citations"]=[]
files=bridge.prepare(model)
print(json.dumps({k:base64.b64encode(v).decode() for k,v in files.items()}))
`;
function fixture(kind='normal'){
  const p=spawnSync('python3',['-B','-c',python,kind],{cwd:ROOT,encoding:'utf8',timeout:15000,maxBuffer:1024*1024});
  assert.equal(p.status,0,p.stderr);
  return Object.fromEntries(Object.entries(JSON.parse(p.stdout)).map(([k,v])=>[k,Buffer.from(v,'base64')]));
}
const simple=Buffer.from('<style xmlns="http://purl.org/net/xbiblio/csl" class="in-text" version="1.0"><info><title>OMI test</title><id>urn:omi:test:csl</id><updated>2026-11-30T00:00:00+00:00</updated></info><citation disambiguate-add-year-suffix="true"><layout prefix="(" suffix=")" delimiter="; "><group delimiter=" "><names variable="author"><name form="short" and="text"/></names><date variable="issued"><date-part name="year"/></date></group></layout></citation><bibliography><sort><key variable="title"/></sort><layout><text variable="title"/></layout></bibliography></style>');
test('actual APA, Chicago author-date and MLA styles render every native group',()=>{
  const files=fixture();
  const outputs=[];
  for(const name of ['apa','chicago-author-date','modern-language-association']){
    const result=render({files,style:builtinStyle(name)});
    assert.equal(result.fixtureOutcome,'pass');
    assert.equal(result.outcome,'indeterminate');
    assert.equal(result.citations.length,4);
    assert.deepEqual(result.citations.map(x=>x.originalLabel),['[2,1,3]','[1,2]','(2020)','[1]']);
    assert.ok(result.citations.every(x=>x.text.trim()&&!x.text.includes('[NO_PRINTED_FORM]')));
    assert.deepEqual(result.bibliography.flatMap(x=>x.ids).sort(),['r1','r2','r3']);
    assert.ok(result.bibliography.every(x=>x.text.trim()));
    assert.deepEqual(render({files,style:builtinStyle(name)}),result);
    outputs.push(result.citations.map(x=>x.text));
  }
  assert.notDeepEqual(outputs[0],outputs[2]);
});
test('stateful year disambiguation and repeated citation output',()=>{
  const result=render({files:fixture('disambiguation'),style:simple});
  assert.match(result.citations[0].text,/2025[ab]/);
  assert.match(result.citations[1].text,/2025[ab]/);
  assert.notEqual(result.citations[0].text,result.citations[1].text);
  assert.equal(result.citations[0].text,result.citations[2].text);
});
test('forced locale selection and localized conjunction',()=>{
  const files=fixture('uncited');
  const en=render({files,style:simple,language:'en-US'});
  const hu=render({files,style:simple,language:'hu-HU'});
  const de=render({files,style:simple,language:'de-DE'});
  assert.match(en.citations[0].text,/\band\b/);
  assert.match(hu.citations[0].text,/és/u);
  assert.match(de.citations[0].text,/\bund\b/);
  assert.ok(hu.locales.used.includes('hu-HU'));
  assert.ok(de.locales.used.includes('de-DE'));
});
test('uncited records are included only explicitly; empty citation inventory works',()=>{
  const files=fixture('uncited');
  assert.deepEqual(render({files,style:simple}).bibliography.flatMap(x=>x.ids),['r1']);
  assert.deepEqual(render({files,style:simple,includeUncited:true}).bibliography.flatMap(x=>x.ids).sort(),['r1','r2','r3']);
  const empty=fixture('empty');
  assert.deepEqual(render({files:empty,style:simple}).bibliography,[]);
  assert.equal(render({files:empty,style:simple,includeUncited:true}).bibliography.length,3);
});
test('invalid artifacts, unsafe/dependent/note styles and unknown locale fail closed',()=>{
  const files=fixture();
  const altered=JSON.parse(files['citations.json']);altered[0].citationItems[0].id='missing';
  assert.throws(()=>render({files:{...files,'citations.json':Buffer.from(JSON.stringify(altered))},style:simple}),/INVALID_CSL_BRIDGE/);
  assert.throws(()=>render({files:{...files,'items.json':Buffer.from('[]')},style:simple}),/INVALID_CSL_BRIDGE/);
  assert.throws(()=>render({files,style:Buffer.from('<!DOCTYPE style SYSTEM "https://example.org/a">'+simple)}),/UNSAFE_CSL_XML/);
  assert.throws(()=>render({files,style:Buffer.from(simple.toString().replace('class="in-text"','class="note"'))}),/UNSUPPORTED_CSL_STYLE/);
  assert.throws(()=>render({files,style:Buffer.from(simple.toString().replace('<info>','<info><link rel="independent-parent" href="https://example.org/a"/>'))}),/UNSUPPORTED_CSL_STYLE/);
  assert.throws(()=>render({files,style:simple,language:'xx-XX'}),/INVALID_CSL_OPTIONS/);
});
test('CLI output is exclusive and all original bridge artifacts remain unchanged',()=>{
  const files=fixture(),dir=mkdtempSync(join(tmpdir(),'omi-csl-'));
  try{
    const source=join(dir,'source'),dest=join(dir,'dest');mkdirSync(source);
    for(const [k,v] of Object.entries(files))writeFileSync(join(source,k),v);
    const report=main([source,'apa','en-US',dest]);
    assert.deepEqual(JSON.parse(readFileSync(join(dest,'rendered.json'),'utf8')),report);
    assert.throws(()=>main([source,'apa','en-US',dest]));
    for(const [k,v] of Object.entries(files))assert.deepEqual(readFileSync(join(source,k)),v);
  }finally{rmSync(dir,{recursive:true,force:true});}
});

test('XML parsing rejects malformed comment splicing and processing instructions',()=>{
  const files=fixture();
  const raw=simple.toString();
  for(const style of [
    raw.replace('<style','<st<!-- split -->yle'),
    raw.replace('<info>','<info><!-- malformed <!-- inner --> -->'),
    raw.replace('<info>','<info><?unexpected instruction?>'),
    raw.replace('<info>','<info><!DOCTYPE fake [<!ENTITY x "x">]>'),
    raw.replace('<title>','<title><![CDATA[hidden]]>'),
    raw.replace('<style xmlns="http://purl.org/net/xbiblio/csl"','<style xmlns="urn:wrong"'),
  ]){
    assert.throws(()=>render({files,style:Buffer.from(style)}),/UNSAFE_CSL_XML/);
  }
  const clean=render({files,style:simple});
  const withComment=render({files,style:Buffer.from(raw.replace('<info>','<!-- <style class="note"> <?fake?> --><info>'))});
  assert.deepEqual(withComment.citations,clean.citations);
  assert.deepEqual(withComment.bibliography,clean.bibliography);
  assert.notEqual(withComment.artifacts.style,clean.artifacts.style);
});

const noteDigest=raw=>'sha256:'+createHash('sha256').update(raw).digest('hex');
function noteContext(files,indexes){
  return {profile:'urn:omi:profile:reference-csl-note-context:0.1.0',
    contextDigest:noteDigest(files['context.json']),citationsDigest:noteDigest(files['citations.json']),
    notes:JSON.parse(files['citations.json']).map((c,i)=>({citationID:c.citationID,noteIndex:indexes[i]}))};
}
const bytes=x=>Buffer.from(JSON.stringify(x));
const noteStyle=Buffer.from('<style xmlns="http://purl.org/net/xbiblio/csl" class="note" version="1.0"><info><title>OMI notes test</title><id>urn:omi:test:notes</id><updated>2026-11-30T00:00:00+00:00</updated></info><citation><layout delimiter="; "><choose><if position="ibid"><text value="IBID"/></if><else-if position="subsequent"><text value="SHORT"/></else-if><else><text value="FULL"/></else></choose><text variable="title" prefix=" "/></layout></citation><bibliography><layout><text variable="title"/></layout></bibliography></style>');
test('actual Chicago notes and bibliography with repeated references',()=>{
  const files=fixture('notes'),notes=bytes(noteContext(files,[1,2,4,5]));
  const style=builtinStyle('chicago-notes-bibliography');
  const report=render({files,style,notes});
  assert.equal(report.profile,'urn:omi:profile:reference-csl-note-rendering:0.1.0');
  assert.equal(report.fixtureOutcome,'pass');
  assert.equal(report.outcome,'indeterminate');
  assert.deepEqual(report.citations.map(c=>c.noteIndex),[1,2,4,5]);
  assert.deepEqual(report.citations.map(c=>c.originalLabel),['first','immediate','group','repeat']);
  assert.ok(report.citations.every(c=>c.text.trim()&&!c.text.includes('[NO_PRINTED_FORM]')));
  assert.notEqual(report.citations[0].text,report.citations[3].text);
  assert.deepEqual(report.bibliography.flatMap(x=>x.ids).sort(),['r1','r2','r3']);
  assert.equal(report.artifacts.notes,noteDigest(notes));
  assert.deepEqual(render({files,style,notes}),report);
});
test('note positions use engine state, not inferred labels',()=>{
  const files=fixture('notes');
  const result=render({files,style:noteStyle,notes:bytes(noteContext(files,[1,2,4,5]))});
  assert.match(result.citations[0].text,/FULL/);
  assert.match(result.citations[1].text,/IBID/);
  assert.match(result.citations[3].text,/SHORT/);
  const same=render({files,style:noteStyle,notes:bytes(noteContext(files,[3,3,7,9]))});
  assert.deepEqual(same.citations.map(c=>c.noteIndex),[3,3,7,9]);
  assert.equal(same.citations.length,4);
});
test('note context rejects mismatch, duplicate members and invalid indexes',()=>{
  const files=fixture('notes');
  const good=noteContext(files,[1,2,4,5]);
  const invalid=[
    {...good,contextDigest:'sha256:wrong'},
    {...good,citationsDigest:'sha256:wrong'},
    {...good,notes:good.notes.slice(0,3)},
    {...good,notes:[...good.notes].reverse()},
    ...[[0,2,4,5],[1,2,1,5],[1,2,true,5],[1,2,4,1000001],[1,2,4,5.5]].map(v=>noteContext(files,v))
  ];
  for(const ctx of invalid)assert.throws(()=>render({files,style:noteStyle,notes:bytes(ctx)}),/INVALID_NOTE_CONTEXT/);
  const duplicate=bytes(good).toString().replace('"profile":','"profile":"duplicate","profile":');
  assert.throws(()=>render({files,style:noteStyle,notes:Buffer.from(duplicate)}),/INVALID_NOTE_CONTEXT/);
  assert.throws(()=>render({files,style:noteStyle}),/UNSUPPORTED_CSL_STYLE/);
  assert.throws(()=>render({files,style:simple,notes:bytes(good)}),/UNSUPPORTED_CSL_STYLE/);
});
test('note rendering CLI keeps original bridge and explicit context unchanged',()=>{
  const files=fixture('notes'),notes=bytes(noteContext(files,[1,2,4,5]));
  const dir=mkdtempSync(join(tmpdir(),'omi-csl-notes-'));
  try{
    const source=join(dir,'source'),dest=join(dir,'dest'),notePath=join(dir,'notes.json');
    mkdirSync(source);
    for(const [k,v] of Object.entries(files))writeFileSync(join(source,k),v);
    writeFileSync(notePath,notes);
    const report=main([source,'chicago-notes-bibliography','en-US',dest,'--notes',notePath,'--include-uncited']);
    assert.deepEqual(JSON.parse(readFileSync(join(dest,'rendered.json'),'utf8')),report);
    for(const [k,v] of Object.entries(files))assert.deepEqual(readFileSync(join(source,k)),v);
    assert.deepEqual(readFileSync(notePath),notes);
    assert.throws(()=>main([source,'chicago-notes-bibliography','en-US',dest,'--notes',notePath]));
  }finally{rmSync(dir,{recursive:true,force:true});}
});

function optionsContext(files){
  return {profile:'urn:omi:profile:reference-csl-citation-options:0.1.0',
    itemsDigest:noteDigest(files['items.json']),contextDigest:noteDigest(files['context.json']),
    citationsDigest:noteDigest(files['citations.json']),
    citations:JSON.parse(files['citations.json']).map(c=>({citationID:c.citationID,
      items:c.citationItems.map(item=>({id:item.id,options:{}}))}))};
}
const locatorStyle=Buffer.from('<style xmlns="http://purl.org/net/xbiblio/csl" class="in-text" version="1.0"><info><title>OMI locators</title><id>urn:omi:test:locators</id><updated>2026-11-30T00:00:00+00:00</updated></info><citation><layout delimiter="; "><group delimiter=" "><text variable="title"/><label variable="locator" form="short"/><text variable="locator"/></group></layout></citation><bibliography><layout><text variable="title"/></layout></bibliography></style>');
test('per-item locator labels, ranges and affixes preserve grouped identities',()=>{
  const files=fixture(),ctx=optionsContext(files);
  ctx.citations[0].items[0].options={label:'page',locator:'007–019',prefix:'See ',suffix:', emphasis added'};
  ctx.citations[0].items[1].options={label:'folio',locator:'42r–43v'};
  ctx.citations[0].items[2].options={label:'section',locator:'MNL OL, P 123, 4. d.',prefix:'Vö. '};
  const citationOptions=bytes(ctx);
  const report=render({files,style:locatorStyle,citationOptions});
  assert.equal(report.profile,'urn:omi:profile:reference-csl-citation-options-rendering:0.1.0');
  assert.equal(report.fixtureOutcome,'pass');
  assert.equal(report.outcome,'indeterminate');
  assert.deepEqual(report.citations[0].citationItems,ctx.citations[0].items.map(i=>({id:i.id,...i.options})));
  for(const term of ['007','42r','43v','MNL OL','P 123','See','emphasis added','Vö.'])
    assert.ok(report.citations[0].text.includes(term),report.citations[0].text);
  assert.equal(report.artifacts.citationOptions,noteDigest(citationOptions));
  assert.deepEqual(report.bibliography,render({files,style:locatorStyle}).bibliography);
  assert.deepEqual(render({files,style:locatorStyle,citationOptions}),report);
});
test('actual APA and Chicago note styles receive explicit locators',()=>{
  const files=fixture('notes'),ctx=optionsContext(files);
  ctx.citations[0].items[0].options={label:'page',locator:'42',prefix:'See '};
  ctx.citations[1].items[0].options={label:'page',locator:'43'};
  ctx.citations[3].items[0].options={label:'chapter',locator:'7'};
  const citationOptions=bytes(ctx),notes=bytes(noteContext(files,[1,2,4,5]));
  const apa=render({files,style:builtinStyle('apa'),citationOptions});
  assert.match(apa.citations[0].text,/42/);
  assert.match(apa.citations[1].text,/43/);
  const chicago=render({files,style:builtinStyle('chicago-notes-bibliography'),notes,citationOptions});
  assert.deepEqual(chicago.citations.map(c=>c.noteIndex),[1,2,4,5]);
  assert.match(chicago.citations[0].text,/42/);
  assert.match(chicago.citations[1].text,/43/);
  assert.equal(chicago.citations[3].citationItems[0].label,'chapter');
  assert.equal(chicago.artifacts.notes,noteDigest(notes));
  assert.equal(chicago.artifacts.citationOptions,noteDigest(citationOptions));
});
test('options reject mismatched artifact digests, occurrences and item order',()=>{
  const files=fixture(),ctx=optionsContext(files);
  const bad=[
    {...ctx,itemsDigest:'sha256:wrong'},
    {...ctx,contextDigest:'sha256:wrong'},
    {...ctx,citationsDigest:'sha256:wrong'},
    {...ctx,citations:ctx.citations.slice(1)},
    {...ctx,citations:[...ctx.citations].reverse()}
  ];
  const reversed=structuredClone(ctx);reversed.citations[0].items.reverse();bad.push(reversed);
  const missing=structuredClone(ctx);missing.citations[0].items.pop();bad.push(missing);
  for(const item of bad)
    assert.throws(()=>render({files,style:locatorStyle,citationOptions:bytes(item)}),/INVALID_CITATION_OPTIONS/);
});
test('options reject unknown fields, invalid locator pairs, markup and duplicate members',()=>{
  const files=fixture(),ctx=optionsContext(files);
  for(const fields of [
    {locator:'5'}, {label:'page'}, {locator:'5',label:'unknown'},
    {locator:5,label:'page'}, {locator:' 5',label:'page'}, {locator:'',label:'page'},
    {locator:'x'.repeat(257),label:'page'}, {prefix:'x'.repeat(513)},
    {suffix:'<b>unsafe</b>'}, {prefix:'line\nbreak'}, {prefix:true},
    {prefix:' '}, {'suppress-author':true}
  ]){
    const changed=structuredClone(ctx);changed.citations[0].items[0].options=fields;
    assert.throws(()=>render({files,style:locatorStyle,citationOptions:bytes(changed)}),/INVALID_CITATION_OPTIONS/);
  }
  const duplicate=bytes(ctx).toString().replace('"options":{}','"options":{"prefix":"a","prefix":"b"}');
  assert.throws(()=>render({files,style:locatorStyle,citationOptions:Buffer.from(duplicate)}),/INVALID_CITATION_OPTIONS/);
});
test('citation options CLI and explicit note context remain unchanged',()=>{
  const files=fixture('notes'),ctx=optionsContext(files);
  ctx.citations[0].items[0].options={label:'page',locator:'42'};
  const citationOptions=bytes(ctx),notes=bytes(noteContext(files,[1,2,4,5]));
  const dir=mkdtempSync(join(tmpdir(),'omi-csl-options-'));
  try{
    const source=join(dir,'source'),dest=join(dir,'dest'),notePath=join(dir,'notes.json'),optionsPath=join(dir,'citation-options.json');
    mkdirSync(source);
    for(const [k,v] of Object.entries(files))writeFileSync(join(source,k),v);
    writeFileSync(notePath,notes);writeFileSync(optionsPath,citationOptions);
    const report=main([source,'chicago-notes-bibliography','en-US',dest,'--notes',notePath,'--citation-options',optionsPath,'--include-uncited']);
    assert.deepEqual(JSON.parse(readFileSync(join(dest,'rendered.json'),'utf8')),report);
    for(const [k,v] of Object.entries(files))assert.deepEqual(readFileSync(join(source,k)),v);
    assert.deepEqual(readFileSync(notePath),notes);
    assert.deepEqual(readFileSync(optionsPath),citationOptions);
    assert.throws(()=>main([source,'apa','en-US',dest,'--citation-options',optionsPath,'--citation-options',optionsPath]),/USAGE/);
  }finally{rmSync(dir,{recursive:true,force:true});}
});
test('empty occurrence inventory and unchanged legacy rendering',()=>{
  const files=fixture('empty'),citationOptions=bytes(optionsContext(files));
  const result=render({files,style:locatorStyle,citationOptions});
  assert.deepEqual(result.citations,[]);
  assert.deepEqual(result.bibliography,[]);
  const legacy=render({files,style:locatorStyle});
  assert.equal(legacy.profile,'urn:omi:profile:reference-csl-style-rendering:0.1.0');
  assert.ok(!Object.hasOwn(legacy.artifacts,'citationOptions'));
});
