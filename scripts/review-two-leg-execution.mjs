// SPEC-340 §13.69.1: bind two reported transformations without executing them.
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';
import {parseBoundedContractJSON as parse} from './review-transformation-contract.mjs';
import {reviewRegisteredTransformation} from './review-registered-transformation.mjs';
import {validateInvariantPolicy,reviewSemanticInvariants} from './review-semantic-invariants.mjs';
import {planCrossFormatTests} from '../static/tools/cross-format-test-matrix-0.1.mjs';

const ajv=new Ajv2020({strict:true});
const load=name=>ajv.compile(JSON.parse(readFileSync(new URL('../static/schemas/omi-'+name+'-0.1.schema.json',import.meta.url),'utf8')));
const executionSchema=load('two-leg-execution'),matrixSchema=load('cross-format-test-matrix');
const matrixBytes=readFileSync(new URL('../static/examples/omi-exchange/0.1.0/cross-format-test-matrix.json',import.meta.url));
const catalogBytes=readFileSync(new URL('../static/examples/omi-exchange/0.1.0/semantic-invariant-catalog.json',import.meta.url));
const matrix=parse(matrixBytes),catalog=parse(catalogBytes);
const sha=v=>'sha256:'+createHash('sha256').update(v).digest('hex');
const bytes=(v,max=1024*1024)=>v instanceof Uint8Array&&v.byteLength<=max;
const same=(a,b)=>a.byteLength===b.byteLength&&Buffer.from(a).equals(Buffer.from(b));
const completed=r=>['completed','completed-with-loss'].includes(r.status);
const invalid=codes=>({outcome:'invalid',coverage:'incomplete',evidenceStatus:'unverified',
  diagnostics:[...new Set(codes)].sort().map(code=>({code}))});
const binding=(decl,leg)=>decl.requestDigest===sha(leg.requestBytes)&&
  decl.resultDigest===sha(leg.resultBytes)&&decl.profileDigest===sha(leg.profileBytes);
const summary=(r,review)=>({status:r.status,reportedCoverage:r.coverage,lossState:r.loss.state,
  structuredReview:review.outcome,reportedSummary:review.reportedSummary??null});
const protectedPolicy=(a,b)=>a==='included'||(a==='redacted'&&b!=='included')||a===b;

export function getCrossFormatMatrixDigest(){return sha(matrixBytes);}

