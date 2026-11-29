// OMI-SPEC-310@0.2.0. Synthetic preflight only; caller enforces schema and byte gate.
import {createHash} from 'node:crypto';
const scopeKeys=['authorityId','tenantId','workspaceId','principalId'];
const scopeOf=x=>scopeKeys.map(k=>x[k]);
const sameScope=(a,b)=>scopeKeys.every(k=>a[k]===b?.[k]);
const hash=x=>createHash('sha256').update(JSON.stringify(x),'utf8').digest('hex');
const safe=x=>typeof x==='string'&&x.length<=256&&x.trim().length>0&&!/[\uD800-\uDFFF]/u.test(x);
const digest=x=>typeof x==='string'&&/^[a-f0-9]{64}$/.test(x);
const decision=(outcome,code)=>({outcome,code});
export function requestFingerprint(q){
 if(q.action==='read')throw new Error('Read has no mutation fingerprint');
 return hash([...scopeOf(q),q.apiVersion,q.resourceId,q.action,q.precondition.kind,q.precondition.revisionId??null,q.representation,q.payloadDigest]);
}
export function ledgerBinding(l){
 return hash([...scopeOf(l),l.entries.map(e=>[e.operationId,e.fingerprint,e.state,e.committedRevision??null]).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0)]);
}
export function evaluateApiOperation(s,trusted){
 const q=s.request,l=s.ledger;
 if(l.entries.length>256)return decision('indeterminate','RESOURCE_LIMIT');
 const stack=[s];while(stack.length){const v=stack.pop();if(typeof v==='string'){if(v.length>256)return decision('indeterminate','RESOURCE_LIMIT');if(!safe(v))return decision('invalid','INVALID_STRING');}else if(v&&typeof v==='object')stack.push(...Object.values(v));}
 if(!sameScope(q,l))return decision('invalid','LEDGER_SCOPE_MISMATCH');
 if(new Set(l.entries.map(e=>e.operationId)).size!==l.entries.length)return decision('invalid','DUPLICATE_OPERATION_ID');
 if(!trusted||!scopeKeys.every(k=>safe(trusted[k]))||!safe(trusted.apiVersion)||!safe(trusted.resourceId)||!['read','create','update','delete'].includes(trusted.action)||!Number.isSafeInteger(trusted.epoch)||trusted.epoch<0||typeof trusted.authorized!=='boolean')
   return decision('indeterminate','TRUSTED_CONTEXT_UNAVAILABLE');
 if(!sameScope(q,trusted)||q.resourceId!==trusted.resourceId||q.action!==trusted.action)return decision('denied','REQUEST_SCOPE_MISMATCH');
 if(q.epoch!==trusted.epoch||q.apiVersion!==trusted.apiVersion)return decision('denied','REQUEST_CONTEXT_STALE');
 if(!trusted.authorized)return decision('denied','ACCESS_DENIED');
 if(q.action!=='read'){
   if(trusted.ledgerComplete!==true||!digest(trusted.ledgerDigest)||trusted.ledgerDigest!==ledgerBinding(l))return decision('indeterminate','LEDGER_EVIDENCE_UNAVAILABLE');
   const prior=l.entries.find(e=>e.operationId===q.operationId);
   if(prior){
     if(prior.fingerprint!==requestFingerprint(q))return decision('conflict','OPERATION_FINGERPRINT_MISMATCH');
     if(prior.state==='committed')return decision('replay','ALREADY_COMMITTED');
     return decision('hold','PRIOR_OPERATION_REQUIRES_RECOVERY');
   }
 }
 const resource=trusted.resource;
 if(!resource||!['present','absent'].includes(resource.state)||(resource.state==='present'?!safe(resource.revisionId):resource.revisionId!==undefined))
   return decision('indeterminate','RESOURCE_EVIDENCE_UNAVAILABLE');
 if(q.action==='read')return resource.state==='present'?decision('proceed-within-scope','READ_PREFLIGHT_PASSED'):decision('denied','RESOURCE_UNAVAILABLE');
 if(q.precondition.kind==='absent'&&resource.state!=='absent'||q.precondition.kind==='revision'&&(resource.state!=='present'||resource.revisionId!==q.precondition.revisionId))
   return decision('conflict','REVISION_PRECONDITION_FAILED');
 return decision('proceed-within-scope','MUTATION_PREFLIGHT_PASSED');
}
