// OMI-SPEC-170@0.2.0. Node.js reference; input must pass schema and byte gate.
import {createHash} from 'node:crypto';
export const textDigest = text => createHash('sha256').update(text,'utf8').digest('hex');
const scalar=text=>!/[\uD800-\uDFFF]/u.test(text);
const nonblank=text=>text.trim().length>0;
export function evaluateTranslationSnapshot(s,policy) {
  return evaluateTranslationUnits(s, policy, {
    parts: a => [{text: a.targetText, path: '/targetText'}],
    reviewMatchesTarget: (a, review) => review.targetDigest === textDigest(a.targetText),
  });
}

// Shared source freshness, policy, and review checks for schema-validated profiles.
export function evaluateTranslationUnits(s, policy, target) {
  const diagnostics=[], variants=[],add=(code,path)=>diagnostics.push({code,path});
  const finish=(outcome,complete)=>({outcome,complete,diagnostics,variants});
  if(s.sourceUnits.length>256||s.variants.length>16||s.variants.some(v=>v.alignments.length>256)){
    add('RESOURCE_LIMIT','');return finish('indeterminate',false);
  }
  for(const u of s.sourceUnits){
    if(u.text.length>16384){add('RESOURCE_LIMIT','/sourceUnits');return finish('indeterminate',false);}
    if(!scalar(u.text)){add('INVALID_UNICODE','/sourceUnits');return finish('invalid',true);}
  }
  const ids=new Set(),units=new Map();
  const record=(id,path)=>{if(ids.has(id))add('IDENTITY_COLLISION',path);else ids.add(id);};
  for(const [i,u] of s.sourceUnits.entries()){record(u.id,'/sourceUnits/'+i+'/id');units.set(u.id,{unit:u,digest:textDigest(u.text)});}
  for(const [i,v] of s.variants.entries()){
    const p='/variants/'+i;record(v.id,p+'/id');
    if(v.targetLanguage===s.sourceLanguage)add('SAME_LANGUAGE_TRANSLATION',p+'/targetLanguage');
    const active=new Set();
    for(const [j,a] of v.alignments.entries()){
      const q=p+'/alignments/'+j;record(a.id,q+'/id');
      for (const part of target.parts(a)) {
        if (part.text.length > 16384) { add('RESOURCE_LIMIT', q); return finish('indeterminate', false); }
        if (!scalar(part.text)) add('INVALID_UNICODE', q + part.path);
      }
      if(a.state==='active'){if(active.has(a.sourceUnitId))add('DUPLICATE_ACTIVE_ALIGNMENT',q+'/sourceUnitId');active.add(a.sourceUnitId);}
    }
  }
  if(diagnostics.length)return finish('invalid',true);
  const knownPolicy=policy&&['metadata-only','full-text'].includes(policy.scope)&&typeof policy.inventoryComplete==='boolean';
  const completeInventory=knownPolicy&&policy.inventoryComplete;
  const metadata=['title','abstract','keywords'];
  const inventoryIssues=[];
  for(const kind of metadata){
    const matching=s.sourceUnits.filter(u=>u.kind===kind);
    if(matching.length!==1||!nonblank(matching[0].text))inventoryIssues.push('REQUIRED_METADATA_INVENTORY');
  }
  if(knownPolicy&&policy.scope==='full-text'&&(!s.sourceUnits.some(u=>u.kind==='body')||s.sourceUnits.some(u=>u.kind==='body'&&!nonblank(u.text))))inventoryIssues.push('REQUIRED_BODY_INVENTORY');
  const required=s.sourceUnits.filter(u=>metadata.includes(u.kind)||(knownPolicy&&policy.scope==='full-text'&&u.kind==='body'));
  for(const [i,v] of s.variants.entries()){
    const p='/variants/'+i, active=new Map(), alignments=[], issues=[];
    if(!completeInventory)issues.push({code:'COVERAGE_EVIDENCE_UNAVAILABLE',path:p});
    for(const code of new Set(inventoryIssues))issues.push({code,path:'/sourceUnits'});
    for(const [j,a] of v.alignments.entries()){
      const q=p+'/alignments/'+j, u=units.get(a.sourceUnitId);
      const freshness=!u?'missing':u.digest===a.baselineDigest?'current':'stale';
      const review=a.review;
      const reviewState=!review?'unreviewed':review.sourceManuscriptId===s.sourceManuscriptId&&review.sourceUnitId===a.sourceUnitId&&review.sourceLanguage===s.sourceLanguage&&review.variantId===v.id&&review.targetLanguage===v.targetLanguage&&review.sourceRevisionId===a.baselineRevisionId&&review.sourceDigest===a.baselineDigest&&target.reviewMatchesTarget(a, review)&&review.equivalence===a.equivalence&&freshness==='current'?'current':'stale';
      const result={path:q,state:a.state,freshness,reviewState};
      alignments.push(result);
      if(a.state==='active')active.set(a.sourceUnitId,{a,result});
    }
    for(const u of required){
      const item=active.get(u.id);
      if(!item){issues.push({code:'REQUIRED_ALIGNMENT_MISSING',path:p+'/alignments'});continue;}
      const {a,result}=item;
      if(result.freshness!=='current')issues.push({code:'SOURCE_STALE_OR_MISSING',path:result.path});
      if(target.parts(a).some(part => !nonblank(part.text)))issues.push({code:'TARGET_EMPTY',path:result.path});
      if(a.equivalence==='unassessed')issues.push({code:'EQUIVALENCE_UNASSESSED',path:result.path});
      if(result.reviewState!=='current')issues.push({code:'REVIEW_NOT_CURRENT',path:result.path});
    }
    // Unresolved active records cannot be silently represented as a complete reviewed variant.
    for(const {result} of active.values())if(result.freshness==='missing')issues.push({code:'ACTIVE_SOURCE_MISSING',path:result.path});
    const knownFailure=issues.some(x=>x.code!=='COVERAGE_EVIDENCE_UNAVAILABLE');
    const readiness=knownFailure?'not-ready':!completeInventory?'indeterminate':'ready-within-scope';
    variants.push({path:p,readiness,coverageComplete:Boolean(completeInventory),requiredUnitCount:required.length,alignments,issues});
  }
  return finish('valid-within-scope',true);
}
