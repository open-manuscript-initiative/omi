import { createHash } from 'node:crypto';
import { parseUniqueJson } from './parse-unique-json-spans.mjs';
import { reviewInlineEdit } from './review-inline-edit.mjs';

const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const stop = (code, outcome = 'conflict') => ({ outcome, code });
const limit = 8 * 1024 * 1024;
const supported = new Map([
  ['org.omi.mechanics', '1'],
  ['org.omi.genealogy', 'omi-research-graph/1'],
]);

// Operate on UTF-16 offsets into the decoded text, never on reserialized values.
// Preserve the BOM, if any, outside the span offsets.
function snapshot(bytes) {
  const text = new TextDecoder('utf-8', { fatal: true }).decode(bytes);
  const spans = new Map();
  const project = parseUniqueJson(text, { maxInputBytes: limit, maxNestingDepth: 64 },
    (path, start, end) => {
      if (path === '/updatedAt' || /^\/resources\/\d+\/inline$/.test(path)) spans.set(path, [start, end]);
    });
  const bom = bytes[0] === 0xef && bytes[1] === 0xbb && bytes[2] === 0xbf ? '\uFEFF' : '';
  const token = path => text.slice(...spans.get(path));
  function replace(path, payload, time) {
    const edits = [[...spans.get(path), payload], [...spans.get('/updatedAt'), time]];
    let output = text;
    for (const [start, end, value] of edits.sort((a, b) => b[0] - a[0]))
      output = output.slice(0, start) + value + output.slice(end);
    return bom + output;
  }
  return { project, token, replace };
}

// Independent selections and the original digest come from the editing sessions.
// A proposed result is not a storage receipt. The caller must enforce ifMatch atomically.
export function reviewProjectConflict({ base, baseSha256, local, remote, revision, decision }) {
  if (typeof revision !== 'string' || !revision.trim() || revision.length > 256)
    return stop('REVISION_REQUIRED', 'indeterminate');
  if (![base, local?.bytes, remote?.bytes].every(bytes => bytes instanceof Uint8Array))
    return stop('SNAPSHOT_REQUIRED', 'indeterminate');
  if ([base, local.bytes, remote.bytes].some(bytes => bytes.byteLength > limit))
    return stop('RESOURCE_LIMIT', 'indeterminate');
  if (sha(base) !== baseSha256) return stop('BASE_MISMATCH', 'invalid');
  for (const side of [local, remote]) {
    const check = reviewInlineEdit(base, side.bytes, side.selection);
    if (check.outcome !== 'valid-within-scope') return check;
    const { resourceType, schemaVersion, mediaType } = side.selection;
    if (mediaType !== 'application/json' || supported.get(resourceType) !== schemaVersion)
      return stop('UNSUPPORTED_TARGET', 'indeterminate');
  }

  const original = snapshot(base);
  const left = snapshot(local.bytes);
  const right = snapshot(remote.bytes);
  function pathFor(side) {
    const index = original.project.resources.findIndex(r => r.resourceId === side.selection.resourceId);
    return '/resources/' + index + '/inline';
  }
  const a = pathFor(local);
  const b = pathFor(remote);
  // A parsed-value comparison alone could miss a rounded decimal in an opaque resource.
  for (const [side, path] of [[left, a], [right, b]]) {
    if (original.replace(path, 'null', 'null') !== side.replace(path, 'null', 'null'))
      return stop('UNREVIEWED_BYTES');
  }
  const keep = code => ({ outcome: 'unchanged', code });
  const localValue = left.token(a);
  const remoteValue = right.token(b);
  const divergent = a === b && localValue !== remoteValue &&
    localValue !== original.token(a) && remoteValue !== original.token(b);
  if (decision !== undefined && !divergent) return stop('DECISION_NOT_APPLICABLE', 'invalid');
  if (localValue === original.token(a)) return keep('NO_LOCAL_CHANGE');
  if (a === b && localValue === remoteValue) return keep('ALREADY_APPLIED');
  if (divergent) {
    const reviewId = sha(JSON.stringify([baseSha256, sha(local.bytes), sha(remote.bytes),
      revision, original.project.projectId, local.selection.resourceId]));
    if (decision === undefined) return { ...stop('DIVERGENT_PAYLOAD'), reviewId };
    if (decision?.reviewId !== reviewId || !['local', 'remote'].includes(decision?.choice))
      return stop('DECISION_MISMATCH', 'invalid');
    if (decision.choice === 'remote') return keep('REMOTE_SELECTED');
  }

  const later = Date.parse(left.project.updatedAt) > Date.parse(right.project.updatedAt) ? left : right;
  const bytes = Buffer.from(right.replace(a, localValue, later.token('/updatedAt')));
  const check = reviewInlineEdit(remote.bytes, bytes, local.selection);
  if (check.outcome !== 'valid-within-scope') return check;
  return {
    outcome: 'proposed', code: divergent ? 'LOCAL_SELECTED' : 'COMPATIBLE_EDITS',
    ifMatch: revision, remoteSha256: sha(remote.bytes), bytes,
  };
}
