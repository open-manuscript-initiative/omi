import assert from 'node:assert/strict';
import test from 'node:test';
import { spawnSync } from 'node:child_process';
import { collectRequirementInventory } from '../scripts/spec-requirement-inventory.mjs';
import { composeStatus, collectStatus, interpretTap } from '../scripts/build-spec-status.mjs';
import { suitesBySpec } from '../scripts/spec-status-suites.mjs';

const inventory = await collectRequirementInventory();
const [spec] = inventory;
const studioCommit = 'a'.repeat(40);
const summary = (pass, fail, cancelled = 0, skipped = 0, todo = 0) =>
  ['TAP version 13', '# tests ' + (pass + fail + cancelled + skipped + todo), '# suites 0', '# pass ' + pass, '# fail ' + fail,
    '# cancelled ' + cancelled, '# skipped ' + skipped, '# todo ' + todo, '# duration_ms 2'].join('\n');

test('reference verdicts distinguish failure, timeout, skipped and missing results', () => {
  assert.equal(interpretTap(summary(5, 0), 0).status, 'passed');
  assert.equal(interpretTap(summary(4, 1), 1).status, 'failed');
  assert.equal(interpretTap(summary(5, 0, 0, 1), 0).status, 'incomplete');
  assert.equal(interpretTap(summary(0, 0, 0, 1), 0).status, 'incomplete');
  assert.equal(interpretTap(summary(5, 0, 1), 1).status, 'error');
  assert.equal(interpretTap(summary(5, 0), 0, true).status, 'error');
  assert.equal(interpretTap(summary(5, 0), 1).status, 'error');
  assert.equal(interpretTap('', 0).status, 'error');
  assert.equal(interpretTap(summary(0, 0), 0).status, 'error');
});

test('parses the actual Node TAP reporter', () => {
  const env = {...process.env}; delete env.NODE_TEST_CONTEXT;
  const run = spawnSync(process.execPath, ['--input-type=module', '--test-reporter=tap', '-e',
    "import { test } from 'node:test'; test('example', () => {}); test.skip('skipped', () => {});"], {encoding: 'utf8', env});
  assert.equal(run.status, 0, run.stderr);
  assert.equal(interpretTap(run.stdout, run.status).status, 'incomplete');
});

test('all canonical active specifications are represented; new entries remain explicit', async () => {
  const snapshot = await collectStatus();
  assert.deepEqual(snapshot.models.map(m => m.identifier), inventory.map(m => m.identifier));
  for (const model of snapshot.models) {
    assert.ok(model.suites.length, model.identifier + ' needs a reference suite mapping');
    assert.ok(model.suites.every(s => s.status === 'not-run'));
    assert.equal(model.sourceSha256, inventory.find(m => m.identifier === model.identifier).sourceSha256);
  }
  const fresh = {...spec, identifier: 'OMI-SPEC-999', requirements: []};
  const item = composeStatus([...inventory, fresh], []).models.at(-1);
  assert.equal(item.implementation, 'unverified');
  assert.deepEqual(item.suites, []);
  assert.ok(Object.keys(suitesBySpec).every(id => inventory.some(m => m.identifier === id)));
});

test('green reference tests and changed paths cannot promote implementation', () => {
  const docs = [['studio-spec-sync.json', {through: studioCommit, models: [{identifier: spec.identifier, hits: [{}]}]}]];
  const results = {[suitesBySpec[spec.identifier][0]]: {path: 'tests/core-review.test.mjs', ...interpretTap(summary(5, 0), 0)}};
  const result = composeStatus([spec], docs, results).models[0];
  assert.equal(result.implementation, 'unverified');
  assert.equal(result.changedInLatestInterval, true);
  assert.equal(result.suites[0].status, 'passed');
});

test('an older source is not upgraded by a newer related-only review', () => {
  const report = {format: 'omi-studio-specification-reconciliation', studioCommit, completeConformance: false, reviewDate: '2026-12-01',
    models: [{identifier: spec.identifier, version: spec.version, sourceSha256: 'b'.repeat(64), classification: 'bounded'}]};
  const supplement = {...report, reviewDate: '2026-12-02', models: [{identifier: spec.identifier, version: spec.version, classification: 'related'}]};
  const result = composeStatus([spec], [['review.json', report], ['new.json', supplement]]).models[0];
  assert.equal(result.implementation, 'historical');
  assert.equal(result.evidence[1].sourceMatch, false);
  assert.equal(result.evidence[0].kind, 'related');
});

test('scoped evidence remains partial even with a matching current source', () => {
  const report = {format: 'omi-studio-specification-reconciliation', studioCommit, completeConformance: false, reviewDate: '2026-12-01',
    models: [{identifier: spec.identifier, version: spec.version, sourceSha256: spec.sourceSha256, classification: 'bounded'}]};
  const result = composeStatus([spec], [['review.json', report]]).models[0];
  assert.equal(result.implementation, 'partial');
  assert.equal(result.evidence[0].sourceMatch, true);
});

test('historic case counts cannot become full coverage and separate shared suites', async () => {
  const report = await collectStatus();
  const core = report.models.find(m => m.identifier === 'OMI-SPEC-100');
  assert.ok(core.evidence.some(e => e.kind === 'core-observation' && e.cases.pass > 0));
  assert.ok(core.suites.some(s => s.shared));
  const graph = report.models.find(m => m.identifier === 'OMI-SPEC-360');
  assert.ok(graph.evidence.some(e => e.kind === 'scoped-observation' && e.cases?.pass > 0));
  assert.notEqual(graph.implementation, 'complete');
});
