// Bounded reference review for OMI-SPEC-320@0.2.0 and @0.3.0.
// Does not alter the published wire schemas, approve a migration or write files.
import {createHash} from 'node:crypto';
import {parseUniqueJson} from './parse-unique-json-spans.mjs';
import {validateDocument} from './validate-file-format-compatibility.mjs';
const versions=new Map(['0.2.0','0.3.0'].map(v=>[v,'https://openmanuscript.org/schemas/omi-manuscript-'+v.slice(0,3)+'.schema.json']));
const knownProfiles=new Set(['core-snapshot','history-exchange','lossless-round-trip']);
const limit=2*1024*1024;
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const failure=(outcome,code)=>({outcome,code});
function inspect(raw){
 if(!(raw instanceof Uint8Array))return {result:failure('invalid','BYTE_INPUT_REQUIRED')};
 if(raw.byteLength>limit)return {result:failure('indeterminate','RESOURCE_LIMIT')};
 let text;
 try{text=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(raw);}catch{return {result:failure('invalid','INVALID_UTF8')};}
 const bom=text.startsWith('\uFEFF');
 if(bom)text=text.slice(1);
 const spans=new Map();let doc;
 try{doc=parseUniqueJson(text,{maxInputBytes:limit},(path,start,end)=>{
  if(['','/schema','/omi/version'].includes(path))spans.set(path,[start,end]);
 });}catch(e){return {result:failure(e.code==='RESOURCE_LIMIT'?'indeterminate':'invalid',e.code??'INVALID_JSON')};}
 if(!doc||typeof doc!=='object'||Array.isArray(doc)||doc.omi?.format!=='manuscript'||typeof doc.omi?.version!=='string')return {result:failure('invalid','FORMAT_ENVELOPE_INVALID')};
 const version=doc.omi.version;
 if(!versions.has(version))return {result:failure('quarantine','UNSUPPORTED_FORMAT_VERSION')};
 if(doc.schema!==versions.get(version))return {result:failure('invalid','SCHEMA_VERSION_MISMATCH')};
 const ds=validateDocument(doc,{formatVersion:version});
 // Never echo diagnostic messages, arbitrary pointer keys or related IDs.
 const codes=[...new Set(ds.map(d=>d.code))].sort();
 if(ds.some(d=>d.severity==='error'))return {result:{outcome:codes.includes('FMT-RESOURCE-LIMIT')?'indeterminate':'invalid',code:'FORMAT_VALIDATION_FAILED',diagnosticCodes:codes}};
 if(doc.omi.profiles.some(p=>!knownProfiles.has(p)))return {result:failure('quarantine','UNSUPPORTED_DECLARED_PROFILE')};
 return {result:{outcome:'valid-within-scope',formatVersion:version,warnings:bom?['UTF8_BOM_RECOVERY']:[]},text,doc,spans,bom};
}
export const inspectManuscriptVersion=raw=>inspect(raw).result;
function hasVisual(doc){
 const sections=[...doc.sections];
 while(sections.length){
  const s=sections.pop();sections.push(...(s.children??[]));
  const blocks=[...s.blocks];
  while(blocks.length){const b=blocks.pop();if(Object.hasOwn(b,'visual'))return true;blocks.push(...(b.children??[]));}
 }
 return false;
}
// The caller must independently determine that there are no legacy source assertions
// requiring conversion and retain the exact original before exposing any candidate.
export function prepareMigrationCandidate(raw,options={}){
 const x=inspect(raw);if(x.result.outcome!=='valid-within-scope')return x.result;
 if(x.result.formatVersion!=='0.2.0')return failure('quarantine','MIGRATION_ROUTE_UNSUPPORTED');
 if(x.bom)return failure('quarantine','BOM_REQUIRES_EXPLICIT_RECOVERY');
 if(Object.hasOwn(x.doc,'sourceAttributions')||hasVisual(x.doc))return failure('quarantine','NEW_FIELD_SEMANTICS_REQUIRE_REVIEW');
 if(options.noSourceAttributionConversionRequired!==true)return failure('quarantine','SOURCE_ATTRIBUTION_REVIEW_REQUIRED');
 const time=options.migratedAt;
 if(typeof time!=='string'||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/.test(time)||!Number.isFinite(Date.parse(time))||new Date(time).toISOString()!==time.replace('Z','.000Z'))return failure('invalid','MIGRATION_TIME_REQUIRED');
 const [schemaStart,schemaEnd]=x.spans.get('/schema'),[versionStart,versionEnd]=x.spans.get('/omi/version'),[,rootEnd]=x.spans.get('');
 // Change only the two envelope value tokens and insert a known-empty collection.
 // All other original UTF-8 text, including numeric lexemes and opaque fields, survives.
 const patches=[[schemaStart,schemaEnd,JSON.stringify(versions.get('0.3.0'))],[versionStart,versionEnd,'"0.3.0"'],[rootEnd-1,rootEnd-1,',"sourceAttributions":[]']];
 let candidate=x.text;
 for(const [start,end,replacement] of patches.sort((a,b)=>b[0]-a[0]))candidate=candidate.slice(0,start)+replacement+candidate.slice(end);
 const target=Buffer.from(candidate,'utf8'),y=inspect(target);
 if(y.result.outcome!=='valid-within-scope'||y.result.formatVersion!=='0.3.0')return failure(y.result.outcome==='indeterminate'?'indeterminate':'quarantine','TARGET_VALIDATION_FAILED');
 const record={sourceFormatVersion:'0.2.0',targetFormatVersion:'0.3.0',tool:{name:'OMI bounded migration candidate',version:'0.1.0'},migratedAt:time,sourceDigest:{algorithm:'sha256',scope:'exact-input-bytes',value:hash(raw)},targetDigest:{algorithm:'sha256',scope:'exact-candidate-bytes',value:hash(target)},steps:['replace-schema-uri','replace-format-version','add-reviewed-empty-source-attributions'],warnings:['CANDIDATE_ONLY','FULL_SEMANTIC_EQUIVALENCE_UNVERIFIED'],losses:[],extensionsPreserved:Object.keys(x.doc.extensions??{}),validation:{source:x.result,target:y.result},equivalence:'unverified',losslessClaim:false};
 return {outcome:'candidate',candidate,record};
}
