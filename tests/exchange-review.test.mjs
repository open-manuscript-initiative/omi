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
test('34 stable requirement IDs and Draft version',async()=>{const text=await readFile(new URL('../docs/specifications/import-export-model.md',import.meta.url),'utf8');assert.deepEqual([...text.matchAll(/\*\*REQ-IO-(\d{3}):\*\*/g)].map(m=>m[1]),Array.from({length:34},(_,i)=>String(i+1).padStart(3,'0')));assert.ok(text.includes('| Version | '+String.fromCharCode(96)+'0.7.0'+String.fromCharCode(96)+' |'));assert.ok(text.includes('| Status | Draft |'));});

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


import {validateMappingProfile,negotiateMappingProfile} from '../static/tools/mapping-profile-0.1.mjs';
const mappingStructural=new Ajv2020({strict:true}).compile(JSON.parse(await readFile(new URL('../static/schemas/omi-mapping-profile-0.1.schema.json',import.meta.url),'utf8')));
const mappingExample=JSON.parse(await readFile(new URL('../static/examples/omi-exchange/0.1.0/canonical-mapping-profile.json',import.meta.url),'utf8'));
const mappingSample=()=>structuredClone(mappingExample);
function mappingRequest(p=mappingExample){
  return {specVersion:p.specVersion,operation:p.operation,mapping:{id:p.id,version:p.version},
    source:{format:p.source.format,version:p.source.versions[0],versionDetection:'declared'},
    target:{format:p.target.format,version:p.target.versions[0]},canonicalVersion:p.canonicalVersion,
    requiredInvariants:[...p.invariants.required],satisfiedPreconditions:[...p.preconditions],
    policy:{authorization:'granted',externalResources:'blocked',activeContent:'blocked',originalRetained:true}};
}
function mappingCheck(change,code){
  const p=mappingSample();change(p);assert.equal(mappingStructural(p),true,JSON.stringify(mappingStructural.errors));
  const before=JSON.stringify(p),actual=validateMappingProfile(p);
  assert.equal(actual.outcome,'invalid');assert.ok(actual.diagnostics.some(d=>d.code===code),JSON.stringify(actual));
  assert.equal(JSON.stringify(p),before);assert.deepEqual(validateMappingProfile(p),actual);
}
function negotiationCheck(change,code){
  const p=mappingSample(),r=mappingRequest(p);change(r);
  const before=JSON.stringify([p,r]),actual=negotiateMappingProfile(p,r);
  assert.equal(actual.outcome,'incompatible');assert.ok(actual.diagnostics.some(d=>d.code===code),JSON.stringify(actual));
  assert.equal(JSON.stringify([p,r]),before);assert.deepEqual(negotiateMappingProfile(p,r),actual);
}
test('candidate mapping profile and exact canonical import/export routes',()=>{
  const p=mappingSample();assert.equal(mappingStructural(p),true,JSON.stringify(mappingStructural.errors));
  assert.deepEqual(validateMappingProfile(p),{outcome:'valid-within-scope',diagnostics:[]});
  assert.deepEqual(negotiateMappingProfile(p,mappingRequest(p)),{outcome:'compatible-within-scope',diagnostics:[]});
  p.operation='export';[p.source,p.target]=[p.target,p.source];
  for(const r of p.rules.filter(r=>r.targetConstructs.length))[r.sourceConstructs,r.targetConstructs]=[r.targetConstructs,r.sourceConstructs];
  p.rules=p.rules.filter(r=>r.disposition!=='omitted');
  assert.equal(mappingStructural(p),true,JSON.stringify(mappingStructural.errors));
  assert.equal(negotiateMappingProfile(p,mappingRequest(p)).outcome,'compatible-within-scope');
});
test('mapping schema bounds, exact version syntax and closed fields',()=>{
  for(const change of [p=>p.extra=true,p=>p.version='1.0',p=>p.source.versions=['*'],
    p=>p.source.versions=Array.from({length:33},(_,i)=>'v'+i),
    p=>p.rules[0].sourceConstructs=[],p=>p.rules[0].sourceConstructs=['x\nPRIVATE'],
    p=>p.rules[0].identity='invent',p=>p.invariants.required=[]]){
    const p=mappingSample();change(p);assert.equal(mappingStructural(p),false,JSON.stringify(p));
  }
});
test('mapping route and canonical version consistency',()=>{
  mappingCheck(p=>p.target.format='html','CANONICAL_ROUTE_REQUIRED');
  mappingCheck(p=>p.target.versions=['0.4.0'],'CANONICAL_VERSION_MISMATCH');
  mappingCheck(p=>p.target.versions.push('0.4.0'),'CANONICAL_VERSION_MISMATCH');
});
test('mapping rule identity and selector ambiguity',()=>{
  mappingCheck(p=>p.rules[1].id=p.rules[0].id,'DUPLICATE_RULE_ID');
  mappingCheck(p=>p.rules[1].sourceConstructs.push(p.rules[0].sourceConstructs[0]),'AMBIGUOUS_SOURCE_CONSTRUCT');
});
test('mapping required invariant coverage and loss rejection',()=>{
  mappingCheck(p=>p.invariants.optional.push('text'),'INVALID_INVARIANT_INVENTORY');
  mappingCheck(p=>p.rules[0].invariants=['missing'],'UNKNOWN_INVARIANT');
  mappingCheck(p=>p.rules[0].invariants=[],'REQUIRED_INVARIANT_UNMAPPED');
  mappingCheck(p=>{p.rules[0].disposition='degraded';p.rules[0].transformation='fallback';},'REQUIRED_INVARIANT_LOSS');
});
test('mapping declared fallback, identity and unsupported policy',()=>{
  mappingCheck(p=>p.rules[1].transformation=null,'TRANSFORMATION_REQUIRED');
  mappingCheck(p=>p.rules[0].transformation='other','UNDECLARED_NORMALIZATION');
  mappingCheck(p=>p.rules[0].identity='generate','PRESERVATION_CONFLICT');
  mappingCheck(p=>p.rules[3].targetConstructs=['bogus'],'INVALID_ABSENT_RULE');
  mappingCheck(p=>p.rules[0].targetConstructs=[],'TARGET_CONSTRUCT_REQUIRED');
  mappingCheck(p=>p.unsupportedPolicy='reject','REJECT_POLICY_MISMATCH');
  mappingCheck(p=>{p.rules[3].disposition='opaque';p.rules[3].transformation='retain';p.rules[3].targetConstructs=['opaque'];p.rules[3].cardinality='one-to-one';},'OPAQUE_POLICY_MISMATCH');
});
test('mapping negotiation rejects unknown versions and silent revision substitution',()=>{
  negotiationCheck(r=>r.mapping.version='0.2.0','MAPPING_IDENTITY_MISMATCH');
  negotiationCheck(r=>r.mapping.id='urn:omi:mapping:other','MAPPING_IDENTITY_MISMATCH');
  negotiationCheck(r=>r.specVersion='0.8.0','SPEC_REVISION_MISMATCH');
  negotiationCheck(r=>r.source.versionDetection='unknown','SOURCE_VERSION_UNKNOWN');
  negotiationCheck(r=>r.source.version='ECMA-376-6','SOURCE_VERSION_UNSUPPORTED');
  negotiationCheck(r=>r.target.version='0.4.0','TARGET_VERSION_UNSUPPORTED');
  negotiationCheck(r=>r.canonicalVersion='0.4.0','CANONICAL_VERSION_MISMATCH');
  negotiationCheck(r=>r.operation='export','ROUTE_MISMATCH');
});
test('mapping negotiation requires preconditions, invariants and policy',()=>{
  negotiationCheck(r=>r.satisfiedPreconditions.pop(),'PRECONDITION_UNSATISFIED');
  negotiationCheck(r=>r.requiredInvariants.push('pagination'),'REQUIRED_INVARIANT_UNAVAILABLE');
  for(const change of [r=>r.policy.authorization='unknown',r=>r.policy.externalResources='allowed',
    r=>r.policy.activeContent='allowed',r=>r.policy.originalRetained=false])negotiationCheck(change,'POLICY_UNRESOLVED');
});
test('mapping reviewer does not mutate or disclose supplied private values',()=>{
  const p=mappingSample();p.rules[0].identity='generate';p.rules[0].sourceConstructs=['PRIVATE'];
  assert.equal(mappingStructural(p),true);
  assert.ok(!JSON.stringify(validateMappingProfile(p)).includes('PRIVATE'));
  assert.equal(validateMappingProfile(null).outcome,'invalid');
  assert.equal(negotiateMappingProfile(mappingSample(),null).outcome,'invalid');
});


const mappingNegotiationStructural=new Ajv2020({strict:true}).compile(JSON.parse(await readFile(new URL('../static/schemas/omi-mapping-negotiation-0.1.schema.json',import.meta.url),'utf8')));
test('mapping negotiation input schema accepts bounded declarations, not arbitrary fields',()=>{
  const r=mappingRequest();assert.equal(mappingNegotiationStructural(r),true,JSON.stringify(mappingNegotiationStructural.errors));
  r.source.versionDetection='unknown';delete r.source.version;
  assert.equal(mappingNegotiationStructural(r),true);assert.equal(negotiateMappingProfile(mappingExample,r).outcome,'incompatible');
  for(const change of [r=>r.extra=true,r=>r.mapping.version='*',r=>r.source.version='*',
    r=>r.requiredInvariants=Array.from({length:129},(_,i)=>'i'+i),r=>r.policy.originalRetained='yes']){
    const invalid=mappingRequest();change(invalid);assert.equal(mappingNegotiationStructural(invalid),false);
  }
});


import {reviewTransformation} from '../scripts/review-transformation-contract.mjs';

