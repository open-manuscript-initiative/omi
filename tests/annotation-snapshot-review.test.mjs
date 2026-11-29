import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import Ajv2020 from 'ajv/dist/2020.js';
import {validateAnnotationSnapshot,projectPublicNotes} from '../static/tools/annotation-snapshot-review-0.1.mjs';
const read=async p=>JSON.parse(await readFile(new URL(p,import.meta.url),'utf8'));
const ajv=new Ajv2020({strict:true});
ajv.addSchema(await read('../static/schemas/omi-anchor-snapshot-0.1.schema.json'));
const structural=ajv.compile(await read('../static/schemas/omi-annotation-snapshot-0.1.schema.json'));
const note=(id='n')=>({id,kind:'footnote',anchorIds:['a'],body:{format:'text/plain',text:'Árvíztűrő 😀'},audience:'public',state:'open'});
const snapshot=()=>({profile:'urn:omi:profile:annotation-snapshot-review:0.1.0',documentId:'d',revisionId:'r1',anchorSnapshot:{profile:'urn:omi:profile:anchor-snapshot-review:0.1.0',documentId:'d',revisionId:'r1',objects:[{id:'b',text:'Text'}],anchors:[{id:'a',targets:[{objectId:'b',revisionId:'r1',selector:{kind:'object'}}]}]},annotations:[note()]});
function check(change,code){
  const s=snapshot();change(s);assert.equal(structural(s),true,JSON.stringify(structural.errors));
  const before=JSON.stringify(s),result=validateAnnotationSnapshot(s);
  assert.deepEqual(validateAnnotationSnapshot(s),result);
  assert.equal(result.outcome,code?'invalid':'valid-within-scope');
  if(code){assert.ok(result.diagnostics.some(d=>d.code===code));assert.deepEqual(projectPublicNotes(s).annotations,[]);}
  assert.equal(JSON.stringify(s),before);return s;
}
test('valid public note and detached projection',()=>{const s=check(()=>{}),p=projectPublicNotes(s);assert.deepEqual(p.annotations,[{id:'n',kind:'footnote',anchorIds:['a'],body:{format:'text/plain',text:'Árvíztűrő 😀'}}]);p.annotations[0].anchorIds.push('x');assert.deepEqual(s.annotations[0].anchorIds,['a']);});
test('identity collisions across all collections',()=>{for(const id of ['a','b','n'])check(s=>s.annotations.push(note(id)),'IDENTITY_COLLISION');});
test('missing anchor and duplicate references',()=>{check(s=>{s.annotations[0].anchorIds=['missing'];},'MISSING_ANCHOR');check(s=>{s.annotations[0].anchorIds=['a','a'];},'DUPLICATE_ANCHOR_REFERENCE');});
test('stale anchor cannot silently resolve',()=>check(s=>{s.anchorSnapshot.anchors[0].targets[0].revisionId='r0';},'ANCHOR_SNAPSHOT_INVALID'));
test('cross-revision and cross-document envelope rejected',()=>{check(s=>{s.revisionId='r2';},'ANCHOR_SCOPE_MISMATCH');check(s=>{s.documentId='other';},'ANCHOR_SCOPE_MISMATCH');});
test('private notes excluded from public projection',()=>{const s=check(s=>s.annotations.push({...note('private'),audience:'editor-only',body:{format:'text/plain',text:'PRIVATE'}}));assert.equal(projectPublicNotes(s).annotations.length,1);assert.ok(!JSON.stringify(projectPublicNotes(s)).includes('PRIVATE'));});
test('non-note public payload rejected',()=>{for(const kind of ['comment','review','editorial','translator-note'])check(s=>{s.annotations[0].kind=kind;},'PUBLIC_KIND_FORBIDDEN');});
test('withdrawn parent suppresses eligible descendant',()=>{const s=check(s=>{s.annotations[0].state='withdrawn';s.annotations.push({...note('child'),parentId:'n'});});assert.deepEqual(projectPublicNotes(s).annotations,[]);});
test('valid narrower audience reply',()=>{const s=check(s=>s.annotations.push({...note('child'),parentId:'n',audience:'editor-only'}));assert.deepEqual(projectPublicNotes(s).annotations.map(a=>a.id),['n']);});
test('reply cannot widen parent audience',()=>check(s=>{s.annotations[0].audience='editor-only';s.annotations.push({...note('child'),parentId:'n'});},'AUDIENCE_ESCALATION'));
test('missing parent and mismatching thread kind',()=>{check(s=>{s.annotations[0].parentId='missing';},'MISSING_PARENT');check(s=>s.annotations.push({...note('child'),kind:'endnote',parentId:'n'}),'INCOMPATIBLE_THREAD');});
test('self and mutual thread cycle',()=>{check(s=>{s.annotations[0].parentId='n';},'THREAD_CYCLE');check(s=>{s.annotations[0].parentId='child';s.annotations.push({...note('child'),parentId:'n'});},'THREAD_CYCLE');});
test('schema rejects absent audience, unknown body and absent anchors',()=>{for(const change of [s=>{delete s.annotations[0].audience;},s=>{s.annotations[0].body.format='text/html';},s=>{s.annotations[0].anchorIds=[];}]){const s=snapshot();change(s);assert.equal(structural(s),false);}});
test('Unicode and resource exhaustion never grant public output',()=>{check(s=>{s.annotations[0].body.text=String.fromCharCode(0xd800);},'INVALID_UNICODE');const s=snapshot();s.annotations[0].body.text='😀'.repeat(8193);assert.equal(structural(s),true);assert.equal(validateAnnotationSnapshot(s).outcome,'indeterminate');assert.deepEqual(projectPublicNotes(s).annotations,[]);});
test('diagnostics contain no private body or ID',()=>{const s=check(s=>{s.annotations[0].id='PRIVATE-ID';s.annotations[0].body.text='PRIVATE-BODY';s.annotations[0].kind='review';},'PUBLIC_KIND_FORBIDDEN');const json=JSON.stringify(validateAnnotationSnapshot(s));assert.ok(!json.includes('PRIVATE'));});
test('18 permanent requirements and Draft version',async()=>{const text=await readFile(new URL('../docs/specifications/annotation-model.md',import.meta.url),'utf8');assert.ok(text.includes('| Version | '+String.fromCharCode(96)+'0.3.0'+String.fromCharCode(96)+' |'));assert.ok(text.includes('| Status | Draft |'));assert.deepEqual([...text.matchAll(/\*\*REQ-ANN-(\d{3}):\*\*/g)].map(m=>m[1]),Array.from({length:18},(_,i)=>String(i+1).padStart(3,'0')));});
