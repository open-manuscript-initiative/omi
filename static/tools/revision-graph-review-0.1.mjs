// OMI-SPEC-160@0.2.0. Requires schema-validated, byte-bounded JSON.
export function validateRevisionGraph(s) {
  const diagnostics=[], add=(code,path)=>diagnostics.push({code,path});
  const finish=(outcome,complete)=>({outcome,complete,diagnostics});
  const groups=[s.revisions,s.changeSets,s.branches,s.merges,s.tombstones,s.headRevisionIds];
  if(groups.some(g=>g.length>256)||s.revisions.some(r=>[r.parentRevisionIds,r.omittedParentIds,r.changeSetIds].some(a=>a.length>16))||s.changeSets.some(c=>c.baseRevisionIds.length>16||c.events.length>32)||s.merges.some(m=>[m.sourceRevisionIds,m.baseRevisionIds,m.conflicts].some(a=>a.length>16))){
    add('RESOURCE_LIMIT','');return finish('indeterminate',false);
  }
  const stack=[s];while(stack.length){const v=stack.pop();if(typeof v==='string'){if(v.length>256){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}if(/[\uD800-\uDFFF]/u.test(v)){add('INVALID_UNICODE','');return finish('invalid',true);}}else if(v&&typeof v==='object')stack.push(...Object.values(v));}
  const ids=new Set(), revs=new Map(), sets=new Map(), events=new Map(), owners=new Map();
  const record=(id,path)=>{if(ids.has(id))add('IDENTITY_COLLISION',path);else ids.add(id);};
  const unique=(a,p)=>{if(new Set(a).size!==a.length)add('DUPLICATE_REFERENCE',p);};
  const same=(a,b)=>a.length===b.length&&new Set(a).size===a.length&&new Set(b).size===b.length&&a.every(x=>b.includes(x));
  for(const [i,r] of s.revisions.entries()){record(r.id,'/revisions/'+i+'/id');revs.set(r.id,r);}
  for(const [i,c] of s.changeSets.entries()){record(c.id,'/changeSets/'+i+'/id');sets.set(c.id,c);for(const [j,e] of c.events.entries()){record(e.id,'/changeSets/'+i+'/events/'+j+'/id');events.set(e.id,{event:e,set:c.id});}}
  for(const [i,b] of s.branches.entries())record(b.id,'/branches/'+i+'/id');
  for(const [i,m] of s.merges.entries()){record(m.id,'/merges/'+i+'/id');for(const [j,c] of m.conflicts.entries())record(c.id,'/merges/'+i+'/conflicts/'+j+'/id');}
  for(const [i,t] of s.tombstones.entries())record(t.id,'/tombstones/'+i+'/id');
  if(diagnostics.length)return finish('invalid',true);
  const partial=s.historyScope==='partial';
  if(partial!==Boolean(s.omissionNotice))add('HISTORY_SCOPE_NOTICE','/historyScope');
  const roots=s.revisions.filter(r=>r.origin==='creation').length;
  if((!partial&&roots!==1)||(partial&&roots>1))add('CREATION_ROOT_COUNT','/revisions');
  for(const [i,r] of s.revisions.entries()){
    const p='/revisions/'+i;
    if(r.entityId!==s.entityId)add('ENTITY_SCOPE_MISMATCH',p+'/entityId');
    for(const k of ['parentRevisionIds','omittedParentIds','changeSetIds'])unique(r[k],p+'/'+k);
    const missing=r.parentRevisionIds.filter(id=>!revs.has(id));
    if(!same(missing,r.omittedParentIds)||(!partial&&missing.length))add('MISSING_PARENT_BOUNDARY',p);
    if(r.origin==='creation'&&(r.parentRevisionIds.length||r.changeSetIds.length))add('CREATION_ORIGIN_INVALID',p);
    if(r.origin==='boundary'&&(!partial||!missing.length||r.changeSetIds.length))add('BOUNDARY_ORIGIN_INVALID',p);
    if(r.origin==='commit'&&(!r.parentRevisionIds.length||missing.length||!r.changeSetIds.length))add('COMMIT_ORIGIN_INVALID',p);
    for(const id of r.changeSetIds){
      const cs=sets.get(id);
      if(!cs){add('CHANGE_SET_MISSING',p+'/changeSetIds');continue;}
      if(owners.has(id))add('CHANGE_SET_MULTIPLE_OWNERS',p+'/changeSetIds');else owners.set(id,r.id);
      if(!same(cs.baseRevisionIds,r.parentRevisionIds))add('CHANGE_SET_BASE_MISMATCH',p+'/changeSetIds');
    }
  }
  for(const [i,c] of s.changeSets.entries()){
    const p='/changeSets/'+i;
    if(c.entityId!==s.entityId)add('ENTITY_SCOPE_MISMATCH',p+'/entityId');
    unique(c.baseRevisionIds,p+'/baseRevisionIds');
    if(!owners.has(c.id))add('ORPHAN_CHANGE_SET',p);
  }
  // Iterative Kahn traversal: only included parent edges; no recursion or
  // temporal ordering assumptions. A cyclic graph is never traversed further.
  const degree=new Map(), children=new Map();
  for(const r of s.revisions){const parents=new Set(r.parentRevisionIds.filter(id=>revs.has(id)));degree.set(r.id,parents.size);for(const parent of parents){if(!children.has(parent))children.set(parent,[]);children.get(parent).push(r.id);}}
  const queue=[...degree].filter(([,n])=>n===0).map(([id])=>id);
  for(let i=0;i<queue.length;i++)for(const child of children.get(queue[i])??[]){const n=degree.get(child)-1;degree.set(child,n);if(n===0)queue.push(child);}
  if(queue.length!==revs.size){add('REVISION_CYCLE','/revisions');return finish('invalid',true);}
  // Memoized ancestor sets, bounded by 256 revisions.
  const ancestry=new Map();
  for(const id of queue){const a=new Set();for(const parent of revs.get(id).parentRevisionIds){if(!revs.has(parent))continue;a.add(parent);for(const prior of ancestry.get(parent))a.add(prior);}ancestry.set(id,a);}
  unique(s.headRevisionIds,'/headRevisionIds');
  const reachable=new Set();
  for(const [i,id] of s.headRevisionIds.entries()){if(!revs.has(id)){add('HEAD_MISSING','/headRevisionIds/'+i);continue;}reachable.add(id);for(const a of ancestry.get(id))reachable.add(a);}
  if(reachable.size!==revs.size)add('UNREACHABLE_REVISION','/revisions');
  for(const [i,b] of s.branches.entries())if(!s.headRevisionIds.includes(b.headRevisionId))add('BRANCH_HEAD_INVALID','/branches/'+i+'/headRevisionId');
  const mergeResults=new Set(), resolutionEvents=new Set();
  for(const [i,m] of s.merges.entries()){
    const p='/merges/'+i,r=revs.get(m.resultRevisionId);
    if(mergeResults.has(m.resultRevisionId))add('DUPLICATE_MERGE_RESULT',p);mergeResults.add(m.resultRevisionId);
    if(!r||r.origin!=='commit'||!same(r.parentRevisionIds,m.sourceRevisionIds)||r.parentRevisionIds.length<2)add('MERGE_PARENT_MISMATCH',p);
    unique(m.baseRevisionIds,p+'/baseRevisionIds');
    for(const id of m.baseRevisionIds)if(!revs.has(id)||!m.sourceRevisionIds.every(parent=>ancestry.get(parent)?.has(id)||parent===id&&revs.has(parent)))add('MERGE_BASE_UNPROVEN',p+'/baseRevisionIds');
    for(const [j,c] of m.conflicts.entries()){
      const q=p+'/conflicts/'+j,e=events.get(c.resolutionEventId);
      if(c.status==='resolved'){
        if(!e||e.event.operation!=='resolve-conflict'||e.event.targetId!==c.targetId||owners.get(e.set)!==m.resultRevisionId||resolutionEvents.has(c.resolutionEventId))add('CONFLICT_RESOLUTION_INVALID',q);
        if(c.resolutionEventId)resolutionEvents.add(c.resolutionEventId);
      }else if(c.resolutionEventId!==undefined)add('UNRESOLVED_CONFLICT_HAS_RESOLUTION',q);
    }
  }
  for(const [i,r] of s.revisions.entries())if(r.origin==='commit'&&r.parentRevisionIds.length>1&&!mergeResults.has(r.id))add('MERGE_RECORD_MISSING','/revisions/'+i);
  const deleted=new Set();
  for(const [i,t] of s.tombstones.entries()){
    const p='/tombstones/'+i,e=events.get(t.eventId);
    if(!e||e.event.operation!=='delete'||e.event.targetId!==t.targetId||owners.get(e.set)!==t.revisionId||deleted.has(t.eventId))add('TOMBSTONE_INVALID',p);
    deleted.add(t.eventId);
  }
  for(const [i,c] of s.changeSets.entries())for(const [j,e] of c.events.entries()){
    const p='/changeSets/'+i+'/events/'+j,owner=owners.get(c.id);
    if(e.operation==='delete'&&!deleted.has(e.id))add('TOMBSTONE_MISSING',p);
    if(e.operation==='resolve-conflict'&&!resolutionEvents.has(e.id))add('ORPHAN_RESOLUTION_EVENT',p);
    if(e.operation==='revert'){
      if(!e.revertRevisionId||!ancestry.get(owner)?.has(e.revertRevisionId))add('REVERT_ANCESTOR_UNPROVEN',p);
    }else if(e.revertRevisionId!==undefined)add('UNEXPECTED_REVERT_REFERENCE',p);
  }
  return finish(diagnostics.length?'invalid':'valid-within-scope',true);
}
