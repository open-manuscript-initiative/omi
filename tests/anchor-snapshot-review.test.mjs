import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import Ajv2020 from 'ajv/dist/2020.js';
import {resolveAnchorSnapshot} from '../static/tools/anchor-snapshot-resolver-0.1.mjs';
const schema=JSON.parse(await readFile(new URL('../static/schemas/omi-anchor-snapshot-0.1.schema.json',import.meta.url),'utf8'));
const validate=new Ajv2020({strict:true}).compile(schema);
const snapshot=()=>({profile:'urn:omi:profile:anchor-snapshot-review:0.1.0',documentId:'d',revisionId:'r1',objects:[{id:'b',text:'A😀B'},{id:'B',text:'other'}],anchors:[{id:'a',targets:[{objectId:'b',revisionId:'r1',selector:{kind:'text',unit:'utf16',start:1,end:3,quote:'😀'}}]}]});
const sel=s=>s.anchors[0].targets[0].selector;
function check(change,code) {
  const s=snapshot();change(s);
  assert.equal(validate(s),true,JSON.stringify(validate.errors));
  const before=JSON.stringify(s), result=resolveAnchorSnapshot(s);
  assert.deepEqual(resolveAnchorSnapshot(s),result);
  assert.equal(JSON.stringify(s),before);
  assert.equal(result.outcome,code?'invalid':'valid-within-scope');
  assert.deepEqual(result.diagnostics.map(d=>d.code),code?[code]:[]);
  return result;
}
test('exact Unicode range and case-sensitive IDs',()=>check(()=>{}));
test('point selector',()=>check(s=>Object.assign(sel(s),{end:1,quote:''})));
test('split surrogate',()=>check(s=>{sel(s).end=2;},'SPLIT_SURROGATE'));
test('out of range',()=>check(s=>{sel(s).end=5;},'INVALID_RANGE'));
test('reversed range',()=>check(s=>{sel(s).start=4;},'INVALID_RANGE'));
test('quote mismatch is not reattached',()=>check(s=>{s.objects[0].text='AXXB😀';},'QUOTE_MISMATCH'));
test('missing target',()=>check(s=>{s.objects[0].id='different';},'MISSING_TARGET'));
test('stale revision',()=>check(s=>{s.revisionId='r2';},'STALE_REVISION'));
test('duplicate identities',()=>{check(s=>s.objects.push({id:'b'}),'DUPLICATE_OBJECT_ID');check(s=>s.anchors.push(s.anchors[0]),'DUPLICATE_ANCHOR_ID');});
test('anchor and object IDs cannot collide in the same live scope',()=>check(s=>{s.anchors[0].id='b';},'ANCHOR_OBJECT_ID_COLLISION'));
test('ordered multi-target result',()=>{
  const result=check(s=>s.anchors[0].targets.push({objectId:'missing',revisionId:'r1',selector:{kind:'object'}}),'MISSING_TARGET');
  assert.deepEqual(result.targets.map(t=>t.status),['resolved','unresolved']);
});
test('object without text and unavailable text range',()=>{
  check(s=>{delete s.objects[0].text;s.anchors[0].targets[0].selector={kind:'object'};});
  check(s=>{delete s.objects[0].text;},'TEXT_UNAVAILABLE');
});
test('structural rejection',()=>{
  for(const change of [s=>{s.anchors[0].targets[0].selector={kind:'page'};},s=>{s.anchors[0].targets=[];},s=>{s.objects=Array.from({length:257},(_,i)=>({id:String(i)}));}]) {
    const s=snapshot();change(s);assert.equal(validate(s),false);
  }
});
test('UTF-16 resource limit and invalid scalar',()=>{
  const s=snapshot();s.objects[0].text='😀'.repeat(8193);
  assert.equal(validate(s),true);assert.equal(resolveAnchorSnapshot(s).outcome,'indeterminate');
  check(s=>{s.objects[0].text=String.fromCharCode(0xD800);},'INVALID_UNICODE');
});
test('12 permanent requirement IDs and Draft version',async()=>{
  const spec=await readFile(new URL('../docs/specifications/anchor-model.md',import.meta.url),'utf8');
  assert.ok(spec.includes('| Version | '+String.fromCharCode(96)+'0.2.0'+String.fromCharCode(96)+' |'));
  assert.ok(spec.includes('| Status | Draft |'));
  assert.deepEqual([...spec.matchAll(/\*\*REQ-ANC-(\d{3}):\*\*/g)].map(x=>x[1]),Array.from({length:12},(_,i)=>String(i+1).padStart(3,'0')));
});
