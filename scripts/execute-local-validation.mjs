// SPEC-340 §13.70.1: actually execute bounded local structural checks and
// emit SPEC-180 raw-file reports. This does not execute external applications.
import {createHash} from 'node:crypto';
import {spawnSync} from 'node:child_process';
import {openSync,closeSync,readSync} from 'node:fs';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {validateRawDocument} from './validate-file-format-fixtures.mjs';
import {summarizeValidation} from '../static/tools/validation-report-review-0.1.mjs';

const MAX_BYTES=4*1024*1024,MAX_FINDINGS=128;
const native=new Set(['docx','odt','jats','html','epub','idml']);
const sha=v=>createHash('sha256').update(v).digest('hex');
const digest=v=>'sha256:'+sha(v);
const token=/^[A-Za-z0-9][A-Za-z0-9._+:-]{0,127}$/;
const pythonFile=fileURLToPath(new URL('./check-local-native-structure.py',import.meta.url));
const datePattern=/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{3})?Z$/;
function checkInput(format,formatVersion){
  if(!(format==='omi'||native.has(format))||typeof formatVersion!=='string'||!token.test(formatVersion))
    throw Error('UNSUPPORTED_FORMAT');
}
export function localValidationProfile(format,formatVersion){
  checkInput(format,formatVersion);
  const checkId=format==='omi'?'omi-320-bounded-raw-document':'native-bounded-container-root';
  const manifest={id:'urn:omi:profile:local-validation:'+format,version:'0.1.0',
    checks:[{id:checkId,version:'0.1.0'}]};
  const configurationBytes=Buffer.from(JSON.stringify({profile:'local-validation-0.1.0',
    format,formatVersion,maxBytes:MAX_BYTES,maxFindings:MAX_FINDINGS,
    checkId,pythonTimeoutMs:5000}));
  return {format,formatVersion,representation:format+'-'+formatVersion,manifest,
    validator:{id:'omi-local-structural-validator',version:'0.1.0',configurationDigest:digest(configurationBytes)},
    configurationBytes};
}
function nativeCheck(data,format){
  // The trusted installation supplies python3. No shell, user-selected
  // executable, archive extraction, external resource fetch or arbitrary args.
  const r=spawnSync('python3',['-I','-B',pythonFile,format],{input:data,encoding:'utf8',
    timeout:5000,maxBuffer:16384,windowsHide:true});
  if(r.error||r.status!==0)return {status:'error',codes:['LOCAL_CHECK_EXECUTION_ERROR']};
  let output;
  try{output=JSON.parse(r.stdout);}catch{return {status:'error',codes:['LOCAL_CHECK_EXECUTION_ERROR']};}
  if(!['pass','fail','skipped'].includes(output?.status)||typeof output.code!=='string'||
    !/^[A-Z][A-Z0-9_]{0,63}$/.test(output.code))
    return {status:'error',codes:['LOCAL_CHECK_EXECUTION_ERROR']};
  return {status:output.status,codes:output.status==='pass'?[]:[output.code]};
}
function canonicalCheck(data,version){
  if(version!=='0.3.0')return {status:'skipped',codes:['UNSUPPORTED_CANONICAL_VERSION']};
  try{
    const found=validateRawDocument(data,{maxDiagnostics:MAX_FINDINGS,parserLimits:{maxInputBytes:MAX_BYTES}});
    const codes=[...new Set(found.filter(x=>x.severity==='error').map(x=>x.code))].sort();
    const bounded=codes.includes('FMT-RESOURCE-LIMIT');
    const errors=codes.filter(x=>x!=='FMT-RESOURCE-LIMIT');
    if(errors.length)return {status:'fail',codes:errors,truncated:bounded};
    if(bounded)return {status:'skipped',codes:['FMT-RESOURCE-LIMIT']};
    // Do not suppress warning-level findings.
    return {status:'pass',codes:[...new Set(found.filter(x=>x.severity==='warning').map(x=>x.code))].sort()};
  }catch{return {status:'error',codes:['LOCAL_CHECK_EXECUTION_ERROR']};}
}

export function executeLocalValidation({format,formatVersion,artifactBytes,createdAt=new Date().toISOString()}={}){
  const profile=localValidationProfile(format,formatVersion);
  if(!(artifactBytes instanceof Uint8Array)||artifactBytes.byteLength>MAX_BYTES)throw Error('RESOURCE_OR_INPUT_LIMIT');
  if(typeof createdAt!=='string'||!datePattern.test(createdAt)||!Number.isFinite(Date.parse(createdAt))||
    new Date(createdAt).toISOString()!==createdAt.replace(/Z$/,createdAt.includes('.')?'Z':'.000Z'))
    throw Error('INVALID_VALIDATION_TIMESTAMP');
  const actual=format==='omi'?canonicalCheck(artifactBytes,formatVersion):nativeCheck(artifactBytes,format);
  const expected=profile.manifest.checks[0],knownError=actual.status==='fail';
  const complete=['pass','fail'].includes(actual.status)&&!actual.truncated;
  const diagnostics=actual.codes.map((code,i)=>({id:'local-'+i,checkId:expected.id,checkVersion:expected.version,
    code,severity:knownError?'error':'warning',path:''}));
  const checks=[{...expected,status:actual.status,complete,truncated:Boolean(actual.truncated),knownError,
    diagnosticIds:diagnostics.map(d=>d.id)}];
  const exclusions=format==='omi'?
    ['Container payload integrity, runtime behavior and independent semantic equivalence not assessed.']:
    ['Full native standard and version conformance, active content safety, rendering and semantic equivalence not assessed.'];
  const report={profile:'urn:omi:profile:validation-report-review:0.1.0',
    id:'local-'+format+'-'+sha(artifactBytes),createdAt,manifest:profile.manifest,
    subject:{kind:'raw-file',representation:profile.representation,stateDigest:{algorithm:'sha256',
      value:sha(artifactBytes),canonicalization:'raw-file-bytes'}},
    checks,diagnostics,summary:summarizeValidation(checks,diagnostics),exclusions};
  return {report,profile};
}

function main(){
  if(process.argv.length!==5){console.error('USAGE');return 2;}
  let fd;
  try{
    const [, ,format,formatVersion,path]=process.argv;
    checkInput(format,formatVersion);
    fd=openSync(path,'r');
    const buffer=Buffer.alloc(MAX_BYTES+1);
    let offset=0;
    while(offset<buffer.length){
      const n=readSync(fd,buffer,offset,buffer.length-offset,null);
      if(!n)break;
      offset+=n;
    }
    const {report}=executeLocalValidation({format,formatVersion,artifactBytes:buffer.subarray(0,offset)});
    console.log(JSON.stringify(report));
    return report.summary.outcome==='invalid'?1:report.summary.outcome==='indeterminate'?3:0;
  }catch{console.error('LOCAL_VALIDATION_INPUT_UNAVAILABLE_OR_LIMIT');return 2;}
  finally{if(fd!==undefined)closeSync(fd);}
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href)process.exitCode=main();
