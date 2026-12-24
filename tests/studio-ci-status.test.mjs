import assert from 'node:assert/strict';
import test from 'node:test';
import { selectRuns, composeStudioReport, observations } from '../scripts/collect-studio-ci-status.mjs';
const main = 'a'.repeat(40), prior = 'b'.repeat(40), workflow = 'c'.repeat(40);
const repo = {full_name: 'open-manuscript-initiative/open-manuscript-studio'};
const run = (id, commit, status = 'completed', extras = {}) => ({id, run_attempt: 1, head_sha: commit,
  head_branch: 'main', head_repository: repo, status, event: 'push', ...extras});
const job = (conclusion, name = 'OMI-SPEC-100 | document-structure') => [{
  id: 700, name: 'Studio bounded SPEC suites', steps: [{ name, status: 'completed', conclusion }],
}];
const inventory = [{identifier: 'OMI-SPEC-100'}, {identifier: 'OMI-SPEC-999'}];
const report = (a, b, j, k, w = workflow, v = workflow) =>
  composeStudioReport(inventory, main, a, b, j, k, w, v, '2026-12-21T19:00:00Z');
test('only exact main revision and earlier completed run from canonical repository are selected', () => {
  const current = run(20, main, 'in_progress'), previous = run(10, prior);
  const selected = selectRuns([run(30, main, 'completed', {event: 'pull_request'}),
    run(29, main, 'completed', {head_repository: {full_name: 'fork/studio'}}), current,
    run(15, prior, 'queued'), previous], main);
  assert.deepEqual(selected, {current, previous});
  assert.equal(selectRuns([previous], main).current, null);
});
test('failed current suite after a passed prior suite is reported, not concealed by latest successful run', () => {
  const r = report(run(20, main), run(10, prior), job('failure'), job('success'));
  assert.equal(r.models[0].comparison, 'regression');
  assert.equal(r.models[0].current.status, 'non-success');
  assert.equal(r.models[1].current.status, 'not-run');
  assert.equal(r.models[0].implementation, undefined);
});
test('pending, missing, skipped and changed scope are never certified or confused with failure', () => {
  assert.equal(report(run(20, main,'in_progress'), run(10, prior), [], job('success')).models[0].comparison, 'not-comparable');
  assert.equal(report(null, run(10, prior), [], job('success')).models[0].current.status, 'not-run');
  assert.equal(report(run(20, main), run(10, prior), job('skipped'), job('success')).models[0].comparison, 'lost-verification');
  assert.equal(report(run(20, main), run(10, prior), job('failure'), job('success'), 'd'.repeat(40)).models[0].comparison, 'not-comparable');
  assert.equal(report(run(20, main), run(10, prior), job('failure','OMI-SPEC-100 | core-model-review'), job('success')).models[0].comparison, 'not-comparable');
  assert.equal(report(run(20, main), run(10, prior), job('success'), job('failure')).models[0].comparison, 'recovered');
});
test('unrelated or duplicate job metadata cannot supply a result', () => {
  assert.equal(observations([{...job('success')[0],name:'unrelated'}]).size, 0);
  assert.throws(() => observations([...job('success'), ...job('failure')]), /Duplicate/);
  assert.throws(() => report(run(20, prior), null, job('success'), []), /not Studio main/);
});

const exchange = (extras = {}) => ({
  id: 701, run_id: 20, run_attempt: 1, head_sha: main, status: 'completed', conclusion: 'success',
  name: 'SPEC-350/360 publication exchange v1 @ ' + prior,
  steps: [{ name: 'Verify 63 synthetic publication checks', status: 'completed', conclusion: 'success' }],
  ...extras,
});
test('exchange results bind both revisions and stay separate from Studio suite and implementation status', () => {
  const previous = exchange({ id: 702, run_id: 10, head_sha: prior, conclusion: 'failure' });
  const result = report(run(20, main), run(10, prior), [exchange()], [previous]);
  assert.deepEqual(result.publicationExchange.current, { status: 'passed', jobId: 701, omiCommit: prior });
  assert.equal(result.publicationExchange.previous.status, 'non-success');
  assert.equal(result.models[0].current.status, 'not-run');
  assert.equal(result.models[0].implementation, undefined);
  const missing = report(null, run(10, prior), [], [previous]);
  assert.equal(missing.publicationExchange.current.status, 'not-run');
});
test('a partial, malformed, duplicate or wrong-attempt exchange cannot supply a pass', () => {
  const status = jobs => report(run(20, main), null, jobs, []).publicationExchange.current.status;
  for (const change of [{ run_attempt: 2 }, { run_id: 10 }, { head_sha: prior }, { steps: [] },
    { steps: [...exchange().steps, ...exchange().steps] },
    { steps: [{ ...exchange().steps[0], conclusion: 'skipped' }] },
    { name: 'SPEC-350/360 publication exchange v1 @ main' }])
    assert.equal(status([exchange(change)]), 'unknown');
  assert.equal(status([exchange(), exchange()]), 'unknown');
  assert.equal(status([exchange({ status: 'in_progress' })]), 'pending');
  assert.equal(status([exchange({ conclusion: 'cancelled' })]), 'cancelled');
  assert.equal(status([exchange({ conclusion: 'failure' })]), 'non-success');
  assert.equal(status([exchange({ name: 'Resolve OMI publication reference', conclusion: 'failure' })]), 'non-success');
  assert.equal(status(job('success', 'OMI-SPEC-360 | research-project')), 'not-run');
});

test('SPEC-350: row-order-v1 needs its own successful observation on the same exchange', () => {
  const base = exchange().steps[0];
  const order = { ...base, name: 'Compare selected row order with OMI v1' };
  const read = (steps, extra = {}) => report(run(20, main), null, [exchange({ steps, ...extra })], [])
    .publicationExchange.current.rowOrderV1;
  assert.equal(read([base]), undefined);
  assert.equal(read([base, order]), 'passed');
  assert.equal(read([order]), 'unknown');
  assert.equal(read([base, order, order]), 'unknown');
  assert.equal(read([base, { ...order, name: order.name + '0' }]), undefined);
  assert.equal(read([base, order], { run_attempt: 2 }), undefined);
  assert.equal(read([base, order], { head_sha: prior }), undefined);
  assert.equal(read([base, order], { conclusion: 'failure' }), 'unknown');
  assert.equal(read([base, { ...order, conclusion: 'skipped' }]), 'skipped');
  assert.equal(read([base, { ...order, conclusion: 'failure' }], { conclusion: 'failure' }), 'non-success');
});
