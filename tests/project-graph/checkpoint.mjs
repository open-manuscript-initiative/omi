import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { applyEdits, changeDecision, checkpointLimits, resumeCheckpoint, saveCheckpoint }
  from '../../scripts/graph-review-checkpoint.mjs';
import { reviewGraphItems } from '../../scripts/review-graph-conflict.mjs';
import { reviewCaseCoverage } from '../../scripts/review-case-coverage.mjs';
import { collectRequirementInventory } from '../../scripts/spec-requirement-inventory.mjs';
import { sha } from '../project-concurrency/store.mjs';
import { loadStudio } from './load-studio.mjs';
import pin from './studio.json' with { type: 'json' };

assert.equal(process.platform, 'linux');
assert.match(process.version, /^v24\./);
const studio = await loadStudio(process.argv[2]);
const read = file => readFileSync(new URL(file, import.meta.url));
const encode = value => Buffer.from(JSON.stringify(value));
const fixture = '../../static/examples/research-project/0.1.json';
const project = JSON.parse(read(fixture));
const { resourceId, resourceType, schemaVersion, mediaType, inline } = project.resources[0];
const selection = { projectId: project.projectId, resourceId, resourceType, schemaVersion, mediaType };
inline.nodes.push({ ...studio.newGraphNode('private-person-id'), label: 'Ágnes',
  alternateNames: ['A', 'B', 'C'], notes: 'private-note', source: 'private-source' });
