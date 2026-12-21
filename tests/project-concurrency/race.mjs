import assert from 'node:assert/strict';
import { once } from 'node:events';
import { Worker } from 'node:worker_threads';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { connect, sha } from './store.mjs';
import { reviewProjectConflict } from '../../scripts/review-project-conflict.mjs';

export async function race(base, candidates, mode, expected) {
  const dir = mkdtempSync(join(tmpdir(), 'spec-360-race-'));
  const path = join(dir, 'project.sqlite');
  const workers = [];
  let store;
  try {
    connect(path, base).close();
    for (const [i, candidate] of candidates.entries()) {
      workers.push(new Worker(new URL('store.mjs', import.meta.url), {
        workerData: { path, name: String(i), bytes: candidate.bytes },
      }));
    }
    const timeout = AbortSignal.timeout(30000);
    const receive = worker => once(worker, 'message', { signal: timeout }).then(([value]) => value);
    const readings = await Promise.all(workers.map(receive));
    for (const reading of readings) assert.deepEqual(reading, { revision: '1', digest: sha(base) });
    const results = workers.map(receive);
    for (const worker of workers) worker.postMessage('write');
    const statuses = await Promise.all(results);
    assert.deepEqual(statuses.slice().sort(), ['conflict', 'written']);
    const winner = statuses.indexOf('written');
    const loser = 1 - winner;
    store = connect(path);
    const head = store.read();
    assert.equal(head.revision, '2');
    assert.deepEqual(head.bytes, candidates[winner].bytes);
    for (const i of [0, 1]) assert.deepEqual(store.retained(String(i)), candidates[i].bytes);
    const review = {
      base, baseSha256: sha(base), revision: head.revision, local: candidates[loser],
      remote: { ...candidates[winner], bytes: head.bytes },
    };
    const plan = reviewProjectConflict(review);
    let final = head.bytes;
    let revision = '2';
    if (mode === 'divergent' || mode === 'choose-local') {
      assert.equal(plan.code, 'DIVERGENT_PAYLOAD');
      assert.equal(plan.outcome, 'conflict');
      assert.ok(!Object.hasOwn(plan, 'bytes'));
      if (mode === 'choose-local') {
        const decision = { reviewId: plan.reviewId, choice: 'local' };
        const proposal = reviewProjectConflict({ ...review, decision });
        assert.equal(proposal.code, 'LOCAL_SELECTED');
        assert.equal(store.write('resolved', proposal), 'written');
        // Keep the losing writer's payload but never move the project clock back.
        const selected = JSON.parse(candidates[loser].bytes);
        selected.updatedAt = candidates.map(c => JSON.parse(c.bytes).updatedAt).sort().at(-1);
        assert.deepEqual(JSON.parse(proposal.bytes), selected);
        final = proposal.bytes;
        revision = '3';
      }
    } else {
      assert.equal(plan.outcome, 'proposed');
      assert.deepEqual(plan.bytes, expected);
      revision = '3';
      if (mode === 'third-write' || mode === 'restored-bytes') {
        // Another editor changes the project between preview and acceptance.
        final = Buffer.from(head.bytes.toString().replace('Mixed project', 'Renamed project'));
        assert.equal(store.write('third', { ...plan, bytes: final }), 'written');
        if (mode === 'restored-bytes') {
          // Restore exactly the previous bytes. The old revision is still stale.
          assert.equal(store.write('undo', {
            ifMatch: revision, remoteSha256: sha(final), bytes: head.bytes,
          }), 'written');
          final = head.bytes;
          revision = '4';
        }
        assert.equal(store.write('stale-proposal', plan), 'conflict');
        assert.deepEqual(store.retained('stale-proposal'), expected);
      } else {
        assert.equal(store.write('accepted', plan), 'written');
        assert.equal(store.write('replay', plan), 'conflict');
        final = expected;
      }
    }
    store.close();
    store = connect(path);
    assert.deepEqual(store.read(), {
      revision, digest: sha(final), bytes: final,
    });
    for (const i of [0, 1]) assert.deepEqual(store.retained(String(i)), candidates[i].bytes);
  } finally {
    await Promise.all(workers.map(worker => worker.terminate()));
    store?.close();
    rmSync(dir, { recursive: true, force: true });
  }
}