const transformationJSON=value=>Buffer.from(JSON.stringify(value),'utf8');
const transformationDigest=value=>'sha256:'+createHash('sha256').update(value).digest('hex');
function transformationFixture(){
  const p=mappingSample(),profileBytes=transformationJSON(p);
  const sourceBytes=Buffer.from('synthetic input'),optionsBytes=Buffer.from('{}'),outputBytes=Buffer.from('synthetic candidate');
  const q={profile:'urn:omi:profile:transformation-request:0.1.0',requestId:'job-1',negotiation:mappingRequest(p),
    mappingDigest:transformationDigest(profileBytes),sourceArtifact:{digest:transformationDigest(sourceBytes),bytes:sourceBytes.length},
    optionsDigest:transformationDigest(optionsBytes),engine:{id:'reference-engine',version:'0.1.0'},
    limits:{maxBytes:100000,maxDepth:32,maxTimeMs:1000},privateData:'excluded',purpose:'semantic-interchange',commitMode:'review-only'};
  const r={profile:'urn:omi:profile:transformation-result:0.1.0',requestId:q.requestId,requestDigest:transformationDigest(transformationJSON(q)),
    mappingDigest:q.mappingDigest,sourceDigest:q.sourceArtifact.digest,engine:{...q.engine},status:'completed',coverage:'complete',
    candidate:{format:q.negotiation.target.format,version:q.negotiation.target.version,digest:transformationDigest(outputBytes),
      bytes:outputBytes.length,acceptance:'review-required'},
    validation:{outcome:'pass',subjectDigest:transformationDigest(outputBytes),evidenceDigest:transformationDigest(Buffer.from('reported validation'))},
    invariants:[...p.invariants.required,...p.invariants.optional].map(id=>({id,outcome:'pass',evidenceDigest:transformationDigest(Buffer.from(id))})),
    loss:{state:'none-known',reportDigest:null},recovery:{originalDigest:q.sourceArtifact.digest,retained:true},terminationCode:null};
  return {p,q,r,profileBytes,sourceBytes,optionsBytes,outputBytes};
}
function transformationInput(f,bind=true){
  const requestBytes=transformationJSON(f.q);
  if(bind)f.r.requestDigest=transformationDigest(requestBytes);
  return {profileBytes:f.profileBytes,requestBytes,resultBytes:transformationJSON(f.r),
    sourceBytes:f.sourceBytes,optionsBytes:f.optionsBytes,outputBytes:f.outputBytes,lossReportBytes:f.lossReportBytes};
}
function transformationCheck(change,code,bind=true){
  const f=transformationFixture();change(f);
  const input=transformationInput(f,bind),before=JSON.stringify(input),actual=reviewTransformation(input);
  assert.equal(actual.outcome,'invalid');assert.ok(actual.diagnostics.some(d=>d.code===code),JSON.stringify(actual));
  assert.equal(JSON.stringify(input),before);assert.deepEqual(reviewTransformation(input),actual);
}
test('candidate transformation binds exact artifacts but does not certify evidence',()=>{
  const f=transformationFixture(),input=transformationInput(f);
  const actual=reviewTransformation(input);
  assert.equal(actual.outcome,'consistent-within-scope');
  assert.equal(actual.coverage,'incomplete');
  assert.equal(actual.evidenceStatus,'unverified');
  assert.ok(actual.diagnostics.some(d=>d.code==='NO_COMMIT_AUTHORIZATION'));
  assert.deepEqual(reviewTransformation(input),actual);
});
test('transformation rejects stale request, mapping and engine bindings',()=>{
  transformationCheck(f=>f.q.purpose='publication-projection','REQUEST_BINDING_MISMATCH',false);
  transformationCheck(f=>f.profileBytes=Buffer.concat([f.profileBytes,Buffer.from(' ')]),'MAPPING_DIGEST_MISMATCH');
  transformationCheck(f=>f.r.mappingDigest=transformationDigest(Buffer.from('other')),'MAPPING_DIGEST_MISMATCH');
  transformationCheck(f=>f.r.engine.version='0.2.0','ENGINE_MISMATCH');
  transformationCheck(f=>f.r.requestId='job-2','REQUEST_BINDING_MISMATCH');
});
test('transformation input, options and output raw bytes are independently hashed',()=>{
  transformationCheck(f=>f.sourceBytes=Buffer.from('different'),'SOURCE_BINDING_MISMATCH');
  transformationCheck(f=>f.optionsBytes=Buffer.from('{"changed":true}'),'OPTIONS_DIGEST_MISMATCH');
  transformationCheck(f=>f.outputBytes=Buffer.from('different'),'OUTPUT_BINDING_MISMATCH');
  transformationCheck(f=>f.r.candidate.bytes++,'OUTPUT_BINDING_MISMATCH');
  transformationCheck(f=>delete f.outputBytes,'CANDIDATE_REQUIRED');
  transformationCheck(f=>f.r.candidate.version='0.4.0','TARGET_ROUTE_MISMATCH');
});
test('transformation blocks unqualified completion and stale validation subjects',()=>{
  transformationCheck(f=>f.r.validation.outcome='fail','COMPLETION_REQUIRES_VALIDATION');
  transformationCheck(f=>f.r.validation.evidenceDigest=null,'COMPLETION_REQUIRES_VALIDATION');
  transformationCheck(f=>f.r.validation.subjectDigest=f.q.sourceArtifact.digest,'VALIDATION_SUBJECT_MISMATCH');
  transformationCheck(f=>f.r.coverage='incomplete','UNQUALIFIED_COMPLETION');
  transformationCheck(f=>f.r.terminationCode='CANCELLED','COMPLETION_WITH_TERMINATION');
});
test('profile-required invariants cannot be dropped by request or result',()=>{
  transformationCheck(f=>{f.q.negotiation.requiredInvariants=[];f.r.invariants.shift();},'MANDATORY_INVARIANT_UNPROVEN');
  transformationCheck(f=>f.r.invariants[0].evidenceDigest=null,'INVARIANT_EVIDENCE_REQUIRED');
  transformationCheck(f=>f.r.invariants[0].outcome='indeterminate','MANDATORY_INVARIANT_UNPROVEN');
  transformationCheck(f=>f.r.invariants.push({...f.r.invariants[0]}),'DUPLICATE_INVARIANT');
  transformationCheck(f=>f.r.invariants[0].id='unmapped','UNDECLARED_INVARIANT');
  transformationCheck(f=>f.r.invariants.pop(),'INCOMPLETE_EVIDENCE_COVERAGE');
});
test('loss summary cannot imply complete lossless coverage without evidence',()=>{
  const f=transformationFixture();f.r.status='completed-with-loss';f.r.loss.state='reported';
  f.r.invariants.at(-1).outcome='fail';f.lossReportBytes=Buffer.from('opaque reported loss');
  f.r.loss.reportDigest=transformationDigest(f.lossReportBytes);
  assert.equal(reviewTransformation(transformationInput(f)).outcome,'consistent-within-scope');
  transformationCheck(g=>{g.r.status='completed-with-loss';g.r.loss.state='reported';},'LOSS_REPORT_REQUIRED');
  transformationCheck(g=>{g.r.status='completed-with-loss';g.r.loss.state='reported';g.r.loss.reportDigest=g.q.sourceArtifact.digest;g.lossReportBytes=Buffer.from('other');},'LOSS_REPORT_DIGEST_MISMATCH');
  transformationCheck(g=>g.r.status='completed-with-loss','LOSS_OR_INCOMPLETE_COVERAGE_REQUIRED');
  transformationCheck(g=>g.r.loss.state='unknown','INCOMPLETE_EVIDENCE_COVERAGE');
  const h=transformationFixture();h.r.status='completed-with-loss';h.r.coverage='incomplete';h.r.loss.state='unknown';h.r.invariants.pop();
  assert.equal(reviewTransformation(transformationInput(h)).outcome,'consistent-within-scope');
});
test('failed or cancelled transformations preserve original and cannot publish candidates',()=>{
  for(const status of ['failed','cancelled']){
    const f=transformationFixture();Object.assign(f.r,{status,coverage:'incomplete',candidate:null,
      validation:{outcome:'not-run',subjectDigest:null,evidenceDigest:null},invariants:[],
      loss:{state:'unknown',reportDigest:null},terminationCode:status.toUpperCase()});
    delete f.outputBytes;
    assert.equal(reviewTransformation(transformationInput(f)).outcome,'consistent-within-scope');
    f.r.recovery.retained=false;
    assert.ok(reviewTransformation(transformationInput(f)).diagnostics.some(d=>d.code==='RECOVERY_DECLARATION_INVALID'));
  }
  transformationCheck(f=>f.r.status='cancelled','TERMINATED_CANDIDATE_FORBIDDEN');
});
test('transformation preflight policy and byte limits are enforced within review scope',()=>{
  transformationCheck(f=>f.q.negotiation.policy.authorization='denied','NEGOTIATION_INCOMPATIBLE');
  transformationCheck(f=>f.q.negotiation.source.versionDetection='unknown','NEGOTIATION_INCOMPATIBLE');
  transformationCheck(f=>f.q.limits.maxBytes=1,'DECLARED_BYTE_LIMIT_EXCEEDED');
  transformationCheck(f=>f.sourceBytes=Buffer.alloc(4*1024*1024+1),'RESOURCE_OR_INPUT_LIMIT');
  transformationCheck(f=>f.q.commitMode='overwrite','CONTRACT_SCHEMA_INVALID');
  transformationCheck(f=>f.r.candidate.acceptance='accepted','CONTRACT_SCHEMA_INVALID');
});
test('transformation strict input rejects duplicate escaped JSON keys and malformed encoding',()=>{
  const f=transformationFixture(),input=transformationInput(f);
  for(const requestBytes of [Buffer.from('{"requestId":"x","request\\u0049d":"y"}'),Buffer.from([0xff]),Buffer.from('{')]){
    assert.deepEqual(reviewTransformation({...input,requestBytes}).diagnostics,[{code:'INVALID_OR_AMBIGUOUS_JSON'}]);
  }
  const duplicate=Buffer.from(input.requestBytes.toString().replace('"requestId":"job-1"','"requestId":"job-1","request\\u0049d":"job-1"'));
  assert.deepEqual(reviewTransformation({...input,requestBytes:duplicate}).diagnostics,[{code:'INVALID_OR_AMBIGUOUS_JSON'}]);
});


import {reviewStructuredTransformation} from '../scripts/review-structured-transformation-loss.mjs';
function structuredLossFixture(){
  const f=transformationFixture();
  f.r.status='completed-with-loss';
  f.r.invariants.find(i=>i.id==='pagination').outcome='fail';
  f.r.loss.state='reported';
  f.loss={profile:'urn:omi:profile:transformation-loss-report:0.1.0',
    requestId:f.q.requestId,requestDigest:f.r.requestDigest,mappingDigest:f.q.mappingDigest,
    sourceDigest:f.q.sourceArtifact.digest,targetDigest:f.r.candidate.digest,coverage:'complete',
    unknownConstructCoverage:'complete',ruleCoverage:f.p.rules.map(r=>({ruleId:r.id,coverage:'complete'})),
    events:[{id:'event-1',ruleId:'unsupported-layout',feature:'pagination',code:'LAYOUT_OMITTED',
      severity:'warning',disposition:'omitted',sourceLocator:{kind:'object',id:'section-1'},
      targetLocators:[],affectedInvariants:['pagination'],consequenceCode:'PAGINATION_NOT_RETAINED',
      reversibility:'irreversible',evidenceDigest:transformationDigest(Buffer.from('reported source observation')),
      policyDecisionDigest:null}],
    summary:{materialEvents:1,uncertaintyEvents:0,policyExclusions:0,normalizedEvents:0,totalMaterialEvents:1}};
  return f;
}
function structuredLossInput(f,bindSubject=true){
  if(bindSubject)f.loss.requestDigest=transformationDigest(transformationJSON(f.q));
  f.lossReportBytes=transformationJSON(f.loss);
  f.r.loss.reportDigest=transformationDigest(f.lossReportBytes);
  return transformationInput(f);
}
function structuredLossCheck(change,code){
  const f=structuredLossFixture();change(f);
  const input=structuredLossInput(f),before=JSON.stringify(input),actual=reviewStructuredTransformation(input);
  assert.equal(actual.outcome,'invalid');assert.ok(actual.diagnostics.some(d=>d.code===code),JSON.stringify(actual));
  assert.equal(JSON.stringify(input),before);assert.deepEqual(reviewStructuredTransformation(input),actual);
}
test('structured transformation loss binds reported events without verifying inventory truth',()=>{
  const f=structuredLossFixture(),input=structuredLossInput(f);
  const actual=reviewStructuredTransformation(input);
  assert.equal(actual.outcome,'consistent-within-scope');assert.equal(actual.coverage,'incomplete');
  assert.equal(actual.evidenceStatus,'unverified');assert.deepEqual(actual.reportedSummary,f.loss.summary);
  assert.deepEqual(reviewStructuredTransformation(input),actual);
  assert.equal(reviewStructuredTransformation(transformationInput(transformationFixture())).outcome,'indeterminate');
});
test('structured loss rejects report subject substitution and malformed content',()=>{
  structuredLossCheck(f=>f.loss.sourceDigest=f.loss.targetDigest,'LOSS_REPORT_SUBJECT_MISMATCH');
  structuredLossCheck(f=>f.loss.targetDigest=null,'LOSS_REPORT_SUBJECT_MISMATCH');
  structuredLossCheck(f=>f.loss.mappingDigest=transformationDigest(Buffer.from('other')),'LOSS_REPORT_SUBJECT_MISMATCH');
  structuredLossCheck(f=>f.loss.requestId='other-job','LOSS_REPORT_SUBJECT_MISMATCH');
  structuredLossCheck(f=>f.loss.events[0].secret='PRIVATE','LOSS_REPORT_SCHEMA_INVALID');
  const f=structuredLossFixture(),input=structuredLossInput(f);
  f.lossReportBytes=Buffer.from(input.lossReportBytes.toString().replace('"requestId":"job-1"','"requestId":"job-1","request\\u0049d":"job-1"'));
  f.r.loss.reportDigest=transformationDigest(f.lossReportBytes);
  assert.deepEqual(reviewStructuredTransformation(transformationInput(f)).diagnostics,[{code:'INVALID_OR_AMBIGUOUS_LOSS_JSON'}]);
});
test('structured loss distinguishes incomplete coverage from exact reported totals',()=>{
  structuredLossCheck(f=>f.loss.summary.materialEvents=2,'LOSS_SUMMARY_MISMATCH');
  structuredLossCheck(f=>f.loss.ruleCoverage.pop(),'RULE_COVERAGE_MISSING');
  structuredLossCheck(f=>f.loss.ruleCoverage[0].coverage='incomplete','FALSE_COMPLETE_LOSS_COVERAGE');
  structuredLossCheck(f=>f.loss.unknownConstructCoverage='incomplete','FALSE_COMPLETE_LOSS_COVERAGE');
  structuredLossCheck(f=>f.loss.coverage='incomplete','LOSS_COVERAGE_MISMATCH');
  const f=structuredLossFixture();f.r.coverage=f.loss.coverage='incomplete';
  f.loss.ruleCoverage.at(-1).coverage='incomplete';
  f.loss.summary.totalMaterialEvents=null;
  assert.equal(reviewStructuredTransformation(structuredLossInput(f)).outcome,'consistent-within-scope');
  f.loss.summary.totalMaterialEvents=1;
  assert.ok(reviewStructuredTransformation(structuredLossInput(f)).diagnostics.some(d=>d.code==='LOSS_SUMMARY_MISMATCH'));
});
test('structured loss rejects conflicting occurrence dispositions and invalid mapping scopes',()=>{
  structuredLossCheck(f=>f.loss.events.push({...f.loss.events[0],sourceLocator:{kind:'object',id:'other'}}),'DUPLICATE_LOSS_EVENT');
  structuredLossCheck(f=>f.loss.events.push({...f.loss.events[0],id:'event-2'}),'CONFLICTING_LOSS_DISPOSITION');
  structuredLossCheck(f=>f.loss.ruleCoverage.push({...f.loss.ruleCoverage[0],coverage:'incomplete'}),'DUPLICATE_RULE_COVERAGE');
  structuredLossCheck(f=>f.loss.events[0].feature='notes','LOSS_RULE_MISMATCH');
  structuredLossCheck(f=>f.loss.events[0].affectedInvariants=[],'LOSS_RULE_IMPACT_INCOMPLETE');
  structuredLossCheck(f=>f.loss.events[0].affectedInvariants=['text'],'LOSS_RULE_INVARIANT_MISMATCH');
});
test('structured loss cannot contradict mandatory invariant pass or omit failed invariant explanation',()=>{
  structuredLossCheck(f=>Object.assign(f.loss.events[0],{ruleId:'body-text',feature:'text',affectedInvariants:['text']}),'MANDATORY_INVARIANT_IMPACT');
  structuredLossCheck(f=>f.r.invariants.find(i=>i.id==='pagination').outcome='pass','PASS_CONTRADICTS_REPORTED_IMPACT');
  structuredLossCheck(f=>f.loss.events=[],'FAILED_INVARIANT_WITHOUT_LOSS_EVENT');
  structuredLossCheck(f=>f.loss.events[0].severity='error','ERROR_IN_COMPLETED_RESULT');
  structuredLossCheck(f=>f.loss.events[0].severity='info','MATERIAL_IMPACT_SEVERITY');
});
test('structured loss enforces locator, evidence and policy distinctions',()=>{
  structuredLossCheck(f=>f.loss.events[0].evidenceDigest=null,'LOSS_EVIDENCE_REFERENCE_REQUIRED');
  structuredLossCheck(f=>f.loss.events[0].targetLocators=[{kind:'object',id:'target'}],'ABSENT_DISPOSITION_HAS_TARGET');
  structuredLossCheck(f=>f.loss.events[0].sourceLocator={kind:'object',id:null},'INVALID_LOSS_LOCATOR');
  structuredLossCheck(f=>f.loss.events[0].policyDecisionDigest=f.loss.sourceDigest,'UNEXPECTED_POLICY_DECISION');
  structuredLossCheck(f=>Object.assign(f.loss.events[0],{disposition:'policy-excluded',policyDecisionDigest:null}),'POLICY_EXCLUSION_UNSUPPORTED');
  structuredLossCheck(f=>Object.assign(f.loss.events[0],{disposition:'opaque',targetLocators:[{kind:'asset',id:'opaque-1'}]}),'OPAQUE_POLICY_MISMATCH');
});
test('structured loss counts normalization and authorized policy exclusion separately',()=>{
  const f=structuredLossFixture();
  f.loss.events.push({...f.loss.events[0],id:'event-2',ruleId:'language',feature:'language',code:'LANG_NORMALIZED',
    severity:'info',disposition:'normalized',sourceLocator:{kind:'object',id:'lang-1'},targetLocators:[{kind:'object',id:'lang-2'}],
    affectedInvariants:['language'],consequenceCode:'LANGUAGE_TAG_NORMALIZED',reversibility:'unknown'});
  // Policy exclusion of an occurrence of the optional pagination rule is
  // separate from accidental omission; both affect the same optional invariant.
  f.loss.events.push({...f.loss.events[0],id:'event-3',sourceLocator:{kind:'object',id:'section-2'},
    disposition:'policy-excluded',code:'PRIVATE_LAYOUT_EXCLUDED',policyDecisionDigest:f.loss.sourceDigest,
    consequenceCode:'PRIVATE_DATA_EXCLUDED',reversibility:'not-applicable'});
  f.loss.summary.normalizedEvents=1;f.loss.summary.policyExclusions=1;
  assert.equal(reviewStructuredTransformation(structuredLossInput(f)).outcome,'consistent-within-scope');
  f.q.privateData='included';
  assert.ok(reviewStructuredTransformation(structuredLossInput(f)).diagnostics.some(d=>d.code==='POLICY_EXCLUSION_UNSUPPORTED'));
});
test('unknown content prevents complete coverage and complete no-loss assertion',()=>{
  const f=structuredLossFixture();
  f.loss.events.push({...f.loss.events[0],id:'event-2',ruleId:null,feature:'vendor-extension',
    disposition:'unknown',sourceLocator:{kind:'unknown',id:null},affectedInvariants:[],
    reversibility:'unknown',evidenceDigest:null,code:'UNKNOWN_CONSTRUCT',consequenceCode:'COVERAGE_UNKNOWN'});
  f.loss.summary.uncertaintyEvents=1;
  assert.ok(reviewStructuredTransformation(structuredLossInput(f)).diagnostics.some(d=>d.code==='UNCERTAINTY_WITH_COMPLETE_COVERAGE'));
  f.loss.coverage=f.r.coverage=f.loss.unknownConstructCoverage='incomplete';f.loss.summary.totalMaterialEvents=null;
  assert.equal(reviewStructuredTransformation(structuredLossInput(f)).outcome,'consistent-within-scope');
});
test('structured loss reviewer preserves privacy and refuses empty material report for complete lossy result',()=>{
  structuredLossCheck(f=>{f.loss.events=[];f.loss.summary.materialEvents=0;f.loss.summary.totalMaterialEvents=0;
    f.r.invariants.find(i=>i.id==='pagination').outcome='pass';},'MATERIAL_LOSS_REQUIRED');
  const f=structuredLossFixture();f.loss.events[0].sourceLocator.id='PRIVATE';
  f.loss.events[0].severity='info';
  assert.ok(!JSON.stringify(reviewStructuredTransformation(structuredLossInput(f))).includes('PRIVATE'));
});


