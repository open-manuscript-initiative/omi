// OMI-SPEC-221@0.2.0. Schema-validated, byte-bounded input only.
// Pure review of local references and declared proposals; not a registry or updater.
import {validateCitationSnapshot} from './citation-snapshot-review-0.1.mjs';
import {validateBibliographicSnapshot} from './bibliographic-snapshot-review-0.1.mjs';
export function validateReferenceLibrary(s){
 const diagnostics=[],readinessFindings=[],add=(code,path)=>diagnostics.push({code,path}),finding=(code,path)=>readinessFindings.push({code,path});
 const finish=(outcome,complete)=>({outcome,complete,diagnostics,readiness:outcome==='indeterminate'?'indeterminate':outcome==='invalid'||readinessFindings.length?'not-ready':'ready-within-scope',readinessFindings});
 if([s.entries,s.candidates,s.proposals].some(a=>a.length>256)||s.entries.some(e=>e.protectedTitleIds.length>32)||s.proposals.some(p=>p.changes.length>32)){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}
 const stack=[s.documentId,s.revisionId,...s.entries,...s.candidates,...s.proposals];
 while(stack.length){const v=stack.pop();if(typeof v==='string'){if(v.length>256){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}if(/[\uD800-\uDFFF]/u.test(v)){add('INVALID_UNICODE','');return finish('invalid',true);}}else if(v&&typeof v==='object')stack.push(...Object.values(v));}
 const b=validateBibliographicSnapshot(s.bibliography),c=validateCitationSnapshot(s.citations);
 for(const [key,res] of [['bibliography',b],['citations',c]]){
   for(const d of res.diagnostics)add(d.code,'/'+key+d.path);
   for(const d of res.readinessFindings)finding(d.code,'/'+key+d.path);
 }
 if(b.outcome==='invalid'||c.outcome==='invalid')return finish('invalid',b.complete&&c.complete);
 if(!b.complete||!c.complete)return finish('indeterminate',false);
 if(s.documentId!==s.citations.documentId||s.revisionId!==s.citations.revisionId)add('CITATION_SCOPE_MISMATCH','/citations');
 const records=new Map(s.bibliography.records.map(r=>[r.id,r])),entries=new Map(),candidates=new Map(),proposalIds=new Set(),applied=new Set(),newVersions=new Set();
 for(const [i,e] of s.entries.entries()){
   const p='/entries/'+i,r=records.get(e.recordId);
   if(entries.has(e.recordId))add('DUPLICATE_ENTRY',p);entries.set(e.recordId,e);
   if(!r){add('ENTRY_RECORD_MISSING',p);continue;}
   if(new Set(e.protectedTitleIds).size!==e.protectedTitleIds.length)add('DUPLICATE_PROTECTED_TITLE',p);
   for(const id of e.protectedTitleIds)if(!r.titles.some(t=>t.id===id))add('PROTECTED_TITLE_MISSING',p);
 }
 for(const [i,r] of s.bibliography.records.entries())if(!entries.has(r.id))add('LOCAL_ENTRY_MISSING','/bibliography/records/'+i);
 for(const [i,t] of s.citations.targets.entries()){
   const p='/citations/targets/'+i,e=entries.get(t.id),r=records.get(t.id);
   if(!e||!r){add('CITATION_LOCAL_TARGET_MISSING',p);continue;}
   if(t.recordRevisionId!==e.revisionId)add('CITATION_RECORD_REVISION_MISMATCH',p);
   if(t.status!==(r.status==='verified'?'resolved':r.status))add('CITATION_RECORD_STATUS_MISMATCH',p);
 }
 for(const [i,o] of s.citations.occurrences.entries())if(entries.get(o.targetId)?.selection==='exclude')add('CITED_TARGET_EXCLUDED','/citations/occurrences/'+i);
 for(const [i,x] of s.candidates.entries()){
   const p='/candidates/'+i;
   if(candidates.has(x.id))add('DUPLICATE_CANDIDATE',p);candidates.set(x.id,x);
   if((x.status==='found')!==(x.sourceRecordRef!==undefined))add('CANDIDATE_OUTCOME_INVALID',p);
 }
 for(const [i,x] of s.proposals.entries()){
   const p='/proposals/'+i,e=entries.get(x.recordId),r=records.get(x.recordId),candidate=candidates.get(x.candidateId);
   if(proposalIds.has(x.id)||candidates.has(x.id))add('PROPOSAL_ID_COLLISION',p);proposalIds.add(x.id);
   if(!e||!r){add('PROPOSAL_RECORD_MISSING',p);continue;}
   if(candidate?.status!=='found')add('PROPOSAL_CANDIDATE_UNAVAILABLE',p);
   if(x.newRevisionId===x.baseRevisionId||x.newRevisionId===e.revisionId)add('NEW_REVISION_NOT_FRESH',p);
   const versionKey=JSON.stringify([x.recordId,x.newRevisionId]);
   if(newVersions.has(versionKey))add('DUPLICATE_PROPOSED_REVISION',p);newVersions.add(versionKey);
   const stale=x.baseRevisionId!==e.revisionId;
   if(stale&&x.state==='applied')add('STALE_PROPOSAL_APPLIED',p);
   else if(stale&&x.state==='pending')finding('STALE_PROPOSAL',p);
   const titles=new Set(),baseTitles=new Set(r.titles.map(t=>t.id));
   for(const [j,ch] of x.changes.entries()){
     const q=p+'/changes/'+j;
     if(titles.has(ch.titleId))add('DUPLICATE_TITLE_CHANGE',q);titles.add(ch.titleId);
     // Stale, unapplied proposals may describe titles absent from the current snapshot.
     if(!stale&&!baseTitles.has(ch.titleId))add('CHANGE_TITLE_MISSING',q);
     if(ch.decision==='accept-incoming'&&!stale&&e.protectedTitleIds.includes(ch.titleId)&&!ch.approvalRef)add('PROTECTED_CHANGE_APPROVAL_REQUIRED',q);
   }
   if(x.state==='applied'){
     const key=JSON.stringify([x.recordId,x.baseRevisionId]);
     if(applied.has(key))add('MULTIPLE_APPLIED_PROPOSALS',p);applied.add(key);
     if(!x.approvalRef||x.changes.some(ch=>ch.decision==='pending')||!x.changes.some(ch=>ch.decision==='accept-incoming'))add('APPLIED_PROPOSAL_INCOMPLETE',p);
   }
 }
 return finish(diagnostics.length?'invalid':'valid-within-scope',true);
}
export function selectBibliography(s){
 if(validateReferenceLibrary(s).outcome!=='valid-within-scope')return {available:false,recordIds:[]};
 const cited=new Set(s.citations.occurrences.map(o=>o.targetId));
 return {available:true,recordIds:s.entries.filter(e=>e.selection==='include'||cited.has(e.recordId)).map(e=>e.recordId)};
}
