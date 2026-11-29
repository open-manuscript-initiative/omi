// OMI-SPEC-220@0.2.0. Local review only; caller enforces schema and byte gate.
const scalar=s=>!/[\uD800-\uDFFF]/u.test(s);
const digit=c=>c==='X'?10:Number(c);
const isbn13Check=first12=>String((10-[...first12].reduce((sum,c,i)=>sum+Number(c)*(i%2?3:1),0)%10)%10);
export function isbnComparisonKey(value){
  if(/^[0-9]{9}[0-9X]$/.test(value)){
    if([...value].reduce((sum,c,i)=>sum+digit(c)*(10-i),0)%11!==0)return null;
    const first12='978'+value.slice(0,9);return first12+isbn13Check(first12);
  }
  if(/^(978|979)[0-9]{10}$/.test(value)&&isbn13Check(value.slice(0,12))===value[12])return value;
  return null;
}
export function validIssn(value){
  if(!/^[0-9]{4}-[0-9]{3}[0-9X]$/.test(value))return false;
  return [...value.replace('-','')].reduce((sum,c,i)=>sum+digit(c)*(8-i),0)%11===0;
}
export function doiComparisonKey(value){
  return /^10\.[0-9]+(?:\.[0-9]+)*\/[!-~]+$/.test(value)?value.replace(/[A-Z]/g,c=>c.toLowerCase()):null;
}
function validDate(d){
  const n={year:4,month:7,day:10}[d.precision];
  if(d.value.length!==n||d.value.startsWith('0000'))return false;
  const full=d.precision==='year'?d.value+'-01-01':d.precision==='month'?d.value+'-01':d.value;
  const t=new Date(full+'T00:00:00Z');return Number.isFinite(t.valueOf())&&t.toISOString().slice(0,10)===full;
}
export function validateBibliographicSnapshot(s){
  const diagnostics=[],readinessFindings=[],add=(code,path)=>diagnostics.push({code,path}),finding=(code,path)=>readinessFindings.push({code,path});
  const finish=(outcome,complete)=>({outcome,complete,diagnostics,readiness:outcome==='indeterminate'?'indeterminate':outcome==='invalid'||readinessFindings.length?'not-ready':'ready-within-scope',readinessFindings});
  if(s.records.length>256||s.agents.length>256||s.relations.length>512||s.records.some(r=>[r.titles,r.identifiers,r.contributors].some(a=>a.length>32))){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}
  const stack=[s];while(stack.length){const v=stack.pop();if(typeof v==='string'){if(v.length>256){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}if(!scalar(v)){add('INVALID_UNICODE','');return finish('invalid',true);}}else if(v&&typeof v==='object')stack.push(...Object.values(v));}
  const ids=new Set(),records=new Map(),agents=new Map(),identifierOwners=new Map(),edges=new Set();
  const register=(id,p)=>{if(ids.has(id))add('IDENTITY_COLLISION',p);else ids.add(id);};
  for(const [i,a] of s.agents.entries()){register(a.id,'/agents/'+i+'/id');agents.set(a.id,a);}
  for(const [i,r] of s.records.entries()){register(r.id,'/records/'+i+'/id');records.set(r.id,r);}
  for(const [i,r] of s.records.entries()){
    const p='/records/'+i,selected=new Set(),positions=new Set();
    if(!['resolved','verified'].includes(r.status))finding('RECORD_NOT_RESOLVED',p+'/status');
    if(['resolved','verified'].includes(r.status)&&!r.titles.some(t=>t.role==='original'))add('ORIGINAL_TITLE_REQUIRED',p+'/titles');
    if(r.status==='verified'&&!r.verificationEvidenceRef)add('RECORD_VERIFICATION_EVIDENCE_REQUIRED',p);
    if(r.issued&&!validDate(r.issued))add('ISSUED_DATE_INVALID',p+'/issued');
    for(const [j,t] of r.titles.entries()){
      const q=p+'/titles/'+j;register(t.id,q+'/id');
      const key=JSON.stringify([t.language,t.role]);
      if(t.selected){if(selected.has(key))add('SELECTED_TITLE_CONFLICT',q);selected.add(key);}
    }
    for(const [j,x] of r.identifiers.entries()){
      const q=p+'/identifiers/'+j;register(x.id,q+'/id');
      let key=null;
      if(x.scheme==='doi')key=doiComparisonKey(x.value);
      if(x.scheme==='isbn'){
        key=isbnComparisonKey(x.value);if(r.level!=='manifestation')add('ISBN_SCOPE_INVALID',q);
      }
      if(x.scheme==='issn'){
        key=validIssn(x.value)?x.value:null;
        if(r.level!=='manifestation'||!['journal','series'].includes(r.type))add('ISSN_SCOPE_INVALID',q);
      }
      if(x.scheme==='archival-code'){
        if(agents.get(x.repositoryId)?.kind!=='organization')add('ARCHIVAL_REPOSITORY_INVALID',q);
        else key=JSON.stringify([x.repositoryId,x.collectionCode??null,x.value]);
      }else if(x.repositoryId!==undefined||x.collectionCode!==undefined)add('UNEXPECTED_ARCHIVAL_SCOPE',q);
      if(key===null)add('IDENTIFIER_INVALID_OR_UNSUPPORTED',q+'/value');
      if(x.state==='registry-verified'&&!x.evidenceRef)add('IDENTIFIER_VERIFICATION_EVIDENCE_REQUIRED',q);
      if(key!==null&&x.state!=='rejected'){
        const k=JSON.stringify([x.scheme,key]),prior=identifierOwners.get(k);
        if(prior!==undefined&&prior!==r.id)finding('IDENTIFIER_COLLISION',q);
        else identifierOwners.set(k,r.id);
      }
    }
    for(const [j,x] of r.contributors.entries()){
      const q=p+'/contributors/'+j;register(x.id,q+'/id');
      if(!agents.has(x.agentId))add('CONTRIBUTOR_MISSING',q+'/agentId');
      if(x.position!==undefined){
        const k=JSON.stringify([x.role,x.position]);
        if(positions.has(k))add('CONTRIBUTOR_POSITION_COLLISION',q);positions.add(k);
      }
    }
  }
  const levelPairs={'expression-of':['expression','work'],'manifestation-of':['manifestation','expression'],'item-of':['item','manifestation']};
  const children=new Map([...records.keys()].map(id=>[id,[]])),degree=new Map([...records.keys()].map(id=>[id,0]));
  for(const [i,e] of s.relations.entries()){
    const p='/relations/'+i;register(e.id,p+'/id');
    const from=records.get(e.fromId),to=records.get(e.toId),k=JSON.stringify([e.fromId,e.toId,e.kind]);
    if(edges.has(k))add('DUPLICATE_RELATION',p);edges.add(k);
    if(!from||!to){add('RELATION_TARGET_MISSING',p);continue;}
    if(e.fromId===e.toId)add('SELF_RELATION',p);
    const pair=levelPairs[e.kind];
    if(pair&&(from.level!==pair[0]||to.level!==pair[1]))add('RELATION_LEVEL_MISMATCH',p);
    if(pair||e.kind==='part-of'){children.get(e.toId).push(e.fromId);degree.set(e.fromId,degree.get(e.fromId)+1);}
  }
  const queue=[...degree].filter(([,n])=>n===0).map(([id])=>id);
  for(let i=0;i<queue.length;i++)for(const child of children.get(queue[i])){const n=degree.get(child)-1;degree.set(child,n);if(n===0)queue.push(child);}
  if(queue.length!==records.size)add('CONTAINMENT_CYCLE','/relations');
  return finish(diagnostics.length?'invalid':'valid-within-scope',true);
}