const base = encode(project);
function side(label, variant, other) {
  const snapshot = structuredClone(project);
  Object.assign(snapshot.resources[0].inline.nodes[0], { label, alternateNames: ['A', variant, 'C'], ...other });
  snapshot.updatedAt = '2026-12-20T08:00:00Z';
  return { selection, bytes: encode(snapshot) };
}
const local = side('Private name', 'Anita', { birthPlace: 'Pest' });
const remote = side('Other name', 'Anna', { deathPlace: 'Buda' });
const request = { base, baseSha256: sha(base), revision: 'provider-revision-1', local, remote };
function context(patch = {}, sourceLines = false) {
  const verdict = reviewGraphItems({ ...request, ...patch }, studio, { sourceLines });
  assert.equal(verdict.code, 'ITEM_CHOICE_REQUIRED');
  return { reviewId: verdict.reviewId, conflicts: verdict.conflicts, sourceLines };
}
const review = context();
assert.equal(review.conflicts.length, 2);
const blank = (n = 2) => ({ choices: Array(n).fill(null), cursor: 0, past: [], future: [] });
function act(state, index, choice) {
  const action = changeDecision(state.choices, index, choice);
  applyEdits(state.choices, action, false);
  state.cursor = index;
  state.past.push(action);
  state.future = [];
}
function undo(state) {
  const action = state.past.pop();
  applyEdits(state.choices, action, true);
  state.future.push(action);
  state.cursor = action.cursor;
}
const state = blank();
act(state, 0, 'local');
act(state, 1, 'remote');
act(state, 0, 'reset');
undo(state);
undo(state);
const bytes = Buffer.from(saveCheckpoint(review, state));
const cases = [];
const add = (id, number, run) => cases.push({ id, requirement: 'REQ-PRJ-' + number, run });
const restore = (ctx = review, data = bytes) => resumeCheckpoint(ctx, data);
const mutate = (edit, recompute = true) => {
  const file = JSON.parse(bytes);
  edit(file);
  // Compute an independent checksum so semantic tests reach the replay checks.
  if (recompute) file.checksum = sha(encode([file.format, file.version, file.reviewId, file.sourceLines,
    file.slots, file.actions, file.position, file.cursor]));
  return encode(file);
};
add('partial-and-redo', '014', () => assert.deepEqual(restore(), state));
add('reset-then-undo', '014', () => {
  const copy = restore();
  while (copy.future.length) {
    const action = copy.future.pop();
    applyEdits(copy.choices, action, false);
    copy.past.push(action);
  }
  assert.deepEqual(copy.choices, [null, null]);
  undo(copy);
  assert.deepEqual(copy.choices, ['local', 'remote']);
});
add('edit-after-undo', '014', () => {
  const copy = restore();
  act(copy, 1, 'local');
  assert.deepEqual(restore(review, saveCheckpoint(review, copy)), copy);
  assert.deepEqual(copy.future, []);
});
add('stable-item-identities', '025', () => {
  const reversed = { ...review, conflicts: [...review.conflicts].reverse() };
  const copy = restore(reversed);
  assert.deepEqual(copy.choices, [null, 'local']);
  assert.equal(copy.cursor, 0);
  assert.deepEqual(restore(review, saveCheckpoint(reversed, copy)), state);
});
add('no-raw-project-data', '022', () => {
  const raw = bytes.toString();
  for (const token of ['Private name', 'Other name', 'Ágnes', 'Anita', 'private-person-id', 'private-note',
    'private-source', 'alternateNames', request.revision, project.projectId, resourceId])
    assert(!raw.includes(token), token);
  assert.deepEqual(Object.keys(restore()).sort(), ['choices', 'cursor', 'future', 'past']);
});
add('revalidate-before-proposing', '026', () => {
  const copy = restore();
  const resolve = () => reviewGraphItems({ ...request, decision: { reviewId: review.reviewId,
    choices: review.conflicts.map((c, i) => ({ ...c, choice: copy.choices[i] })) } }, studio);
  assert.equal(resolve().code, 'DECISION_MISMATCH');
  act(copy, 1, 'remote');
  const result = resolve();
  assert.equal(result.outcome, 'proposed');
  assert.equal(result.ifMatch, request.revision);
  assert.equal(result.remoteSha256, sha(remote.bytes));
  const reopened = studio.parseResearchProjectFile(result.bytes.toString());
  const node = reopened.resources[0].inline.nodes[0];
  assert.equal(node.label, 'Private name');
  assert.deepEqual(node.alternateNames, ['A', 'Anna', 'C']);
  assert.equal(node.birthPlace, 'Pest');
  assert.equal(node.deathPlace, 'Buda');
  assert.deepEqual(reopened.resources[1], project.resources[1]);
});
for (const [id, patch] of [
  ['new-revision-same-bytes', { revision: 'provider-revision-2' }],
  ['swapped-candidates', { local: remote, remote: local }],
  ['changed-local', { local: side('Replacement', 'Anita') }],
  ['changed-remote', { remote: side('Replacement', 'Anna') }],
]) add(id, '014', () => assert.throws(() => restore(context(patch)), /REVIEW_MISMATCH/));
add('changed-source-mode', '014', () => assert.throws(() => restore(context({}, true)), /SOURCE_MODE_MISMATCH/));
add('changed-base', '014', () => {
  const changed = Buffer.from(base.toString().replace('Ágnes', 'Changed'));
  assert.throws(() => restore(context({ base: changed, baseSha256: sha(changed) })), /REVIEW_MISMATCH/);
});
add('changed-field-path', '025', () => {
  const other = structuredClone(review);
  other.conflicts[1].fields = ['alternateNames', '2'];
  assert.throws(() => restore(other), /CONFLICT_MISMATCH/);
});
for (const [name, edit, code = /INVALID_CHECKPOINT/] of [
  ['unknown-version', f => { f.version = '9'; }],
  ['invalid-choice', f => { f.actions[0][1] = 'overwrite'; }],
  ['duplicate-slot', f => { f.slots[0] = f.slots[1]; }, /CONFLICT_MISMATCH/],
  ['missing-slot', f => f.slots.pop(), /CONFLICT_MISMATCH/],
  ['foreign-slot', f => { f.slots[0][0] = '0'.repeat(64); }, /CONFLICT_MISMATCH/],
  ['bad-undo-boundary', f => { f.position = 8; }],
  ['missing-cursor', f => { f.cursor = 3; }],
  ['future-out-of-range', f => { f.actions[2][0] = 3; }],
  ['redo-no-op', f => { f.actions[1] = [0, 'local']; }],
  ['empty-reset', f => { f.actions[0] = [0, 'reset']; }],
  ['excess-history', f => { f.actions = Array(1025).fill([0, 'local']); }],
  ['unexpected-property', f => { f.notes = 'extra'; }, { code: 'RESOURCE_LIMIT' }],
]) add(name, '015', () => assert.throws(() => restore(review, mutate(edit)), code));
add('damaged', '015', () => assert.throws(() =>
  restore(review, mutate(f => { f.actions[0][1] = 'remote'; }, false)), /CHECKPOINT_DAMAGED/));
