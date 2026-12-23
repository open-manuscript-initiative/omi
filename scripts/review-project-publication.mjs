import { createHash } from 'node:crypto';
import { isDeepStrictEqual } from 'node:util';
import { parseUniqueJson } from './parse-unique-json.mjs';
import { reviewResearchProject } from './review-research-project.mjs';

export const profile = 'urn:omi:profile:project-metadata-publication-review:0.1.0';
const sourceLimit = 8 * 1024 * 1024;
const publicLimit = 64 * 1024;
const decisionLimit = 8 * 1024;
const fields = new Set(['title', 'description', 'language', 'keywords']);
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const digest = value => typeof value === 'string' && value.length === 64 && /^[a-f0-9]{64}$/.test(value);
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const exact = (value, names) => object(value) && Object.keys(value).length === names.length
  && names.every(key => Object.hasOwn(value, key));
const result = (outcome, code) => ({ outcome, code });
const invalid = code => result('invalid', code);
const unknown = code => result('indeterminate', code);

// A deliberately narrow, link-free metadata profile. These checks are not a
// credential detector or a substitute for inspecting the approved text.
const allowedText = (value, max) => typeof value === 'string' && value.trim().length > 0
  && Array.from(value).length <= max && !/[\u0000-\u001f\u007f]/u.test(value)
  && !/[:][\/]{2}|(?:^|\s)\/\/|\b(?:www\.|mailto:|file:|data:)/iu.test(value);
function allowedValue(field, value) {
  switch (field) {
    case 'title': return allowedText(value, 1000);
    case 'description': return allowedText(value, 4000);
    case 'language': return typeof value === 'string' && /^[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8}){0,7}$/.test(value);
    case 'keywords': return Array.isArray(value) && value.length > 0 && value.length <= 32
      && value.every(item => allowedText(item, 200));
    default: return false;
  }
}

/**
 * Detached review of an independently materialized metadata-only JSON output.
 * The caller must supply the current private project, proposed public bytes and
 * the independently obtained editorial decision. No publication or IO occurs.
 * The decision and source must not be copied to the public output or logs.
 */
export function reviewProjectPublication(sourceBytes, outputBytes, decisionBytes) {
  const inputs = [
    [sourceBytes, sourceLimit], [outputBytes, publicLimit], [decisionBytes, decisionLimit],
  ];
  if (inputs.some(([bytes]) => !(bytes instanceof Uint8Array))) return unknown('MISSING_INPUT');
  if (inputs.some(([bytes, limit]) => bytes.byteLength > limit)) return unknown('RESOURCE_LIMIT');
  let source, output, decision;
  try {
    [source, output, decision] = inputs.map(([bytes, maxInputBytes]) =>
      parseUniqueJson(bytes, { maxInputBytes, maxNestingDepth: 64 }));
  } catch (error) {
    const code = error.code ?? 'INVALID_JSON';
    return ['RESOURCE_LIMIT', 'UNSAFE_INTEGER'].includes(code) ? unknown(code) : invalid(code);
  }

  // This profile requires a completely validated inline package. An external
  // member is not fetched, followed, or interpreted (unavailable => indeterminate).
  const review = reviewResearchProject(sourceBytes);
  if (review.outcome !== 'valid-within-scope')
    return result(review.outcome, review.diagnostics[0].code);

  if (!exact(decision, ['profile', 'projectId', 'sourceSha256', 'outputSha256',
    'audience', 'disposition', 'fields'])
    || decision.profile !== profile || typeof decision.projectId !== 'string'
    || !digest(decision.sourceSha256) || !digest(decision.outputSha256))
    return invalid('INVALID_DECISION');
  if (decision.audience !== 'public' || decision.disposition !== 'approve')
    return invalid('PUBLICATION_NOT_APPROVED');
  if (decision.projectId !== source.projectId || decision.sourceSha256 !== hash(sourceBytes))
    return invalid('STALE_OR_DIFFERENT_SOURCE');
  if (decision.outputSha256 !== hash(outputBytes)) return invalid('OUTPUT_DIGEST_MISMATCH');

  if (!Array.isArray(decision.fields) || decision.fields.length === 0 || decision.fields.length > fields.size
    || new Set(decision.fields).size !== decision.fields.length
    || !decision.fields.every(field => fields.has(field)))
    return invalid('UNSUPPORTED_SELECTION');
  if (!exact(output, ['format', 'version', 'metadata']) || output.format !== 'omi-public-project-metadata'
    || output.version !== '0.1.0' || !exact(output.metadata, decision.fields))
    return invalid('UNREVIEWED_OUTPUT_FIELDS');

  for (const field of decision.fields) {
    if (!Object.hasOwn(source, field)) return invalid('SOURCE_FIELD_MISSING');
    if (!allowedValue(field, source[field]) || !allowedValue(field, output.metadata[field]))
      return invalid('UNSUPPORTED_PUBLIC_VALUE');
    if (!isDeepStrictEqual(source[field], output.metadata[field])) return invalid('PROJECTION_VALUE_MISMATCH');
  }
  return result('valid-within-scope', 'MATCH');
}

// Compare only after independently establishing the original decision. Names
// come from the fixed profile, never from untrusted object keys.
export function compareReviewedMetadata(source, approved, decision, candidate) {
  if (reviewProjectPublication(source, approved, decision).code !== 'MATCH') return unknown('BASELINE_NOT_VERIFIED');
  if (!(candidate instanceof Uint8Array) || candidate.byteLength > publicLimit) return unknown('CANDIDATE_RESOURCE_LIMIT');
  let file;
  try { file = parseUniqueJson(candidate, { maxInputBytes: publicLimit, maxNestingDepth: 64 }); }
  catch { return invalid('INVALID_CANDIDATE'); }
  const baseline = parseUniqueJson(approved, { maxInputBytes: publicLimit, maxNestingDepth: 64 });
  if (!exact(file, ['format', 'version', 'metadata']) || file.format !== baseline.format || file.version !== baseline.version ||
      !object(file.metadata) || !Object.keys(file.metadata).length ||
      !Object.entries(file.metadata).every(([name, value]) => allowedValue(name, value)))
    return invalid('INCOMPATIBLE_PUBLIC_PROJECTION');
  const added = [], removed = [], modified = [];
  for (const name of fields) {
    const before = Object.hasOwn(baseline.metadata, name), after = Object.hasOwn(file.metadata, name);
    if (!before && after) added.push(name);
    else if (before && !after) removed.push(name);
    else if (before && !isDeepStrictEqual(baseline.metadata[name], file.metadata[name])) modified.push(name);
  }
  return { outcome: 'compared-within-scope', code: 'PUBLIC_METADATA_COMPARISON',
    exactBytes: Buffer.from(approved).equals(candidate), approvalGranted: false, added, removed, modified };
}

// Called after the detached pair and current envelope pass review. Only
// fixed profile names leave this function, never the projected values.
export function metadataSourceImpact(project, decision, approved) {
  const values = {};
  for (const field of decision.fields) {
    if (!fields.has(field) || !Object.hasOwn(project, field) || !allowedValue(field, project[field])) return;
    values[field] = project[field];
  }
  const candidate = { format: 'omi-public-project-metadata', version: '0.1.0', metadata: values };
  if (Buffer.byteLength(JSON.stringify(candidate, null, 2)) > publicLimit) return;
  const modified = [...fields].filter(field => Object.hasOwn(values, field) &&
    !isDeepStrictEqual(approved.metadata[field], values[field]));
  return modified.length ? { kind: 'metadata', modified } : { kind: 'unchanged' };
}