export function reviewTwoLegExecution(input={}){
  if(!input||typeof input!=='object')return invalid(['INPUT_REQUIRED']);
  const {executionBytes,policyBytes,trustedRegistryBytes,contractNegotiationBytes,importLeg,exportLeg,semanticEvidence}=input;
  if(![executionBytes,policyBytes,trustedRegistryBytes,contractNegotiationBytes].every(v=>bytes(v)))
    return invalid(['RESOURCE_OR_INPUT_LIMIT']);
  let e,p;
  try{e=parse(executionBytes);p=parse(policyBytes);}catch{return invalid(['INVALID_OR_AMBIGUOUS_JSON']);}
  if(!executionSchema(e)||!matrixSchema(matrix))return invalid(['CONTRACT_SCHEMA_INVALID']);
  const policyReview=validateInvariantPolicy(p);
  if(policyReview.outcome!=='valid-within-scope')return invalid(policyReview.diagnostics.map(d=>d.code));
  if(e.matrixDigest!==getCrossFormatMatrixDigest()||e.policyDigest!==sha(policyBytes)||
    e.registryDigest!==sha(trustedRegistryBytes)||e.contractNegotiationDigest!==sha(contractNegotiationBytes))
    return invalid(['REQUEST_BINDING_MISMATCH']);
  const plan=planCrossFormatTests(matrix,catalog,{source:e.source.format,target:e.target.format,classId:e.classId});
  if(plan.outcome!=='indeterminate'||p.class!==e.classId||
     p.comparison!==(e.source.format===e.target.format?'source-returned':'source-target'))
    return invalid(['ROUTE_MISMATCH']);
  if(p.comparison==='source-returned'&&e.source.version!==e.target.version)
    return invalid(['SOURCE_VERSION_UNSUPPORTED']);
  const reviewLeg=leg=>reviewRegisteredTransformation({...leg,trustedRegistryBytes,contractNegotiationBytes});
  const imported=reviewLeg(importLeg);
  if(imported.outcome==='invalid')return invalid(imported.diagnostics.map(d=>d.code));
  const iq=parse(importLeg.requestBytes),ir=parse(importLeg.resultBytes),ip=parse(importLeg.profileBytes);
  if(!binding(e.import,importLeg)||iq.sourceArtifact.digest!==e.source.digest)
    return invalid(['REQUEST_BINDING_MISMATCH']);
  const route=iq.negotiation;
  if(route.operation!=='import'||route.source.format!==e.source.format||route.source.version!==e.source.version||
     route.target.format!=='omi'||route.target.version!==e.canonicalVersion||route.canonicalVersion!==e.canonicalVersion)
    return invalid(['ROUTE_MISMATCH']);
  const mandatory=p.required.map(v=>v.id);
  if(mandatory.some(id=>!ip.invariants.required.includes(id)))return invalid(['REQUIRED_INVARIANT_UNAVAILABLE']);
  let exported=null,er=null,semantic=null;
  if(!completed(ir)){
    if(e.export!==null||exportLeg!==undefined||e.canonicalDigest!==null||e.outputDigest!==null||
       e.semanticEvidenceDigest!==null||semanticEvidence!==undefined)
      return invalid(['TERMINATED_CANDIDATE_FORBIDDEN']);
    if(e.status!==ir.status)return invalid(['UNQUALIFIED_COMPLETION']);
  }else{
    if(e.canonicalDigest!==ir.candidate.digest)return invalid(['OUTPUT_BINDING_MISMATCH']);
    if(e.export===null||!exportLeg)return invalid(['CANDIDATE_REQUIRED']);
    exported=reviewLeg(exportLeg);
    if(exported.outcome==='invalid')return invalid(exported.diagnostics.map(d=>d.code));
    const eq=parse(exportLeg.requestBytes),ep=parse(exportLeg.profileBytes);
    er=parse(exportLeg.resultBytes);
    if(!binding(e.export,exportLeg)||iq.requestId===eq.requestId)return invalid(['REQUEST_BINDING_MISMATCH']);
    const n=eq.negotiation;
    if(n.operation!=='export'||n.source.format!=='omi'||n.source.version!==e.canonicalVersion||
       n.target.format!==e.target.format||n.target.version!==e.target.version||n.canonicalVersion!==e.canonicalVersion)
      return invalid(['ROUTE_MISMATCH']);
    if(mandatory.some(id=>!ep.invariants.required.includes(id)))return invalid(['REQUIRED_INVARIANT_UNAVAILABLE']);
    if(eq.sourceArtifact.digest!==e.canonicalDigest||!same(importLeg.outputBytes,exportLeg.sourceBytes))
      return invalid(['SOURCE_BINDING_MISMATCH']);
    if(!protectedPolicy(iq.privateData,eq.privateData))return invalid(['POLICY_UNRESOLVED']);
    if(!completed(er)){
      if(e.outputDigest!==null||e.semanticEvidenceDigest!==null||semanticEvidence!==undefined)
        return invalid(['TERMINATED_CANDIDATE_FORBIDDEN']);
      if(e.status!==er.status)return invalid(['UNQUALIFIED_COMPLETION']);
    }else{
      if(e.outputDigest!==er.candidate.digest)return invalid(['OUTPUT_BINDING_MISMATCH']);
      const status=ir.status==='completed-with-loss'||er.status==='completed-with-loss'?'completed-with-loss':'completed';
      if(e.status!==status)return invalid(['UNQUALIFIED_COMPLETION']);
      if(!semanticEvidence||!bytes(semanticEvidence.evidenceBytes)||
         e.semanticEvidenceDigest!==sha(semanticEvidence.evidenceBytes))
        return invalid(['INVARIANT_EVIDENCE_REQUIRED']);
      let manifest;
      try{manifest=parse(semanticEvidence.evidenceBytes);}catch{return invalid(['INVALID_OR_AMBIGUOUS_JSON']);}
      if(manifest?.source?.format!==e.source.format||manifest?.returned?.format!==e.target.format)
        return invalid(['ROUTE_MISMATCH']);
      semantic=reviewSemanticInvariants({policyBytes,evidenceBytes:semanticEvidence.evidenceBytes,
        sourceSnapshotBytes:semanticEvidence.sourceSnapshotBytes,returnedSnapshotBytes:semanticEvidence.returnedSnapshotBytes,
        sourceBytes:importLeg.sourceBytes,returnedBytes:exportLeg.outputBytes});
      if(semantic.outcome==='invalid')return invalid(semantic.diagnostics.map(d=>d.code));
    }
  }
  // Aggregate per-leg observations without claiming a count of distinct lost
  // objects: the same underlying object may be affected in both legs.
  const steps=[summary(ir,imported),...(er?[summary(er,exported)]:[])];
  return {outcome:semantic?.outcome==='fail'?'fail':'indeterminate',coverage:'incomplete',evidenceStatus:'unverified',
    reportedStatus:e.status,canonicalStatus:'unverified',steps,semantic:semantic??null,
    diagnostics:[{code:'ARTIFACT_BINDINGS_CONSISTENT'},{code:'DECLARATIONS_AND_EVIDENCE_NOT_INDEPENDENTLY_VERIFIED'},
      {code:'NO_ZERO_LOSS_CLAIM'},{code:'NO_COMMIT_AUTHORIZATION'}]};
}
