// SPEC-340 §13.70.2: bind a separately selected application observation.
// Never start an application from document-supplied configuration.
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';
import {parseBoundedContractJSON as parse} from './review-transformation-contract.mjs';

const ajv=new Ajv2020({strict:true});
const load=name=>ajv.compile(JSON.parse(readFileSync(new URL('../static/schemas/omi-'+name+'-0.1.schema.json',import.meta.url),'utf8')));
const planSchema=load('application-observation-plan'),evidenceSchema=load('application-observation-evidence');
const digest=b=>'sha256:'+createHash('sha256').update(b).digest('hex');
const bytes=(v,max=1024*1024)=>v instanceof Uint8Array&&v.byteLength<=max;
const invalid=code=>({outcome:'invalid',coverage:'incomplete',evidenceStatus:'unverified',diagnostics:[{code}]});
const toolMatches=(a,b)=>a.id===b.id&&a.version===b.version&&a.configurationDigest===b.configurationDigest;

export function reviewApplicationObservation(input={}){
  if(!input||typeof input!=='object')return invalid('INPUT_REQUIRED');
  const {trustedPlanBytes,evidenceBytes,artifactBytes,configurationBytes,logBytes,outputBytes}=input;
  if(![trustedPlanBytes,evidenceBytes,configurationBytes].every(v=>bytes(v))||
     !bytes(artifactBytes,4*1024*1024)||(logBytes!==undefined&&!bytes(logBytes))||
     (outputBytes!==undefined&&!bytes(outputBytes,4*1024*1024)))return invalid('RESOURCE_OR_INPUT_LIMIT');
  let p,e;
  try{p=parse(trustedPlanBytes);e=parse(evidenceBytes);}catch{return invalid('INVALID_OR_AMBIGUOUS_JSON');}
  if(!planSchema(p)||!evidenceSchema(e))return invalid('CONTRACT_SCHEMA_INVALID');
  if(e.planDigest!==digest(trustedPlanBytes))return invalid('REQUEST_BINDING_MISMATCH');
  if(p.artifactDigest!==digest(artifactBytes)||e.artifactDigest!==p.artifactDigest)
    return invalid('SOURCE_BINDING_MISMATCH');
  if(!toolMatches(p.application,e.application)||p.application.configurationDigest!==digest(configurationBytes))
    return invalid('ENGINE_MISMATCH');
  if(p.operation!==e.operation)return invalid('ROUTE_MISMATCH');
  const ran=e.status!=='not-run';
  if(!ran&&(e.logDigest!==null||logBytes!==undefined||e.outputDigest!==null||outputBytes!==undefined))
    return invalid('TERMINATED_CANDIDATE_FORBIDDEN');
  if(ran&&(!logBytes||!logBytes.byteLength||e.logDigest!==digest(logBytes)))
    return invalid('INCOMPLETE_EVIDENCE_COVERAGE');
  // A reported successful render/reexport has a bound output. A simple
  // open observation has no output. Partial failure artifacts are not admitted.
  const requiresOutput=e.status==='observed-success'&&['render','reexport'].includes(e.operation);
  if(requiresOutput){
    if(!outputBytes||!outputBytes.byteLength||e.outputDigest!==digest(outputBytes))
      return invalid('OUTPUT_BINDING_MISMATCH');
  }else if(e.outputDigest!==null||outputBytes!==undefined)return invalid('TERMINATED_CANDIDATE_FORBIDDEN');
  return {outcome:e.status==='observed-failure'?'fail':'indeterminate',coverage:'incomplete',
    evidenceStatus:'unverified',reportedStatus:e.status,operation:p.operation,
    diagnostics:[{code:'ARTIFACT_BINDINGS_CONSISTENT'},
      {code:'DECLARATIONS_AND_EVIDENCE_NOT_INDEPENDENTLY_VERIFIED'},
      {code:'NO_COMMIT_AUTHORIZATION'}]};
}
