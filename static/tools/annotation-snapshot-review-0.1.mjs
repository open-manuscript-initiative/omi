// OMI-SPEC-130@0.3.0. Requires schema-validated, byte-bounded JSON.
import {resolveAnchorSnapshot} from './anchor-snapshot-resolver-0.1.mjs';
const audienceRank = new Map([['public',0],['author-and-editor',1],['editor-only',2]]);
const publicKinds = new Set(['footnote','endnote','author-note','margin-note']);
export function validateAnnotationSnapshot(s) {
  const diagnostics=[];
  const finish=(outcome,complete)=>({outcome,complete,diagnostics});
  const add=(code,path)=>diagnostics.push({code,path});
  if(s.annotations.length>256||s.annotations.some(a=>a.anchorIds.length>16||a.body.text.length>16384)){
    add('RESOURCE_LIMIT','/annotations');return finish('indeterminate',false);
  }
  if(s.documentId!==s.anchorSnapshot.documentId||s.revisionId!==s.anchorSnapshot.revisionId){
    add('ANCHOR_SCOPE_MISMATCH','/anchorSnapshot');return finish('invalid',true);
  }
  const anchorResult=resolveAnchorSnapshot(s.anchorSnapshot);
  if(!anchorResult.complete){add('ANCHOR_INSPECTION_INCOMPLETE','/anchorSnapshot');return finish('indeterminate',false);}
  if(anchorResult.outcome!=='valid-within-scope'){
    add('ANCHOR_SNAPSHOT_INVALID','/anchorSnapshot');return finish('invalid',true);
  }
  const anchorIds=new Set(s.anchorSnapshot.anchors.map(a=>a.id));
  const used=new Set([...anchorIds,...s.anchorSnapshot.objects.map(o=>o.id)]);
  const byId=new Map();
  for(const [i,a] of s.annotations.entries()){
    const path='/annotations/'+i;
    if(used.has(a.id))add('IDENTITY_COLLISION',path+'/id');
    else used.add(a.id);
    if(!byId.has(a.id))byId.set(a.id,a);
    if(new Set(a.anchorIds).size!==a.anchorIds.length)add('DUPLICATE_ANCHOR_REFERENCE',path+'/anchorIds');
    if(a.anchorIds.some(id=>!anchorIds.has(id)))add('MISSING_ANCHOR',path+'/anchorIds');
    if(a.audience==='public'&&!publicKinds.has(a.kind))add('PUBLIC_KIND_FORBIDDEN',path+'/audience');
    if(/[\uD800-\uDFFF]/u.test(a.body.text))add('INVALID_UNICODE',path+'/body/text');
  }
  for(const [i,a] of s.annotations.entries()){
    if(a.parentId===undefined)continue;
    const path='/annotations/'+i+'/parentId',parent=byId.get(a.parentId);
    if(!parent){add('MISSING_PARENT',path);continue;}
    if(parent.kind!==a.kind||JSON.stringify(parent.anchorIds)!==JSON.stringify(a.anchorIds))add('INCOMPATIBLE_THREAD',path);
    if(audienceRank.get(a.audience)<audienceRank.get(parent.audience))add('AUDIENCE_ESCALATION',path);
    const visited=new Set([a.id]);let next=parent;
    while(next){
      if(visited.has(next.id)){add('THREAD_CYCLE',path);break;}
      visited.add(next.id);next=byId.get(next.parentId);
    }
  }
  return finish(diagnostics.length?'invalid':'valid-within-scope',true);
}
export function projectPublicNotes(s){
  const validation=validateAnnotationSnapshot(s);
  if(validation.outcome!=='valid-within-scope')return {validation,annotations:[]};
  const byId=new Map(s.annotations.map(a=>[a.id,a]));
  const eligible=a=>a.audience==='public'&&a.state!=='withdrawn'&&publicKinds.has(a.kind);
  return {validation,annotations:s.annotations.filter(a=>{
    for(let current=a;current;current=byId.get(current.parentId))if(!eligible(current))return false;
    return true;
  }).map(a=>({id:a.id,kind:a.kind,anchorIds:[...a.anchorIds],body:{...a.body}}))};
}
