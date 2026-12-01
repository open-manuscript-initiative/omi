// Candidate SPEC-340 §13.69 test planning. Reference inventory is not
// a verified canonical import/export capability or transitive evidence.
const formats=['docx','odt','jats','html','epub','idml'];
const object=v=>v!==null&&typeof v==='object'&&!Array.isArray(v);
const result=(outcome,codes)=>({outcome,coverage:'incomplete',diagnostics:codes.map(code=>({code}))});
const exactSet=(a,b)=>Array.isArray(a)&&a.length===b.length&&new Set(a).size===b.length&&b.every(x=>a.includes(x));
const families=[['docx','odt'],['jats','html'],['epub','idml']];
const paired=(a,b)=>a!==b&&families.some(pair=>pair.includes(a)&&pair.includes(b));
const legId=(f,d)=>f+'-'+d;
const routeId=(s,t)=>s+'-to-'+t;
const classIds=(s,t)=>s===t?['core-semantic-exchange','preservation-round-trip']:
  ['core-semantic-exchange','publication-projection'];
const pairId=(s,t)=>s+'>'+t;
const expectedLegs=formats.flatMap(f=>[
  {id:legId(f,'import'),source:f,target:'omi',direction:'import'},
  {id:legId(f,'export'),source:'omi',target:f,direction:'export'}]);
const expectedRoutes=formats.flatMap(s=>formats.map(t=>({id:routeId(s,t),source:s,target:t,
  legs:[legId(s,'import'),legId(t,'export')],classes:classIds(s,t),reference:paired(s,t)?'paired-reference-inventory':'none'})));

export function validateCrossFormatMatrix(m){
  if(!object(m)||m.profile!=='urn:omi:profile:cross-format-test-matrix:0.1.0'||
    m.version!=='0.1.0'||m.specVersion!=='0.7.0'||m.status!=='draft'||m.canonicalFormat!=='omi'||
    !exactSet(m.formats,formats)||!Array.isArray(m.legs)||m.legs.length!==12||
    !Array.isArray(m.routes)||m.routes.length!==36||!Array.isArray(m.referenceRoutes)||m.referenceRoutes.length!==6)
    return result('invalid',['CONTRACT_SCHEMA_INVALID']);
  const legs=new Map(),routes=new Map(),refs=new Map();
  for(const l of m.legs){
    if(!object(l)||legs.has(l.id)||l.status!=='unverified')return result('invalid',['ROUTE_MISMATCH']);
    legs.set(l.id,l);
  }
  for(const e of expectedLegs){
    const l=legs.get(e.id);
    if(!l||l.source!==e.source||l.target!==e.target||l.direction!==e.direction)
      return result('invalid',['ROUTE_MISMATCH']);
  }
  for(const r of m.routes){
    if(!object(r)||routes.has(r.id)||r.status!=='unverified')return result('invalid',['ROUTE_MISMATCH']);
    routes.set(r.id,r);
  }
  for(const e of expectedRoutes){
    const r=routes.get(e.id);
    if(!r||r.source!==e.source||r.target!==e.target||!Array.isArray(r.legs)||r.legs.length!==2||
       r.legs.some((x,i)=>x!==e.legs[i])||!exactSet(r.classes,e.classes)||r.reference!==e.reference)
      return result('invalid',['ROUTE_MISMATCH']);
  }
  for(const r of m.referenceRoutes){
    if(!object(r)||!paired(r.source,r.target)||refs.has(pairId(r.source,r.target))||
      r.status!=='fixture-defined'||typeof r.runner!=='string'||typeof r.test!=='string'||
      typeof r.profile!=='string'||typeof r.scope!=='string'||typeof r.testMethod!=='string')
      return result('invalid',['INCOMPLETE_EVIDENCE_COVERAGE']);
    refs.set(pairId(r.source,r.target),r);
  }
  for(const pair of families){
    const a=refs.get(pairId(pair[0],pair[1])),b=refs.get(pairId(pair[1],pair[0]));
    if(!a||!b||['runner','test','testMethod','profile','scope'].some(k=>a[k]!==b[k]))
      return result('invalid',['INCOMPLETE_EVIDENCE_COVERAGE']);
  }
  return result('valid-within-scope',[]);
}

// catalog is the independently selected, schema-validated §13.68 catalog.
// This planner does not verify its byte provenance or run a converter.
export function planCrossFormatTests(m,catalog,{source,target,classId}={}){
  const valid=validateCrossFormatMatrix(m);
  if(valid.outcome!=='valid-within-scope')return valid;
  if(!formats.includes(source)||!formats.includes(target)||!classIds(source,target).includes(classId))
    return result('invalid',['ROUTE_MISMATCH']);
  if(!object(catalog)||catalog.profile!=='urn:omi:profile:semantic-invariant-catalog:0.1.0'||
     catalog.version!=='0.1.0'||catalog.specVersion!==m.specVersion||!Array.isArray(catalog.classes)||
     !Array.isArray(catalog.invariants)||catalog.invariants.length>128)
    return result('invalid',['INVALID_INVARIANT_INVENTORY']);
  const entry=catalog.classes.find(c=>c.id===classId);
  const known=new Set(catalog.invariants.map(i=>i.id));
  if(!entry||!Array.isArray(entry.required)||!entry.required.length||
    new Set(entry.required).size!==entry.required.length||entry.required.some(id=>!known.has(id)))
    return result('invalid',['INVALID_INVARIANT_INVENTORY']);
  const route=m.routes.find(r=>r.id===routeId(source,target));
  const reference=m.referenceRoutes.find(r=>r.source===source&&r.target===target);
  const required=[...entry.required].sort().map(id=>({id,scope:'required',outcome:'indeterminate'}));
  const legs=route.legs.map(id=>{
    const l=m.legs.find(v=>v.id===id);
    return {id:l.id,source:l.source,target:l.target,direction:l.direction,status:l.status};
  });
  const gates=['source-validation','exact-import-profile','import-candidate-validation',
    'canonical-artifact-binding','exact-export-profile','export-candidate-validation',
    'structured-loss-review','semantic-invariant-evidence','independent-native-validation'];
  if(source===target)gates.push('same-format-return-validation');
  return {outcome:'indeterminate',coverage:'incomplete',routeId:route.id,classId,source,target,legs,
    required,tests:gates.map(id=>({id,status:'not-run'})),canonicalStatus:'unverified',
    reference:reference?{runner:reference.runner,test:reference.test,testMethod:reference.testMethod,
      profile:reference.profile,scope:reference.scope,status:'fixture-defined'}:null,
    diagnostics:[{code:'DECLARATIONS_AND_EVIDENCE_NOT_INDEPENDENTLY_VERIFIED'},
      {code:'NO_ZERO_LOSS_CLAIM'},{code:'NO_COMMIT_AUTHORIZATION'}]};
}