import {validateDiagnosticRegistry,localizeDiagnostic,negotiateContractBundle,expectedContractBundle,
  reviewRegisteredLossCodes} from '../static/tools/diagnostic-registry-0.1.mjs';
import {reviewRegisteredTransformation} from '../scripts/review-registered-transformation.mjs';
const diagnosticRegistryBytes=await readFile(new URL('../static/examples/omi-exchange/0.1.0/diagnostic-registry.json',import.meta.url));
const diagnosticRegistry=JSON.parse(diagnosticRegistryBytes);
const registryStructural=new Ajv2020({strict:true}).compile(JSON.parse(await readFile(new URL('../static/schemas/omi-diagnostic-registry-0.1.schema.json',import.meta.url),'utf8')));
const contractNegotiationStructural=new Ajv2020({strict:true}).compile(JSON.parse(await readFile(new URL('../static/schemas/omi-contract-negotiation-0.1.schema.json',import.meta.url),'utf8')));
function contractNegotiation(){
  return {profile:'urn:omi:profile:contract-negotiation:0.1.0',specVersion:diagnosticRegistry.specVersion,
    registryVersion:diagnosticRegistry.version,registryDigest:transformationDigest(diagnosticRegistryBytes),contracts:expectedContractBundle()};
}
function registeredInput(f=structuredLossFixture(),q=contractNegotiation()){
  return {...structuredLossInput(f),trustedRegistryBytes:diagnosticRegistryBytes,contractNegotiationBytes:transformationJSON(q)};
}
test('candidate diagnostic registry conforms and covers all current contract reviewer codes',async()=>{
  assert.equal(registryStructural(diagnosticRegistry),true,JSON.stringify(registryStructural.errors));
  assert.equal(validateDiagnosticRegistry(diagnosticRegistry).outcome,'valid-within-scope');
  const reviewCodes=new Set(diagnosticRegistry.entries.filter(e=>e.kind==='review').map(e=>e.code));
  for(const path of ['../static/tools/mapping-profile-0.1.mjs','../scripts/review-transformation-contract.mjs',
    '../scripts/review-structured-transformation-loss.mjs','../static/tools/diagnostic-registry-0.1.mjs',
    '../scripts/review-registered-transformation.mjs','../scripts/review-semantic-invariants.mjs','../static/tools/cross-format-test-matrix-0.1.mjs','../scripts/review-two-leg-execution.mjs','../scripts/review-execution-validation.mjs','../scripts/review-studio-adapter-session.mjs']){
    const source=await readFile(new URL(path,import.meta.url),'utf8');
    for(const [,code] of source.matchAll(/'([A-Z][A-Z0-9_]{2,63})'/g)){
      if(['STRING','DEPTH','DUPLICATE'].includes(code))continue; // internal parser exceptions, not emitted diagnostics
      assert.ok(reviewCodes.has(code),path+': '+code);
    }
  }
  for(const c of expectedContractBundle()){
    const schema=JSON.parse(await readFile(new URL('../static/schemas/'+c.schemaId.split('/').at(-1),import.meta.url),'utf8'));
    assert.equal(schema.$id,c.schemaId);
  }
});
test('diagnostic registry rejects duplicate IDs, missing translations and inconsistent severity',()=>{
  for(const change of [r=>r.entries.push({...r.entries[0],severity:'warning'}),
    r=>delete r.entries[0].messages.hu,r=>r.entries[0].messages.de=' ',
    r=>r.entries[0].messages.en='invalid\ntext',r=>r.entries.find(e=>e.kind==='event'&&e.disposition==='normalized').severity='error',
    r=>r.entries.find(e=>e.kind==='review').disposition='unknown',r=>r.contracts[0].version='0.2.0']){
    const r=structuredClone(diagnosticRegistry);change(r);
    assert.ok(!registryStructural(r)||validateDiagnosticRegistry(r).outcome==='invalid');
  }
});
test('diagnostic localization retains code and severity, with deterministic English fallback',()=>{
  const code='SOURCE_VERSION_UNKNOWN';
  const localized=['en','hu','de'].map(l=>localizeDiagnostic(diagnosticRegistry,code,l));
  assert.equal(new Set(localized.map(x=>x.message)).size,3);
  assert.ok(localized.every(x=>x.code===code&&x.severity==='error'));
  assert.deepEqual(localizeDiagnostic(diagnosticRegistry,code,'fr'),localized[0]);
  const unknown=localizeDiagnostic(diagnosticRegistry,'PRIVATE_UNKNOWN_CODE','hu');
  assert.equal(unknown.code,'DIAGNOSTIC_CODE_UNREGISTERED');
  assert.ok(!JSON.stringify(unknown).includes('PRIVATE_UNKNOWN_CODE'));
  assert.equal(localizeDiagnostic(diagnosticRegistry,'LAYOUT_OMITTED','de','event').kind,'event');
  assert.equal(localizeDiagnostic(diagnosticRegistry,'LAYOUT_OMITTED','de','review').code,'DIAGNOSTIC_CODE_UNREGISTERED');
});
test('exact candidate bundle negotiation binds every schema and registry digest',()=>{
  const q=contractNegotiation();
  assert.equal(contractNegotiationStructural(q),true,JSON.stringify(contractNegotiationStructural.errors));
  const digest=transformationDigest(diagnosticRegistryBytes);
  assert.equal(negotiateContractBundle(diagnosticRegistry,q,digest).outcome,'compatible-within-scope');
  q.contracts.reverse();
  assert.equal(negotiateContractBundle(diagnosticRegistry,q,digest).outcome,'compatible-within-scope');
  for(const [change,code] of [
    [r=>r.registryVersion='0.2.0','REGISTRY_VERSION_MISMATCH'],
    [r=>r.specVersion='0.8.0','SPEC_REVISION_MISMATCH'],
    [r=>r.registryDigest='sha256:'+'f'.repeat(64),'REGISTRY_DIGEST_MISMATCH'],
    [r=>r.contracts[0].version='0.2.0','CONTRACT_BUNDLE_MISMATCH'],
    [r=>r.contracts[0].schemaId=r.contracts[1].schemaId,'CONTRACT_BUNDLE_MISMATCH'],
    [r=>r.contracts.pop(),'CONTRACT_BUNDLE_MISMATCH'],
    [r=>r.contracts[0]={...r.contracts[1]},'CONTRACT_BUNDLE_MISMATCH']]){
    const r=contractNegotiation();change(r);const actual=negotiateContractBundle(diagnosticRegistry,r,digest);
    assert.equal(actual.outcome,'incompatible');assert.ok(actual.diagnostics.some(d=>d.code===code));
  }
});
test('registered loss codes enforce kind, disposition and declared severity',()=>{
  const report=structuredLossFixture().loss;
  assert.equal(reviewRegisteredLossCodes(diagnosticRegistry,report).outcome,'valid-within-scope');
  for(const [change,code] of [
    [e=>e.code='UNREGISTERED_PRIVATE','DIAGNOSTIC_CODE_UNREGISTERED'],
    [e=>e.code='SOURCE_VERSION_UNKNOWN','DIAGNOSTIC_CODE_UNREGISTERED'],
    [e=>e.consequenceCode='LAYOUT_OMITTED','DIAGNOSTIC_CODE_UNREGISTERED'],
    [e=>e.code='FEATURE_DEGRADED','DIAGNOSTIC_DISPOSITION_MISMATCH'],
    [e=>e.severity='error','DIAGNOSTIC_SEVERITY_MISMATCH']]){
    const r=structuredClone(report);change(r.events[0]);
    const actual=reviewRegisteredLossCodes(diagnosticRegistry,r);
    assert.ok(actual.diagnostics.some(d=>d.code===code));assert.ok(!JSON.stringify(actual).includes('UNREGISTERED_PRIVATE'));
  }
  assert.equal(reviewRegisteredLossCodes(diagnosticRegistry,{events:[]},'CANCELLED').outcome,'valid-within-scope');
  assert.equal(reviewRegisteredLossCodes(diagnosticRegistry,{events:[]},'LAYOUT_OMITTED').outcome,'invalid');
});
test('registered transformation composition checks actual registry bytes and prior report bindings',()=>{
  const input=registeredInput(),before=JSON.stringify(input),actual=reviewRegisteredTransformation(input);
  assert.equal(actual.outcome,'consistent-within-scope');assert.equal(actual.evidenceStatus,'unverified');
  assert.deepEqual(reviewRegisteredTransformation(input),actual);assert.equal(JSON.stringify(input),before);
  const tampered=Buffer.concat([diagnosticRegistryBytes,Buffer.from(' ')]);
  assert.ok(reviewRegisteredTransformation({...input,trustedRegistryBytes:tampered}).diagnostics.some(d=>d.code==='REGISTRY_DIGEST_MISMATCH'));
  const f=structuredLossFixture();f.loss.events[0].code='NEW_VENDOR_CODE';
  assert.ok(reviewRegisteredTransformation(registeredInput(f)).diagnostics.some(d=>d.code==='DIAGNOSTIC_CODE_UNREGISTERED'));
  const g=structuredLossFixture();g.loss.sourceDigest=g.loss.targetDigest;
  assert.ok(reviewRegisteredTransformation(registeredInput(g)).diagnostics.some(d=>d.code==='LOSS_REPORT_SUBJECT_MISMATCH'));
});
test('registered transformation rejects ambiguous registry JSON and unknown contract fields',()=>{
  const input=registeredInput();
  const duplicate=Buffer.from(diagnosticRegistryBytes.toString().replace('"version": "0.1.0"','"version": "0.1.0", "version": "0.1.0"'));
  assert.deepEqual(reviewRegisteredTransformation({...input,trustedRegistryBytes:duplicate}).diagnostics,[{code:'INVALID_OR_AMBIGUOUS_JSON'}]);
  const q=contractNegotiation();q.unknown=true;
  assert.equal(contractNegotiationStructural(q),false);
  assert.deepEqual(reviewRegisteredTransformation({...input,contractNegotiationBytes:transformationJSON(q)}).diagnostics,[{code:'DIAGNOSTIC_CONTRACT_SCHEMA_INVALID'}]);
});


