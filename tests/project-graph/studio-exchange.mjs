// Run from a trusted Studio checkout with its test loader. See reconciliation.md.
// This optional integration test runs Studio's adapter and OMI's independent
// item reviewer over the same three project exports, in both source modes.
import { reviewLinkedReceipt } from '../../scripts/review-linked-project-receipt.mjs';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
import * as ref from '../../scripts/graph-review-checkpoint.mjs';
import { compareDecisions, takeDecisions, groupDecisions, takeGroup, previousAnswers, recoverDecisions } from '../../scripts/reconcile-graph-decisions.mjs';
import { reviewGraphItems } from '../../scripts/review-graph-conflict.mjs';
import { conflictValue } from './visual/conflict-value.mjs';
import { loadStudio } from './load-studio.mjs';
const root = pathToFileURL(resolve('src/modules/genealogy') + '/');
const moduleAt = (file) => import(new URL(file, root).href);
const C = await moduleAt('graphMergeCheckpoint.ts');
const { previousAnswers: studioPrevious, recoverDecisions: studioRecover, comparisonCopy } = await moduleAt('refreshGraphReview.ts');
const { reviewGraphMerge } = await moduleAt('mergeResearchGraph.ts');
const { createGraphWorkspace, newGraphNode } = await moduleAt('model.ts');
const { createResearchProjectFile } = await moduleAt('projectFile.ts');
const studio = await loadStudio('.');
const w = createGraphWorkspace();
w.title = 'Csere';
w.projectId = 'urn:example:decisions';
w.nodes = [{ ...newGraphNode('a'), label: 'Alap', source: '1\n2\n3' }];
const base = createResearchProjectFile(w, '2026-12-21T11:00:00Z');
base.resources[0].resourceId = 'urn:example:graph';
const local = structuredClone(base);
const remote = structuredClone(base);
Object.assign(local.resources[0].inline.nodes[0], { label: 'A', source: '1\n3' });
Object.assign(remote.resources[0].inline.nodes[0], { label: 'B', source: '1\nK\n3' });
const sha = (bytes) => createHash('sha256').update(bytes).digest('hex');
const [x, y, z] = [base, local, remote].map((p) => Buffer.from(JSON.stringify(p, null, 2)));
const { resourceId, resourceType, schemaVersion, mediaType } = base.resources[0];
const selection = { projectId: base.projectId, resourceId, resourceType, schemaVersion, mediaType };
let groupPass = 0, groupBlocked = 0;
let refreshed = 0, refreshFiles = 0, recovered = 0, exported = 0;
const copy = new File([comparisonCopy(remote)], 'old.json');
assert.deepEqual(Buffer.from(await copy.arrayBuffer()), z);
function cards(conflicts, right) {
  return conflicts.map(c => {
    const rows = [base, local, right].map(project =>
      project.resources[0].inline[c.group].find(row => row.id === c.id));
    return { ...c, values: rows.map(row => conflictValue(c.fields, rows[0], row)) };
  });
}
let pass = 0,
  blocked = 0;
