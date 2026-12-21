import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { isDeepStrictEqual } from 'node:util';
import { limitedFile } from './read-limited-file.mjs';
import { parseUniqueJson } from './parse-unique-json.mjs';
import { reviewResearchProject } from './review-research-project.mjs';

const reader = fileURLToPath(new URL('read-project-members.py', import.meta.url));
const limit = 16 * 1024 * 1024;
const invalid = code => ({ outcome: 'invalid', code });
const unknown = code => ({ outcome: 'indeterminate', code });
const digest = data => createHash('sha256').update(data).digest('hex');

// Experimental project profile. Reuse ZIP framing only, never infer a manuscript.
export function reviewProjectArchive(bytes) {
  if (!(bytes instanceof Uint8Array)) throw new TypeError('Expected archive bytes');
  if (bytes.length > limit) return unknown('RESOURCE_LIMIT');
  const data = Buffer.from(bytes);
  const child = spawnSync('python3', ['-I', '-B', reader], {
    input: data, timeout: 15000, maxBuffer: 24 * 1024 * 1024,
  });
  if (child.error || child.status !== 0) return unknown('READER_UNAVAILABLE');
  const unpacked = JSON.parse(child.stdout);
  if (!unpacked.entries) return unpacked;
  const members = new Map(unpacked.entries.map(([path, value]) => [path, Buffer.from(value, 'base64')]));
  const envelope = members.get('project.json');
  members.delete('project.json');
  const result = reviewResearchProject(envelope, members);
  const problem = result.diagnostics.find(d => d.code !== 'MEMBER_UNAVAILABLE');
  if (problem) return { outcome: result.outcome, code: problem.code };

  // With the full directory in hand, a missing member is a known omission.
  const project = parseUniqueJson(envelope, { maxInputBytes: 8 * 1024 * 1024, maxNestingDepth: 64 });
  const paths = new Set(project.resources.filter(r => Object.hasOwn(r, 'path')).map(r => r.path));
  if (paths.has('project.json')) return invalid('ENVELOPE_AS_RESOURCE');
  for (const path of paths) if (!members.has(path)) return invalid('MEMBER_MISSING');
  for (const path of members.keys()) if (!paths.has(path)) return invalid('UNDECLARED_MEMBER');
  return {
    outcome: 'valid-within-scope', code: 'PROJECT_ARCHIVE_VERIFIED',
    identity: { projectId: project.projectId, resourceIds: project.resources.map(r => r.resourceId) },
    sizeBytes: data.length, sha256: digest(data),
  };
}

// The caller retains the original review separately from the adapter's receipt
// and the returned bytes. This check is intentionally confined to a local write.
export function reviewLocalRestore(original, receiptBytes, restoredBytes) {
  if (original?.outcome !== 'valid-within-scope' || original.code !== 'PROJECT_ARCHIVE_VERIFIED')
    return unknown('ORIGINAL_NOT_VERIFIED');
  if (receiptBytes == null) return unknown('RECEIPT_UNAVAILABLE');
  if (!(receiptBytes instanceof Uint8Array)) throw new TypeError('Expected receipt bytes');
  if (receiptBytes.length > 64 * 1024) return unknown('RESOURCE_LIMIT');
  let receipt;
  try {
    receipt = parseUniqueJson(receiptBytes, { maxNestingDepth: 4 });
  } catch {
    return invalid('RECEIPT_INVALID');
  }
  const expected = {
    profile: 'urn:omi:profile:local-project-receipt:0.1.0',
    placement: 'local', sizeBytes: original.sizeBytes, sha256: original.sha256,
  };
  if (!isDeepStrictEqual(receipt, expected)) return invalid('RECEIPT_MISMATCH');
  const restored = reviewProjectArchive(restoredBytes);
  if (restored.outcome !== 'valid-within-scope') return restored;
  if (!isDeepStrictEqual(restored.identity, original.identity)) return invalid('IDENTITY_MISMATCH');
  if (restored.sizeBytes !== expected.sizeBytes || restored.sha256 !== expected.sha256)
    return invalid('REVISION_MISMATCH');
  return { outcome: 'valid-within-scope', code: 'LOCAL_READBACK_VERIFIED' };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2);
  if (![1, 3].includes(args.length)) throw new Error('Expected ORIGINAL.zip [RECEIPT.json RESTORED.zip]');
  let result;
  try {
    const original = reviewProjectArchive(await limitedFile(args[0], limit));
    result = args.length === 1 || original.outcome !== 'valid-within-scope' ? original :
      reviewLocalRestore(original, await limitedFile(args[1], 65536), await limitedFile(args[2], limit));
  } catch (error) {
    if (error.message === 'INPUT_LIMIT') result = unknown('RESOURCE_LIMIT');
    else if (error.code === 'ENOENT') result = unknown('INPUT_UNAVAILABLE');
    else throw error;
  }
  console.log(JSON.stringify(result, null, 2));
  if (result.outcome !== 'valid-within-scope') process.exitCode = 1;
}
