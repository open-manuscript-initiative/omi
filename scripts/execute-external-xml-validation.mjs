// SPEC-340 §13.70.2: opt-in external XML well-formedness probe.
// The trusted installation supplies xmllint; no document selects a command.
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {summarizeValidation} from '../static/tools/validation-report-review-0.1.mjs';

const MAX_BYTES=4*1024*1024,MAX_OUTPUT=16384,TIMEOUT=5000;
const sha=v=>createHash('sha256').update(v).digest('hex');
const digest=v=>'sha256:'+sha(v);
const token=/^[A-Za-z0-9][A-Za-z0-9._+:-]{0,127}$/;
const env={...process.env,LC_ALL:'C',LANG:'C',XML_CATALOG_FILES:'',SGML_CATALOG_FILES:''};
function run(args,input){
  return spawnSync('xmllint',args,{input,encoding:'utf8',timeout:TIMEOUT,maxBuffer:MAX_OUTPUT,
    windowsHide:true,env});
}
export function probeXmlValidator(){
  const p=run(['--version']);
  if(p.error?.code==='ENOENT')return {status:'unavailable',version:null};
  if(p.error||p.status!==0)return {status:'error',version:null};
  const match=(p.stdout+'\n'+p.stderr).match(/using libxml version ([0-9]{5,8})(?![0-9])/);
  return match?{status:'available',version:'libxml-'+match[1]}:{status:'error',version:null};
}
function preflight(bytes){
  let text;
  try{text=new TextDecoder('utf-8',{fatal:true}).decode(bytes);}catch{return 'UNSUPPORTED_XML_ENCODING';}
  if(text.includes('\0'))return 'UNSUPPORTED_XML_ENCODING';
  if(/<!\s*(?:DOCTYPE|ENTITY)\b/i.test(text))return 'UNSAFE_XML';
  const decl=text.match(/^\s*<\?xml\s+[^?]*encoding\s*=\s*(['"])([^'"]+)\1/i);
  if(decl&&!['utf-8','utf8'].includes(decl[2].toLowerCase()))return 'UNSUPPORTED_XML_ENCODING';
  return null;
}
export function executeExternalXmlValidation({format,formatVersion,artifactBytes,createdAt=new Date().toISOString()}={}){
  if(!['jats','html'].includes(format)||typeof formatVersion!=='string'||!token.test(formatVersion))
    throw Error('UNSUPPORTED_FORMAT');
  if(!(artifactBytes instanceof Uint8Array)||artifactBytes.byteLength>MAX_BYTES)throw Error('RESOURCE_OR_INPUT_LIMIT');
  if(typeof createdAt!=='string'||!Number.isFinite(Date.parse(createdAt))||
     !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/.test(createdAt)||
     new Date(createdAt).toISOString()!==createdAt)throw Error('INVALID_VALIDATION_TIMESTAMP');
  const probe=probeXmlValidator(),pre=preflight(artifactBytes);
  const manifest={id:'urn:omi:profile:external-xml-wellformedness:'+format,version:'0.1.0',
    checks:[{id:'xmllint-xml-wellformedness',version:'0.1.0'}]};
  const configurationBytes=Buffer.from(JSON.stringify({profile:'external-xml-0.1.0',format,formatVersion,
    executable:'xmllint',detectedVersion:probe.version,arguments:['--nonet','--noout','-'],
    maxBytes:MAX_BYTES,timeoutMs:TIMEOUT,maxOutputBytes:MAX_OUTPUT,allowDtd:false}));
  let status='skipped',code=pre??'EXTERNAL_VALIDATOR_UNAVAILABLE';
  if(!pre&&probe.status==='error'){status='error';code='EXTERNAL_VALIDATOR_EXECUTION_ERROR';}
  if(!pre&&probe.status==='available'){
    const r=run(['--nonet','--noout','-'],artifactBytes);
    if(r.error||r.signal){status='error';code='EXTERNAL_VALIDATOR_EXECUTION_ERROR';}
    else if(r.status===0){status='pass';code=null;}
    else if(r.status===4){status='fail';code='EXTERNAL_XML_PARSE_FAILED';}
    else {status='error';code='EXTERNAL_VALIDATOR_EXECUTION_ERROR';}
  }
  const knownError=status==='fail',complete=['pass','fail'].includes(status);
  const c=manifest.checks[0];
  const diagnostics=code?[{id:'external-0',checkId:c.id,checkVersion:c.version,code,
    severity:knownError?'error':'warning',path:''}]:[];
  const checks=[{...c,status,complete,truncated:false,knownError,diagnosticIds:diagnostics.map(d=>d.id)}];
  const representation=format+'-'+formatVersion;
  const report={profile:'urn:omi:profile:validation-report-review:0.1.0',
    id:'external-xml-'+sha(artifactBytes),createdAt,manifest,
    subject:{kind:'raw-file',representation,stateDigest:{algorithm:'sha256',value:sha(artifactBytes),canonicalization:'raw-file-bytes'}},
    checks,diagnostics,summary:summarizeValidation(checks,diagnostics),
    exclusions:['Only XML well-formedness assessed; no JATS DTD/XSD, HTML standard, application, rendering, active content or semantic conformance.']};
  return {report,profile:{format,formatVersion,representation,manifest,configurationBytes,
    validator:{id:'xmllint',version:probe.version??'unavailable',configurationDigest:digest(configurationBytes)}},availability:probe.status};
}
