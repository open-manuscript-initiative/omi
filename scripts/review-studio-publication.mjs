import { createHash } from 'node:crypto';
import { constants, closeSync, fstatSync, openSync, readSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { reviewResearchProject } from './review-research-project.mjs';
import { parseUniqueJson } from './parse-unique-json.mjs';
import { profile as metadata, reviewProjectPublication, metadataSourceImpact, compareReviewedMetadata } from './review-project-publication.mjs';
import { profile as resource, reviewProjectResourcePublication, graphSourceImpact, readPublicationInput, resultSourceImpact, compareReviewedGraph, compareReviewedProjectResourcePublication } from './review-project-resource-publication.mjs';

const sourceLimit = 8 * 1024 * 1024;
const fingerprintLimit = 256;
const decisionLimit = 128 * 1024;
const publicLimit = 256 * 1024;
const privateLimit = 2 * (sourceLimit + decisionLimit) + 1024;
const unknown = code => ({ outcome: 'indeterminate', code });
const invalid = code => ({ outcome: 'invalid', code });

// Read only the detached pair. Never resolve a path from the project or
// serialize either inner document again. Preserve numeric spellings and hashes.
export function reviewStudioPublication(output, evidence, candidate = undefined, keyColumns = undefined) {
  return reviewInputs(output, evidence, candidate, keyColumns);
}

// A third, independently supplied private snapshot is mandatory in this
// mode. Never fall back to checking the historical pair if it is missing.
export function checkCurrentStudioSource(output, evidence, currentSource) {
  if (!(currentSource instanceof Uint8Array)) return unknown('MISSING_CURRENT_SOURCE');
  if (currentSource.byteLength > sourceLimit) return unknown('RESOURCE_LIMIT');
  return reviewInputs(output, evidence, undefined, undefined, { source: currentSource });
}

// A separate mode prevents a compact fingerprint from being mistaken for
// the stronger check against an independently supplied complete snapshot.
export function checkStudioSourceFingerprint(output, evidence, fingerprint) {
  if (!(fingerprint instanceof Uint8Array)) return unknown('MISSING_SOURCE_FINGERPRINT');
  if (fingerprint.byteLength > fingerprintLimit) return unknown('RESOURCE_LIMIT');
  return reviewInputs(output, evidence, undefined, undefined, { fingerprint });
}

function fingerprintBytes(sourceBytes, sourceSha256) {
  return Buffer.from(JSON.stringify({
    format: 'omi-private-source-fingerprint', version: '0.1.0', sourceBytes, sourceSha256,
  }));
}

// Parse only after exact comparison has failed. Never relax the byte check
// or put any part of the untrusted file into diagnostics.
function fingerprintReason(fingerprint, expectedLength) {
  try {
    const value = parseUniqueJson(fingerprint, { maxInputBytes: fingerprintLimit, maxNestingDepth: 2, maxObjectMembers: 4 });
    if (!value || typeof value !== 'object' || Array.isArray(value) || Object.keys(value).length !== 4 ||
        value.format !== 'omi-private-source-fingerprint' || value.version !== '0.1.0' ||
        !Number.isInteger(value.sourceBytes) || value.sourceBytes < 1 || value.sourceBytes > sourceLimit ||
        typeof value.sourceSha256 !== 'string' || !/^[a-f0-9]{64}$/.test(value.sourceSha256)) return 'INVALID_FINGERPRINT';
    if (!fingerprintBytes(value.sourceBytes, value.sourceSha256).equals(fingerprint)) return 'NONCANONICAL_FINGERPRINT';
    return value.sourceBytes !== expectedLength ? 'SOURCE_LENGTH_DIFFERS' : 'SOURCE_DIGEST_DIFFERS';
  } catch { return 'INVALID_FINGERPRINT'; }
}

function fingerprintMismatch(sourceBytes, sourceSha256, fingerprint) {
  if (fingerprintBytes(sourceBytes, sourceSha256).equals(fingerprint)) return;
  return { ...invalid('SOURCE_FINGERPRINT_MISMATCH'), reason: fingerprintReason(fingerprint, sourceBytes) };
}

// Check a standalone private project snapshot without a publication pair.
// Never interpret the fingerprint as a project, approval or signed assertion.
export function checkSourceFingerprint(source, fingerprint) {
  if (!(source instanceof Uint8Array)) return unknown('MISSING_CURRENT_SOURCE');
  if (!(fingerprint instanceof Uint8Array)) return unknown('MISSING_SOURCE_FINGERPRINT');
  if (source.byteLength > sourceLimit || fingerprint.byteLength > fingerprintLimit) return unknown('RESOURCE_LIMIT');
  const review = reviewResearchProject(source);
  if (review.outcome !== 'valid-within-scope')
    return { outcome: review.outcome, code: review.diagnostics[0].code };
  const digest = createHash('sha256').update(source).digest('hex');
  const mismatch = fingerprintMismatch(source.byteLength, digest, fingerprint);
  if (mismatch) return mismatch;
  return { outcome: 'valid-within-scope', code: 'SOURCE_ONLY_FINGERPRINT_MATCH',
    publicationChecked: false, approvalGranted: false };
}

// Impact is a comparison only. Never rewrite a decision for a new revision.
export function compareStudioSourceImpact(output, evidence, currentSource) {
  if (!(currentSource instanceof Uint8Array)) return unknown('MISSING_CURRENT_SOURCE');
  if (currentSource.byteLength > sourceLimit) return unknown('RESOURCE_LIMIT');
  return reviewInputs(output, evidence, undefined, undefined, { impact: currentSource });
}

function sourceImpact(source, output, decision, current) {
  const review = reviewResearchProject(current);
  if (review.outcome !== 'valid-within-scope') return { outcome: review.outcome, code: review.diagnostics[0].code };
  let impact;
  if (decision.profile === resource && decision.selection.kind === 'result-table') {
    const next = readPublicationInput(current, 'source');
    if (next.value.projectId !== decision.projectId) return invalid('DIFFERENT_PROJECT');
    impact = resultSourceImpact(source, decision, readPublicationInput(output, 'output'), next);
  } else {
    const project = parseUniqueJson(current, { maxInputBytes: sourceLimit, maxNestingDepth: 64 });
    if (project.projectId !== decision.projectId) return invalid('DIFFERENT_PROJECT');
    const approved = parseUniqueJson(output, { maxInputBytes: publicLimit, maxNestingDepth: 64 });
    impact = decision.profile === metadata
      ? metadataSourceImpact(project, decision, approved)
      : graphSourceImpact(project, decision, approved);
  }
  if (!impact) return unknown('SELECTION_UNAVAILABLE');
  return { outcome: 'compared-within-scope', code: 'SOURCE_IMPACT', sourceChanged: !source.equals(current),
    impact, approvalGranted: false };
}

function reviewInputs(output, evidence, candidate, keyColumns, current) {
  if (!(output instanceof Uint8Array) || !(evidence instanceof Uint8Array)) return unknown('MISSING_INPUT');
  if (output.byteLength > publicLimit || evidence.byteLength > privateLimit) return unknown('RESOURCE_LIMIT');
  try {
    const text = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(evidence);
    const record = parseUniqueJson(text, { maxInputBytes: privateLimit, maxNestingDepth: 2,
      maxObjectMembers: 4, maxStringLength: sourceLimit });
    if (!record || typeof record !== 'object' || Array.isArray(record) || Object.keys(record).length !== 4
        || record.format !== 'omi-private-publication-review' || record.version !== '0.1.0'
        || typeof record.sourceText !== 'string' || typeof record.decisionText !== 'string')
      return invalid('INVALID_EVIDENCE');
    const source = Buffer.from(record.sourceText, 'utf8');
    const decision = Buffer.from(record.decisionText, 'utf8');
    if (source.length > sourceLimit || decision.length > decisionLimit) return unknown('RESOURCE_LIMIT');
    const parsed = parseUniqueJson(decision, { maxInputBytes: decisionLimit, maxNestingDepth: 64 });
    if (candidate !== undefined) {
      if (parsed?.profile === metadata && keyColumns === undefined)
        return compareReviewedMetadata(source, output, decision, candidate);
      if (parsed?.profile === resource && parsed.selection?.kind === 'graph' && keyColumns === undefined)
        return compareReviewedGraph(source, output, decision, candidate);
      if (parsed?.profile !== resource) return invalid('UNSUPPORTED_COMPARISON');
      return compareReviewedProjectResourcePublication(source, output, decision, candidate, keyColumns);
    }
    const review = parsed?.profile === metadata ? reviewProjectPublication(source, output, decision)
      : parsed?.profile === resource ? reviewProjectResourcePublication(source, output, decision)
        : invalid('UNSUPPORTED_PROFILE');
    if (!current || review.code !== 'MATCH') return review;
    if (current.impact) return sourceImpact(source, output, parsed, current.impact);
    if (current.fingerprint) {
      // Both reviewers already recomputed and checked sourceSha256 over
      // these source bytes. Compare the entire compact wire representation.
      const mismatch = fingerprintMismatch(source.byteLength, parsed.sourceSha256, current.fingerprint);
      if (mismatch) return mismatch;
      return { outcome: 'valid-within-scope', code: 'SOURCE_FINGERPRINT_MATCH', approvalGranted: false };
    }
    // Exact equality also binds omitted fields and extensions. The verified
    // snapshot is already validated, so the third file need not be parsed.
    if (!source.equals(current.source)) return invalid('CURRENT_SOURCE_MISMATCH');
    return { outcome: 'valid-within-scope', code: 'CURRENT_SOURCE_MATCH', approvalGranted: false };
  } catch (error) {
    return error.code === 'RESOURCE_LIMIT' ? unknown('RESOURCE_LIMIT') : invalid('INVALID_EVIDENCE');
  }
}

// Only regular files. Cap reads even when a file changes after the size check.
function readBounded(path, limit) {
  const fd = openSync(path, constants.O_RDONLY | constants.O_NONBLOCK);
  try {
    const stat = fstatSync(fd);
    if (!stat.isFile()) throw Error();
    if (stat.size > limit) return;
    const bytes = Buffer.alloc(stat.size + 1);
    let used = 0;
    while (used < bytes.length) {
      const count = readSync(fd, bytes, used, bytes.length - used, null);
      if (!count) break;
      used += count;
    }
    if (used !== stat.size) throw Error();
    return bytes.subarray(0, used);
  } finally { closeSync(fd); }
}

function run(args) {
  try {
    if (args[0] === '--check-source-fingerprint') {
      if (args.length !== 3) return unknown('EXPECTED_SOURCE_AND_FINGERPRINT_FILES');
      const source = readBounded(args[1], sourceLimit);
      const file = readBounded(args[2], fingerprintLimit);
      return source && file ? checkSourceFingerprint(source, file) : unknown('RESOURCE_LIMIT');
    }
    const comparison = args[0] === '--compare';
    const impact = args[0] === '--source-impact';
    const current = impact || args[0] === '--check-current';
    const fingerprint = args[0] === '--check-fingerprint';
    if (fingerprint && args.length !== 4) return unknown('EXPECTED_PUBLIC_PRIVATE_AND_FINGERPRINT_FILES');
    if (current && args.length !== 4) return unknown('EXPECTED_PUBLIC_PRIVATE_AND_CURRENT_FILES');
    if (!current && !fingerprint && (comparison ? ![4, 5].includes(args.length) : args.length !== 2))
      return unknown('EXPECTED_PUBLIC_AND_PRIVATE_FILES');
    const paths = comparison || current || fingerprint ? args.slice(1) : args;
    const output = readBounded(paths[0], publicLimit);
    const evidence = readBounded(paths[1], privateLimit);
    if (!output || !evidence) return unknown('RESOURCE_LIMIT');
    if (fingerprint) {
      const file = readBounded(paths[2], fingerprintLimit);
      return file ? checkStudioSourceFingerprint(output, evidence, file) : unknown('RESOURCE_LIMIT');
    }
    if (current) {
      const snapshot = readBounded(paths[2], sourceLimit);
      if (!snapshot) return unknown('RESOURCE_LIMIT');
      return impact ? compareStudioSourceImpact(output, evidence, snapshot) : checkCurrentStudioSource(output, evidence, snapshot);
    }
    if (!comparison) return reviewStudioPublication(output, evidence);
    if (paths[3] !== undefined && !/^\d+(,\d+)*$/.test(paths[3])) return invalid('INVALID_KEY_COLUMNS');
    const candidate = readBounded(paths[2], publicLimit);
    return candidate ? reviewStudioPublication(output, evidence, candidate, paths[3]?.split(',').map(Number)) : unknown('RESOURCE_LIMIT');
  } catch {
    // No filenames, input text, hashes or exception messages in logs.
    return unknown('INPUT_UNAVAILABLE');
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const result = run(process.argv.slice(2));
  console.log(JSON.stringify(result));
  process.exitCode = ['valid-within-scope', 'compared-within-scope'].includes(result.outcome) ? 0 : result.outcome === 'invalid' ? 1 : 2;
}
