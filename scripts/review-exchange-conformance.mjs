// SPEC-340 §13.73. Independent orchestration of bounded review evidence.
// Never promotes a reported pass to certified production conformance.
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import {parseBoundedContractJSON as parse} from './review-transformation-contract.mjs';
import {reviewExecutionValidation} from './review-execution-validation.mjs';
import {reviewApplicationObservation} from './review-application-observation.mjs';
import {validateReviewReport} from '../static/tools/validation-report-review-0.1.mjs';

const ajv=new Ajv2020({strict:true});addFormats(ajv);
const load=name=>ajv.compile(JSON.parse(readFileSync(new URL('../static/schemas/omi-'+name+'-0.1.schema.json',import.meta.url),'utf8')));
const planSchema=load('conformance-review-plan'),resultSchema=load('conformance-review-result'),
  reportSchema=load('validation-report'),applicationPlanSchema=load('application-observation-plan');
const digest=b=>'sha256:'+createHash('sha256').update(b).digest('hex');
const bytes=(v,max=1024*1024)=>v instanceof Uint8Array&&v.byteLength<=max;
const invalid=codes=>({outcome:'invalid',coverage:'incomplete',evidenceStatus:'unverified',
  certified:false,commitAuthorized:false,diagnostics:[...new Set(codes)].sort().map(code=>({code}))});
const policyFile=fileURLToPath(new URL('./check-exchange-policy-markers.py',import.meta.url));
const policyChecks=['active-content-markers','external-resource-markers','privacy-markers','accessibility-markers'];
function localPolicy(artifact,format,version,privacy){
  const run=spawnSync('python3',['-I','-B',policyFile,format,version,privacy],{
    input:artifact,encoding:'utf8',timeout:5000,maxBuffer:16384,windowsHide:true});
  if(run.error||![0,1,3].includes(run.status))return null;
  try{
    const {report,profile}=parse(Buffer.from(run.stdout));
    if(!reportSchema(report)||validateReviewReport(report,profile.manifest).outcome!=='valid-within-scope'||
      report.subject.kind!=='raw-file'||report.subject.representation!==format+'-'+version||
      report.subject.stateDigest.canonicalization!=='raw-file-bytes'||
      'sha256:'+report.subject.stateDigest.value!==digest(artifact)||
      report.checks.length!==policyChecks.length||
      !policyChecks.every(id=>report.checks.some(c=>c.id===id)))return null;
    return new Map(report.checks.map(c=>[c.id,c.knownError||c.status==='fail'?'fail':'indeterminate']));
  }catch{return null;}
}

