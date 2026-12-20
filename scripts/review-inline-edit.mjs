import { isDeepStrictEqual } from 'node:util';
import { parseUniqueJson } from './parse-unique-json.mjs';
import { reviewResearchProject } from './review-research-project.mjs';

// Compare parsed JSON values, never mutate an active project or follow member paths.
export function reviewInlineEdit(beforeBytes, afterBytes, selection) {
  const limits = { maxInputBytes: 8 * 1024 * 1024, maxNestingDepth: 64 };
  const snapshots = [beforeBytes, afterBytes];
  const reviews = snapshots.map(bytes => reviewResearchProject(bytes));
  for (const outcome of ['invalid', 'indeterminate']) {
    const problem = reviews.find(review => review.outcome === outcome);
    if (problem) return { outcome, code: problem.diagnostics[0].code };
  }
  const invalid = code => ({ outcome: 'invalid', code });
  const [before, after] = snapshots.map(bytes => parseUniqueJson(bytes, limits));
  if (before.projectId !== selection?.projectId || after.projectId !== before.projectId)
    return invalid('PROJECT_MISMATCH');
  const index = before.resources.findIndex(r => r.resourceId === selection.resourceId);
  const target = before.resources[index];
  if (!target || !['resourceType', 'schemaVersion', 'mediaType'].every(k => target[k] === selection[k]))
    return invalid('TARGET_MISMATCH');
  const time = [before.createdAt, before.updatedAt, after.updatedAt].map(Date.parse);
  // This narrow comparator supports UTC instants with millisecond precision.
  if (!time.every(Number.isFinite) || ![before.createdAt, before.updatedAt, after.updatedAt]
    .every(value => /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,3})?Z$/.test(value)))
    return { outcome: 'indeterminate', code: 'UNSUPPORTED_TIME' };
  if (time[1] < time[0] || time[2] < time[1]) return invalid('TIME_REGRESSION');
  const replacement = after.resources[index];
  if (!replacement || replacement.resourceId !== target.resourceId)
    return invalid('TARGET_MISMATCH');
  const expected = { ...before, updatedAt: after.updatedAt, resources: before.resources.slice() };
  expected.resources[index] = { ...target, inline: replacement.inline };
  if (!isDeepStrictEqual(expected, after)) return invalid('UNRELATED_CHANGE');
  return { outcome: 'valid-within-scope' };
}
