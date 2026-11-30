import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import Ajv2020 from 'ajv/dist/2020.js';
import {validateExchangeReview} from '../static/tools/exchange-review-0.1.mjs';
const structural=new Ajv2020({strict:true}).compile(JSON.parse(await readFile(new URL('../static/schemas/omi-exchange-review-0.1.schema.json',import.meta.url),'utf8')));
const digest='sha256:'+'a'.repeat(64), returned='sha256:'+'b'.repeat(64);
const sample=()=>({profile:'urn:omi:profile:exchange-review:0.1.0',specVersion:'0.2.0',operation:'export',source:{format:'omi',version:'0.3.0',versionDetection:'declared',digest},target:{format:'docx',version:'2007',digest:returned},mapping:{id:'synthetic:docx',version:'0.1.0',sourceFormat:'omi',sourceVersion:'0.3.0',targetFormat:'docx',targetVersion:'2007',operation:'export',unsupportedPolicy:'report',requiredInvariants:['text','notes'],preconditions:[]},engine:{id:'synthetic',version:'0.1.0'},canonicalVersion:'0.3.0',optionsDigest:digest,policy:{originalRetained:true,authorization:'granted',externalResources:'blocked',activeContent:'blocked',maxBytes:100000,maxDepth:20,maxTimeMs:1000,privateData:'excluded'},status:'completed',coverage:'complete',diagnostics:[],identityMap:[{sourceId:'a',targetId:'b'}],validation:{outcome:'pass',evidenceDigest:digest},invariants:['text','notes'].map(id=>({id,outcome:'pass',evidenceDigest:digest}))});
const loss=()=>({code:'NOTE_DEGRADED',severity:'warning',disposition:'degraded',feature:'notes',sourceLocator:'n1',reason:'synthetic fallback',consequence:'not editable'});
function check(change=()=>{},code) {
 const s=sample();change(s);assert.equal(structural(s),true,JSON.stringify(structural.errors));
 const before=JSON.stringify(s),result=validateExchangeReview(s);
 assert.deepEqual(validateExchangeReview(s),result);assert.equal(JSON.stringify(s),before);
 assert.equal(result.outcome,code?'invalid':'valid-within-scope');
 if(code)assert.ok(result.diagnostics.some(d=>d.code===code),JSON.stringify(result));return result;
}
test('qualified complete report and disclosed loss',()=>{check();check(s=>{s.status='completed-with-loss';s.diagnostics.push({...loss(),feature:'optional-formatting'});});});
test('coverage incomplete cannot claim completion',()=>{check(s=>{s.coverage='incomplete';},'UNQUALIFIED_COMPLETION');check(s=>{s.status='completed-with-loss';s.coverage='incomplete';});});
test('loss and private data policy are separate',()=>{check(s=>s.diagnostics.push(loss()),'UNQUALIFIED_COMPLETION');check(s=>s.diagnostics.push({...loss(),disposition:'policy-excluded'}));check(s=>{s.status='completed-with-loss';},'LOSS_DISPOSITION_MISSING');});
test('exact mapping and known source version',()=>{check(s=>{s.mapping.targetVersion='other';},'MAPPING_MISMATCH');check(s=>{s.source.versionDetection='unknown';},'SOURCE_VERSION_UNKNOWN');});
test('output, original and authorization are required',()=>{check(s=>{delete s.target.digest;},'OUTPUT_MISSING');check(s=>{s.policy.originalRetained=false;},'ORIGINAL_NOT_RETAINED');check(s=>{s.policy.authorization='denied';},'POLICY_UNRESOLVED');check(s=>{s.policy.privateData='unknown';},'POLICY_UNRESOLVED');});
test('validation evidence and mandatory invariants',()=>{check(s=>{delete s.validation.evidenceDigest;},'VALIDATION_EVIDENCE_MISSING');check(s=>{s.validation.outcome='fail';},'VALIDATION_FAILED');check(s=>{s.invariants.pop();},'MANDATORY_INVARIANT_UNPROVEN');check(s=>{s.invariants[1].outcome='indeterminate';},'MANDATORY_INVARIANT_UNPROVEN');check(s=>{delete s.invariants[0].evidenceDigest;},'INVARIANT_EVIDENCE_MISSING');});
test('duplicate invariants and identity collisions',()=>{check(s=>s.invariants.push(s.invariants[0]),'DUPLICATE_INVARIANT');check(s=>s.identityMap.push({sourceId:'c',targetId:'b'}),'IDENTITY_COLLISION');});
test('failed and cancelled reports may lack output',()=>{for(const status of ['failed','cancelled'])check(s=>{s.status=status;delete s.target.digest;s.invariants=[];s.validation={outcome:'not-run'};});});
test('round trip requires evidence, matching digests and mandatory scope',()=>{const rt=s=>{s.operation=s.mapping.operation='round-trip';s.roundTrip={direction:'canonical-target-canonical',fixtureDigest:digest,returnedDigest:returned,normalization:[],exclusions:[]};};check(rt);check(s=>{rt(s);delete s.roundTrip;},'ROUND_TRIP_EVIDENCE_MISSING');check(s=>{rt(s);s.roundTrip.returnedDigest=digest;},'ROUND_TRIP_DIGEST_MISMATCH');check(s=>{rt(s);s.roundTrip.exclusions=['notes'];},'MANDATORY_INVARIANT_EXCLUDED');});
test('error cannot coexist with completion and diagnostics do not echo values',()=>{const result=check(s=>s.diagnostics.push({...loss(),severity:'error',reason:'PRIVATE'}),'ERROR_IN_COMPLETED_REPORT');assert.ok(!JSON.stringify(result).includes('PRIVATE'));});
test('structural schema rejects unknown fields, malformed digests and unbounded policy',()=>{for(const change of [s=>{s.secret='private';},s=>{s.source.digest='sha256:example';},s=>{s.policy.externalResources='allowed';},s=>{s.policy.maxDepth=999;},s=>{s.identityMap=Array(129).fill(s.identityMap[0]);}]){const s=sample();change(s);assert.equal(structural(s),false);}});
test('34 stable requirement IDs and Draft version',async()=>{const text=await readFile(new URL('../docs/specifications/import-export-model.md',import.meta.url),'utf8');assert.deepEqual([...text.matchAll(/\*\*REQ-IO-(\d{3}):\*\*/g)].map(m=>m[1]),Array.from({length:34},(_,i)=>String(i+1).padStart(3,'0')));assert.ok(text.includes('| Version | '+String.fromCharCode(96)+'0.4.0'+String.fromCharCode(96)+' |'));assert.ok(text.includes('| Status | Draft |'));});