for (const sourceLines of [true, false]) {
  const result = reviewGraphItems(
    {
      base: x,
      baseSha256: sha(x),
      revision: sha(z),
      local: { bytes: y, selection },
      remote: { bytes: z, selection },
    },
    studio,
    { sourceLines },
  );
  const ctx = {
    base,
    local,
    remote,
    sourceLines,
    conflicts: reviewGraphMerge(base, local, remote, [], sourceLines).conflicts,
  };
  const reference = { ...result, sourceLines };
  assert.equal(ctx.conflicts.length, 2);
  const values = [null, 'local', 'remote'];
  assert.equal(result.conflicts.length, 2);
  const cases = await Promise.all(
    values.flatMap((a) =>
      values.map(async (b) => {
        const decisions = { ...C.emptyDecisions(), initial: [a, b] };
        const checkpoint = Buffer.from(await C.saveDecisions(ctx, decisions));
        return { d: await C.loadDecisions(ctx, checkpoint), r: ref.resumeCheckpoint(reference, checkpoint),
          checkpoint, file: new File([checkpoint], 'same.json') };
      }),
    ),
  );
  // Replace only the other file. Unchanged, altered and resolved values
  // are independent for the label and the citation (including deletion).
  const oldCards = cards(result.conflicts, remote);
  for (const label of ['B', 'C', 'A']) for (const source of ['1\nK\n3', '1\nZ\n3', '1\n3']) {
    const latest = structuredClone(remote);
    Object.assign(latest.resources[0].inline.nodes[0], { label, source, notes: 'New independent edit' });
    latest.updatedAt = '2026-12-21T11:10:00Z';
    const bytes = Buffer.from(JSON.stringify(latest, null, 2));
    const updated = reviewGraphItems({
      base: x, baseSha256: sha(x), revision: sha(bytes),
      local: { bytes: y, selection }, remote: { bytes, selection },
    }, studio, { sourceLines });
    assert.ok(updated.code === 'ITEM_CHOICE_REQUIRED' || ['proposed', 'unchanged'].includes(updated.outcome));
    const newCards = cards(updated.conflicts ?? [], latest);
    const fresh = { ...ctx, remote: latest, conflicts: reviewGraphMerge(base, local, latest, [], sourceLines).conflicts };
    assert.equal(newCards.length, fresh.conflicts.length);
    const current = {
      cards: newCards,
      refresh: earlier => {
        assert.deepEqual(earlier, z);
        return { cards: oldCards, context: reference };
      },
    };
    for (const first of cases) for (const second of [null, ...cases]) {
      const group = second ? [first, second] : [first];
      const offer = recoverDecisions(current, z, group.map(c => c.checkpoint));
      const actual = await studioRecover(fresh, copy, group.map(c => c.file));
      assert.deepEqual(actual, offer);
      recovered++;
      if (!offer.eligible) continue;
      const selected = new Map();
      for (const vector of offer.vectors) vector.forEach((value, i) => {
        if (value && !selected.has(i)) selected.set(i, value);
      });
      const blank = { choices: newCards.map(() => null), past: [] };
      const indices = new Set(selected.keys());
      const plan = second ? takeGroup(blank, offer.vectors, selected)
        : takeDecisions(blank, offer.vectors[0], indices);
      const state = second ? C.takeGroup(C.emptyDecisions(), actual.vectors, selected)
        : C.takeDecisions(C.emptyDecisions(), { ...C.emptyDecisions(), initial: actual.vectors[0] }, indices);
      const file = ref.saveCheckpoint({ ...updated, sourceLines }, plan);
      assert.equal(await C.saveDecisions(fresh, state), Buffer.from(file).toString());
      assert.deepEqual(await C.loadDecisions(fresh, file), state);
      exported++;
    }
    for (const { r } of cases) {
      const offer = previousAnswers(oldCards, newCards, r.choices);
      const actual = studioPrevious(base, local, remote, latest, r.choices, sourceLines);
      assert.deepEqual(actual.state.initial, offer.choices);
      assert.equal(actual.eligible, offer.eligible);
      assert.equal(actual.excluded, offer.excluded);
      refreshed++;
      if (!offer.eligible) continue;
      const selected = new Set(offer.choices.flatMap((v, i) => v ? [i] : []));
      const planned = takeDecisions({ choices: newCards.map(() => null), past: [] }, offer.choices, selected);
      const file = ref.saveCheckpoint({ ...updated, sourceLines }, planned);
      const state = C.takeDecisions(C.emptyDecisions(), actual.state, selected);
      assert.equal(await C.saveDecisions(fresh, state), Buffer.from(file).toString());
      assert.deepEqual(await C.loadDecisions(fresh, file), state);
      refreshFiles++;
    }
  }
  for (const a of cases)
    for (const b of cases) {
      const summary = compareDecisions(a.r.choices, b.r.choices);
      const { local, values, ...test } = C.compareDecisions(a.d, b.d);
      assert.deepEqual(test, summary);
      assert.deepEqual(local, a.r.choices);
      assert.deepEqual(values, b.r.choices);
      for (const s of [[], [0], [1], [1, 0]]) {
        const selected = new Set(s);
        if (!s.length || s.some((i) => !b.r.choices[i] || a.r.choices[i] === b.r.choices[i])) {
          assert.throws(() => C.takeDecisions(a.d, b.d, selected));
          assert.throws(() => takeDecisions(a.r, b.r.choices, selected));
          blocked++;
          continue;
        }
        const d = C.takeDecisions(a.d, b.d, selected),
          r = takeDecisions(a.r, b.r.choices, selected);
        const file = ref.saveCheckpoint(reference, r);
        assert.equal(await C.saveDecisions(ctx, d), Buffer.from(file).toString());
        assert.deepEqual(d, await C.loadDecisions(ctx, file));
        pass++;
      }
    }
  // Compare all current decisions, two incoming files, and choices of
  // skip/local/remote per row, including requests unsupported by both files.
  for (const a of cases) for (const b of cases) for (const c of cases) {
    const vectors = [b.r.choices, c.r.choices];
    const { manual, unanimous } = C.groupDecisions(a.d, vectors);
    assert.deepEqual({ manual, unanimous }, groupDecisions(a.r.choices, vectors));
    for (const x of values) for (const y of values) {
      const selection = new Map();
      if (y) selection.set(1, y);
      if (x) selection.set(0, x);
      const valid = selection.size && [...selection].every(([i, side]) =>
        side !== a.r.choices[i] && vectors.some(v => v[i] === side));
      if (!valid) {
        assert.throws(() => C.takeGroup(a.d, vectors, selection));
        assert.throws(() => takeGroup(a.r, vectors, selection));
        groupBlocked++;
        continue;
      }
      const d = C.takeGroup(a.d, vectors, selection);
      const r = takeGroup(a.r, vectors, selection);
      const file = ref.saveCheckpoint(reference, r);
      assert.equal(await C.saveDecisions(ctx, d), Buffer.from(file).toString());
      assert.deepEqual(d, await C.loadDecisions(ctx, file));
      groupPass++;
    }
  }
}
assert.deepEqual([pass, blocked], [176, 472]);
console.log({ pass, blocked, total: pass + blocked });
assert.deepEqual([groupPass, groupBlocked], [2960, 10162]);
console.log({ groupPass, groupBlocked, total: groupPass + groupBlocked });
assert.deepEqual([refreshed, refreshFiles], [162, 64]);
console.log({ refreshed, refreshFiles });
assert.deepEqual([recovered, exported], [1620, 800]);
console.log({ recovered, exported });

