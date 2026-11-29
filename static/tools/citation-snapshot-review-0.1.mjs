// OMI-SPEC-210@0.3.0. Caller enforces schema and byte gate before invocation.
import {resolveAnchorSnapshot} from './anchor-snapshot-resolver-0.1.mjs';
export function validateCitationSnapshot(s){
  const diagnostics=[],readinessFindings=[],add=(code,path)=>diagnostics.push({code,path});
  const finish=(outcome,complete)=>({outcome,complete,diagnostics,readiness:outcome==='indeterminate'?'indeterminate':outcome==='invalid'||readinessFindings.length?'not-ready':'ready-within-scope',readinessFindings});
  if([s.targets,s.occurrences,s.groups].some(a=>a.length>256)||s.occurrences.some(o=>o.locators.length>16)||s.groups.some(g=>g.members.length>64)){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}
  const stack=[s.documentId,s.revisionId,...s.targets,...s.occurrences,...s.groups];
  while(stack.length){const v=stack.pop();if(typeof v==='string'){if(v.length>256){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}if(/[\uD800-\uDFFF]/u.test(v)){add('INVALID_UNICODE','');return finish('invalid',true);}}else if(v&&typeof v==='object')stack.push(...Object.values(v));}
  if(s.documentId!==s.anchorSnapshot.documentId||s.revisionId!==s.anchorSnapshot.revisionId){add('ANCHOR_SCOPE_MISMATCH','/anchorSnapshot');return finish('invalid',true);}
  const ar=resolveAnchorSnapshot(s.anchorSnapshot);
  if(!ar.complete){add('ANCHOR_INSPECTION_INCOMPLETE','/anchorSnapshot');return finish(ar.outcome==='invalid'?'invalid':'indeterminate',false);}
  if(ar.outcome!=='valid-within-scope'){add('ANCHOR_SNAPSHOT_INVALID','/anchorSnapshot');return finish('invalid',true);}
  const anchors=new Set(s.anchorSnapshot.anchors.map(a=>a.id));
  const ids=new Set([...anchors,...s.anchorSnapshot.objects.map(o=>o.id)]);
  const record=(id,p)=>{if(ids.has(id))add('IDENTITY_COLLISION',p);else ids.add(id);};
  const targets=new Map(),occurrences=new Map(),grouped=new Set();
  for(const [i,t] of s.targets.entries()){record(t.id,'/targets/'+i+'/id');targets.set(t.id,t);}
  for(const [i,o] of s.occurrences.entries()){
    const p='/occurrences/'+i;record(o.id,p+'/id');occurrences.set(o.id,o);
    const t=targets.get(o.targetId);
    if(!t)add('TARGET_MISSING',p+'/targetId');
    else if(t.status!=='resolved')readinessFindings.push({code:'TARGET_NOT_RESOLVED',path:p+'/targetId'});
    if(!anchors.has(o.anchorId))add('ANCHOR_MISSING',p+'/anchorId');
    for(const [j,l] of o.locators.entries()){
      const q=p+'/locators/'+j;
      if(l.interpretation==='positive-decimal'&&l.from!==undefined&&Number(l.from)>Number(l.to))add('NUMERIC_RANGE_REVERSED',q);
    }
  }
  for(const [i,g] of s.groups.entries()){
    const p='/groups/'+i;record(g.id,p+'/id');
    if(!anchors.has(g.anchorId))add('GROUP_ANCHOR_MISSING',p+'/anchorId');
    for(const [j,id] of g.members.entries()){
      const q=p+'/members/'+j,o=occurrences.get(id);
      if(grouped.has(id))add('DUPLICATE_GROUP_MEMBERSHIP',q);
      grouped.add(id);
      if(!o)add('GROUP_MEMBER_MISSING',q);
      else if(o.anchorId!==g.anchorId)add('GROUP_ANCHOR_MISMATCH',q);
    }
  }
  return finish(diagnostics.length?'invalid':'valid-within-scope',true);
}
