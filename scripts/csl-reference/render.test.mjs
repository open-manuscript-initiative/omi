import assert from 'node:assert/strict';
import {test} from 'node:test';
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