import {getInvariantCatalogDigest,validateInvariantPolicy,reviewSemanticInvariants} from '../scripts/review-semantic-invariants.mjs';
const invariantCatalog=JSON.parse(await readFile(new URL('../static/examples/omi-exchange/0.1.0/semantic-invariant-catalog.json',import.meta.url),'utf8'));
function invariantPolicy(classId='core-semantic-exchange',comparison='source-target',optionalIds=[]){
  const required=invariantCatalog.classes.find(c=>c.id===classId).required;
  return {profile:'urn:omi:profile:semantic-invariant-policy:0.1.0',version:'0.1.0',
    catalogDigest:getInvariantCatalogDigest(),class:classId,comparison,
    required:required.map(id=>({id,normalization:'exact'})),
    optional:optionalIds.map(id=>({id,normalization:'exact'})),
    excluded:invariantCatalog.invariants.filter(i=>!required.includes(i.id)&&!optionalIds.includes(i.id)).map(i=>({id:i.id,reason:'out-of-scope'}))};
}
function invariantFixture(policy=invariantPolicy()){
  const sourceBytes=Buffer.from('source fixture'),returnedBytes=Buffer.from('returned fixture');
  const source={profile:'urn:omi:profile:exchange-semantic-snapshot:0.1.0',
    coverage:{blocks:true,items:true,links:true},
    blocks:[{id:'p1',parentId:null,kind:'paragraph',text:'Árvíz 😀',language:'hu'}],
    items:[],links:[]};
  const returned=structuredClone(source);
  return {policy,sourceBytes,returnedBytes,source,returned,sourceProducer:'observer-a',returnedProducer:'observer-b',
    sourceFormat:policy.comparison==='canonical-returned'?'omi':'docx',
    returnedFormat:policy.comparison==='source-target'?'omi':policy.comparison==='canonical-returned'?'omi':'docx'};
}
function invariantInput(f){
  const policyBytes=transformationJSON(f.policy),sourceSnapshotBytes=transformationJSON(f.source),returnedSnapshotBytes=transformationJSON(f.returned);
  const manifest={profile:'urn:omi:profile:semantic-invariant-evidence:0.1.0',version:'0.1.0',
    catalogDigest:f.policy.catalogDigest,policyDigest:transformationDigest(policyBytes),
    source:{format:f.sourceFormat,artifactDigest:transformationDigest(f.sourceBytes),snapshotDigest:transformationDigest(sourceSnapshotBytes),producerId:f.sourceProducer},
    returned:{format:f.returnedFormat,artifactDigest:transformationDigest(f.returnedBytes),snapshotDigest:transformationDigest(returnedSnapshotBytes),producerId:f.returnedProducer}};
  return {policyBytes,evidenceBytes:transformationJSON(manifest),sourceBytes:f.sourceBytes,returnedBytes:f.returnedBytes,sourceSnapshotBytes,returnedSnapshotBytes};
}
const invariantRow=(result,id)=>result.invariants.find(i=>i.id===id);
test('semantic invariant catalog has three minimum classes and 24 distinct entries',()=>{
  assert.equal(invariantCatalog.invariants.length,24);
  assert.equal(new Set(invariantCatalog.invariants.map(i=>i.id)).size,24);
  for(const c of invariantCatalog.classes){
    const p=invariantPolicy(c.id,c.id==='preservation-round-trip'?'source-returned':'source-target');
    assert.equal(validateInvariantPolicy(p).outcome,'valid-within-scope');
    const removed=p.required.pop();p.excluded.push({id:removed.id,reason:'unsupported'});
    assert.deepEqual(validateInvariantPolicy(p).diagnostics,[{code:'REQUIRED_INVARIANT_UNAVAILABLE'}]);
  }
});
test('invariant policy requires complete disjoint classification and declared normalization',()=>{
  const p=invariantPolicy();p.optional.push({...p.required[0]});
  assert.equal(validateInvariantPolicy(p).outcome,'invalid');
  const q=invariantPolicy();q.excluded.pop();
  assert.equal(validateInvariantPolicy(q).outcome,'invalid');
  const r=invariantPolicy();r.required.find(i=>i.id==='hierarchy').normalization='unicode-nfc';
  assert.deepEqual(validateInvariantPolicy(r).diagnostics,[{code:'UNDECLARED_NORMALIZATION'}]);
  assert.equal(validateInvariantPolicy(invariantPolicy('preservation-round-trip')).outcome,'invalid');
  assert.equal(validateInvariantPolicy(invariantPolicy('core-semantic-exchange','source-target',['binary-equivalence'])).outcome,'invalid');
});
test('matching bound snapshots do not establish full semantic preservation',()=>{
  const input=invariantInput(invariantFixture()),before=JSON.stringify(input),r=reviewSemanticInvariants(input);
  assert.equal(r.outcome,'indeterminate');assert.equal(r.evidenceStatus,'unverified');
  assert.equal(r.requiredObservationOutcome,'indeterminate');
  for(const id of ['text','hierarchy','block-identity-order','language'])assert.equal(invariantRow(r,id).outcome,'pass');
  for(const id of ['note-linkage','citation-linkage','contributors','metadata','table-structure'])assert.equal(invariantRow(r,id).outcome,'indeterminate');
  assert.deepEqual(reviewSemanticInvariants(input),r);assert.equal(JSON.stringify(input),before);
});
test('bound semantic observations distinguish exact Unicode and explicitly permitted NFC',()=>{
  const f=invariantFixture();f.returned.blocks[0].text=f.source.blocks[0].text.normalize('NFD');
  let r=reviewSemanticInvariants(invariantInput(f));assert.equal(invariantRow(r,'text').outcome,'fail');assert.equal(r.outcome,'fail');
  f.policy.required.find(i=>i.id==='text').normalization='unicode-nfc';
  r=reviewSemanticInvariants(invariantInput(f));assert.equal(invariantRow(r,'text').outcome,'pass');assert.equal(r.outcome,'indeterminate');
  f.returned.blocks[0].language='de';
  r=reviewSemanticInvariants(invariantInput(f));assert.equal(invariantRow(r,'language').outcome,'fail');
});
test('incomplete snapshot coverage never implies preservation',()=>{
  const f=invariantFixture();f.returned.coverage.blocks=false;
  const r=reviewSemanticInvariants(invariantInput(f));
  assert.equal(r.outcome,'indeterminate');assert.equal(invariantRow(r,'text').outcome,'indeterminate');
  assert.equal(invariantRow(r,'hierarchy').outcome,'indeterminate');
});
test('optional binary comparison is confined to same-format return legs',()=>{
  const f=invariantFixture(invariantPolicy('preservation-round-trip','source-returned',['binary-equivalence']));
  let r=reviewSemanticInvariants(invariantInput(f));assert.equal(invariantRow(r,'binary-equivalence').outcome,'fail');
  f.returnedBytes=Buffer.from(f.sourceBytes);r=reviewSemanticInvariants(invariantInput(f));
  assert.equal(invariantRow(r,'binary-equivalence').outcome,'pass');assert.equal(invariantRow(r,'binary-equivalence').method,'raw-byte-comparison');
  assert.equal(r.outcome,'indeterminate');
  f.returnedFormat='odt';assert.deepEqual(reviewSemanticInvariants(invariantInput(f)).diagnostics,[{code:'ROUTE_MISMATCH'}]);
});
test('semantic invariant manifest rejects stale bytes and shared producer declarations',()=>{
  const f=invariantFixture(),input=invariantInput(f);
  assert.deepEqual(reviewSemanticInvariants({...input,returnedBytes:Buffer.from('tampered')}).diagnostics,[{code:'OUTPUT_BINDING_MISMATCH'}]);
  assert.deepEqual(reviewSemanticInvariants({...input,sourceSnapshotBytes:input.returnedSnapshotBytes,sourceBytes:Buffer.from('tampered')}).diagnostics,[{code:'SOURCE_BINDING_MISMATCH'}]);
  f.returnedProducer=f.sourceProducer;
  assert.deepEqual(reviewSemanticInvariants(invariantInput(f)).diagnostics,[{code:'INCOMPLETE_EVIDENCE_COVERAGE'}]);
});
test('semantic invariant policy and evidence reject ambiguous JSON and invalid snapshot topology',()=>{
  const f=invariantFixture(),input=invariantInput(f);
  assert.deepEqual(reviewSemanticInvariants({...input,policyBytes:Buffer.from('{"version":"0.1.0","version":"0.1.0"}')}).diagnostics,[{code:'INVALID_OR_AMBIGUOUS_JSON'}]);
  f.returned.blocks.push({...f.returned.blocks[0]});
  assert.deepEqual(reviewSemanticInvariants(invariantInput(f)).diagnostics,[{code:'INCOMPLETE_EVIDENCE_COVERAGE'}]);
  const privateFixture=invariantFixture();privateFixture.returned.blocks[0].text='PRIVATE';
  assert.ok(!JSON.stringify(reviewSemanticInvariants(invariantInput(privateFixture))).includes('PRIVATE'));
});


import {validateCrossFormatMatrix,planCrossFormatTests} from '../static/tools/cross-format-test-matrix-0.1.mjs';
const crossMatrix=JSON.parse(await readFile(new URL('../static/examples/omi-exchange/0.1.0/cross-format-test-matrix.json',import.meta.url),'utf8'));
const crossStructural=new Ajv2020({strict:true}).compile(JSON.parse(await readFile(new URL('../static/schemas/omi-cross-format-test-matrix-0.1.schema.json',import.meta.url),'utf8')));
test('cross-format matrix has exactly twelve canonical legs and thirty-six composed routes',()=>{
  assert.equal(crossStructural(crossMatrix),true,JSON.stringify(crossStructural.errors));
  assert.equal(validateCrossFormatMatrix(crossMatrix).outcome,'valid-within-scope');
  assert.equal(crossMatrix.legs.length,12);
  assert.equal(crossMatrix.routes.length,36);
  assert.equal(crossMatrix.routes.filter(r=>r.source===r.target).length,6);
  assert.equal(crossMatrix.routes.filter(r=>r.reference==='paired-reference-inventory').length,6);
  assert.ok(crossMatrix.legs.every(l=>l.status==='unverified'));
  assert.ok(crossMatrix.routes.every(r=>r.status==='unverified'));
});
test('all seventy-two class-specific cross-format plans retain unverified status',()=>{
  let count=0;
  for(const route of crossMatrix.routes){
    for(const classId of route.classes){
      const p=planCrossFormatTests(crossMatrix,invariantCatalog,{source:route.source,target:route.target,classId});
      assert.equal(p.outcome,'indeterminate');
      assert.equal(p.coverage,'incomplete');
      assert.equal(p.canonicalStatus,'unverified');
      assert.deepEqual(p.legs.map(l=>l.id),route.legs);
      assert.equal(p.legs[0].target,'omi');assert.equal(p.legs[1].source,'omi');
      const required=invariantCatalog.classes.find(c=>c.id===classId).required;
      assert.deepEqual(p.required.map(i=>i.id),[...required].sort());
      assert.ok(p.required.every(i=>i.outcome==='indeterminate'));
      assert.ok(p.tests.every(t=>t.status==='not-run'));
      assert.equal(p.tests.length,route.source===route.target?10:9);
      assert.equal(Boolean(p.reference),route.reference==='paired-reference-inventory');
      count++;
    }
  }
  assert.equal(count,72);
});
test('matrix rejects omitted, duplicate, reordered-leg or incompatible route declarations',()=>{
  for(const change of [m=>m.legs.pop(),m=>m.routes.pop(),m=>m.legs[1]={...m.legs[0]},
    m=>m.routes[1]={...m.routes[0]},m=>m.routes[0].legs.reverse(),
    m=>m.routes[0].classes[1]='publication-projection',
    m=>m.legs[0].target='html',m=>m.routes[0].target='odt']){
    const m=structuredClone(crossMatrix);change(m);
    assert.ok(!crossStructural(m)||validateCrossFormatMatrix(m).outcome==='invalid');
  }
});
test('paired reference declarations cannot be promoted or extrapolated transitively',()=>{
  for(const change of [m=>m.routes[1].status='verified',m=>m.legs[0].status='verified',
    m=>m.referenceRoutes[0].status='passed',m=>m.referenceRoutes[0].target='html',
    m=>m.referenceRoutes[0].runner=m.referenceRoutes[2].runner,
    m=>m.routes.find(r=>r.source==='docx'&&r.target==='html').reference='paired-reference-inventory']){
    const m=structuredClone(crossMatrix);change(m);
    assert.ok(!crossStructural(m)||validateCrossFormatMatrix(m).outcome==='invalid');
  }
  const p=planCrossFormatTests(crossMatrix,invariantCatalog,{source:'docx',target:'html',classId:'core-semantic-exchange'});
  assert.equal(p.reference,null);assert.equal(p.outcome,'indeterminate');
});
test('paired reference inventory points to existing runner profiles and test methods',async()=>{
  for(const row of crossMatrix.referenceRoutes){
    const runner=await readFile(new URL('../'+row.runner,import.meta.url),'utf8');
    const source=await readFile(new URL('../'+row.test,import.meta.url),'utf8');
    assert.ok(runner.includes(row.profile),row.runner);
    assert.ok(source.includes('def '+row.testMethod+'('),row.test);
    assert.ok(source.includes('"'+row.source+'"')&&source.includes('"'+row.target+'"'),row.test);
  }
});
test('route class planning rejects incompatible classes and catalog references',()=>{
  for(const q of [{source:'pdf',target:'docx',classId:'core-semantic-exchange'},
    {source:'docx',target:'odt',classId:'preservation-round-trip'},
    {source:'docx',target:'docx',classId:'publication-projection'},
    {source:'omi',target:'epub',classId:'core-semantic-exchange'}]){
    assert.equal(planCrossFormatTests(crossMatrix,invariantCatalog,q).outcome,'invalid');
  }
  const c=structuredClone(invariantCatalog);c.classes.find(x=>x.id==='core-semantic-exchange').required.push('unknown');
  assert.equal(planCrossFormatTests(crossMatrix,c,{source:'docx',target:'odt',classId:'core-semantic-exchange'}).outcome,'invalid');
});
test('cross-format planning is deterministic and does not mutate or disclose source data',()=>{
  const q={source:'epub',target:'idml',classId:'publication-projection'};
  const before=JSON.stringify([crossMatrix,invariantCatalog,q]);
  assert.deepEqual(planCrossFormatTests(crossMatrix,invariantCatalog,q),planCrossFormatTests(crossMatrix,invariantCatalog,q));
  assert.equal(JSON.stringify([crossMatrix,invariantCatalog,q]),before);
  assert.equal(planCrossFormatTests(null,invariantCatalog,q).outcome,'invalid');
});