add('duplicate-json-key', '015', () => assert.throws(() =>
  restore(review, Buffer.from('{"version":"0.1.0",' + bytes.toString().slice(1))), { code: 'DUPLICATE_KEY' }));
add('invalid-utf8', '015', () => assert.throws(() => restore(review, Buffer.from([255])), { code: 'INVALID_UTF8' }));
add('truncated', '015', () => assert.throws(() => restore(review, bytes.subarray(0, -2)), { code: 'INVALID_JSON' }));
add('input-limit', '016', () => assert.throws(() =>
  restore(review, Buffer.alloc(checkpointLimits.bytes + 1)), /CHECKPOINT_LIMIT/));
add('maximum-window-and-folded-decisions', '016', () => {
  const copy = blank(checkpointLimits.slots);
  copy.choices[1] = 'remote';
  const conflicts = copy.choices.map((_, i) => ({ ...review.conflicts[0], id: String(i) }));
  const many = { ...review, conflicts };
  for (let i = 0; i < checkpointLimits.actions; i++) act(copy, 0, i % 2 ? 'remote' : 'local');
  const checkpoint = saveCheckpoint(many, copy);
  assert(checkpoint.length <= checkpointLimits.bytes);
  const resumed = restore(many, checkpoint);
  while (resumed.past.length) undo(resumed);
  assert.equal(resumed.choices[0], null);
  assert.equal(resumed.choices[1], 'remote');
  assert.throws(() => restore({ ...many, conflicts: [...conflicts, review.conflicts[1]] }, checkpoint), /CHECKPOINT_LIMIT/);
});

const inventory = await collectRequirementInventory();
const model = inventory.find(m => m.identifier === 'OMI-SPEC-360');
const profile = 'urn:omi:profile:case-coverage-review:0.2.0';
const scope = { module: resourceType, schemaVersion, operation: 'resume-graph-review',
  role: 'project-consumer', environment: 'node24-linux-studio-graph', placement: 'local', evidence: 'synthetic' };
const sources = Object.fromEntries([
  'checkpoint.mjs', 'studio.json', 'load-studio.mjs', fixture, '../project-concurrency/store.mjs',
  '../../scripts/graph-review-checkpoint.mjs', '../../scripts/graph-checkpoint-schema.mjs',
  '../../scripts/review-graph-conflict.mjs', '../../scripts/merge-graph-items.mjs',
  '../../scripts/merge-graph-fields.mjs', '../../scripts/review-project-conflict.mjs',
  '../../scripts/review-inline-edit.mjs', '../../scripts/review-research-project.mjs',
  '../../scripts/parse-unique-json.mjs', '../../scripts/parse-unique-json-spans.mjs',
  '../../static/schemas/graph-review-checkpoint-0.1.schema.json', '../../static/schemas/research-project-0.1.schema.json',
].map(path => [path, sha(read(path))]));
const build = 'graph-checkpoint-' + sha(encode(sources));
const plan = { profile, specification: model.identifier, version: model.version, sourceSha256: model.sourceSha256,
  scope, role: scope.role, sources, studio: pin.commit, baseSha256: sha(base),
  cases: cases.map(({ id, requirement }) => ({ id, requirement })) };
const results = [];
for (const item of cases) {
  try {
    item.run();
    results.push({ caseId: item.id, status: 'pass' });
  } catch (error) {
    console.error(item.id, error);
    process.exitCode = 1;
    results.push({ caseId: item.id, status: error instanceof assert.AssertionError ? 'fail' : 'error' });
  }
}
const run = { profile, scope, build, planSha256: sha(encode(plan)), results };
const report = reviewCaseCoverage(inventory, encode(plan), encode(run), build, scope);
console.log(JSON.stringify({ format: 'omi-graph-review-checkpoint-assessment', version: '0.1.0',
  completeConformance: false, planText: JSON.stringify(plan), run, report }, null, 2));