import {validateRepresentabilityMatrix as validateMatrix,planExchangeReview as plan} from '../static/tools/exchange-representability-0.1.mjs';
const matrix=JSON.parse(await readFile(new URL('../static/examples/omi-exchange/0.1.0/representability-matrix.json',import.meta.url),'utf8'));
const matrixSchema=new Ajv2020({strict:true}).compile(JSON.parse(await readFile(new URL('../static/schemas/omi-exchange-representability-matrix-0.1.schema.json',import.meta.url),'utf8')));
test('representability matrix covers all 96 combinations without adapter claims',()=>{
 assert.equal(matrixSchema(matrix),true,JSON.stringify(matrixSchema.errors));
 assert.equal(validateMatrix(matrix).outcome,'valid-within-scope');
 assert.equal(matrix.features.length,16);
 assert.deepEqual(matrix.formats.map(f=>f.format),['docx','odt','jats','html','epub','idml']);
 assert.equal(matrix.formats.reduce((n,f)=>n+f.features.length,0),96);
});
test('matrix rejects duplicates missing rows and false adapter claims',()=>{
 for (const change of [m=>m.features[1].id=m.features[0].id,m=>m.formats[1].format=m.formats[0].format,m=>m.formats[0].features.pop(),m=>m.formats[0].features[1].feature=m.formats[0].features[0].feature,m=>m.formats[0].export='verified',m=>m.formats[0].features[0].construct=null]){
   const m=structuredClone(matrix);change(m);assert.equal(validateMatrix(m).outcome,'invalid');
 }
});
test('schema forbids claiming verified converters and unsupported proof',()=>{
 for(const change of [m=>m.formats[0].import='verified',m=>m.formats[0].features[0].evidence='unsupported',m=>m.status='approved']){
   const m=structuredClone(matrix);change(m);assert.equal(matrixSchema(m),false);
 }
});
test('preflight distinguishes projected observed candidate and unassessed',()=>{
 const r=plan(matrix,{format:'idml',direction:'export',required:['text','page-layout','notes','asset-bytes']});
 assert.equal(r.outcome,'indeterminate');assert.equal(r.coverage,'incomplete');
 assert.deepEqual(r.features.map(f=>f.evidence),['projected','observed','candidate','unassessed']);
 assert.deepEqual(r.features.map(f=>f.action),['independent-semantic-check','extend-semantic-projection','verify-mapping-and-adapter','investigate-feature']);
 assert.ok(r.features.every(f=>f.adapterStatus==='unverified'));
});
test('preflight preserves priorities and does not mutate matrix',()=>{
 const before=JSON.stringify(matrix),opts={format:'jats',direction:'import',required:['notes','bibliography'],optional:['style-declarations']};
 const r=plan(matrix,opts);assert.deepEqual(r,plan(matrix,opts));assert.equal(JSON.stringify(matrix),before);
 assert.deepEqual(r.features.map(f=>f.priority),['required','required','optional']);
});
test('invalid feature requests fail closed',()=>{
 for(const opts of [{format:'pdf',direction:'export',required:['text']},{format:'html',direction:'round-trip',required:['text']},{format:'html',direction:'import',required:['text'],optional:['text']},{format:'html',direction:'import',required:['missing']},{format:'html',direction:'import',required:[]}]){
   const r=plan(matrix,opts);assert.equal(r.outcome,'indeterminate');assert.deepEqual(r.features,[]);assert.ok(r.diagnostics.length);
 }
});
test('representability boundaries remain explicit',()=>{
 for(const [format,feature,evidence] of [['docx','notes','projected'],['odt','table-grid','observed'],['jats','bibliography','projected'],['html','asset-bytes','unassessed'],['epub','note-calls','candidate'],['idml','page-layout','observed']]){
   assert.equal(matrix.formats.find(f=>f.format===format).features.find(r=>r.feature===feature).evidence,evidence);
 }
 assert.ok(matrix.formats.every(f=>f.features.find(r=>r.feature==='effective-rendering').evidence==='unassessed'));
});