import {reviewTwoLegExecution,getCrossFormatMatrixDigest} from '../scripts/review-two-leg-execution.mjs';
function twoLegFixture(source='docx',target='odt',classId='core-semantic-exchange'){
  const policy=invariantPolicy(classId,source===target?'source-returned':'source-target');
  const required=policy.required.map(i=>i.id);
  const a=transformationFixture(),b=transformationFixture();
  const configure=(f,direction,from,to,requestId)=>{
    const externalVersion='synthetic-1';
    f.p.id='urn:omi:mapping:'+requestId;
    f.p.operation=direction;
    f.p.source={format:from,versions:[from==='omi'?'0.3.0':externalVersion]};
    f.p.target={format:to,versions:[to==='omi'?'0.3.0':externalVersion]};
    f.p.invariants={required:[...required],optional:[]};
    f.p.rules=required.map(id=>({id,feature:id,sourceConstructs:['source:'+id],targetConstructs:['target:'+id],
      cardinality:'one-to-one',disposition:'preserved',identity:'none',order:'preserve',invariants:[id],transformation:null}));
    f.profileBytes=transformationJSON(f.p);
    f.q.requestId=requestId;f.q.negotiation=mappingRequest(f.p);f.q.mappingDigest=transformationDigest(f.profileBytes);
    f.r.requestId=requestId;f.r.mappingDigest=f.q.mappingDigest;
    f.r.invariants=required.map(id=>({id,outcome:'pass',evidenceDigest:transformationDigest(Buffer.from(id))}));
  };
  configure(a,'import',source,'omi','import-job');
  configure(b,'export','omi',target,'export-job');
  a.sourceBytes=Buffer.from('external source');a.outputBytes=Buffer.from('synthetic canonical candidate');
  b.sourceBytes=Buffer.from(a.outputBytes);b.outputBytes=Buffer.from('external output');
  const observations=invariantFixture(policy);
  observations.sourceFormat=source;observations.returnedFormat=target;
  return {a,b,policy,observations,statusOverride:null,omitEvidence:false};
}
function bindTwoLeg(f){
  f.q.sourceArtifact={digest:transformationDigest(f.sourceBytes),bytes:f.sourceBytes.length};
  f.r.sourceDigest=f.q.sourceArtifact.digest;f.r.recovery.originalDigest=f.q.sourceArtifact.digest;
  if(f.outputBytes!==undefined){
    const n=f.q.negotiation.target;
    f.r.candidate={format:n.format,version:n.version,digest:transformationDigest(f.outputBytes),
      bytes:f.outputBytes.length,acceptance:'review-required'};
    f.r.validation.subjectDigest=f.r.candidate.digest;
  }
  return transformationInput(f);
}
function terminateTwoLeg(f,status='failed'){
  delete f.outputBytes;
  Object.assign(f.r,{status,coverage:'incomplete',candidate:null,
    validation:{outcome:'not-run',subjectDigest:null,evidenceDigest:null},invariants:[],
    loss:{state:'unknown',reportDigest:null},terminationCode:status.toUpperCase()});
}
function twoLegInput(f){
  const importLeg=bindTwoLeg(f.a),exportLeg=f.b?bindTwoLeg(f.b):undefined;
  const policyBytes=transformationJSON(f.policy),contractNegotiationBytes=transformationJSON(contractNegotiation());
  const binding=leg=>({requestDigest:transformationDigest(leg.requestBytes),
    resultDigest:transformationDigest(leg.resultBytes),profileDigest:transformationDigest(leg.profileBytes)});
  const completed=f.b&&f.a.outputBytes!==undefined&&f.b.outputBytes!==undefined;
  let semanticEvidence;
  if(completed&&!f.omitEvidence){
    f.observations.policy=f.policy;f.observations.sourceBytes=f.a.sourceBytes;
    f.observations.returnedBytes=f.b.outputBytes;
    const evidence=invariantInput(f.observations);
    semanticEvidence={evidenceBytes:evidence.evidenceBytes,sourceSnapshotBytes:evidence.sourceSnapshotBytes,
      returnedSnapshotBytes:evidence.returnedSnapshotBytes};
  }
  const status=f.statusOverride??(!f.a.outputBytes?f.a.r.status:!f.b?f.a.r.status:!f.b.outputBytes?f.b.r.status:
    [f.a.r.status,f.b.r.status].includes('completed-with-loss')?'completed-with-loss':'completed');
  const e={profile:'urn:omi:profile:two-leg-execution:0.1.0',version:'0.1.0',specVersion:'0.7.0',executionId:'execution-1',
    matrixDigest:getCrossFormatMatrixDigest(),policyDigest:transformationDigest(policyBytes),
    registryDigest:transformationDigest(diagnosticRegistryBytes),contractNegotiationDigest:transformationDigest(contractNegotiationBytes),
    source:{format:f.a.q.negotiation.source.format,version:f.a.q.negotiation.source.version,digest:f.a.q.sourceArtifact.digest},
    target:{format:f.observations.returnedFormat,version:'synthetic-1'},canonicalVersion:'0.3.0',classId:f.policy.class,
    import:binding(importLeg),export:exportLeg?binding(exportLeg):null,canonicalDigest:f.a.r.candidate?.digest??null,
    outputDigest:f.b?.r.candidate?.digest??null,semanticEvidenceDigest:semanticEvidence?transformationDigest(semanticEvidence.evidenceBytes):null,
    status,acceptance:'review-only'};
  return {executionBytes:transformationJSON(e),policyBytes,trustedRegistryBytes:diagnosticRegistryBytes,
    contractNegotiationBytes,importLeg,exportLeg,semanticEvidence};
}
function alterExecution(input,change){
  const e=JSON.parse(input.executionBytes);change(e);return {...input,executionBytes:transformationJSON(e)};
}
function twoLegInvalid(input,code){
  const before=JSON.stringify(input),r=reviewTwoLegExecution(input);
  assert.equal(r.outcome,'invalid');assert.ok(r.diagnostics.some(d=>d.code===code),JSON.stringify(r));
  assert.deepEqual(reviewTwoLegExecution(input),r);assert.equal(JSON.stringify(input),before);
}
test('two-leg execution binds all 36 synthetic routes without certifying canonical semantics',()=>{
  for(const route of crossMatrix.routes){
    const f=twoLegFixture(route.source,route.target);
    const input=twoLegInput(f),before=JSON.stringify(input),r=reviewTwoLegExecution(input);
    assert.equal(r.outcome,'indeterminate',JSON.stringify(r));assert.equal(r.reportedStatus,'completed');
    assert.equal(r.canonicalStatus,'unverified');assert.equal(r.steps.length,2);
    assert.equal(r.steps[0].structuredReview,'indeterminate');assert.equal(r.semantic.requiredObservationOutcome,'indeterminate');
    assert.deepEqual(reviewTwoLegExecution(input),r);assert.equal(JSON.stringify(input),before);
  }
});
test('two-leg execution rejects replaced canonical bytes even with individually rebound legs',()=>{
  const f=twoLegFixture();f.b.sourceBytes=Buffer.from('substituted canonical data');
  twoLegInvalid(twoLegInput(f),'SOURCE_BINDING_MISMATCH');
  const g=twoLegFixture();g.b.q.requestId=g.a.q.requestId;g.b.r.requestId=g.a.q.requestId;
  twoLegInvalid(twoLegInput(g),'REQUEST_BINDING_MISMATCH');
});
test('two-leg execution pins matrix, policy, registry, exact requests and output digests',()=>{
  const input=twoLegInput(twoLegFixture());
  for(const key of ['matrixDigest','policyDigest','registryDigest','contractNegotiationDigest'])
    twoLegInvalid(alterExecution(input,e=>e[key]='sha256:'+'f'.repeat(64)),'REQUEST_BINDING_MISMATCH');
  twoLegInvalid(alterExecution(input,e=>e.import.resultDigest='sha256:'+'f'.repeat(64)),'REQUEST_BINDING_MISMATCH');
  twoLegInvalid(alterExecution(input,e=>e.canonicalDigest='sha256:'+'f'.repeat(64)),'OUTPUT_BINDING_MISMATCH');
  twoLegInvalid(alterExecution(input,e=>e.outputDigest='sha256:'+'f'.repeat(64)),'OUTPUT_BINDING_MISMATCH');
  twoLegInvalid(alterExecution(input,e=>e.canonicalVersion='0.4.0'),'ROUTE_MISMATCH');
});
test('two-leg execution preserves the class minimum and privacy across both legs',()=>{
  const f=twoLegFixture();f.b.q.privateData='included';
  twoLegInvalid(twoLegInput(f),'POLICY_UNRESOLVED');
  const g=twoLegFixture();g.a.q.privateData='redacted';g.b.q.privateData='excluded';
  assert.equal(reviewTwoLegExecution(twoLegInput(g)).outcome,'indeterminate');
  const h=twoLegFixture();const removed=h.b.p.invariants.required.pop();
  h.b.p.rules=h.b.p.rules.filter(r=>r.id!==removed);h.b.q.negotiation.requiredInvariants=h.b.p.invariants.required;
  h.b.r.invariants=h.b.r.invariants.filter(r=>r.id!==removed);
  h.b.profileBytes=transformationJSON(h.b.p);h.b.q.mappingDigest=transformationDigest(h.b.profileBytes);h.b.r.mappingDigest=h.b.q.mappingDigest;
  twoLegInvalid(twoLegInput(h),'REQUIRED_INVARIANT_UNAVAILABLE');
});
test('two-leg completion retains loss status and requires matching semantic evidence',()=>{
  const f=twoLegFixture();f.a.r.status='completed-with-loss';f.a.r.coverage='incomplete';f.a.r.loss.state='unknown';
  const r=reviewTwoLegExecution(twoLegInput(f));assert.equal(r.reportedStatus,'completed-with-loss');assert.equal(r.outcome,'indeterminate');
  f.statusOverride='completed';twoLegInvalid(twoLegInput(f),'UNQUALIFIED_COMPLETION');
  const g=twoLegFixture();g.omitEvidence=true;twoLegInvalid(twoLegInput(g),'INVARIANT_EVIDENCE_REQUIRED');
  const h=twoLegFixture();h.observations.returned.blocks[0].text='changed';
  const changed=reviewTwoLegExecution(twoLegInput(h));assert.equal(changed.outcome,'fail');assert.equal(changed.reportedStatus,'completed');
  assert.equal(changed.semantic.invariants.find(i=>i.id==='text').outcome,'fail');
});
test('failed or cancelled import prevents export and candidate exposure',()=>{
  for(const status of ['failed','cancelled']){
    const f=twoLegFixture();terminateTwoLeg(f.a,status);f.b=null;
    const r=reviewTwoLegExecution(twoLegInput(f));
    assert.equal(r.outcome,'indeterminate',JSON.stringify(r));assert.equal(r.reportedStatus,status);assert.equal(r.steps.length,1);
    twoLegInvalid(alterExecution(twoLegInput(f),e=>e.outputDigest='sha256:'+'a'.repeat(64)),'TERMINATED_CANDIDATE_FORBIDDEN');
  }
  const g=twoLegFixture();terminateTwoLeg(g.a);
  twoLegInvalid(twoLegInput(g),'TERMINATED_CANDIDATE_FORBIDDEN');
});
test('failed export preserves the imported candidate but cannot expose a final candidate',()=>{
  const f=twoLegFixture();terminateTwoLeg(f.b,'cancelled');
  const input=twoLegInput(f),r=reviewTwoLegExecution(input);
  assert.equal(r.outcome,'indeterminate',JSON.stringify(r));assert.equal(r.reportedStatus,'cancelled');assert.equal(r.steps.length,2);
  assert.equal(r.semantic,null);
  twoLegInvalid(alterExecution(input,e=>e.status='completed'),'UNQUALIFIED_COMPLETION');
  twoLegInvalid(alterExecution(input,e=>e.outputDigest='sha256:'+'a'.repeat(64)),'TERMINATED_CANDIDATE_FORBIDDEN');
});
test('two-leg evidence rejects wrong route, malformed manifest and unbound snapshots',()=>{
  const input=twoLegInput(twoLegFixture());
  twoLegInvalid(alterExecution(input,e=>e.classId='preservation-round-trip'),'ROUTE_MISMATCH');
  twoLegInvalid(alterExecution(input,e=>e.acceptance='accepted'),'CONTRACT_SCHEMA_INVALID');
  twoLegInvalid({...input,executionBytes:Buffer.from('{"version":"0.1.0","version":"0.1.0"}')},'INVALID_OR_AMBIGUOUS_JSON');
  const bad={...input,semanticEvidence:{...input.semanticEvidence,returnedSnapshotBytes:Buffer.from('{}')}};
  twoLegInvalid(bad,'CONTRACT_SCHEMA_INVALID');
});