// Check the exact file representation used by the Studio file adapter.
const { confirmProjectWrite, reviewProjectReceipt } = await moduleAt('projectReadback.ts');
for (const project of [base, local, remote]) {
  const written = Buffer.from(JSON.stringify(project, null, 2) + '\n');
  const record = await confirmProjectWrite(written, Buffer.from(written));
  const receipt = Buffer.from(JSON.stringify(record));
  assert.equal(reviewLinkedReceipt(written, receipt, written).code, 'ORIGINAL_MATCH');
  const changed = Buffer.from(written.toString().replace(/\n$/, ' '));
  assert.equal(await confirmProjectWrite(written, changed), undefined);
  assert.equal(reviewLinkedReceipt(changed, receipt).code, 'FILE_MISMATCH');
  assert.equal(reviewLinkedReceipt(written, receipt, changed).code, 'ORIGINAL_MISMATCH');
  const empty = Buffer.alloc(0);
  const duplicate = Buffer.from('{"\\u0073izeBytes":1,' + receipt.toString().slice(1));
  for (const primary of [written, changed, empty]) {
    for (const original of [undefined, written, changed, empty]) {
      for (const input of [receipt, duplicate, Buffer.from([255]), Buffer.alloc(65537)]) {
        const { outcome, ...expected } = reviewLinkedReceipt(primary, input, original);
        assert.deepEqual(await reviewProjectReceipt(primary, input, original), expected);
        assert.equal(outcome === 'valid-within-scope', primary === written && input === receipt &&
          (original === undefined || original === written));
      }
    }
  }
}
console.log('PASS 144 linked-file receipt comparisons across three versions');
