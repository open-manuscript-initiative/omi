// SPEC-340 §13.70: independently selected validation plan and raw report binding.
// This reviewer does not run or authenticate external validators.
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import {parseBoundedContractJSON as parse} from './review-transformation-contract.mjs';
import {reviewTwoLegExecution} from './review-two-leg-execution.mjs';
import {validateReviewReport,reviewReportFreshness} from '../static/tools/validation-report-review-0.1.mjs';

const ajv=new Ajv2020({strict:true});addFormats(ajv);
const load=name=>ajv.compile(JSON.parse(readFileSync(new URL('../static/schemas/omi-'+name+'-0.1.schema.json',import.meta.url),'utf8')));
const planSchema=load('execution-validation-plan'),evidenceSchema=load('execution-validation-evidence'),
  reportSchema=load('validation-report');
const sha=v=>createHash('sha256').update(v).digest('hex');
const digest=v=>'sha256:'+sha(v);
const bytes=(v,max=1024*1024)=>v instanceof Uint8Array&&v.byteLength<=max;
const sameValidator=(a,b)=>a.id===b.id&&a.version===b.version&&a.configurationDigest===b.configurationDigest;
const invalid=codes=>({outcome:'invalid',coverage:'incomplete',evidenceStatus:'unverified',
  diagnostics:[...new Set(codes)].sort().map(code=>({code}))});
const completed=r=>['completed','completed-with-loss'].includes(r.status);

export function reviewExecutionValidation(input={}){
  if(!input||typeof input!=='object')return invalid(['INPUT_REQUIRED']);
  const {trustedValidationPlanBytes,validationEvidenceBytes,validationReports,validatorConfigurations}=input;
  if(!bytes(trustedValidationPlanBytes)||!bytes(validationEvidenceBytes)||
     !(validationReports instanceof Map)||!(validatorConfigurations instanceof Map)||
     validationReports.size>3||validatorConfigurations.size>3||
     [...validationReports.values(),...validatorConfigurations.values()].some(v=>!bytes(v)))
    return invalid(['RESOURCE_OR_INPUT_LIMIT']);
  const chain=reviewTwoLegExecution(input);
  if(chain.outcome==='invalid')return invalid(chain.diagnostics.map(d=>d.code));
  let p,e;
  try{p=parse(trustedValidationPlanBytes);e=parse(validationEvidenceBytes);}
  catch{return invalid(['INVALID_OR_AMBIGUOUS_JSON']);}
  if(!planSchema(p)||!evidenceSchema(e))return invalid(['CONTRACT_SCHEMA_INVALID']);
  const execution=parse(input.executionBytes),ir=parse(input.importLeg.resultBytes);
  const er=input.exportLeg?parse(input.exportLeg.resultBytes):null;
  if(p.executionDigest!==digest(input.executionBytes)||e.executionDigest!==p.executionDigest||
    e.planDigest!==digest(trustedValidationPlanBytes))return invalid(['REQUEST_BINDING_MISMATCH']);
  const actual=[{role:'source',format:execution.source.format,version:execution.source.version,artifact:input.importLeg.sourceBytes,result:null}];
  if(completed(ir))actual.push({role:'canonical',format:'omi',version:execution.canonicalVersion,artifact:input.importLeg.outputBytes,result:ir});
  if(er&&completed(er))actual.push({role:'target',format:execution.target.format,version:execution.target.version,artifact:input.exportLeg.outputBytes,result:er});
  const plans=new Map(p.stages.map(s=>[s.role,s])),records=new Map(e.stages.map(s=>[s.role,s]));
  if(plans.size!==p.stages.length||records.size!==e.stages.length||
     plans.size!==actual.length||records.size!==actual.length||validationReports.size!==actual.length||
     validatorConfigurations.size!==actual.length)
    return invalid(['INCOMPLETE_EVIDENCE_COVERAGE']);
  const engines=new Set([ir.engine.id,...(er?[er.engine.id]:[])]);
  const stages=[];
  for(const s of actual){
    const plan=plans.get(s.role),record=records.get(s.role),raw=validationReports.get(s.role),
      config=validatorConfigurations.get(s.role);
    if(!plan||!record||!bytes(raw)||!bytes(config))return invalid(['INCOMPLETE_EVIDENCE_COVERAGE']);
    if(plan.format!==s.format||plan.formatVersion!==s.version)return invalid(['ROUTE_MISMATCH']);
    if(engines.has(plan.validator.id)||!sameValidator(plan.validator,record.validator)||
       plan.validator.configurationDigest!==digest(config))return invalid(['ENGINE_MISMATCH']);
    if(record.artifactDigest!==digest(s.artifact)||record.reportDigest!==digest(raw))
      return invalid(['OUTPUT_BINDING_MISMATCH']);
    if(s.result&&(s.result.validation.subjectDigest!==record.artifactDigest||
      s.result.validation.evidenceDigest!==record.reportDigest))return invalid(['VALIDATION_SUBJECT_MISMATCH']);
    let report;
    try{report=parse(raw);}catch{return invalid(['INVALID_OR_AMBIGUOUS_JSON']);}
    if(!reportSchema(report))return invalid(['CONTRACT_SCHEMA_INVALID']);
    if(validateReviewReport(report,plan.manifest).outcome!=='valid-within-scope')
      return invalid(['INCOMPLETE_EVIDENCE_COVERAGE']);
    const subject={kind:'raw-file',representation:plan.representation,
      stateDigest:{algorithm:'sha256',value:sha(s.artifact),canonicalization:'raw-file-bytes'}};
    if(reviewReportFreshness(report,plan.manifest,subject,plan.manifest)!=='current')
      return invalid(['VALIDATION_SUBJECT_MISMATCH']);
    const reported=report.summary.outcome==='invalid'?'reported-fail':
      report.summary.outcome==='valid'&&report.summary.complete&&
      report.checks.every(c=>c.status==='pass'&&c.complete&&!c.truncated&&!c.knownError)&&
      report.exclusions.length===0?'reported-pass':'indeterminate';
    stages.push({role:s.role,format:s.format,formatVersion:s.version,validationOutcome:reported,
      artifactDigest:record.artifactDigest,reportDigest:record.reportDigest});
  }
  const allPass=stages.every(s=>s.validationOutcome==='reported-pass');
  const anyFail=stages.some(s=>s.validationOutcome==='reported-fail');
  // A reported failure or an observed semantic mismatch can block the route;
  // matching reports never elevate the unverified execution to conformance.
  return {outcome:anyFail||chain.outcome==='fail'?'fail':'indeterminate',coverage:'incomplete',
    evidenceStatus:'unverified',reportedStatus:execution.status,
    validationOutcome:anyFail?'reported-fail':allPass?'reported-pass':'indeterminate',
    stages,chain,diagnostics:[{code:'ARTIFACT_BINDINGS_CONSISTENT'},
      {code:'DECLARATIONS_AND_EVIDENCE_NOT_INDEPENDENTLY_VERIFIED'},
      {code:'NO_COMMIT_AUTHORIZATION'}]};
}