import {reviewExecutionValidation} from '../scripts/review-execution-validation.mjs';
function executionValidationFixture(f=twoLegFixture()){
  const sourceStages=[['source',f.a.q.negotiation.source.format,f.a.q.negotiation.source.version,f.a.sourceBytes,null]];
  if(f.a.outputBytes!==undefined)sourceStages.push(['canonical','omi','0.3.0',f.a.outputBytes,f.a]);
  if(f.b?.outputBytes!==undefined)sourceStages.push(['target',f.b.q.negotiation.target.format,f.b.q.negotiation.target.version,f.b.outputBytes,f.b]);
  const stages=sourceStages.map(([role,format,formatVersion,artifact,leg])=>{
    const config=Buffer.from('synthetic configuration '+role);
    const validator={id:'independent-validator-'+role,version:'0.1.0',configurationDigest:transformationDigest(config)};
    const manifest={id:'synthetic-'+format,version:'0.1.0',checks:[{id:'structure',version:'0.1.0'},{id:'references',version:'0.1.0'}]};
    const representation=format+'-'+formatVersion;
    const report={profile:'urn:omi:profile:validation-report-review:0.1.0',id:'report-'+role,
      createdAt:'2026-12-01T00:00:00Z',manifest:structuredClone(manifest),
      subject:{kind:'raw-file',representation,stateDigest:{algorithm:'sha256',value:transformationDigest(artifact).slice(7),canonicalization:'raw-file-bytes'}},
      checks:manifest.checks.map(c=>({...c,status:'pass',complete:true,truncated:false,knownError:false,diagnosticIds:[]})),
      diagnostics:[],exclusions:[]};
    report.summary=summarizeValidation(report.checks,report.diagnostics);
    return {role,format,formatVersion,artifact,leg,config,validator,manifest,representation,report};
  });
  return {f,stages};
}
function executionValidationInput(v){
  const validationReports=new Map(),validatorConfigurations=new Map();
  for(const s of v.stages){
    const raw=transformationJSON(s.report);
    validationReports.set(s.role,raw);validatorConfigurations.set(s.role,s.config);
    if(s.leg)s.leg.r.validation.evidenceDigest=transformationDigest(raw);
  }
  const input=twoLegInput(v.f),executionDigest=transformationDigest(input.executionBytes);
  const plan={profile:'urn:omi:profile:execution-validation-plan:0.1.0',version:'0.1.0',specVersion:'0.7.0',executionDigest,
    stages:v.stages.map(({role,format,formatVersion,validator,manifest,representation})=>({role,format,formatVersion,validator,manifest,representation}))};
  const trustedValidationPlanBytes=transformationJSON(plan);
  const evidence={profile:'urn:omi:profile:execution-validation-evidence:0.1.0',version:'0.1.0',executionDigest,
    planDigest:transformationDigest(trustedValidationPlanBytes),
    stages:v.stages.map(s=>({role:s.role,artifactDigest:transformationDigest(s.artifact),validator:s.validator,
      reportDigest:transformationDigest(validationReports.get(s.role))}))};
  return {...input,trustedValidationPlanBytes,validationEvidenceBytes:transformationJSON(evidence),validationReports,validatorConfigurations};
}
function validationExecutionInvalid(input,code){
  const r=reviewExecutionValidation(input);assert.equal(r.outcome,'invalid');
  assert.ok(r.diagnostics.some(d=>d.code===code),JSON.stringify(r));
  assert.deepEqual(reviewExecutionValidation(input),r);
}
function alterValidationEvidence(input,fn){
  const e=JSON.parse(input.validationEvidenceBytes);fn(e);
  return {...input,validationEvidenceBytes:transformationJSON(e)};
}
test('execution validation binds three stage reports but does not certify external execution',()=>{
  const input=executionValidationInput(executionValidationFixture()),r=reviewExecutionValidation(input);
  assert.equal(r.outcome,'indeterminate',JSON.stringify(r));assert.equal(r.validationOutcome,'reported-pass');
  assert.equal(r.evidenceStatus,'unverified');assert.deepEqual(r.stages.map(s=>s.role),['source','canonical','target']);
  assert.ok(r.stages.every(s=>s.validationOutcome==='reported-pass'));
  assert.deepEqual(reviewExecutionValidation(input),r);
});
test('execution validation rejects altered plan, report and artifact bindings',()=>{
  const input=executionValidationInput(executionValidationFixture());
  validationExecutionInvalid(alterValidationEvidence(input,e=>e.planDigest='sha256:'+'f'.repeat(64)),'REQUEST_BINDING_MISMATCH');
  validationExecutionInvalid(alterValidationEvidence(input,e=>e.stages[1].artifactDigest=e.stages[0].artifactDigest),'OUTPUT_BINDING_MISMATCH');
  const reports=new Map(input.validationReports);reports.set('target',Buffer.from('{}'));
  validationExecutionInvalid({...input,validationReports:reports},'OUTPUT_BINDING_MISMATCH');
  const configs=new Map(input.validatorConfigurations);configs.set('canonical',Buffer.from('different'));
  validationExecutionInvalid({...input,validatorConfigurations:configs},'ENGINE_MISMATCH');
});
test('execution validation cannot use the converter as its declared independent validator',()=>{
  const v=executionValidationFixture();v.stages[1].validator.id=v.f.a.r.engine.id;
  validationExecutionInvalid(executionValidationInput(v),'ENGINE_MISMATCH');
  const w=executionValidationFixture();w.stages[1].format='html';
  validationExecutionInvalid(executionValidationInput(w),'ROUTE_MISMATCH');
});
test('execution validation requires independently selected check inventory and raw subject',()=>{
  const v=executionValidationFixture();v.stages[1].report.manifest.checks.pop();v.stages[1].report.checks.pop();
  validationExecutionInvalid(executionValidationInput(v),'INCOMPLETE_EVIDENCE_COVERAGE');
  for(const change of [r=>r.subject.stateDigest.value='f'.repeat(64),r=>r.subject.representation='other',
    r=>r.subject.stateDigest.canonicalization='canonical-json',r=>r.subject.manuscriptId='m1']){
    const w=executionValidationFixture();change(w.stages[2].report);
    validationExecutionInvalid(executionValidationInput(w),'VALIDATION_SUBJECT_MISMATCH');
  }
});
test('execution validation distinguishes failed, skipped and excluded checks from complete reported pass',()=>{
  const v=executionValidationFixture(),r=v.stages[1].report,c=r.checks[0];
  Object.assign(c,{status:'fail',knownError:true,diagnosticIds:['finding-1']});
  r.diagnostics=[{id:'finding-1',checkId:c.id,checkVersion:c.version,code:'RAW_FINDING',severity:'error',path:''}];
  r.summary=summarizeValidation(r.checks,r.diagnostics);
  const failed=reviewExecutionValidation(executionValidationInput(v));
  assert.equal(failed.outcome,'fail');assert.equal(failed.validationOutcome,'reported-fail');
  const w=executionValidationFixture(),s=w.stages[2].report;
  Object.assign(s.checks[0],{status:'skipped',complete:false});s.summary=summarizeValidation(s.checks,s.diagnostics);
  assert.equal(reviewExecutionValidation(executionValidationInput(w)).validationOutcome,'indeterminate');
  const z=executionValidationFixture();z.stages[0].report.exclusions=['unassessed scope'];
  assert.equal(reviewExecutionValidation(executionValidationInput(z)).validationOutcome,'indeterminate');
});
test('execution validation requires exactly the stage inventory available after termination',()=>{
  const f=twoLegFixture();terminateTwoLeg(f.a,'cancelled');f.b=null;
  const i=executionValidationInput(executionValidationFixture(f)),r=reviewExecutionValidation(i);
  assert.equal(r.outcome,'indeterminate',JSON.stringify(r));assert.deepEqual(r.stages.map(s=>s.role),['source']);
  const g=twoLegFixture();terminateTwoLeg(g.b,'failed');
  const j=executionValidationInput(executionValidationFixture(g)),s=reviewExecutionValidation(j);
  assert.equal(s.outcome,'indeterminate',JSON.stringify(s));assert.deepEqual(s.stages.map(s=>s.role),['source','canonical']);
  const h=executionValidationInput(executionValidationFixture());
  validationExecutionInvalid(alterValidationEvidence(h,e=>e.stages.pop()),'INCOMPLETE_EVIDENCE_COVERAGE');
  validationExecutionInvalid(alterValidationEvidence(h,e=>e.stages[2]={...e.stages[1]}),'INCOMPLETE_EVIDENCE_COVERAGE');
});
test('execution validation retains failed semantic observation despite passing stage reports',()=>{
  const f=twoLegFixture();f.observations.returned.blocks[0].text='different';
  const r=reviewExecutionValidation(executionValidationInput(executionValidationFixture(f)));
  assert.equal(r.outcome,'fail');assert.equal(r.validationOutcome,'reported-pass');assert.equal(r.chain.outcome,'fail');
});
test('execution validation rejects malformed evidence and privacy-safe diagnostics',()=>{
  const input=executionValidationInput(executionValidationFixture());
  validationExecutionInvalid({...input,validationEvidenceBytes:Buffer.from('{"version":"0.1.0","version":"0.1.0"}')},'INVALID_OR_AMBIGUOUS_JSON');
  const v=executionValidationFixture();v.stages[2].report.subject.representation='PRIVATE';
  const r=reviewExecutionValidation(executionValidationInput(v));
  assert.equal(r.outcome,'invalid');assert.ok(!JSON.stringify(r).includes('PRIVATE'));
});


