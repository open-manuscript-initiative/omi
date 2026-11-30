// Offline bridge between the pinned SPEC-180 and SPEC-340 report profiles.
// A trusted expected manifest is supplied independently by the caller.
// The bridge checks binding and reported results; it does not execute validators.
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import {validateExchangeReview} from '../static/tools/exchange-review-0.1.mjs';
import {validateReviewReport,reviewReportFreshness} from '../static/tools/validation-report-review-0.1.mjs';

const ajv=new Ajv2020({strict:true});addFormats(ajv);
const schema=name=>JSON.parse(readFileSync(new URL('../static/schemas/'+name,import.meta.url),'utf8'));
const exchangeSchema=ajv.compile(schema('omi-exchange-review-0.1.schema.json'));
const validationSchema=ajv.compile(schema('omi-validation-report-0.1.schema.json'));
const manifestSchema=ajv.compile(schema('omi-validation-report-0.1.schema.json').properties.manifest);
const MAX_JSON=1024*1024,MAX_ARTIFACT=4*1024*1024;
const sha=v=>createHash('sha256').update(v).digest('hex');
const digest=v=>'sha256:'+sha(v);
const bytes=(v,max)=>v instanceof Uint8Array&&v.byteLength<=max;
const parse=v=>JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(v));

export function reviewExchangeValidation({exchangeBytes,validationBytes,targetBytes,expectedManifest,expectedRepresentation}={}) {
  const fail=code=>({outcome:'invalid',coverage:'incomplete',validationOutcome:'unverified',diagnostics:[code]});
  const unknown=code=>({outcome:'indeterminate',coverage:'incomplete',validationOutcome:'unverified',diagnostics:[code]});
  if (!bytes(exchangeBytes,MAX_JSON)||!bytes(targetBytes,MAX_ARTIFACT)) return fail('RESOURCE_OR_INPUT_LIMIT');
  let exchange,report;
  try {exchange=parse(exchangeBytes);}catch{return fail('INVALID_JSON');}
  if (!exchangeSchema(exchange)||validateExchangeReview(exchange).outcome!=='valid-within-scope') return fail('EXCHANGE_REVIEW_INVALID');
  if (exchange.target.digest!==digest(targetBytes)) return fail('TARGET_DIGEST_MISMATCH');
  const completed=['completed','completed-with-loss'].includes(exchange.status);
  if (exchange.validation.outcome==='not-run') {
    if (validationBytes!==undefined||exchange.validation.evidenceDigest!==undefined) return fail('UNEXPECTED_VALIDATION_EVIDENCE');
    return completed?fail('COMPLETION_REQUIRES_VALIDATION'):unknown('VALIDATION_NOT_RUN');
  }
  if (validationBytes===undefined) return unknown('VALIDATION_EVIDENCE_UNAVAILABLE');
  if (!bytes(validationBytes,MAX_JSON)) return fail('RESOURCE_OR_INPUT_LIMIT');
  if (exchange.validation.evidenceDigest!==digest(validationBytes)) return fail('VALIDATION_REPORT_DIGEST_MISMATCH');
  try {report=parse(validationBytes);}catch{return fail('INVALID_JSON');}
  if (!validationSchema(report)) return fail('VALIDATION_SCHEMA_INVALID');
  if (!expectedManifest||expectedRepresentation===undefined) return unknown('TRUSTED_PROFILE_UNAVAILABLE');
  if (!manifestSchema(expectedManifest)||typeof expectedRepresentation!=='string'||
      expectedRepresentation.length>512||!expectedRepresentation.trim()) return fail('TRUSTED_PROFILE_INVALID');
  const consistency=validateReviewReport(report,expectedManifest);
  if (consistency.outcome!=='valid-within-scope') return fail('VALIDATION_REPORT_INCONSISTENT');
  // Only raw target bytes are supported. A semantic-state canonicalization
  // cannot be substituted for an independently computed raw digest.
  const current={kind:'raw-file',representation:expectedRepresentation,
    stateDigest:{algorithm:'sha256',value:sha(targetBytes),canonicalization:'raw-file-bytes'}};
  if (report.subject.kind!=='raw-file'||report.subject.manuscriptId!==undefined||
      report.subject.headRevisionId!==undefined||report.subject.evidenceDigest!==undefined)
    return fail('UNSUPPORTED_SUBJECT_BINDING');
  if (reviewReportFreshness(report,expectedManifest,current,expectedManifest)!=='current') return fail('STALE_OR_WRONG_TARGET_VALIDATION');
  const actual=report.summary.outcome;
  if (actual==='indeterminate') return fail('INDETERMINATE_VALIDATION_CLAIM');
  if (exchange.validation.outcome!==(actual==='valid'?'pass':'fail')) return fail('VALIDATION_OUTCOME_MISMATCH');
  if (actual==='valid'&&(!report.summary.complete||report.checks.some(c=>c.status!=='pass'||!c.complete||c.truncated)))
    return fail('INCOMPLETE_VALIDATION_CLAIM');
  if (completed&&actual!=='valid') return fail('COMPLETION_REQUIRES_VALIDATION');
  return {outcome:'indeterminate',coverage:'incomplete',validationOutcome:actual==='valid'?'reported-pass':'reported-fail',
    reportDigest:digest(validationBytes),targetDigest:digest(targetBytes),
    diagnostics:['REPORT_BINDING_CONSISTENT','VALIDATOR_EXECUTION_NOT_INDEPENDENTLY_VERIFIED',
      'SEMANTIC_INVARIANTS_NOT_VERIFIED','NO_CONVERTER_CONFORMANCE_CLAIM']};
}
