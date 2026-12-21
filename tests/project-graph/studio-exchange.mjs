// Run from a trusted Studio checkout with its test loader. See reconciliation.md.
// This optional integration test runs Studio's adapter and OMI's independent
// item reviewer over the same three project exports, in both source modes.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
import * as ref from '../../scripts/graph-review-checkpoint.mjs';
import { compareDecisions, takeDecisions, groupDecisions, takeGroup } from '../../scripts/reconcile-graph-decisions.mjs';
import { reviewGraphItems } from '../../scripts/review-graph-conflict.mjs';
import { loadStudio } from './load-studio.mjs';
const root = pathToFileURL(resolve('src/modules/genealogy') + '/');
const moduleAt = (file) => import(new URL(file, root).href);
const C = await moduleAt('graphMergeCheckpoint.ts');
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
        return { d: await C.loadDecisions(ctx, checkpoint), r: ref.resumeCheckpoint(reference, checkpoint) };
      }),
    ),
  );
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
