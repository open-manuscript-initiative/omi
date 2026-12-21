import test from 'node:test';
import assert from 'node:assert/strict';
import { saveCheckpoint, resumeCheckpoint } from '../../scripts/graph-review-checkpoint.mjs';
import { compareDecisions, takeDecisions, groupDecisions, takeGroup, previousAnswers, recoverDecisions } from '../../scripts/reconcile-graph-decisions.mjs';

const context = n => ({ reviewId: 'e'.repeat(64), sourceLines: false,
  conflicts: Array.from({ length: n }, (_, i) => ({ group: 'nodes', id: String(i), fields: ['label'], reason: 'edit-edit' })) });

test('all pairs of two decisions and all selection subsets obey explicit opt-in', () => {
  const values = [null, 'local', 'remote'];
  const pairs = values.flatMap(a => values.map(b => [a, b]));
  for (const choices of pairs) for (const incoming of pairs) {
    const { available, disputed, agreed, retained } = compareDecisions(choices, incoming);
    assert.deepEqual(available, [0, 1].filter(i => !choices[i] && incoming[i]));
    assert.deepEqual(disputed, [0, 1].filter(i => choices[i] && incoming[i] && incoming[i] !== choices[i]));
    assert.equal(agreed, choices.filter((v, i) => v && incoming[i] === v).length);
    assert.equal(retained, choices.filter((v, i) => v && !incoming[i]).length);
    for (const selection of [[], [0], [1], [1, 0]]) {
      const current = { choices, past: [], cursor: 0, future: [] };
      const take = () => takeDecisions(current, incoming, new Set(selection));
      if (!selection.length || selection.some(i => !incoming[i] || incoming[i] === choices[i])) {
        assert.throws(take);
        continue;
      }
      const result = take();
      assert.deepEqual(result.choices, choices.map((v, i) => selection.includes(i) ? incoming[i] : v));
      assert.equal(result.past.length, selection.length);
      assert.deepEqual(resumeCheckpoint(context(2), saveCheckpoint(context(2), result)), result);
    }
  }
});

test('restore by key, ignore foreign reset and redo, branch local history without mutating either input', () => {
  const ctx = context(3);
  const local = takeDecisions({ choices: [null, null, null], past: [] }, ['local', null, 'remote'], new Set([0, 2]));
  local.future.push({ cursor: 0, choice: 'reset', edits: [] });
  const peer = takeDecisions({ choices: [null, null, null], past: [] }, [null, 'remote', 'remote'], new Set([1, 2]));
  peer.future.push({ cursor: 1, choice: 'reset', edits: [] });
  const external = resumeCheckpoint(ctx, saveCheckpoint({ ...ctx, conflicts: ctx.conflicts.toReversed() }, peer));
  const saved = structuredClone([local, external]);
  const result = takeDecisions(local, external.choices, new Set([1]));
  assert.deepEqual(result.choices, ['local', 'remote', 'remote']);
  assert.deepEqual(result.future, []);
  assert.deepEqual(result.past.slice(0, -1), local.past);
  assert.deepEqual([local, external], saved);
});

test('retain exactly the undo window and reject oversized or mismatched proposals atomically', () => {
  const ctx = context(1025), incoming = Array(1025).fill('local');
  const indices = new Set(incoming.keys());
  const current = takeDecisions({ choices: Array(1025).fill(null), past: [] }, incoming, new Set([1024]));
  incoming[1024] = 'remote';
  assert.throws(() => takeDecisions(current, incoming, indices), /CHECKPOINT_LIMIT/);
  indices.delete(1024);
  const result = takeDecisions(current, incoming, indices);
  assert.equal(result.past.length, 1024);
  assert.equal(result.choices[1024], 'local');
  assert.deepEqual(resumeCheckpoint(ctx, saveCheckpoint(ctx, result)), result);
  assert.throws(() => compareDecisions(['local'], []));
  assert.throws(() => compareDecisions(['reset'], [null]));
  assert.throws(() => takeDecisions(current, incoming, new Set([1025])));
});

