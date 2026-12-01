// Offline composition of the candidate structured-loss and registry contracts.
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';
import {parseBoundedContractJSON as parse} from './review-transformation-contract.mjs';
import {reviewStructuredTransformation} from './review-structured-transformation-loss.mjs';
import {negotiateContractBundle,reviewRegisteredLossCodes} from '../static/tools/diagnostic-registry-0.1.mjs';

const ajv=new Ajv2020({strict:true});
const load=name=>ajv.compile(JSON.parse(readFileSync(new URL('../static/schemas/omi-'+name+'-0.1.schema.json',import.meta.url),'utf8')));
const registrySchema=load('diagnostic-registry'),negotiationSchema=load('contract-negotiation');
const digest=v=>'sha256:'+createHash('sha256').update(v).digest('hex');
const bytes=v=>v instanceof Uint8Array&&v.byteLength<=1024*1024;
const invalid=codes=>({outcome:'invalid',coverage:'incomplete',evidenceStatus:'unverified',
  diagnostics:[...new Set(codes)].sort().map(code=>({code})),reportedSummary:null});

// trustedRegistryBytes must originate from an independently trusted caller
// source. Digest equality is not publisher authentication or signature checking.
export function reviewRegisteredTransformation(input={}){
  if(!input||typeof input!=='object'||!bytes(input.trustedRegistryBytes)||!bytes(input.contractNegotiationBytes))
    return invalid(['RESOURCE_OR_INPUT_LIMIT']);
  let registry,negotiation;
  try{
    registry=parse(input.trustedRegistryBytes);
    negotiation=parse(input.contractNegotiationBytes);
  }catch{return invalid(['INVALID_OR_AMBIGUOUS_JSON']);}
  if(!registrySchema(registry))return invalid(['REGISTRY_INVALID']);
  if(!negotiationSchema(negotiation))return invalid(['DIAGNOSTIC_CONTRACT_SCHEMA_INVALID']);
  const matched=negotiateContractBundle(registry,negotiation,digest(input.trustedRegistryBytes));
  if(matched.outcome!=='compatible-within-scope')return invalid(matched.diagnostics.map(d=>d.code));
  const result=reviewStructuredTransformation(input);
  const reviewCodes=new Set(registry.entries.filter(e=>e.kind==='review').map(e=>e.code));
  if(result.diagnostics.some(d=>!reviewCodes.has(d.code)))return invalid(['DIAGNOSTIC_CODE_UNREGISTERED']);
  if(result.outcome==='invalid')return result;
  const r=parse(input.resultBytes);
  const report=r.loss.state==='reported'?parse(input.lossReportBytes):{events:[]};
  const registered=reviewRegisteredLossCodes(registry,report,r.terminationCode);
  if(registered.outcome!=='valid-within-scope')return invalid(registered.diagnostics.map(d=>d.code));
  return result;
}
