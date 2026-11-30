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

import {createHash} from 'node:crypto';
import {reviewLossEvidence} from '../scripts/review-exchange-loss-evidence.mjs';
const hash=v=>'sha256:'+createHash('sha256').update(v).digest('hex');
const encode=v=>Buffer.from(JSON.stringify(v));
function lossEvidenceFixture() {
 const sourceBytes=Buffer.from('synthetic source'),targetBytes=Buffer.from('synthetic target');
 const payload=Buffer.from('synthetic opaque bytes'),payloadDigest=hash(payload);
 const review=sample();
 review.source.digest=hash(sourceBytes);review.target.digest=hash(targetBytes);
 review.status='completed-with-loss';
 review.diagnostics=[
  {...loss(),feature:'optional-formatting',sourceLocator:'f1',disposition:'omitted'},
  {...loss(),feature:'extension',sourceLocator:'e1',disposition:'opaque'},
  {...loss(),feature:'private-review-data',sourceLocator:'p1',disposition:'policy-excluded'}
 ];
 const scopes=review.diagnostics.map(d=>({feature:d.feature,identityScope:'stable-source-identities',
   sourceProducer:'source-inspector',targetProducer:'target-inspector',sourceComplete:true,targetComplete:true,
   source:[{id:d.sourceLocator,digest:payloadDigest}],
   target:d.disposition==='opaque'?[{id:d.sourceLocator,digest:payloadDigest,storage:'opaque'}]:[]}));
 const manifest={profile:'urn:omi:profile:exchange-loss-evidence:0.1.0',
   reviewDigest:hash(encode(review)),sourceDigest:review.source.digest,targetDigest:review.target.digest,scopes,
   claims:review.diagnostics.map((d,i)=>({diagnosticIndex:i,sourceId:d.sourceLocator,disposition:d.disposition,
     ...(d.disposition==='policy-excluded'?{policyDecision:{decision:'exclude',feature:'private-review-data',sourceId:'p1',authority:'policy-owner'}}:{})}))};
 const opaquePayloads=new Map([[payloadDigest,payload]]);
 return {review,manifest,sourceBytes,targetBytes,opaquePayloads};
}
function reviewEvidence(f=lossEvidenceFixture()) {
 return reviewLossEvidence({reviewBytes:encode(f.review),evidenceBytes:encode(f.manifest),
   sourceBytes:f.sourceBytes,targetBytes:f.targetBytes,opaquePayloads:f.opaquePayloads});
}
function bindReview(f) {f.manifest.reviewDigest=hash(encode(f.review));return f;}
test('loss claims consistent with attested evidence but no conformance pass',()=>{
 const f=lossEvidenceFixture(),before=JSON.stringify([f.review,f.manifest]);
 const result=reviewEvidence(f);
 assert.equal(result.outcome,'indeterminate');assert.equal(result.coverage,'incomplete');
 assert.deepEqual(result.claims.map(x=>x.disposition),['omitted','opaque','policy-excluded']);
 assert.deepEqual(result.claims.map(x=>x.bytePayloadChecked),[false,true,false]);
 assert.ok(result.claims.every(x=>x.outcome==='consistent-with-attested-evidence'));
 assert.deepEqual(reviewEvidence(f),result);assert.equal(JSON.stringify([f.review,f.manifest]),before);
});
test('exact source target and report digest binding',()=>{
 for(const change of [f=>f.sourceBytes=Buffer.from('different source'),f=>f.targetBytes=Buffer.from('different target'),f=>f.review.diagnostics[0].reason='changed']){
  const f=lossEvidenceFixture();change(f);assert.deepEqual(reviewEvidence(f).diagnostics,['ARTIFACT_BINDING_MISMATCH']);
 }
});
test('omission needs complete independent attested inventories',()=>{
 for(const [change,code] of [
  [f=>f.manifest.scopes[0].sourceComplete=false,'INCOMPLETE_INVENTORY'],
  [f=>f.manifest.scopes[0].targetComplete=false,'INCOMPLETE_INVENTORY'],
  [f=>f.manifest.scopes[0].targetProducer=f.manifest.scopes[0].sourceProducer,'INDEPENDENT_PRODUCER_IDS_REQUIRED'],
  [f=>f.manifest.scopes[0].source=[],'SOURCE_OBJECT_NOT_ATTESTED'],
  [f=>f.manifest.scopes[0].target=[{...f.manifest.scopes[0].source[0],storage:'semantic'}],'ABSENCE_CONTRADICTED'],
  [f=>f.review.identityMap.push({sourceId:'f1',targetId:'mapped'}),'ABSENCE_CONTRADICTED']
 ]) {const f=lossEvidenceFixture();change(f);bindReview(f);assert.deepEqual(reviewEvidence(f).diagnostics,[code]);}
});
test('opaque claim requires matching sidecar bytes and attested digest',()=>{
 for(const [change,code] of [
  [f=>f.opaquePayloads.clear(),'OPAQUE_PAYLOAD_MISSING'],
  [f=>f.manifest.scopes[1].target[0].storage='semantic','OPAQUE_INVENTORY_MISMATCH'],
  [f=>f.manifest.scopes[1].target[0].digest=digest,'OPAQUE_INVENTORY_MISMATCH'],
  [f=>f.opaquePayloads.set([...f.opaquePayloads.keys()][0],Buffer.from('tampered')),'OPAQUE_DIGEST_MISMATCH']
 ]) {const f=lossEvidenceFixture();change(f);assert.deepEqual(reviewEvidence(f).diagnostics,[code]);}
});
test('policy exclusion requires explicit scoped decision and granted policy',()=>{
 for(const change of [f=>delete f.manifest.claims[2].policyDecision,f=>f.manifest.claims[2].policyDecision.sourceId='other',f=>f.review.policy.privateData='included']){
  const f=lossEvidenceFixture();change(f);bindReview(f);assert.deepEqual(reviewEvidence(f).diagnostics,['POLICY_EXCLUSION_UNSUPPORTED']);
 }
});
test('missing duplicate or conflicting claim evidence fails closed',()=>{
 for(const [change,code] of [
  [f=>f.manifest.claims.pop(),'MISSING_DIAGNOSTIC_EVIDENCE'],
  [f=>f.manifest.claims.push(f.manifest.claims[0]),'DUPLICATE_DIAGNOSTIC_CLAIM'],
  [f=>f.manifest.scopes.push(f.manifest.scopes[0]),'DUPLICATE_FEATURE_SCOPE'],
  [f=>f.manifest.scopes[0].source.push(f.manifest.scopes[0].source[0]),'DUPLICATE_INVENTORY_ID'],
  [f=>f.manifest.claims[0].sourceId='other','CLAIM_DIAGNOSTIC_MISMATCH'],
  [f=>f.manifest.scopes.shift(),'MISSING_FEATURE_SCOPE']
 ]) {const f=lossEvidenceFixture();change(f);assert.deepEqual(reviewEvidence(f).diagnostics,[code]);}
});
test('schema and report limits reject unsupported claims and malformed inputs',()=>{
 const f=lossEvidenceFixture();f.manifest.claims[0].disposition='preserved';assert.deepEqual(reviewEvidence(f).diagnostics,['SCHEMA_INVALID']);
 const g=lossEvidenceFixture();g.review.status='completed';bindReview(g);assert.deepEqual(reviewEvidence(g).diagnostics,['EXCHANGE_REVIEW_INVALID']);
 const h=lossEvidenceFixture();h.sourceBytes=Buffer.alloc(4*1024*1024+1);assert.deepEqual(reviewEvidence(h).diagnostics,['RESOURCE_OR_INPUT_LIMIT']);
 assert.deepEqual(reviewLossEvidence({reviewBytes:Buffer.from('{'),evidenceBytes:Buffer.from('{}'),sourceBytes:Buffer.alloc(0),targetBytes:Buffer.alloc(0)}).diagnostics,['INVALID_JSON']);
});

