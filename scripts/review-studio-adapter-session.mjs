// SPEC-340 §13.72 candidate Studio host/adapter boundary.
// No storage, network, authorization, editor mutation or commit is performed.
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';
import {parseBoundedContractJSON as parse} from './review-transformation-contract.mjs';
import {reviewRegisteredTransformation} from './review-registered-transformation.mjs';

const ajv=new Ajv2020({strict:true});
const load=name=>ajv.compile(JSON.parse(readFileSync(new URL('../static/schemas/omi-studio-adapter-'+name+'-0.1.schema.json',import.meta.url),'utf8')));
const capabilitySchema=load('capability'),sessionSchema=load('session'),decisionSchema=load('decision');
const bytes=(v,max=1024*1024)=>v instanceof Uint8Array&&v.byteLength<=max;
const digest=v=>'sha256:'+createHash('sha256').update(v).digest('hex');
const stateDigest=v=>v===null?null:digest(v);
const result=(outcome,codes)=>({outcome,coverage:'incomplete',evidenceStatus:'unverified',
  commitAuthorized:false,diagnostics:[...new Set(codes)].sort().map(code=>({code}))});
const invalid=code=>result('invalid',[code]);
const completed=r=>['completed','completed-with-loss'].includes(r.status);
const sameEndpoint=(a,b)=>a.format===b.format&&a.version===b.version;
const sameEngine=(a,b)=>a.id===b.id&&a.version===b.version;

export function reviewStudioAdapterSession(input={}){
  if(!input||typeof input!=='object')return invalid('INPUT_REQUIRED');
  const {trustedCapabilityBytes,trustedSessionBytes,decisionBytes,currentStateBytes,
    trustedPrincipalId,trustedDestinationId}=input;
  if(![trustedCapabilityBytes,trustedSessionBytes].every(v=>bytes(v))||
    (decisionBytes!==undefined&&!bytes(decisionBytes))||
    (currentStateBytes!==null&&!bytes(currentStateBytes,4*1024*1024)))
    return invalid('RESOURCE_OR_INPUT_LIMIT');
  let capability,session,decision;
  try{
    capability=parse(trustedCapabilityBytes);session=parse(trustedSessionBytes);
    if(decisionBytes!==undefined)decision=parse(decisionBytes);
  }catch{return invalid('INVALID_OR_AMBIGUOUS_JSON');}
  if(!capabilitySchema(capability)||!sessionSchema(session)||
    (decisionBytes!==undefined&&!decisionSchema(decision)))return invalid('CONTRACT_SCHEMA_INVALID');
  const ids=new Set(),routes=new Set();
  for(const route of capability.routes){
    const importing=route.operation==='import';
    const routeKey=JSON.stringify([route.operation,route.source.format,route.source.version,
      route.target.format,route.target.version,route.mappingDigest]);
    if(ids.has(route.id)||routes.has(routeKey)||
      (importing?(route.source.format==='omi'||route.target.format!=='omi'):
        (route.source.format!=='omi'||route.target.format==='omi'))||
      route.actions.some(a=>importing?a==='export-copy':a!=='export-copy'))
      return invalid('ROUTE_MISMATCH');
    ids.add(route.id);routes.add(routeKey);
  }
  if(session.capabilityDigest!==digest(trustedCapabilityBytes))return invalid('REQUEST_BINDING_MISMATCH');
  if(session.principalId!==trustedPrincipalId||session.destinationId!==trustedDestinationId)
    return invalid('POLICY_UNRESOLVED');
  if(session.expectedStateDigest!==stateDigest(currentStateBytes))return invalid('SOURCE_BINDING_MISMATCH');
  if((session.action==='replace-document'||session.action==='export-copy')&&currentStateBytes===null||
      session.action==='create-copy'&&currentStateBytes!==null)return invalid('POLICY_UNRESOLVED');

  const reviewed=reviewRegisteredTransformation(input);
  if(reviewed.outcome==='invalid')return result('invalid',reviewed.diagnostics.map(d=>d.code));
  const q=parse(input.requestBytes),r=parse(input.resultBytes);
  if(session.requestDigest!==digest(input.requestBytes)||
    session.registryDigest!==digest(input.trustedRegistryBytes)||
    session.negotiationDigest!==digest(input.contractNegotiationBytes))
    return invalid('REQUEST_BINDING_MISMATCH');
  const route=capability.routes.find(v=>v.id===session.routeId);
  if(!route||!route.actions.includes(session.action)||route.operation!==q.negotiation.operation||
    !sameEndpoint(route.source,q.negotiation.source)||!sameEndpoint(route.target,q.negotiation.target)||
    route.mappingDigest!==q.mappingDigest||!sameEngine(capability.adapter,q.engine))
    return invalid('ROUTE_MISMATCH');
  if(session.action==='export-copy'&&q.sourceArtifact.digest!==session.expectedStateDigest)
    return invalid('SOURCE_BINDING_MISMATCH');
  if(!completed(r)){
    if(decisionBytes!==undefined)return invalid('TERMINATED_CANDIDATE_FORBIDDEN');
    return {...result('terminated',['NO_COMMIT_AUTHORIZATION']),reportedStatus:r.status};
  }
  const requiredAcknowledgments=['unverified-evidence'];
  if(r.status==='completed-with-loss')requiredAcknowledgments.push('reported-loss');
  // No structured report for a none-known/unknown result is also an
  // incomplete review, regardless of the producer's declared coverage.
  if(r.coverage!=='complete'||reviewed.outcome!=='consistent-within-scope')
    requiredAcknowledgments.push('incomplete-coverage');

  const info={reportedStatus:r.status,action:session.action,
    candidateDigest:r.candidate.digest,requiredAcknowledgments:requiredAcknowledgments.sort(),
    lossSummary:reviewed.reportedSummary??null};
  if(decisionBytes!==undefined){
    if(decision.sessionDigest!==digest(trustedSessionBytes)||decision.resultDigest!==digest(input.resultBytes)||
      decision.candidateDigest!==r.candidate.digest||decision.lossReportDigest!==r.loss.reportDigest||
      decision.expectedStateDigest!==session.expectedStateDigest||
      decision.principalId!==session.principalId||decision.destinationId!==session.destinationId)
      return invalid('REQUEST_BINDING_MISMATCH');
    if(decision.decision==='reject')return {...result('rejected',['NO_COMMIT_AUTHORIZATION']),...info};
    if(requiredAcknowledgments.some(a=>!decision.acknowledgments.includes(a)))
      return invalid('INCOMPLETE_EVIDENCE_COVERAGE');
  }
  if(!session.allowLoss&&requiredAcknowledgments.includes('reported-loss'))
    return {...result('blocked',['POLICY_UNRESOLVED','NO_COMMIT_AUTHORIZATION']),...info};
  // An acknowledgement of incomplete or unverified evidence cannot
  // authorize replacement. Even copy approval is a review record only.
  if(session.action==='replace-document')
    return {...result('blocked',['DECLARATIONS_AND_EVIDENCE_NOT_INDEPENDENTLY_VERIFIED','NO_COMMIT_AUTHORIZATION']),...info};
  return {...result(decisionBytes===undefined?'review-required':'approval-recorded-within-scope',
    ['DECLARATIONS_AND_EVIDENCE_NOT_INDEPENDENTLY_VERIFIED','NO_COMMIT_AUTHORIZATION']),...info};
}