export function reviewConformance(input={}){
  if(!input||typeof input!=='object')return invalid(['INPUT_REQUIRED']);
  const {trustedConformancePlanBytes,applicationObservations}=input;
  if(!bytes(trustedConformancePlanBytes)||!(applicationObservations instanceof Map)||applicationObservations.size>12)
    return invalid(['RESOURCE_OR_INPUT_LIMIT']);
  let plan;
  try{plan=parse(trustedConformancePlanBytes);}catch{return invalid(['INVALID_OR_AMBIGUOUS_JSON']);}
  if(!planSchema(plan))return invalid(['CONTRACT_SCHEMA_INVALID']);
  const stageReview=reviewExecutionValidation(input);
  if(stageReview.outcome==='invalid')return invalid(stageReview.diagnostics.map(d=>d.code));
  if(plan.executionDigest!==digest(input.executionBytes)||
    plan.validationPlanDigest!==digest(input.trustedValidationPlanBytes))
    return invalid(['REQUEST_BINDING_MISMATCH']);
  const e=parse(input.executionBytes),iq=parse(input.importLeg.requestBytes);
  const completed=['completed','completed-with-loss'].includes(e.status);
  const artifacts=new Map([['source',{format:e.source.format,version:e.source.version,
    bytes:input.importLeg.sourceBytes,privacy:iq.privateData}]]);
  if(completed)artifacts.set('target',{format:e.target.format,version:e.target.version,
    bytes:input.exportLeg.outputBytes,privacy:parse(input.exportLeg.requestBytes).privateData});
  const declared=new Map(),seenDigests=new Set();
  for(const a of plan.applicationPlans){
    if(declared.has(a.id)||seenDigests.has(a.planDigest))return invalid(['INCOMPLETE_EVIDENCE_COVERAGE']);
    declared.set(a.id,a);seenDigests.add(a.planDigest);
  }
  for(const id of applicationObservations.keys())if(!declared.has(id))return invalid(['INCOMPLETE_EVIDENCE_COVERAGE']);
  const applications=[];
  for(const a of plan.applicationPlans){
    const row={id:a.id,role:a.role,planDigest:a.planDigest,evidenceDigest:null,outcome:'not-run'};
    if(applicationObservations.has(a.id)){
      const observation=applicationObservations.get(a.id),artifact=artifacts.get(a.role);
      if(!artifact||!observation||!bytes(observation.trustedPlanBytes)||!bytes(observation.evidenceBytes))
        return invalid(['INCOMPLETE_EVIDENCE_COVERAGE']);
      if(a.planDigest!==digest(observation.trustedPlanBytes))return invalid(['REQUEST_BINDING_MISMATCH']);
      let p;
      try{p=parse(observation.trustedPlanBytes);}catch{return invalid(['INVALID_OR_AMBIGUOUS_JSON']);}
      if(!applicationPlanSchema(p))return invalid(['CONTRACT_SCHEMA_INVALID']);
      if(p.format!==artifact.format||p.formatVersion!==artifact.version)return invalid(['ROUTE_MISMATCH']);
      // Use the actual chain artifact, never a separately supplied substitute.
      const reviewed=reviewApplicationObservation({...observation,artifactBytes:artifact.bytes});
      if(reviewed.outcome==='invalid')return invalid(reviewed.diagnostics.map(d=>d.code));
      row.outcome=reviewed.reportedStatus==='not-run'?'not-run':reviewed.outcome;
      row.evidenceDigest=digest(observation.evidenceBytes);
    }
    applications.push(row);
  }
  const chain=stageReview.chain;
  const gate=(id,outcome)=>({id,outcome});
  const validation=role=>{
    const v=stageReview.stages.find(s=>s.role===role)?.validationOutcome;
    return v==='reported-fail'?'fail':v??'not-run';
  };
  const observations=plan.policyObservation==='execute-bounded'?
    [...artifacts.values()].map(a=>localPolicy(a.bytes,a.format,a.version,a.privacy)):[];
  const policyGate=(...ids)=>plan.policyObservation==='not-run'?'not-run':
    observations.some(o=>o&&ids.some(id=>o.get(id)==='fail'))?'fail':'indeterminate';
  const gates=[
    gate('execution-binding','consistent-within-scope'),
    gate('completion',completed?'reported-pass':'fail'),
    gate('source-validation',validation('source')),
    gate('canonical-validation',validation('canonical')),
    gate('target-validation',validation('target')),
    gate('structured-loss',chain.steps.every(s=>s.structuredReview==='consistent-within-scope')?'consistent-within-scope':'indeterminate'),
    gate('semantic-invariants',chain.semantic?.outcome==='fail'?'fail':chain.semantic?'indeterminate':'not-run'),
    gate('security',policyGate('active-content-markers','external-resource-markers')),
    gate('privacy',policyGate('privacy-markers')),
    gate('accessibility',policyGate('accessibility-markers')),
    gate('application-observations',applications.some(a=>a.outcome==='fail')?'fail':
      applications.some(a=>a.outcome==='indeterminate')?'indeterminate':'not-run'),
    gate('production-conformance','indeterminate')
  ];
  const policy=parse(input.policyBytes);
  const invariants=['required','optional'].flatMap(scope=>policy[scope].map(i=>{
    const found=chain.semantic?.invariants.find(x=>x.id===i.id&&x.scope===scope);
    return {id:i.id,scope,outcome:found?.outcome??'indeterminate',method:found?.method??'unavailable'};
  }));
  const report={profile:'urn:omi:profile:conformance-review-result:0.1.0',version:'0.1.0',specVersion:'0.7.0',
    planDigest:digest(trustedConformancePlanBytes),executionDigest:digest(input.executionBytes),
    validationEvidenceDigest:digest(input.validationEvidenceBytes),
    outcome:gates.some(g=>g.outcome==='fail')?'fail':'indeterminate',
    coverage:'incomplete',evidenceStatus:'unverified',certified:false,commitAuthorized:false,
    gates,invariants,applications,diagnostics:[{code:'DECLARATIONS_AND_EVIDENCE_NOT_INDEPENDENTLY_VERIFIED'},
      {code:'NO_ZERO_LOSS_CLAIM'},{code:'NO_COMMIT_AUTHORIZATION'}]};
  if(!resultSchema(report))return invalid(['CONTRACT_SCHEMA_INVALID']);
  return report;
}