import {reviewExchangeValidation} from '../scripts/review-exchange-validation-evidence.mjs';
import {summarizeValidation} from '../static/tools/validation-report-review-0.1.mjs';
function validationBridgeFixture() {
 const targetBytes=Buffer.from('synthetic target bytes');
 const expectedManifest={id:'synthetic-raw-target',version:'0.1.0',checks:[{id:'raw-structure',version:'0.1.0'},{id:'raw-references',version:'0.1.0'}]};
 const expectedRepresentation='docx';
 const report={profile:'urn:omi:profile:validation-report-review:0.1.0',id:'synthetic-validation',createdAt:'2026-11-30T00:00:00Z',
  manifest:structuredClone(expectedManifest),subject:{kind:'raw-file',representation:expectedRepresentation,stateDigest:{algorithm:'sha256',value:hash(targetBytes).slice(7),canonicalization:'raw-file-bytes'}},
  checks:expectedManifest.checks.map(c=>({...c,status:'pass',complete:true,truncated:false,knownError:false,diagnosticIds:[]})),diagnostics:[],exclusions:['Semantic equivalence not assessed']};
 report.summary=summarizeValidation(report.checks,report.diagnostics);
 const exchange=sample();exchange.target.digest=hash(targetBytes);exchange.validation={outcome:'pass',evidenceDigest:hash(encode(report))};
 return {exchange,report,targetBytes,expectedManifest,expectedRepresentation};
}
function bridge(f=validationBridgeFixture()) {
 return reviewExchangeValidation({exchangeBytes:encode(f.exchange),validationBytes:f.report===undefined?undefined:encode(f.report),
  targetBytes:f.targetBytes,expectedManifest:f.expectedManifest,expectedRepresentation:f.expectedRepresentation});
}
function bindValidation(f) {f.exchange.validation.evidenceDigest=hash(encode(f.report));return f;}
function validationFinding(f) {
 const c=f.report.checks[0];Object.assign(c,{status:'fail',knownError:true,diagnosticIds:['finding-1']});
 f.report.diagnostics=[{id:'finding-1',checkId:c.id,checkVersion:c.version,code:'RAW_FINDING',severity:'error',path:''}];
 f.report.summary=summarizeValidation(f.report.checks,f.report.diagnostics);
}
test('SPEC-180 bridge binds reported pass without claiming executed validation',()=>{
 const f=validationBridgeFixture(),before=JSON.stringify(f);
 const result=bridge(f);assert.equal(result.outcome,'indeterminate');assert.equal(result.coverage,'incomplete');
 assert.equal(result.validationOutcome,'reported-pass');assert.equal(result.targetDigest,hash(f.targetBytes));
 assert.equal(result.reportDigest,hash(encode(f.report)));assert.deepEqual(bridge(f),result);assert.equal(JSON.stringify(f),before);
});
test('SPEC-180 bridge rejects changed target or report bytes',()=>{
 for(const [change,code] of [[f=>f.targetBytes=Buffer.from('other'),'TARGET_DIGEST_MISMATCH'],[f=>f.report.id='other','VALIDATION_REPORT_DIGEST_MISMATCH']]){
  const f=validationBridgeFixture();change(f);assert.deepEqual(bridge(f).diagnostics,[code]);
 }
});
test('SPEC-180 bridge rejects stale raw digest, wrong representation or canonicalization',()=>{
 for(const change of [f=>f.report.subject.stateDigest.value='f'.repeat(64),f=>f.report.subject.representation='html',f=>f.report.subject.stateDigest.canonicalization='canonical-json']){
  const f=validationBridgeFixture();change(f);bindValidation(f);assert.deepEqual(bridge(f).diagnostics,['STALE_OR_WRONG_TARGET_VALIDATION']);
 }
});
test('SPEC-180 bridge cannot substitute working state or revision for raw artifact',()=>{
 for(const change of [f=>f.report.subject.kind='working-state',f=>f.report.subject.manuscriptId='m1',f=>f.report.subject.evidenceDigest=structuredClone(f.report.subject.stateDigest)]){
  const f=validationBridgeFixture();change(f);bindValidation(f);assert.deepEqual(bridge(f).diagnostics,['UNSUPPORTED_SUBJECT_BINDING']);
 }
});
test('SPEC-180 bridge requires independent expected profile',()=>{
 const f=validationBridgeFixture();delete f.expectedManifest;assert.deepEqual(bridge(f).diagnostics,['TRUSTED_PROFILE_UNAVAILABLE']);
 const g=validationBridgeFixture();g.report.manifest.checks.pop();g.report.checks.pop();g.report.summary=summarizeValidation(g.report.checks,[]);bindValidation(g);
 assert.deepEqual(bridge(g).diagnostics,['VALIDATION_REPORT_INCONSISTENT']);
 const h=validationBridgeFixture();h.expectedManifest.checks=[];assert.deepEqual(bridge(h).diagnostics,['TRUSTED_PROFILE_INVALID']);
});
test('SPEC-180 bridge rejects incomplete and forged pass summaries',()=>{
 for(const status of ['skipped','error']){
  const f=validationBridgeFixture();Object.assign(f.report.checks[0],{status,complete:false});
  f.report.summary=summarizeValidation(f.report.checks,[]);bindValidation(f);assert.deepEqual(bridge(f).diagnostics,['INDETERMINATE_VALIDATION_CLAIM']);
  f.report.summary.outcome='valid';bindValidation(f);assert.deepEqual(bridge(f).diagnostics,['VALIDATION_REPORT_INCONSISTENT']);
 }
});
test('SPEC-180 bridge distinguishes reported failure and outcome mismatch',()=>{
 const f=validationBridgeFixture();validationFinding(f);bindValidation(f);
 assert.deepEqual(bridge(f).diagnostics,['VALIDATION_OUTCOME_MISMATCH']);
 f.exchange.status='failed';f.exchange.validation.outcome='fail';
 assert.equal(bridge(f).validationOutcome,'reported-fail');
});
test('SPEC-180 bridge does not accept completion with no validation',()=>{
 const f=validationBridgeFixture();f.exchange.status='completed-with-loss';f.exchange.coverage='incomplete';f.exchange.validation={outcome:'not-run'};delete f.report;
 assert.deepEqual(bridge(f).diagnostics,['COMPLETION_REQUIRES_VALIDATION']);
 f.exchange.status='failed';assert.deepEqual(bridge(f).diagnostics,['VALIDATION_NOT_RUN']);
 const g=validationBridgeFixture();delete g.report;assert.deepEqual(bridge(g).diagnostics,['VALIDATION_EVIDENCE_UNAVAILABLE']);
});
test('SPEC-180 bridge checks schema and resource bounds',()=>{
 const f=validationBridgeFixture();f.report.createdAt='not-a-date';bindValidation(f);assert.deepEqual(bridge(f).diagnostics,['VALIDATION_SCHEMA_INVALID']);
 const g=validationBridgeFixture();g.targetBytes=Buffer.alloc(4*1024*1024+1);assert.deepEqual(bridge(g).diagnostics,['RESOURCE_OR_INPUT_LIMIT']);
 assert.deepEqual(reviewExchangeValidation({exchangeBytes:Buffer.from('{'),targetBytes:Buffer.alloc(0)}).diagnostics,['INVALID_JSON']);
});