import {executeLocalValidation,localValidationProfile} from '../scripts/execute-local-validation.mjs';
import {validateReviewReport,reviewReportFreshness} from '../static/tools/validation-report-review-0.1.mjs';
const localTime='2026-12-01T00:00:00.000Z';
const localCheck=(format,formatVersion,artifactBytes)=>executeLocalValidation({format,formatVersion,artifactBytes,createdAt:localTime});
test('local canonical checker executes actual SPEC-320 validation on existing positive and negative fixtures',async()=>{
  for(const [name,expected] of [['valid-minimal.omi.json','valid'],['invalid-unresolved-reference.omi.json','invalid']]){
    const raw=await readFile(new URL('../static/examples/omi-spec-320/0.3.0/'+name,import.meta.url));
    const {report,profile}=localCheck('omi','0.3.0',raw);
    assert.equal(report.summary.outcome,expected,JSON.stringify(report));
    assert.equal(report.subject.stateDigest.value,transformationDigest(raw).slice(7));
    assert.equal(validateReviewReport(report,profile.manifest).outcome,'valid-within-scope');
    assert.equal(reviewReportFreshness(report,profile.manifest,report.subject,profile.manifest),'current');
    assert.ok(report.exclusions.length);
    assert.deepEqual(localCheck('omi','0.3.0',raw),{report,profile});
  }
});
test('local canonical checker rejects ambiguous JSON, skips unknown versions and omits source content',()=>{
  const raw=Buffer.from('{"PRIVATE":"a","PRIVATE":"b"}');
  const {report,profile}=localCheck('omi','0.3.0',raw);
  assert.equal(report.summary.outcome,'invalid');
  assert.ok(report.diagnostics.some(d=>d.code==='FMT-DUPLICATE-JSON-MEMBER'));
  assert.ok(!JSON.stringify(report).includes('PRIVATE'));
  assert.equal(validateReviewReport(report,profile.manifest).outcome,'valid-within-scope');
  assert.equal(localCheck('omi','0.2.0',raw).report.summary.outcome,'indeterminate');
});
test('local native checker actually invokes the bounded Python checker',()=>{
  for(const [format,raw,expected] of [
    ['jats','<article><body><p>Text</p></body></article>','valid'],
    ['html','<html xmlns="http://www.w3.org/1999/xhtml"><body><p>Text</p></body></html>','valid'],
    ['jats','<wrong/>','invalid'],
    ['jats','<!DOCTYPE article [<!ENTITY x SYSTEM "file:///PRIVATE">]><article><body>&x;</body></article>','indeterminate'],
    ['docx','not a zip','invalid']]){
    const {report,profile}=localCheck(format,'synthetic-1',Buffer.from(raw));
    assert.equal(report.summary.outcome,expected,JSON.stringify(report));
    assert.equal(validateReviewReport(report,profile.manifest).outcome,'valid-within-scope');
    assert.ok(report.exclusions.length);
    assert.ok(!JSON.stringify(report).includes('PRIVATE'));
  }
});
test('local validation profile binds its actual configuration and refuses unsupported input',()=>{
  const p=localValidationProfile('omi','0.3.0');
  assert.equal(p.validator.configurationDigest,transformationDigest(p.configurationBytes));
  assert.deepEqual(localValidationProfile('omi','0.3.0'),p);
  assert.throws(()=>localCheck('pdf','1.0',Buffer.from('x')),/UNSUPPORTED_FORMAT/);
  assert.throws(()=>localCheck('omi','0.3.0',Buffer.alloc(4*1024*1024+1)),/RESOURCE_OR_INPUT_LIMIT/);
  assert.throws(()=>executeLocalValidation({format:'omi',formatVersion:'0.3.0',artifactBytes:Buffer.from('{}'),createdAt:'not-a-date'}),/INVALID_VALIDATION_TIMESTAMP/);
});


import {probeXmlValidator,executeExternalXmlValidation} from '../scripts/execute-external-xml-validation.mjs';
import {reviewApplicationObservation} from '../scripts/review-application-observation.mjs';
const externalCheck=(raw,format='jats')=>executeExternalXmlValidation({format,formatVersion:'synthetic-1',artifactBytes:Buffer.from(raw),createdAt:localTime});
test('external XML adapter never treats missing tool or unsafe markup as a pass',()=>{
  const probe=probeXmlValidator();
  if(process.env.OMI_REQUIRE_XMLLINT==='1')assert.equal(probe.status,'available',JSON.stringify(probe));
  const result=externalCheck('<article><body/></article>');
  assert.equal(result.availability,probe.status);
  assert.equal(result.report.summary.outcome,probe.status==='available'?'valid':'indeterminate');
  assert.equal(validateReviewReport(result.report,result.profile.manifest).outcome,'valid-within-scope');
  assert.equal(result.profile.validator.configurationDigest,transformationDigest(result.profile.configurationBytes));
  assert.ok(result.report.exclusions.length);
  for(const raw of ['<!DOCTYPE article [<!ENTITY x SYSTEM "file:///PRIVATE">]><article>&x;</article>',
    '<?xml version="1.0" encoding="ISO-8859-1"?><article/>']){
    const r=externalCheck(raw);
    assert.equal(r.report.summary.outcome,'indeterminate');assert.ok(!JSON.stringify(r.report).includes('PRIVATE'));
  }
});
test('installed external XML checker executes positive and negative XML probes',()=>{
  const a=externalCheck('<article/>'),b=externalCheck('<article><PRIVATE></article>');
  if(a.availability==='available'){
    assert.equal(a.report.summary.outcome,'valid');
    assert.equal(b.report.summary.outcome,'invalid');
  }else{
    assert.equal(a.report.summary.outcome,'indeterminate');
    assert.equal(b.report.summary.outcome,'indeterminate');
  }
  assert.equal(validateReviewReport(b.report,b.profile.manifest).outcome,'valid-within-scope');
  assert.ok(!JSON.stringify(b.report).includes('PRIVATE'));
  assert.throws(()=>externalCheck('<root/>','docx'),/UNSUPPORTED_FORMAT/);
});
function applicationFixture(operation='open',status='observed-success'){
  const artifactBytes=Buffer.from('synthetic native artifact'),configurationBytes=Buffer.from('synthetic application configuration');
  const logBytes=status==='not-run'?undefined:Buffer.from('PRIVATE application log');
  const outputBytes=status==='observed-success'&&operation!=='open'?Buffer.from('synthetic output'):undefined;
  const application={id:'reference-application',version:'1.0',configurationDigest:transformationDigest(configurationBytes)};
  const p={profile:'urn:omi:profile:application-observation-plan:0.1.0',version:'0.1.0',
    artifactDigest:transformationDigest(artifactBytes),format:'docx',formatVersion:'synthetic-1',application,operation};
  const trustedPlanBytes=transformationJSON(p);
  const e={profile:'urn:omi:profile:application-observation-evidence:0.1.0',version:'0.1.0',planDigest:transformationDigest(trustedPlanBytes),
    artifactDigest:p.artifactDigest,application,operation,status,logDigest:logBytes?transformationDigest(logBytes):null,
    outputDigest:outputBytes?transformationDigest(outputBytes):null};
  return {trustedPlanBytes,evidenceBytes:transformationJSON(e),artifactBytes,configurationBytes,logBytes,outputBytes};
}
test('application evidence binds all three observation operations without certifying interoperability',()=>{
  for(const operation of ['open','render','reexport']){
    const input=applicationFixture(operation),r=reviewApplicationObservation(input);
    assert.equal(r.outcome,'indeterminate');assert.equal(r.reportedStatus,'observed-success');
    assert.equal(r.evidenceStatus,'unverified');assert.ok(!JSON.stringify(r).includes('PRIVATE'));
    assert.deepEqual(reviewApplicationObservation(input),r);
  }
  assert.equal(reviewApplicationObservation(applicationFixture('open','observed-failure')).outcome,'fail');
  assert.equal(reviewApplicationObservation(applicationFixture('render','not-run')).outcome,'indeterminate');
});
test('application evidence rejects stale bytes, missing output and forged execution records',()=>{
  const input=applicationFixture('reexport');
  for(const [key,value,code] of [
    ['artifactBytes',Buffer.from('changed'),'SOURCE_BINDING_MISMATCH'],
    ['configurationBytes',Buffer.from('changed'),'ENGINE_MISMATCH'],
    ['logBytes',undefined,'INCOMPLETE_EVIDENCE_COVERAGE'],
    ['outputBytes',undefined,'OUTPUT_BINDING_MISMATCH']]){
    assert.deepEqual(reviewApplicationObservation({...input,[key]:value}).diagnostics,[{code}]);
  }
  const changed=JSON.parse(input.evidenceBytes);changed.application.version='2.0';
  assert.deepEqual(reviewApplicationObservation({...input,evidenceBytes:transformationJSON(changed)}).diagnostics,[{code:'ENGINE_MISMATCH'}]);
  const notRun=applicationFixture('open','not-run');
  assert.deepEqual(reviewApplicationObservation({...notRun,logBytes:Buffer.from('log')}).diagnostics,[{code:'TERMINATED_CANDIDATE_FORBIDDEN'}]);
});


import {spawnSync as spawnPolicyObserver} from 'node:child_process';
import {fileURLToPath as policyObserverPath} from 'node:url';
const policyObserverFile=policyObserverPath(new URL('../scripts/check-exchange-policy-markers.py',import.meta.url));
test('executed policy observations produce raw-file-bound SPEC-180 reports',()=>{
  const artifact=Buffer.from('<html lang="hu"><body><img src="local.png"/></body></html>');
  const run=spawnPolicyObserver('python3',['-I','-B',policyObserverFile,'html','xhtml-1','excluded'],{
    input:artifact,encoding:'utf8',timeout:5000,maxBuffer:16384});
  assert.equal(run.status,1,run.stderr);
  const {profile,report}=JSON.parse(run.stdout);
  assert.equal(validateReviewReport(report,profile.manifest).outcome,'valid-within-scope');
  assert.equal(report.subject.stateDigest.value,transformationDigest(artifact).slice(7));
  assert.equal(report.summary.outcome,'invalid');
  assert.ok(report.diagnostics.some(d=>d.code==='IMAGE_ALT_ATTRIBUTE_MISSING'));
  assert.ok(report.exclusions.length);
});


import {reviewStudioAdapterSession} from '../scripts/review-studio-adapter-session.mjs';
function studioSessionFixture(action='create-copy',loss=false){
  const f=loss?structuredLossFixture():transformationFixture();
  if(action==='export-copy'){
    f.p.operation='export';[f.p.source,f.p.target]=[f.p.target,f.p.source];
    f.p.rules=f.p.rules.filter(r=>r.targetConstructs.length);
    for(const r of f.p.rules)[r.sourceConstructs,r.targetConstructs]=[r.targetConstructs,r.sourceConstructs];
    f.profileBytes=transformationJSON(f.p);
    f.q.negotiation=mappingRequest(f.p);f.q.mappingDigest=transformationDigest(f.profileBytes);
    f.r.mappingDigest=f.q.mappingDigest;
    f.r.candidate.format=f.p.target.format;f.r.candidate.version=f.p.target.versions[0];
  }
  const leg=loss?structuredLossInput(f):transformationInput(f);
  const contractNegotiationBytes=transformationJSON(contractNegotiation());
  const n=f.q.negotiation;
  const capability={profile:'urn:omi:profile:studio-adapter-capability:0.1.0',version:'0.1.0',specVersion:'0.7.0',
    adapter:f.q.engine,mode:'review-only',routes:[{id:'route-1',operation:n.operation,
      source:{format:n.source.format,version:n.source.version},target:{...n.target},mappingDigest:f.q.mappingDigest,
      actions:n.operation==='import'?['create-copy','replace-document']:['export-copy']}]};
  const trustedCapabilityBytes=transformationJSON(capability);
  const currentStateBytes=action==='create-copy'?null:action==='export-copy'?f.sourceBytes:Buffer.from('existing document revision');
  const session={profile:'urn:omi:profile:studio-adapter-session:0.1.0',version:'0.1.0',sessionId:'session-1',
    capabilityDigest:transformationDigest(trustedCapabilityBytes),routeId:'route-1',requestDigest:transformationDigest(leg.requestBytes),
    registryDigest:transformationDigest(diagnosticRegistryBytes),negotiationDigest:transformationDigest(contractNegotiationBytes),
    principalId:'actor-1',destinationId:'document-1',action,expectedStateDigest:currentStateBytes?transformationDigest(currentStateBytes):null,
    allowLoss:true,mode:'review-only'};
  return {...leg,trustedCapabilityBytes,trustedSessionBytes:transformationJSON(session),trustedRegistryBytes:diagnosticRegistryBytes,
    contractNegotiationBytes,currentStateBytes,trustedPrincipalId:'actor-1',trustedDestinationId:'document-1'};
}
function studioDecision(input,decision='approve-for-review',acknowledgments=['unverified-evidence','incomplete-coverage']){
  const s=JSON.parse(input.trustedSessionBytes),r=JSON.parse(input.resultBytes);
  return {profile:'urn:omi:profile:studio-adapter-decision:0.1.0',version:'0.1.0',
    sessionDigest:transformationDigest(input.trustedSessionBytes),resultDigest:transformationDigest(input.resultBytes),
    candidateDigest:r.candidate.digest,lossReportDigest:r.loss.reportDigest,expectedStateDigest:s.expectedStateDigest,
    principalId:s.principalId,destinationId:s.destinationId,decision,acknowledgments};
}
function studioAlterSession(input,change){
  const s=JSON.parse(input.trustedSessionBytes);change(s);
  return {...input,trustedSessionBytes:transformationJSON(s)};
}
function studioInvalid(input,code){
  const actual=reviewStudioAdapterSession(input);
  assert.equal(actual.outcome,'invalid',JSON.stringify(actual));
  assert.ok(actual.diagnostics.some(d=>d.code===code),JSON.stringify(actual));
  assert.equal(actual.commitAuthorized,false);
}
test('Studio adapter session selects exact import or export route and never commits',()=>{
  for(const action of ['create-copy','export-copy']){
    const input=studioSessionFixture(action),before=JSON.stringify(input),r=reviewStudioAdapterSession(input);
    assert.equal(r.outcome,'review-required',JSON.stringify(r));
    assert.deepEqual(r.requiredAcknowledgments,['incomplete-coverage','unverified-evidence']);
    assert.equal(r.commitAuthorized,false);
    const approved=reviewStudioAdapterSession({...input,decisionBytes:transformationJSON(studioDecision(input))});
    assert.equal(approved.outcome,'approval-recorded-within-scope',JSON.stringify(approved));
    assert.equal(approved.commitAuthorized,false);
    assert.equal(JSON.stringify(input),before);assert.deepEqual(reviewStudioAdapterSession(input),r);
  }
});
test('Studio adapter blocks replacement despite review acknowledgment and rejects stale revision',()=>{
  const input=studioSessionFixture('replace-document');
  assert.equal(reviewStudioAdapterSession(input).outcome,'blocked');
  assert.equal(reviewStudioAdapterSession({...input,decisionBytes:transformationJSON(studioDecision(input))}).outcome,'blocked');
  studioInvalid({...input,currentStateBytes:Buffer.from('concurrent edit')},'SOURCE_BINDING_MISMATCH');
  const copy=studioSessionFixture();
  studioInvalid({...copy,currentStateBytes:Buffer.from('existing target')},'SOURCE_BINDING_MISMATCH');
});
test('Studio adapter binds trusted capability, actor, destination and registry negotiation',()=>{
  const input=studioSessionFixture();
  studioInvalid({...input,trustedPrincipalId:'actor-2'},'POLICY_UNRESOLVED');
  studioInvalid({...input,trustedDestinationId:'document-2'},'POLICY_UNRESOLVED');
  for(const key of ['capabilityDigest','requestDigest','registryDigest','negotiationDigest'])
    studioInvalid(studioAlterSession(input,s=>s[key]='sha256:'+'f'.repeat(64)),'REQUEST_BINDING_MISMATCH');
  studioInvalid(studioAlterSession(input,s=>s.routeId='unknown'),'ROUTE_MISMATCH');
});
test('Studio adapter rejects duplicate routes and disallowed actions in capability',()=>{
  const input=studioSessionFixture();
  for(const change of [c=>c.routes.push({...c.routes[0],id:'route-2'}),
    c=>c.routes[0].actions=['export-copy'],c=>c.routes[0].target.format='odt']){
    const c=JSON.parse(input.trustedCapabilityBytes);change(c);
    const trustedCapabilityBytes=transformationJSON(c);
    const altered=studioAlterSession({...input,trustedCapabilityBytes},s=>s.capabilityDigest=transformationDigest(trustedCapabilityBytes));
    studioInvalid(altered,'ROUTE_MISMATCH');
  }
});
test('Studio review decision is bound to the exact candidate, loss report, state and actor',()=>{
  const input=studioSessionFixture();
  for(const key of ['sessionDigest','resultDigest','candidateDigest','lossReportDigest','expectedStateDigest']){
    const d=studioDecision(input);d[key]='sha256:'+'f'.repeat(64);
    studioInvalid({...input,decisionBytes:transformationJSON(d)},'REQUEST_BINDING_MISMATCH');
  }
  for(const key of ['principalId','destinationId']){
    const d=studioDecision(input);d[key]='other';
    studioInvalid({...input,decisionBytes:transformationJSON(d)},'REQUEST_BINDING_MISMATCH');
  }
  const d=studioDecision(input,'reject',[]);
  assert.equal(reviewStudioAdapterSession({...input,decisionBytes:transformationJSON(d)}).outcome,'rejected');
  studioInvalid({...input,decisionBytes:transformationJSON(studioDecision(input,'approve-for-review',[]))},'INCOMPLETE_EVIDENCE_COVERAGE');
});
test('Studio review preserves known loss and requires explicit acknowledgment',()=>{
  const input=studioSessionFixture('create-copy',true);
  const r=reviewStudioAdapterSession(input);
  assert.equal(r.outcome,'review-required',JSON.stringify(r));
  assert.deepEqual(r.requiredAcknowledgments,['reported-loss','unverified-evidence']);
  assert.equal(r.lossSummary.materialEvents,1);
  const d=studioDecision(input,'approve-for-review',['unverified-evidence']);
  studioInvalid({...input,decisionBytes:transformationJSON(d)},'INCOMPLETE_EVIDENCE_COVERAGE');
  const blocked=studioAlterSession(input,s=>s.allowLoss=false);
  assert.equal(reviewStudioAdapterSession(blocked).outcome,'blocked');
  const accepted=studioDecision(input,'approve-for-review',['reported-loss','unverified-evidence']);
  assert.equal(reviewStudioAdapterSession({...input,decisionBytes:transformationJSON(accepted)}).outcome,'approval-recorded-within-scope');
});
test('Studio adapter refuses substituted export state and ambiguous session JSON',()=>{
  const input=studioSessionFixture('export-copy'),currentStateBytes=Buffer.from('another source revision');
  const altered=studioAlterSession({...input,currentStateBytes},s=>s.expectedStateDigest=transformationDigest(currentStateBytes));
  studioInvalid(altered,'SOURCE_BINDING_MISMATCH');
  studioInvalid({...input,trustedSessionBytes:Buffer.from('{"version":"0.1.0","version":"0.1.0"}')},'INVALID_OR_AMBIGUOUS_JSON');
  const p=studioAlterSession(input,s=>s.mode='overwrite');
  studioInvalid(p,'CONTRACT_SCHEMA_INVALID');
});


