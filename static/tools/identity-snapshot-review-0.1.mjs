// OMI-SPEC-150@0.2.0. Only schema-validated, byte-bounded JSON is accepted.
export function validOrcid(value) {
  if (!/^\d{4}-\d{4}-\d{4}-\d{3}[\dX]$/.test(value)) return false;
  const digits=value.replaceAll('-','');
  let total=0;
  for (const digit of digits.slice(0,15)) total=(total+Number(digit))*2;
  const check=(12-total%11)%11;
  return digits[15]===(check===10?'X':String(check));
}
function validDate(value) {
  if (!value) return true;
  const parsed=new Date(value+'T00:00:00Z');
  return Number.isFinite(parsed.valueOf())&&parsed.toISOString().slice(0,10)===value;
}
export function validateIdentitySnapshot(s) {
  const diagnostics=[], add=(code,path)=>diagnostics.push({code,path});
  const finish=(outcome,complete)=>({outcome,complete,diagnostics});
  const collections=[s.targets,s.agents,s.affiliations,s.contributions];
  if(collections.some(v=>v.length>256)||s.agents.some(a=>a.names.length>16||a.identifiers.length>16)||s.contributions.some(c=>c.roles.length>16||(c.affiliations?.length??0)>16)){
    add('RESOURCE_LIMIT','');return finish('indeterminate',false);
  }
  // Fixed-depth closed schema is a prerequisite. Inspect strings without logging their values.
  const stack=[s];
  while(stack.length){
    const value=stack.pop();
    if(typeof value==='string'){
      if(value.length>256){add('RESOURCE_LIMIT','');return finish('indeterminate',false);}
      if(/[\uD800-\uDFFF]/u.test(value)){add('INVALID_UNICODE','');return finish('invalid',true);}
    } else if(value&&typeof value==='object')stack.push(...Object.values(value));
  }
  const used=new Set(), agents=new Map(), affiliations=new Map(), orcids=new Map(), positions=new Set();
  const record=(id,path)=>{if(used.has(id))add('IDENTITY_COLLISION',path);else used.add(id);};
  for(const [i,id] of s.targets.entries())record(id,'/targets/'+i);
  const targets=new Set(s.targets);
  for(const [i,a] of s.agents.entries()){
    const p='/agents/'+i;
    record(a.id,p+'/id');if(!agents.has(a.id))agents.set(a.id,a);
    if(a.type!=='unidentified'&&!a.names.length)add('NAME_REQUIRED',p+'/names');
    if((a.type==='unidentified')!==(a.identityState==='unidentified'))add('IDENTITY_STATE_MISMATCH',p+'/identityState');
    if(a.identityState==='pseudonymous'&&!a.names.some(n=>n.usage==='pseudonym'))add('PSEUDONYM_REQUIRED',p+'/names');
    const preferred=new Set();
    for(const [j,n] of a.names.entries()){
      const q=p+'/names/'+j;
      record(n.id,q+'/id');
      const key=JSON.stringify([n.language?.toLowerCase()??'',n.script?.toLowerCase()??'',n.usage??'']);
      if(n.preferred){if(preferred.has(key))add('PREFERRED_NAME_COLLISION',q);preferred.add(key);}
    }
    for(const [j,x] of a.identifiers.entries()){
      const q=p+'/identifiers/'+j;record(x.id,q+'/id');
      if(x.subject!==a.id)add('IDENTIFIER_SUBJECT_MISMATCH',q+'/subject');
      if(x.scheme==='orcid'){
        if(a.type!=='person')add('ORCID_AGENT_TYPE',q);
        if(!validOrcid(x.value))add('ORCID_SYNTAX_OR_CHECKSUM',q+'/value');
        else if(x.verification!=='rejected'){
          if(orcids.has(x.value)&&orcids.get(x.value)!==a.id)add('ORCID_AGENT_CONFLICT',q);
          else orcids.set(x.value,a.id);
        }
      }
      if(x.scheme==='ror'&&a.type!=='organization')add('ROR_AGENT_TYPE',q);
      if(x.verification==='registry-verified'&&(!x.verifiedAt||!x.verifiedBy||!x.evidence))add('VERIFICATION_EVIDENCE_REQUIRED',q);
    }
  }
  for(const [i,f] of s.affiliations.entries()){
    const p='/affiliations/'+i;record(f.id,p+'/id');if(!affiliations.has(f.id))affiliations.set(f.id,f);
    if(!agents.has(f.agent))add('AFFILIATION_AGENT_MISSING',p+'/agent');
    if(agents.get(f.organization)?.type!=='organization')add('AFFILIATION_ORGANIZATION_INVALID',p+'/organization');
    if(!validDate(f.validFrom)||!validDate(f.validUntil)||(f.validFrom&&f.validUntil&&f.validFrom>f.validUntil))add('AFFILIATION_DATE_INVALID',p);
  }
  for(const [i,c] of s.contributions.entries()){
    const p='/contributions/'+i;record(c.id,p+'/id');
    if(!agents.has(c.agent))add('CONTRIBUTOR_MISSING',p+'/agent');
    if(!targets.has(c.target))add('CONTRIBUTION_TARGET_MISSING',p+'/target');
    if((c.order===undefined)!==(c.orderContext===undefined))add('ORDER_CONTEXT_REQUIRED',p);
    if(c.order!==undefined&&c.orderContext!==undefined){
      const key=JSON.stringify([c.target,c.orderContext,c.order]);
      if(positions.has(key))add('ORDER_COLLISION',p+'/order');positions.add(key);
    }
    for(const [j,role] of c.roles.entries())record(role.id,p+'/roles/'+j+'/id');
    for(const [j,id] of (c.affiliations??[]).entries())if(affiliations.get(id)?.agent!==c.agent)add('CONTRIBUTION_AFFILIATION_INVALID',p+'/affiliations/'+j);
  }
  return finish(diagnostics.length?'invalid':'valid-within-scope',true);
}
