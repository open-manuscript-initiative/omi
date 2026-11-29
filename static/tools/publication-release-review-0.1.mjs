// OMI-SPEC-230@0.2.0. Review consistency, not an operational release gate.
// Caller must enforce schema and byte gate and independently obtain trusted policy.
import {createHash} from 'node:crypto';
const hash=value=>createHash('sha256').update(JSON.stringify(value),'utf8').digest('hex');
export const sourceBinding=s=>hash(s.components.map(c=>[c.id,c.sourceRevisionId,c.stateDigest]));
export const approvalBinding=s=>hash([s.publicationId,s.releaseRevisionId,s.authorityId,s.policyId,s.policyVersion,sourceBinding(s),
 s.artifacts.map(a=>[a.targetId,a.format,a.publicationProfile.id,a.publicationProfile.version,a.renderer.id,a.renderer.version,a.artifactDigest]).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0)]);
const same=(a,b)=>a?.id===b?.id&&a?.version===b?.version;
const formats=new Set(['html','pdf','epub','docx','jats-xml','crossref-xml','datacite-xml','markdown','plain-text']);
const nonempty=s=>typeof s==='string'&&s.trim().length>0&&s.length<=256&&!/[\uD800-\uDFFF]/u.test(s);
const ver=v=>nonempty(v?.id)&&nonempty(v?.version);
const doiKey=v=>typeof v==='string'&&/^10\.[0-9]+(?:\.[0-9]+)*\/[!-~]+$/.test(v)?v.replace(/[A-Z]/g,c=>c.toLowerCase()):null;
export function validatePublicationRelease(s,policy){
 const diagnostics=[],readinessFindings=[],add=(code,path)=>diagnostics.push({code,path}),finding=(code,path)=>readinessFindings.push({code,path});
 const finish=(outcome,complete)=>({outcome,complete,diagnostics,readiness:outcome==='indeterminate'?'indeterminate':outcome==='invalid'||readinessFindings.length?'not-ready':'ready-within-scope',readinessFindings});
 if([s.components,s.artifacts,s.validations,s.operations].some(a=>a.length>256)||Array.isArray(policy?.targets)&&policy.targets.length>64){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}
 const stack=[s];while(stack.length){const v=stack.pop();if(typeof v==='string'){if(v.length>256){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}if(!nonempty(v)){add('INVALID_STRING','');return finish('invalid',true);}}else if(v&&typeof v==='object')stack.push(...Object.values(v));}
 if(!policy||!['authorityId','publicationId','policyId','policyVersion'].every(k=>nonempty(policy[k])&&policy[k]===s[k])||!Array.isArray(policy.targets)||!policy.targets.length||
 policy.targets.some(t=>!nonempty(t?.id)||!formats.has(t.format)||!ver(t.publicationProfile)||!Array.isArray(t.checks)||!t.checks.length||t.checks.length>16||t.checks.some(c=>!ver(c))||new Set(t.checks.map(c=>c.id)).size!==t.checks.length)||
 new Set(policy.targets.map(t=>t.id)).size!==policy.targets.length){add('TRUSTED_POLICY_UNAVAILABLE','');return finish('indeterminate',false);}
 const ids=new Set(),register=(id,path)=>{if(ids.has(id))add('IDENTITY_COLLISION',path);else ids.add(id);};
 const targets=new Map(policy.targets.map(t=>[t.id,t])),artifacts=new Map(),byTarget=new Map(),checks=new Map();
 const binding=sourceBinding(s);
 for(const [i,c] of s.components.entries()){
  const p='/components/'+i;register(c.id,p);if(c.acceptance!=='accepted')finding('SOURCE_NOT_ACCEPTED',p);
 }
 if(s.kind==='article'&&s.components.length!==1)add('ARTICLE_COMPONENT_COUNT','/components');
 for(const [i,a] of s.artifacts.entries()){
  const p='/artifacts/'+i;register(a.id,p);artifacts.set(a.id,a);
  if(byTarget.has(a.targetId))add('DUPLICATE_TARGET_ARTIFACT',p);byTarget.set(a.targetId,a);
  const t=targets.get(a.targetId);
  if(!t||a.format!==t.format||!same(a.publicationProfile,t.publicationProfile))finding('ARTIFACT_TARGET_UNSUPPORTED',p);
  if(a.sourceBinding!==binding)finding('ARTIFACT_SOURCE_STALE',p);
 }
 for(const [i,v] of s.validations.entries()){
  const p='/validations/'+i,a=artifacts.get(v.artifactId);register(v.id,p);
  const k=JSON.stringify([v.artifactId,v.profile.id]);
  if(checks.has(k))add('DUPLICATE_VALIDATION',p);checks.set(k,v);
  if(!a){add('VALIDATION_ARTIFACT_MISSING',p);continue;}
  if(v.outcome==='valid'&&!v.complete||v.outcome==='indeterminate'&&v.complete)add('VALIDATION_OUTCOME_INCONSISTENT',p);
  if(v.sourceBinding!==a.sourceBinding||v.artifactDigest!==a.artifactDigest)finding('VALIDATION_STALE',p);
  if(v.outcome==='invalid'||!v.complete)finding('VALIDATION_NOT_PASSED',p);
 }
 for(const t of policy.targets){
  const a=byTarget.get(t.id);
  if(!a){finding('REQUIRED_ARTIFACT_MISSING','/artifacts');continue;}
  for(const ref of t.checks){
   const v=checks.get(JSON.stringify([a.id,ref.id]));
   if(!v||!same(v.profile,ref))finding('REQUIRED_VALIDATION_MISSING','/validations');
  }
 }
 if(!s.approval)finding('RELEASE_APPROVAL_MISSING','/approval');
 else if(s.approval.bindingDigest!==approvalBinding(s))finding('RELEASE_APPROVAL_STALE','/approval');
 if(s.lifecycle==='withdrawn')finding('RELEASE_WITHDRAWN','/lifecycle');
 if(s.doi&&!doiKey(s.doi.value))add('DOI_UNSUPPORTED','/doi');
 const publicationSuccess=new Set();
 for(const [i,o] of s.operations.entries()){
  const p='/operations/'+i,a=artifacts.get(o.artifactId);register(o.id,p);
  if(!a||o.releaseRevisionId!==s.releaseRevisionId||o.artifactDigest!==a.artifactDigest)add('OPERATION_BINDING_MISMATCH',p);
  if(o.state==='succeeded'&&!o.receiptRef)add('OPERATION_RECEIPT_REQUIRED',p);
  if(o.kind==='metadata-deposit'){
   if(!doiKey(o.doi)||doiKey(o.doi)!==doiKey(s.doi?.value)||!a||!['crossref-xml','datacite-xml'].includes(a.format))add('DEPOSIT_SCOPE_INVALID',p);
  }else{
   if(o.doi!==undefined)add('UNEXPECTED_DELIVERY_DOI',p);
   if(o.state==='succeeded')publicationSuccess.add(o.artifactId);
  }
 }
 if(s.lifecycle==='released'&&!publicationSuccess.size)finding('DELIVERY_EVIDENCE_MISSING','/operations');
 return finish(diagnostics.length?'invalid':'valid-within-scope',true);
}