test('Studio adapter termination retains original and cannot record candidate approval',()=>{
  const input=studioSessionFixture();
  const decisionBytes=transformationJSON(studioDecision(input));
  const r=JSON.parse(input.resultBytes);
  for(const status of ['failed','cancelled']){
    Object.assign(r,{status,coverage:'incomplete',candidate:null,
      validation:{outcome:'not-run',subjectDigest:null,evidenceDigest:null},invariants:[],
      loss:{state:'unknown',reportDigest:null},terminationCode:status.toUpperCase()});
    const terminated={...input,resultBytes:transformationJSON(r),outputBytes:undefined};
    const reviewed=reviewStudioAdapterSession(terminated);
    assert.equal(reviewed.outcome,'terminated',JSON.stringify(reviewed));
    assert.equal(reviewed.commitAuthorized,false);
    studioInvalid({...terminated,decisionBytes},'TERMINATED_CANDIDATE_FORBIDDEN');
  }
});


import {reviewConformance} from '../scripts/review-exchange-conformance.mjs';
const conformanceResultSchema=new Ajv2020({strict:true}).compile(JSON.parse(await readFile(new URL('../static/schemas/omi-conformance-review-result-0.1.schema.json',import.meta.url),'utf8')));
function conformanceInput(v=executionValidationFixture(),policyObservation='not-run'){
  const input=executionValidationInput(v);
  const plan={profile:'urn:omi:profile:conformance-review-plan:0.1.0',version:'0.1.0',specVersion:'0.7.0',
    executionDigest:transformationDigest(input.executionBytes),validationPlanDigest:transformationDigest(input.trustedValidationPlanBytes),
    mode:'review-only',policyObservation,applicationPlans:[]};
  return {...input,trustedConformancePlanBytes:transformationJSON(plan),applicationObservations:new Map()};
}
function alterConformancePlan(input,change){
  const p=JSON.parse(input.trustedConformancePlanBytes);change(p);
  return {...input,trustedConformancePlanBytes:transformationJSON(p)};
}
const conformanceGate=(r,id)=>r.gates.find(g=>g.id===id).outcome;
function withApplication(input,status='observed-success',role='target'){
  const a=applicationFixture('open',status),p=JSON.parse(a.trustedPlanBytes),e=JSON.parse(a.evidenceBytes);
  const execution=JSON.parse(input.executionBytes);
  const artifact=role==='source'?input.importLeg.sourceBytes:input.exportLeg.outputBytes;
  p.format=execution[role].format;p.formatVersion=execution[role].version;p.artifactDigest=transformationDigest(artifact);
  a.trustedPlanBytes=transformationJSON(p);
  e.artifactDigest=p.artifactDigest;e.planDigest=transformationDigest(a.trustedPlanBytes);
  a.evidenceBytes=transformationJSON(e);
  const planned=alterConformancePlan(input,q=>q.applicationPlans.push({id:'app-1',role,planDigest:e.planDigest}));
  return {...planned,applicationObservations:new Map([['app-1',a]])};
}
test('conformance review produces schema-valid twelve-gate report without certification',()=>{
  const input=conformanceInput(),r=reviewConformance(input);
  assert.equal(r.outcome,'indeterminate',JSON.stringify(r));assert.equal(r.certified,false);
  assert.equal(r.commitAuthorized,false);assert.equal(r.coverage,'incomplete');
  assert.equal(conformanceResultSchema(r),true,JSON.stringify(conformanceResultSchema.errors));
  assert.equal(new Set(r.gates.map(g=>g.id)).size,12);
  assert.equal(conformanceGate(r,'execution-binding'),'consistent-within-scope');
  assert.equal(conformanceGate(r,'canonical-validation'),'reported-pass');
  assert.equal(conformanceGate(r,'structured-loss'),'indeterminate');
  assert.equal(conformanceGate(r,'production-conformance'),'indeterminate');
  assert.equal(conformanceGate(r,'security'),'not-run');
  assert.deepEqual(reviewConformance(input),r);
});
test('conformance review keeps actual semantic mismatch and stage failure visible',()=>{
  const f=twoLegFixture();f.observations.returned.blocks[0].text='changed';
  const r=reviewConformance(conformanceInput(executionValidationFixture(f)));
  assert.equal(r.outcome,'fail');assert.equal(conformanceGate(r,'semantic-invariants'),'fail');
  const v=executionValidationFixture(),report=v.stages[1].report,c=report.checks[0];
  Object.assign(c,{status:'fail',knownError:true,diagnosticIds:['finding-1']});
  report.diagnostics=[{id:'finding-1',checkId:c.id,checkVersion:c.version,code:'RAW_FINDING',severity:'error',path:''}];
  report.summary=summarizeValidation(report.checks,report.diagnostics);
  const failed=reviewConformance(conformanceInput(v));
  assert.equal(failed.outcome,'fail');assert.equal(conformanceGate(failed,'canonical-validation'),'fail');
});
test('conformance review pins trusted plan and rejects malformed or substituted evidence',()=>{
  const input=conformanceInput();
  for(const key of ['executionDigest','validationPlanDigest']){
    assert.deepEqual(reviewConformance(alterConformancePlan(input,p=>p[key]='sha256:'+'f'.repeat(64))).diagnostics,[{code:'REQUEST_BINDING_MISMATCH'}]);
  }
  assert.equal(reviewConformance({...input,trustedConformancePlanBytes:Buffer.from('{"version":"0.1.0","version":"0.1.0"}')}).outcome,'invalid');
  assert.equal(reviewConformance(alterConformancePlan(input,p=>p.mode='certify')).outcome,'invalid');
});
test('application observations cannot be used transitively or from an unrelated artifact',()=>{
  const input=withApplication(conformanceInput());
  const r=reviewConformance(input);
  assert.equal(r.outcome,'indeterminate');assert.equal(conformanceGate(r,'application-observations'),'indeterminate');
  assert.equal(r.applications[0].outcome,'indeterminate');
  const failed=reviewConformance(withApplication(conformanceInput(),'observed-failure'));
  assert.equal(failed.outcome,'fail');assert.equal(conformanceGate(failed,'application-observations'),'fail');
  assert.ok(!JSON.stringify(r).includes('PRIVATE'));
  const missing=reviewConformance({...input,applicationObservations:new Map()});
  assert.equal(missing.applications[0].outcome,'not-run');
  const a=input.applicationObservations.get('app-1'),p=JSON.parse(a.trustedPlanBytes),e=JSON.parse(a.evidenceBytes);
  p.artifactDigest='sha256:'+'f'.repeat(64);const trustedPlanBytes=transformationJSON(p);
  e.planDigest=transformationDigest(trustedPlanBytes);e.artifactDigest=p.artifactDigest;
  const altered=alterConformancePlan(input,q=>q.applicationPlans[0].planDigest=e.planDigest);
  const bad={...altered,applicationObservations:new Map([['app-1',{...a,trustedPlanBytes,evidenceBytes:transformationJSON(e)}]])};
  assert.deepEqual(reviewConformance(bad).diagnostics,[{code:'SOURCE_BINDING_MISMATCH'}]);
});
test('conformance review handles missing final artifact after cancellation',()=>{
  const f=twoLegFixture();terminateTwoLeg(f.b,'cancelled');
  const r=reviewConformance(conformanceInput(executionValidationFixture(f)));
  assert.equal(r.outcome,'fail');assert.equal(conformanceGate(r,'completion'),'fail');
  assert.equal(conformanceGate(r,'target-validation'),'not-run');
  assert.ok(r.invariants.every(i=>i.outcome==='indeterminate'));
});
test('opt-in policy checks operate on actual native bytes but never clear all risks',()=>{
  const f=twoLegFixture('html','html');
  f.a.sourceBytes=Buffer.from('<html lang="hu"><body><script>PRIVATE</script><img src="local.png"/></body></html>');
  f.b.outputBytes=Buffer.from('<html lang="hu"><body><p>Text</p></body></html>');
  const r=reviewConformance(conformanceInput(executionValidationFixture(f),'execute-bounded'));
  assert.equal(r.outcome,'fail',JSON.stringify(r));
  assert.equal(conformanceGate(r,'security'),'fail');assert.equal(conformanceGate(r,'accessibility'),'fail');
  assert.equal(conformanceGate(r,'privacy'),'indeterminate');assert.ok(!JSON.stringify(r).includes('PRIVATE'));
  const g=twoLegFixture('html','html');
  g.a.sourceBytes=g.b.outputBytes=Buffer.from('<html lang="hu"><body><p>Text</p></body></html>');
  const clean=reviewConformance(conformanceInput(executionValidationFixture(g),'execute-bounded'));
  assert.equal(clean.outcome,'indeterminate');assert.equal(conformanceGate(clean,'security'),'indeterminate');
  assert.equal(conformanceGate(clean,'accessibility'),'indeterminate');
});
