import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { reviewInlineEdit } from '../scripts/review-inline-edit.mjs';

const original = readFileSync(new URL('../static/examples/research-project/mechanics-1.json', import.meta.url));
const before = JSON.parse(original);
const selection = {
  projectId: before.projectId, resourceId: 'beam-set', resourceType: 'org.omi.mechanics',
  schemaVersion: '1', mediaType: 'application/json',
};
function edit(change = () => {}, scope = selection) {
  const next = structuredClone(before);
  next.resources[0].inline.cases[0].tables[2][0][2] = '-9';
  next.updatedAt = '2026-12-20T14:00:00Z';
  change(next);
  return reviewInlineEdit(original, Buffer.from(JSON.stringify(next)), scope);
}
test('REQ-PRJ-025/026: editing the beam retains a graph, opaque values and extensions', () => {
  assert.equal(edit().outcome, 'valid-within-scope');
  assert.deepEqual(JSON.parse(original), before);
});
test('REQ-PRJ-025: same names or resource IDs cannot select another project or schema', () => {
  for (const field of Object.keys(selection))
    assert.equal(edit(undefined, { ...selection, [field]: 'other' }).outcome, 'invalid');
  assert.equal(edit(x => x.resources.push(x.resources[0])).code, 'DUPLICATE_RESOURCE_ID');
});
test('REQ-PRJ-026: loss of an unrelated value, changed target metadata or stale time stops the edit', () => {
  for (const change of [
    x => x.resources.pop(), x => delete x.extensions, x => delete x.resources[0].extensions,
    x => x.resources[1].inline.title = 'changed', x => x.resources[2].inline.unrecognized.reverse(),
    x => x.resources[0].schemaVersion = '2', x => x.createdAt = '2025-01-01T00:00:00Z',
  ]) assert.equal(edit(change).code, 'UNRELATED_CHANGE');
  assert.equal(edit(x => x.updatedAt = '2021-01-01T00:00:00Z').code, 'TIME_REGRESSION');
  assert.equal(edit(x => x.updatedAt = '2026-12-20T14:00:00.00001Z').outcome, 'indeterminate');
  assert.equal(edit(x => x.version = '2').outcome, 'indeterminate');
});
