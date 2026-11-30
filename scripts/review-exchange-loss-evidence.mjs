// Offline reference verifier. Inventory completeness and producer/authority
// identities are externally attested, not independently authenticated here.
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';
import {validateExchangeReview} from '../static/tools/exchange-review-0.1.mjs';

const loadSchema=name=>JSON.parse(readFileSync(new URL('../static/schemas/'+name,import.meta.url),'utf8'));
const ajv=new Ajv2020({strict:true});
const reviewSchema=ajv.compile(loadSchema('omi-exchange-review-0.1.schema.json'));
const evidenceSchema=ajv.compile(loadSchema('omi-exchange-loss-evidence-0.1.schema.json'));
const dispositions=new Set(['omitted','opaque','policy-excluded']);
const MAX_ARTIFACT=4*1024*1024, MAX_JSON=1024*1024;
const sha=bytes=>'sha256:'+createHash('sha256').update(bytes).digest('hex');
const bytes=(v,max)=>v instanceof Uint8Array && v.byteLength<=max;
const parse=v=>JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(v));

export function reviewLossEvidence({reviewBytes,evidenceBytes,sourceBytes,targetBytes,opaquePayloads=new Map()}={}) {
  const fail=code=>({outcome:'invalid',coverage:'incomplete',claims:[],diagnostics:[code]});
  if (!bytes(reviewBytes,MAX_JSON)||!bytes(evidenceBytes,MAX_JSON)||
      !bytes(sourceBytes,MAX_ARTIFACT)||!bytes(targetBytes,MAX_ARTIFACT)) return fail('RESOURCE_OR_INPUT_LIMIT');
  if (!(opaquePayloads instanceof Map)||opaquePayloads.size>128) return fail('OPAQUE_INPUT_LIMIT');
  let total=0;
  for (const [digest,payload] of opaquePayloads) {
    if (typeof digest!=='string'||!bytes(payload,MAX_ARTIFACT)) return fail('OPAQUE_INPUT_LIMIT');
    total+=payload.byteLength;
    if (total>MAX_ARTIFACT) return fail('OPAQUE_INPUT_LIMIT');
    if (sha(payload)!==digest) return fail('OPAQUE_DIGEST_MISMATCH');
  }
  let review,manifest;
  try { review=parse(reviewBytes);manifest=parse(evidenceBytes); }
  catch { return fail('INVALID_JSON'); }
  if (!reviewSchema(review)||!evidenceSchema(manifest)) return fail('SCHEMA_INVALID');
  if (validateExchangeReview(review).outcome!=='valid-within-scope') return fail('EXCHANGE_REVIEW_INVALID');
  if (manifest.reviewDigest!==sha(reviewBytes)||manifest.sourceDigest!==sha(sourceBytes)||
      manifest.targetDigest!==sha(targetBytes)||manifest.sourceDigest!==review.source.digest||
      manifest.targetDigest!==review.target.digest) return fail('ARTIFACT_BINDING_MISMATCH');

  const scopes=new Map();
  for (const scope of manifest.scopes) {
    if (scopes.has(scope.feature)) return fail('DUPLICATE_FEATURE_SCOPE');
    const source=new Map(scope.source.map(row=>[row.id,row]));
    const target=new Map(scope.target.map(row=>[row.id,row]));
    if (source.size!==scope.source.length||target.size!==scope.target.length) return fail('DUPLICATE_INVENTORY_ID');
    scopes.set(scope.feature,{scope,source,target});
  }

  const mapped=new Set(review.identityMap.map(row=>row.sourceId));
  const indices=new Set(), claimed=new Set(), usedPayloads=new Set(), claims=[];
  for (const claim of manifest.claims) {
    const index=claim.diagnosticIndex, diagnostic=review.diagnostics[index];
    if (indices.has(index)) return fail('DUPLICATE_DIAGNOSTIC_CLAIM');
    indices.add(index);
    if (!diagnostic||diagnostic.disposition!==claim.disposition||
        diagnostic.sourceLocator!==claim.sourceId) return fail('CLAIM_DIAGNOSTIC_MISMATCH');
    const key=JSON.stringify([diagnostic.feature,claim.sourceId]);
    if (claimed.has(key)) return fail('CONFLICTING_DISPOSITION');
    claimed.add(key);
    const inventory=scopes.get(diagnostic.feature);
    if (!inventory) return fail('MISSING_FEATURE_SCOPE');
    const {scope,source,target}=inventory;
    if (!scope.sourceComplete||!scope.targetComplete) return fail('INCOMPLETE_INVENTORY');
    if (scope.sourceProducer===scope.targetProducer) return fail('INDEPENDENT_PRODUCER_IDS_REQUIRED');
    const input=source.get(claim.sourceId),output=target.get(claim.sourceId);
    if (!input) return fail('SOURCE_OBJECT_NOT_ATTESTED');
    if (claim.disposition==='opaque') {
      if (claim.policyDecision!==undefined) return fail('UNEXPECTED_POLICY_DECISION');
      if (!output||output.storage!=='opaque'||output.digest!==input.digest) return fail('OPAQUE_INVENTORY_MISMATCH');
      if (!opaquePayloads.has(input.digest)) return fail('OPAQUE_PAYLOAD_MISSING');
      usedPayloads.add(input.digest);
    } else {
      if (output||mapped.has(claim.sourceId)) return fail('ABSENCE_CONTRADICTED');
      if (claim.disposition==='policy-excluded') {
        const decision=claim.policyDecision;
        if (!decision||decision.feature!==diagnostic.feature||decision.sourceId!==claim.sourceId||
            review.policy.authorization!=='granted'||review.policy.privateData!=='excluded') return fail('POLICY_EXCLUSION_UNSUPPORTED');
      } else if (claim.policyDecision!==undefined) return fail('UNEXPECTED_POLICY_DECISION');
    }
    claims.push({diagnosticIndex:index,disposition:claim.disposition,
      outcome:'consistent-with-attested-evidence',
      bytePayloadChecked:claim.disposition==='opaque'});
  }
  for (const [i,d] of review.diagnostics.entries()) {
    if (dispositions.has(d.disposition)&&!indices.has(i)) return fail('MISSING_DIAGNOSTIC_EVIDENCE');
  }
  if (usedPayloads.size!==opaquePayloads.size) return fail('UNREFERENCED_OPAQUE_PAYLOAD');
  return {outcome:'indeterminate',coverage:'incomplete',claims,
    diagnostics:['INVENTORY_COMPLETENESS_NOT_INDEPENDENTLY_VERIFIED',
      'PRODUCER_AND_AUTHORITY_NOT_AUTHENTICATED','NO_CONVERTER_CONFORMANCE_CLAIM']};
}