test('only explicit unanimity on open slots permits batch selection across 2–8 files', () => {
  const values = [null, 'local', 'remote'];
  for (const active of values) for (const a of values) for (const b of values) for (const c of values) {
    const current = { choices: [active], past: [], future: [] };
    const vectors = [[a], [b], [c]];
    const { manual, unanimous } = groupDecisions([active], vectors);
    const all = !active && a && a === b && b === c;
    assert.deepEqual([...unanimous], all ? [[0, a]] : []);
    assert.deepEqual(manual, !all && [a, b, c].some(v => v && v !== active) ? [0] : []);
    assert.deepEqual(groupDecisions([active], vectors.toReversed()), { manual, unanimous });
    for (const side of values) {
      const take = () => takeGroup(current, vectors, new Map([[0, side]]));
      if (!side || side === active || ![a, b, c].includes(side)) assert.throws(take);
      else assert.deepEqual(take().choices, [side]);
    }
    assert.deepEqual(current, { choices: [active], past: [], future: [] });
  }
  assert.equal(groupDecisions([null], Array(8).fill(['remote'])).unanimous.get(0), 'remote');
  for (const bad of [[], [[null]], Array(9).fill(['local']), [[null], []], [['local'], ['reset']]])
    assert.throws(() => groupDecisions([null], bad));
});

test('one unsupported selection invalidates the batch and keeps local redo', () => {
  const current = { choices: [null, null], past: [], future: [{ cursor: 0 }] };
  const old = structuredClone(current);
  const vectors = [['local', null], ['remote', 'local']];
  assert.throws(() => takeGroup(current, vectors, new Map([[0, 'local'], [1, 'remote']])));
  assert.deepEqual(current, old);
  const result = takeGroup(current, vectors, new Map([[1, 'local'], [0, 'remote']]));
  assert.deepEqual(result.past.map(a => a.cursor), [0, 1]);
  assert.deepEqual(result.future, []);
  assert.deepEqual(current, old);
});

test('refresh matches all three values, path, group, ID and reason, including absent values', () => {
  const item = { group: 'nodes', id: 'a', fields: ['source', '1'], reason: 'delete-edit',
    values: ['A', undefined, 'B'] };
  const sibling = { ...item, id: 'b' };
  const original = [item, sibling];
  const next = [sibling, { ...item, id: 'new' }, item];
  assert.deepEqual(previousAnswers(original, next, ['local', 'remote']),
    { choices: ['remote', null, 'local'], eligible: 2, excluded: 0 });
  for (const change of [{ id: 'x' }, { group: 'edges' }, { fields: ['source', '2'] },
    { reason: 'edit-edit' }, { values: ['x', undefined, 'B'] }, { values: ['A', null, 'B'] },
    { values: ['A', undefined, 'C'] }]) {
    assert.deepEqual(previousAnswers(original, [{ ...item, ...change }], ['local', null]),
      { choices: [null], eligible: 0, excluded: 1 });
  }
  assert.throws(() => previousAnswers([item, item], next, [null, null]), /CONFLICT_MISMATCH/);
  assert.throws(() => previousAnswers(original, [item, item], [null, null]), /CONFLICT_MISMATCH/);
  assert.throws(() => previousAnswers(original, next, ['reset', null]), /INVALID_CHECKPOINT/);
  assert.throws(() => previousAnswers(original, next, []), /CHECKPOINT_LIMIT/);
  assert.throws(() => previousAnswers(original, Array(4097).fill(item), [null, null]), /CHECKPOINT_LIMIT/);
});

test('recovery validates the entire earlier set, deduplicates questions and ignores inactive answers', () => {
  const prior = context(3);
  const old = prior.conflicts.map(c => ({ ...c, values: ['A', 'B', 'C'] }));
  const current = {
    refresh: () => ({ context: prior, cards: old }),
    cards: [old[2], { ...old[1], values: ['A', 'B', 'D'] }, old[0]],
  };
  const state = { cursor: 0, choices: ['local', 'remote', null], past: [],
    future: [{ cursor: 2, choice: 'local', edits: [] }] };
  const first = saveCheckpoint(prior, state);
  const second = saveCheckpoint({ ...prior, conflicts: prior.conflicts.toReversed() },
    { ...state, choices: ['remote', null, 'local'], future: [] });
  assert.deepEqual(recoverDecisions(current, null, [first, second]),
    { vectors: [[null, null, 'local'], ['remote', null, 'local']], eligible: 2, excluded: 1 });
  assert.equal(recoverDecisions(current, null, Array(8).fill(first)).eligible, 1);
  const foreign = saveCheckpoint({ ...prior, reviewId: 'b'.repeat(64) }, state);
  assert.throws(() => recoverDecisions(current, null, [first, foreign]), /REVIEW_MISMATCH/);
  assert.throws(() => recoverDecisions(current, null, [first, new Uint8Array(524289)]), /CHECKPOINT_LIMIT/);
  for (const files of [[], Array(9).fill(first)])
    assert.throws(() => recoverDecisions(current, null, files), /FILE_COUNT/);
});
