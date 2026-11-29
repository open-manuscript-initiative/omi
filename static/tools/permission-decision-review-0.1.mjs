// OMI-SPEC-190@0.2.0. Synthetic review evaluator, NOT a live authorization service.
// Caller must enforce schema and byte gate and independently establish trusted context.
const contextKeys=['authorityId','tenantId','workspaceId','epoch'];
const scopeMatches=(a,b)=>contextKeys.every(k=>a[k]===b[k]);
const result=(decision,code)=>({decision,allowed:decision==='allowed',code});
const invalid=()=>result('indeterminate','POLICY_INVALID');
const unique=a=>new Set(a).size===a.length;
export function evaluatePermissionReview(s,trusted) {
  const p=s.policy,q=s.request;
  if(!trusted||!Number.isSafeInteger(trusted.now)||trusted.now<0||!Number.isSafeInteger(trusted.epoch)||trusted.epoch<0||
    !contextKeys.slice(0,3).every(k=>typeof trusted[k]==='string'&&trusted[k].trim())||typeof trusted.principalId!=='string'||!trusted.principalId.trim())
    return result('indeterminate','TRUSTED_CONTEXT_UNAVAILABLE');
  if(!scopeMatches(p,trusted))return result('indeterminate','POLICY_CONTEXT_STALE');
  if(!scopeMatches(q,trusted)||q.principalId!==trusted.principalId)return result('denied','REQUEST_CONTEXT_MISMATCH');
  if([p.resources,p.memberships,p.grants,p.assignments,p.sessions].some(a=>a.length>256)||[...p.grants,...p.sessions].some(a=>a.actions.length>16))
    return result('indeterminate','RESOURCE_LIMIT');
  const stack=[s];
  while(stack.length){const v=stack.pop();if(typeof v==='string'){if(v.length>256)return result('indeterminate','RESOURCE_LIMIT');if(/[\uD800-\uDFFF]/u.test(v))return invalid();}else if(v&&typeof v==='object')stack.push(...Object.values(v));}
  const resources=new Map(p.resources.map(r=>[r.id,r])),members=new Map(p.memberships.map(m=>[m.principalId,m]));
  if(resources.size!==p.resources.length||members.size!==p.memberships.length||!unique([...p.resources,...p.grants,...p.assignments,...p.sessions].map(x=>x.id)))return invalid();
  const roots=p.resources.filter(r=>r.parentId===undefined);
  if(roots.length!==1||roots[0].kind!=='manuscript'||p.resources.filter(r=>r.kind==='manuscript').length!==1)return invalid();
  const ancestors=new Map();
  for(const r of p.resources){
    if(r.kind==='translation-variant'){
      if(!r.sourceLanguage||!r.targetLanguage||r.sourceLanguage===r.targetLanguage)return invalid();
    }else if(r.sourceLanguage!==undefined||r.targetLanguage!==undefined)return invalid();
    const visited=new Set([r.id]);let node=r;
    while(node.parentId!==undefined){
      if(visited.has(node.parentId)||!resources.has(node.parentId))return invalid();
      visited.add(node.parentId);node=resources.get(node.parentId);
    }
    ancestors.set(r.id,visited);
  }
  for(const g of p.grants)if(!resources.has(g.resourceId)||!members.has(g.principalId)||!unique(g.actions))return invalid();
  // Exactly one assignment per principal/resource/kind; reopening/history is external.
  const assignmentKeys=new Set();
  for(const a of p.assignments){
    const key=JSON.stringify([a.principalId,a.resourceId,a.kind]),r=resources.get(a.resourceId);
    if(assignmentKeys.has(key)||!members.has(a.principalId)||!r)return invalid();assignmentKeys.add(key);
    if(a.kind==='translation'){
      if(r.kind!=='translation-variant'||a.sourceLanguage!==r.sourceLanguage||a.targetLanguage!==r.targetLanguage)return invalid();
    }else if(r.kind!=='review-assignment'||a.sourceLanguage!==undefined||a.targetLanguage!==undefined)return invalid();
  }
  for(const t of p.sessions)if(!members.has(t.principalId)||!resources.has(t.resourceId)||!unique(t.actions))return invalid();
  const r=resources.get(q.resourceId);
  if(!r)return result('denied','RESOURCE_UNKNOWN');
  if(members.get(q.principalId)?.state!=='active')return result('denied','MEMBERSHIP_INACTIVE');
  if(q.channel==='sync'&&!q.sessionId)return result('denied','SESSION_REQUIRED');
  if(q.sessionId){
    const t=p.sessions.find(t=>t.id===q.sessionId);
    if(!t||!scopeMatches(t,trusted)||t.principalId!==q.principalId||t.resourceId!==q.resourceId||t.state!=='active'||t.expiresAt<=trusted.now||!t.actions.includes(q.action))
      return result('denied','SESSION_INVALID');
  }
  const matches=p.grants.filter(g=>g.principalId===q.principalId&&g.status==='active'&&(g.expiresAt===undefined||g.expiresAt>trusted.now)&&g.actions.includes(q.action)&&(g.resourceId===r.id||g.inherit&&ancestors.get(r.id).has(g.resourceId)));
  if(matches.some(g=>g.effect==='deny'))return result('denied','EXPLICIT_DENY');
  if(!matches.some(g=>g.effect==='allow'))return result('denied','NO_APPLICABLE_GRANT');
  const reviewWrite=['edit-review','submit-review'].includes(q.action);
  if(q.action==='edit-translation'||reviewWrite){
    const kind=reviewWrite?'review':'translation';
    const a=p.assignments.find(a=>a.kind===kind&&a.principalId===q.principalId&&a.resourceId===r.id);
    if(!a||a.state!=='active')return result('denied','ASSIGNMENT_INACTIVE');
  }
  // Alternate generic mutations cannot bypass the dedicated assignment gate.
  const genericWrite=['edit-content','edit-metadata','annotate'].includes(q.action);
  if(genericWrite&&[...ancestors.get(r.id)].some(id=>['translation-variant','review-assignment'].includes(resources.get(id).kind)))
    return result('denied','SPECIALIZED_ACTION_REQUIRED');
  return result('allowed','SCOPED_GRANT');
}
