// OMI-SPEC-225@0.3.0. Schema-validated, byte-bounded input only.
import {createHash} from 'node:crypto';
import {validateBibliographicSnapshot} from './bibliographic-snapshot-review-0.1.mjs';
export function confirmationBinding(documentId,a,object,recordBinding){
  const tuple=[documentId,a.id,a.sourceObjectId,object.stateDigest,a.targetBibliographicRecordId,recordBinding.revisionId,a.predicate,a.role??null,a.locator?.type??null,a.locator?.value??null];
  return createHash('sha256').update(JSON.stringify(tuple),'utf8').digest('hex');
}
export function validateSourceDerivation(s){
 const diagnostics=[],readinessFindings=[],add=(code,path)=>diagnostics.push({code,path}),finding=(code,path)=>readinessFindings.push({code,path});
 const finish=(outcome,complete)=>({outcome,complete,diagnostics,readiness:outcome==='indeterminate'?'indeterminate':outcome==='invalid'||readinessFindings.length?'not-ready':'ready-within-scope',readinessFindings});
 if([s.objects,s.recordBindings,s.attributions,s.rightsAssertions].some(a=>a.length>256)||s.importDeclarations.length>16){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}
 const stack=[s.documentId,s.revisionId,...s.objects,...s.recordBindings,...s.attributions,...s.rightsAssertions,...s.importDeclarations];
 while(stack.length){const v=stack.pop();if(typeof v==='string'){if(v.length>256){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}if(/[\uD800-\uDFFF]/u.test(v)){add('INVALID_UNICODE','');return finish('invalid',true);}}else if(v&&typeof v==='object')stack.push(...Object.values(v));}
 const b=validateBibliographicSnapshot(s.bibliography);
 for(const d of b.diagnostics)add(d.code,'/bibliography'+d.path);
 for(const d of b.readinessFindings)finding(d.code,'/bibliography'+d.path);
 if(b.outcome!=='valid-within-scope')return finish(b.outcome,b.complete);
 const ids=new Set(),register=(id,p)=>{if(ids.has(id))add('IDENTITY_COLLISION',p);else ids.add(id);};
 for(const a of s.bibliography.agents)ids.add(a.id);
 for(const r of s.bibliography.records){ids.add(r.id);for(const x of [...r.titles,...r.identifiers,...r.contributors])ids.add(x.id);}
 for(const x of s.bibliography.relations)ids.add(x.id);
 const objects=new Map(),records=new Map(s.bibliography.records.map(r=>[r.id,r])),bindings=new Map(),attributions=new Map();
 for(const [i,o] of s.objects.entries()){register(o.id,'/objects/'+i+'/id');objects.set(o.id,o);}
 for(const [i,x] of s.recordBindings.entries()){
   const p='/recordBindings/'+i;
   if(bindings.has(x.recordId))add('DUPLICATE_RECORD_BINDING',p);bindings.set(x.recordId,x);
   if(!records.has(x.recordId))add('BINDING_RECORD_MISSING',p);
 }
 for(const [i,r] of s.bibliography.records.entries())if(!bindings.has(r.id))add('RECORD_BINDING_MISSING','/bibliography/records/'+i);
 for(const [i,a] of s.attributions.entries()){
   const p='/attributions/'+i,o=objects.get(a.sourceObjectId),binding=bindings.get(a.targetBibliographicRecordId),record=records.get(a.targetBibliographicRecordId);
   register(a.id,p+'/id');attributions.set(a.id,a);
   if(a.assertionStatus!=='author-confirmed'&&a.confirmation!==undefined)add('UNEXPECTED_CONFIRMATION',p);
   if(a.state==='unresolved'){finding('ATTRIBUTION_UNRESOLVED',p);continue;}
   if(!o)add('DERIVED_OBJECT_MISSING',p+'/sourceObjectId');
   if(!record||!binding)add('SOURCE_RECORD_MISSING',p+'/targetBibliographicRecordId');
   if(!o||!record||!binding)continue;
   if(!['resolved','verified'].includes(record.status))finding('SOURCE_NOT_RESOLVED',p);
   if(a.assertionStatus!=='author-confirmed'||!a.confirmation)finding('CONFIRMATION_UNAVAILABLE',p);
   else if(a.confirmation.bindingDigest!==confirmationBinding(s.documentId,a,o,binding))finding('CONFIRMATION_STALE',p);
 }
 for(const [i,x] of s.rightsAssertions.entries()){
   const p='/rightsAssertions/'+i;register(x.id,p+'/id');
   if(!attributions.has(x.attributionId))add('RIGHTS_ATTRIBUTION_MISSING',p);
   // Rights claims never determine authorization or source confirmation.
 }
 return finish(diagnostics.length?'invalid':'valid-within-scope',true);
}
export function summarizeAttributions(s){
 if(validateSourceDerivation(s).outcome!=='valid-within-scope')return {available:false};
 const counts={'machine-inferred':0,'author-declared':0,'author-confirmed':0,unresolved:0};
 for(const a of s.attributions){counts[a.assertionStatus]++;if(a.state==='unresolved')counts.unresolved++;}
 return {available:true,counts};
}
