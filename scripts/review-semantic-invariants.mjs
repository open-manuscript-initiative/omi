// Candidate SPEC-340 §13.68. Compare bounded observations, never infer
// artifact semantics solely from a producer-supplied snapshot.
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';
import {parseBoundedContractJSON as parse} from './review-transformation-contract.mjs';
import {compareExchangeSnapshots} from '../static/tools/exchange-semantic-comparison-0.1.mjs';

const ajv=new Ajv2020({strict:true});
const load=name=>ajv.compile(JSON.parse(readFileSync(new URL('../static/schemas/omi-'+name+'-0.1.schema.json',import.meta.url),'utf8')));
const catalogSchema=load('semantic-invariant-catalog'),policySchema=load('semantic-invariant-policy'),
  evidenceSchema=load('semantic-invariant-evidence'),snapshotSchema=load('exchange-semantic-snapshot');
const catalogBytes=readFileSync(new URL('../static/examples/omi-exchange/0.1.0/semantic-invariant-catalog.json',import.meta.url));
const sha=v=>'sha256:'+createHash('sha256').update(v).digest('hex');
const bytes=(v,max)=>v instanceof Uint8Array&&v.byteLength<=max;
const catalog=parse(catalogBytes);
const inventory=new Map(catalog.invariants.map(i=>[i.id,i]));
const classes=new Map(catalog.classes.map(i=>[i.id,i.required]));
const checked=new Set(['block-identity-order','text','hierarchy','language']);
const invalid=code=>({outcome:'invalid',coverage:'incomplete',evidenceStatus:'unverified',invariants:[],diagnostics:[{code}]});

export function getInvariantCatalogDigest(){return sha(catalogBytes);}
export function validateInvariantPolicy(policy){
  if(!catalogSchema(catalog)||inventory.size!==catalog.invariants.length||classes.size!==catalog.classes.length)
    return invalid('INVALID_INVARIANT_INVENTORY');
  if(!policySchema(policy))return invalid('CONTRACT_SCHEMA_INVALID');
  if(policy.catalogDigest!==getInvariantCatalogDigest())return invalid('MAPPING_DIGEST_MISMATCH');
  const required=new Set(policy.required.map(i=>i.id));
  const all=[...policy.required,...policy.optional,...policy.excluded];
  if(new Set(all.map(i=>i.id)).size!==all.length||all.length!==inventory.size)
    return invalid('INVALID_INVARIANT_INVENTORY');
  if(all.some(i=>!inventory.has(i.id)))return invalid('UNKNOWN_INVARIANT');
  if(classes.get(policy.class).some(id=>!required.has(id)))return invalid('REQUIRED_INVARIANT_UNAVAILABLE');
  if([...policy.required,...policy.optional].some(i=>!inventory.get(i.id).normalizations.includes(i.normalization)))
    return invalid('UNDECLARED_NORMALIZATION');
  if(policy.class==='preservation-round-trip'&&policy.comparison==='source-target')
    return invalid('ROUTE_MISMATCH');
  if(policy.comparison==='source-target'&&[...policy.required,...policy.optional].some(i=>i.id==='binary-equivalence'))
    return invalid('ROUTE_MISMATCH');
  return {outcome:'valid-within-scope',diagnostics:[]};
}

export function reviewSemanticInvariants(input={}){
  if(!input||typeof input!=='object')return invalid('INPUT_REQUIRED');
  const {policyBytes,evidenceBytes,sourceBytes,returnedBytes,sourceSnapshotBytes,returnedSnapshotBytes}=input;
  if(![policyBytes,evidenceBytes,sourceSnapshotBytes,returnedSnapshotBytes].every(v=>bytes(v,1024*1024))||
    ![sourceBytes,returnedBytes].every(v=>bytes(v,4*1024*1024)))return invalid('RESOURCE_OR_INPUT_LIMIT');
  let policy,manifest,a,b;
  try{policy=parse(policyBytes);manifest=parse(evidenceBytes);a=parse(sourceSnapshotBytes);b=parse(returnedSnapshotBytes);}
  catch{return invalid('INVALID_OR_AMBIGUOUS_JSON');}
  const reviewed=validateInvariantPolicy(policy);
  if(reviewed.outcome!=='valid-within-scope')return reviewed;
  if(!evidenceSchema(manifest)||!snapshotSchema(a)||!snapshotSchema(b))return invalid('CONTRACT_SCHEMA_INVALID');
  if(manifest.catalogDigest!==policy.catalogDigest||manifest.policyDigest!==sha(policyBytes))
    return invalid('REQUEST_BINDING_MISMATCH');
  if(manifest.source.artifactDigest!==sha(sourceBytes)||manifest.source.snapshotDigest!==sha(sourceSnapshotBytes))
    return invalid('SOURCE_BINDING_MISMATCH');
  if(manifest.returned.artifactDigest!==sha(returnedBytes)||manifest.returned.snapshotDigest!==sha(returnedSnapshotBytes))
    return invalid('OUTPUT_BINDING_MISMATCH');
  if(manifest.source.producerId===manifest.returned.producerId)return invalid('INCOMPLETE_EVIDENCE_COVERAGE');
  if(policy.comparison!=='source-target'&&manifest.source.format!==manifest.returned.format)
    return invalid('ROUTE_MISMATCH');
  if(policy.comparison==='canonical-returned'&&manifest.source.format!=='omi')return invalid('ROUTE_MISMATCH');
  const comparisons=new Map();
  for(const normalization of ['exact','unicode-nfc']){
    const c=compareExchangeSnapshots(a,b,{normalization});
    if(c.diagnostics.length)return invalid('INCOMPLETE_EVIDENCE_COVERAGE');
    comparisons.set(normalization,new Map(c.invariants.map(i=>[i.id,i.outcome])));
  }
  const invariants=[];
  for(const scope of ['required','optional']){
    for(const entry of policy[scope]){
      let outcome='indeterminate',method='unavailable';
      if(checked.has(entry.id)){
        outcome=comparisons.get(entry.normalization).get(entry.id)??'indeterminate';
        method='bound-snapshot-observation';
      }else if(entry.id==='binary-equivalence'&&policy.comparison!=='source-target'){
        outcome=sourceBytes.byteLength===returnedBytes.byteLength&&
          Buffer.from(sourceBytes).equals(Buffer.from(returnedBytes))?'pass':'fail';
        method='raw-byte-comparison';
      }
      invariants.push({id:entry.id,scope,normalization:entry.normalization,outcome,method});
    }
  }
  const required=invariants.filter(i=>i.scope==='required');
  const requiredOutcome=required.some(i=>i.outcome==='fail')?'fail':
    required.some(i=>i.outcome==='indeterminate')?'indeterminate':'pass';
  // A snapshot match is an observation, not an independently established
  // semantic pass. Never promote the overall outcome on matching claims.
  return {outcome:invariants.some(i=>i.outcome==='fail')?'fail':'indeterminate',
    coverage:'incomplete',evidenceStatus:'unverified',requiredObservationOutcome:requiredOutcome,
    invariants,excluded:policy.excluded.map(i=>({id:i.id,reason:i.reason})),
    diagnostics:[{code:'ARTIFACT_BINDINGS_CONSISTENT'},
      {code:'DECLARATIONS_AND_EVIDENCE_NOT_INDEPENDENTLY_VERIFIED'},
      {code:'NO_COMMIT_AUTHORIZATION'}]};
}
