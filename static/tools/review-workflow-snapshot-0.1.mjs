// OMI-SPEC-200@0.2.0. Bounded synthetic review profile, not an editorial service.
// Caller must enforce schema, byte limits and independent trusted policy.
const keys=['manuscriptId','authorityId','policyId','policyVersion','mode'];
const matches=(a,b)=>keys.every(k=>typeof b?.[k]==='string'&&b[k]===a[k]);
const scalar=s=>!/[\uD800-\uDFFF]/u.test(s);
export function validateReviewWorkflow(s,policy){
  const diagnostics=[],add=(code,path)=>diagnostics.push({code,path});
  const finish=(outcome,complete)=>({outcome,complete,diagnostics});
  const groups=['revisions','anchors','rounds','assignments','reports','comments','responses','decisions'];
  if(groups.some(k=>s[k].length>256)||s.decisions.some(d=>d.reportIds.length>16)){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}
  const stack=[{value:s,path:''}];
  while(stack.length){const {value:v,path:p}=stack.pop();if(typeof v==='string'){if(v.length>(p.endsWith('/body')?16384:256)){add('RESOURCE_LIMIT',p);return finish('indeterminate',false);}if(!scalar(v)){add('INVALID_UNICODE',p);return finish('invalid',true);}}else if(v&&typeof v==='object')for(const [k,value] of Object.entries(v))stack.push({value,path:p+'/'+k});}
  if(!matches(s,policy)||!['minProfessional','minLanguage'].every(k=>Number.isInteger(policy[k])&&policy[k]>=0&&policy[k]<=256)||policy.minProfessional+policy.minLanguage===0){add('TRUSTED_POLICY_UNAVAILABLE','');return finish('indeterminate',false);}
  const ids=new Set(), maps={};
  for(const k of groups){const m=new Map();for(const [i,x] of s[k].entries()){const id=k==='revisions'?x:x.id;if(ids.has(id))add('IDENTITY_COLLISION','/'+k+'/'+i);ids.add(id);m.set(id,x);}maps[k]=m;}
  if(diagnostics.length)return finish('invalid',true);
  const {revisions,anchors,rounds,assignments,reports,comments}=maps;
  const roundNumbers=new Set(), current=new Map(), successors=new Map();
  for(const [i,a] of s.anchors.entries())if(!revisions.has(a.revisionId))add('ANCHOR_REVISION_MISSING','/anchors/'+i);
  for(const [i,r] of s.rounds.entries()){const p='/rounds/'+i;if(!revisions.has(r.revisionId))add('ROUND_REVISION_MISSING',p);if(roundNumbers.has(r.number))add('ROUND_NUMBER_COLLISION',p);roundNumbers.add(r.number);}
  for(const [i,a] of s.assignments.entries()){const p='/assignments/'+i;if(!rounds.has(a.roundId))add('ASSIGNMENT_ROUND_MISSING',p);if((a.kind==='language')!==(a.variantId!==undefined))add('ASSIGNMENT_VARIANT_INVALID',p);}
  for(const [i,r] of s.reports.entries()){
    const p='/reports/'+i,a=assignments.get(r.assignmentId),round=rounds.get(a?.roundId);
    if(!a||!round||r.revisionId!==round.revisionId)add('REPORT_SCOPE_MISMATCH',p);
    if(r.state==='draft'&&(r.submittedAt!==undefined||r.supersedesId!==undefined))add('DRAFT_SUBMISSION_INVALID',p);
    if(r.state!=='draft'&&(!r.submittedAt||!r.recommendation))add('SUBMISSION_EVIDENCE_MISSING',p);
    if(r.state!=='superseded'){
      if(current.has(r.assignmentId))add('MULTIPLE_CURRENT_REPORTS',p);
      current.set(r.assignmentId,r);
    }
    if(r.supersedesId!==undefined){
      const old=reports.get(r.supersedesId);
      if(!old||old.state!=='superseded'||old.assignmentId!==r.assignmentId||old.revisionId!==r.revisionId||successors.has(r.supersedesId))add('SUPERSESSION_INVALID',p);
      successors.set(r.supersedesId,r.id);
    }
  }
  for(const [i,r] of s.reports.entries()){
    const p='/reports/'+i;
    if(r.state==='superseded'&&!successors.has(r.id))add('SUPERSESSION_SUCCESSOR_MISSING',p);
    const visited=new Set([r.id]);let next=successors.get(r.id);
    while(next!==undefined){if(visited.has(next)){add('SUPERSESSION_CYCLE',p);break;}visited.add(next);next=successors.get(next);}
  }
  for(const [i,a] of s.assignments.entries()){
    const p='/assignments/'+i,r=current.get(a.id);
    if(['submitted','completed'].includes(a.state)&&r?.state!=='submitted')add('ASSIGNMENT_SUBMISSION_MISSING',p);
    if(a.state==='pending'&&r)add('PENDING_ASSIGNMENT_REPORT',p);
    if(a.state==='active'&&r?.state==='submitted')add('ACTIVE_ASSIGNMENT_SUBMITTED',p);
  }
  for(const [i,c] of s.comments.entries()){
    const p='/comments/'+i,r=reports.get(c.reportId);
    if(!r||r.revisionId!==c.revisionId)add('COMMENT_SCOPE_MISMATCH',p);
    if(c.anchorId!==undefined&&anchors.get(c.anchorId)?.revisionId!==c.revisionId)add('COMMENT_ANCHOR_MISMATCH',p);
  }
  for(const [i,a] of s.responses.entries()){
    const p='/responses/'+i,c=comments.get(a.commentId),r=reports.get(c?.reportId);
    if(!c||c.audience!=='author-visible'||!r||r.state==='draft'||!revisions.has(a.revisionId))add('RESPONSE_SCOPE_INVALID',p);
  }
  for(const [i,d] of s.decisions.entries()){
    const p='/decisions/'+i,round=rounds.get(d.roundId);
    if(d.authorityId!==s.authorityId||!round||d.revisionId!==round.revisionId)add('DECISION_SCOPE_MISMATCH',p);
    if(new Set(d.reportIds).size!==d.reportIds.length)add('DUPLICATE_DECISION_EVIDENCE',p);
    const agents={professional:new Set(),language:new Set()};
    for(const id of new Set(d.reportIds)){
      const r=reports.get(id),a=assignments.get(r?.assignmentId);
      if(!r||r.state!=='submitted'||!a||!['submitted','completed'].includes(a.state)||a.roundId!==d.roundId||r.revisionId!==d.revisionId){add('DECISION_EVIDENCE_INVALID',p);continue;}
      agents[a.kind].add(a.agentId);
    }
    if(d.outcome==='accept'&&(agents.professional.size<policy.minProfessional||agents.language.size<policy.minLanguage))add('ACCEPTANCE_EVIDENCE_INSUFFICIENT',p);
  }
  return finish(diagnostics.length?'invalid':'valid-within-scope',true);
}
export function projectAuthorReviewIndex(s,policy,audience){
  const validation=validateReviewWorkflow(s,policy);
  if(validation.outcome!=='valid-within-scope'||!matches(s,audience)||audience.role!=='author')return {available:false,entries:[]};
  const rounds=new Map(s.rounds.map(r=>[r.id,r])),assignments=new Map(s.assignments.map(a=>[a.id,a]));
  const entries=[];
  for(const r of s.reports){
    const a=assignments.get(r.assignmentId);
    if(r.state!=='submitted'||!['submitted','completed'].includes(a.state))continue;
    entries.push({round:rounds.get(a.roundId).number,kind:a.kind,recommendation:r.recommendation,authorVisibleCommentCount:s.comments.filter(c=>c.reportId===r.id&&c.audience==='author-visible').length});
  }
  return {available:true,entries};
}
