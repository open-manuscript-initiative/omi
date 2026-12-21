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
