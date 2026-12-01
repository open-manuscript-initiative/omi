// Candidate SPEC-340 diagnostics: stable codes, static localized text,
// exact bundle selection. No message templates evaluate supplied data.
const names=['contract-negotiation','diagnostic-registry','mapping-negotiation','mapping-profile',
  'transformation-loss-report','transformation-request','transformation-result'];
const codePattern=/^[A-Z][A-Z0-9_]{0,63}$/;
const eventSeverity={
  normalized:['info'],degraded:['warning','error'],omitted:['warning','error'],
  opaque:['warning','error'],rejected:['error'],unknown:['warning','error'],
  unverifiable:['warning','error'],'policy-excluded':['info','warning']
};
const fallback={
  en:'Unregistered diagnostic; consult the supported registry.',
  hu:'Nem regisztrált diagnosztikai kód; ellenőrizze a támogatott regisztert.',
  de:'Nicht registrierter Diagnosecode; prüfen Sie das unterstützte Register.'
};
const locales=['en','hu','de'];
const object=v=>v!==null&&typeof v==='object'&&!Array.isArray(v);
const result=(outcome,codes)=>({outcome,diagnostics:[...new Set(codes)].sort().map(code=>({code}))});

export function expectedContractBundle(){
  return names.map(id=>({id,version:'0.1.0',schemaId:'https://openmanuscript.org/schemas/omi-'+id+'-0.1.schema.json'}));
}
function sameBundle(rows){
  if(!Array.isArray(rows)||rows.length!==names.length)return false;
  const byId=new Map();
  for(const row of rows){
    if(!object(row)||Object.keys(row).length!==3||byId.has(row.id))return false;
    byId.set(row.id,row);
  }
  return expectedContractBundle().every(e=>{
    const row=byId.get(e.id);
    return row?.version===e.version&&row?.schemaId===e.schemaId;
  });
}
export function validateDiagnosticRegistry(r){
  if(!object(r)||r.profile!=='urn:omi:profile:diagnostic-registry:0.1.0'||
    r.version!=='0.1.0'||r.specVersion!=='0.7.0'||r.status!=='draft'||r.defaultLocale!=='en'||
    !sameBundle(r.contracts)||!Array.isArray(r.entries)||!r.entries.length||r.entries.length>512)
    return result('invalid',['REGISTRY_INVALID']);
  const ids=new Set();
  for(const e of r.entries){
    if(!object(e)||typeof e.code!=='string'||!codePattern.test(e.code)||ids.has(e.code)||
       !['review','event','consequence','termination'].includes(e.kind)||
       !['info','warning','error'].includes(e.severity)||!object(e.messages)||
       Object.keys(e.messages).length!==locales.length||
       locales.some(l=>typeof e.messages[l]!=='string'||!e.messages[l].trim()||
         e.messages[l].length>512||/[\x00-\x1f\x7f]/.test(e.messages[l]))||
       (e.kind==='event'?!Object.hasOwn(eventSeverity,e.disposition)||
         !eventSeverity[e.disposition].includes(e.severity):Object.hasOwn(e,'disposition')))
      return result('invalid',['REGISTRY_INVALID']);
    ids.add(e.code);
  }
  return result('valid-within-scope',[]);
}

// Schema validation and a trusted registry source are caller prerequisites.
// A locale fallback changes only the message, never the canonical code.
export function localizeDiagnostic(registry,code,locale='en',kind='review'){
  const lang=locales.includes(locale)?locale:'en';
  const fallbackResult={code:'DIAGNOSTIC_CODE_UNREGISTERED',kind:'review',severity:'error',locale:lang,message:fallback[lang]};
  if(validateDiagnosticRegistry(registry).outcome!=='valid-within-scope')return fallbackResult;
  const entry=registry.entries.find(e=>e.code===code&&e.kind===kind);
  if(!entry)return fallbackResult;
  return {code:entry.code,kind:entry.kind,severity:entry.severity,locale:lang,message:entry.messages[lang]};
}

export function negotiateContractBundle(registry,request,registryDigest){
  if(validateDiagnosticRegistry(registry).outcome!=='valid-within-scope')return result('invalid',['REGISTRY_INVALID']);
  if(!object(request)||request.profile!=='urn:omi:profile:contract-negotiation:0.1.0')
    return result('invalid',['DIAGNOSTIC_CONTRACT_SCHEMA_INVALID']);
  const codes=[];
  if(request.specVersion!==registry.specVersion)codes.push('SPEC_REVISION_MISMATCH');
  if(request.registryVersion!==registry.version)codes.push('REGISTRY_VERSION_MISMATCH');
  if(typeof registryDigest!=='string'||!/^sha256:[a-f0-9]{64}$/.test(registryDigest)||
     request.registryDigest!==registryDigest)codes.push('REGISTRY_DIGEST_MISMATCH');
  if(!sameBundle(request.contracts))codes.push('CONTRACT_BUNDLE_MISMATCH');
  return result(codes.length?'incompatible':'compatible-within-scope',
    codes.length?codes:['DIAGNOSTIC_CONTRACT_COMPATIBLE']);
}

export function reviewRegisteredLossCodes(registry,report,terminationCode=null){
  if(validateDiagnosticRegistry(registry).outcome!=='valid-within-scope')return result('invalid',['REGISTRY_INVALID']);
  if(!object(report)||!Array.isArray(report.events)||report.events.length>1024)
    return result('invalid',['LOSS_REPORT_SCHEMA_INVALID']);
  const entries=new Map(registry.entries.map(e=>[e.code,e]));
  const codes=[];
  for(const event of report.events){
    if(!object(event)){codes.push('LOSS_REPORT_SCHEMA_INVALID');continue;}
    const entry=entries.get(event.code),consequence=entries.get(event.consequenceCode);
    if(entry?.kind!=='event'||consequence?.kind!=='consequence')codes.push('DIAGNOSTIC_CODE_UNREGISTERED');
    if(entry?.kind==='event'){
      if(entry.disposition!==event.disposition)codes.push('DIAGNOSTIC_DISPOSITION_MISMATCH');
      if(entry.severity!==event.severity)codes.push('DIAGNOSTIC_SEVERITY_MISMATCH');
    }
  }
  if(terminationCode!==null&&entries.get(terminationCode)?.kind!=='termination')codes.push('DIAGNOSTIC_CODE_UNREGISTERED');
  return result(codes.length?'invalid':'valid-within-scope',codes);
}
