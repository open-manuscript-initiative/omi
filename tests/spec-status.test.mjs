import assert from 'node:assert/strict';
import test from 'node:test';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import { mkdtemp, readFile, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { collectRequirementInventory } from '../scripts/spec-requirement-inventory.mjs';
import { composeStatus, collectStatus, interpretTap } from '../scripts/build-spec-status.mjs';
import { releasePath, followUpPath } from '../scripts/validate-studio-spec-reconciliation.mjs';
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


// Match the website's synchronous plugin loader rather than a native import,
// which would not catch top-level await in a transitive CLI import.
test('Docusaurus jiti loader reads native ESM status and validates CI snapshots', async () => {
  const require = createRequire(import.meta.url);
  const jiti = require('jiti');
  const load = (jiti.createJiti || jiti)(fileURLToPath(import.meta.url), {interopDefault: true});
  const factory = load(fileURLToPath(new URL('../plugins/spec-status/index.js', import.meta.url)));
  const plugin = (factory.default || factory)({siteDir: fileURLToPath(new URL('../', import.meta.url))});
  const expected = await collectStatus();
  const old = process.env.OMI_SPEC_STATUS_REPORT;
  const dir = await mkdtemp(join(tmpdir(), 'omi-status-test-'));
  const file = join(dir, 'snapshot.json');
  try {
    delete process.env.OMI_SPEC_STATUS_REPORT;
    assert.deepEqual(await plugin.loadContent(), expected);
    await writeFile(file, JSON.stringify(expected));
    process.env.OMI_SPEC_STATUS_REPORT = file;
    assert.deepEqual(await plugin.loadContent(), expected);
    await writeFile(file, JSON.stringify({...expected, commit: 'f'.repeat(40)}));
    await assert.rejects(() => plugin.loadContent(), /AssertionError/);
  } finally {
    if (old === undefined) delete process.env.OMI_SPEC_STATUS_REPORT;
    else process.env.OMI_SPEC_STATUS_REPORT = old;
    await rm(dir, {recursive: true, force: true});
  }
});

test('release results retain their source links and cannot turn related-only reviews into implementation claims', async () => {
  const status = await collectStatus();
  for (const model of status.models) {
    const release = model.evidence.filter(e => e.studioVersion === '1.0.0');
    assert.equal(release.length, 1, model.identifier);
    const [entry] = release;
    assert.equal(entry.sourceMatch, true);
    assert.equal(entry.commit, '43a6f6363984c995edee4d226112ac8c0cc394f7');
    assert.equal(entry.cases.pass, entry.cases.tests);
    assert.ok(entry.files.length);
    assert.equal(entry.kind === 'related', !entry.requirements.length);
    assert.ok(model.suites.every(s => s.status === 'not-run'));
  }
  const review = JSON.parse(await readFile(new URL('../' + releasePath, import.meta.url), 'utf8'));
  const releaseFile = [releasePath.split('/').pop(), review];
  const releaseOnly = composeStatus(inventory, [releaseFile]);
  const older = 'readiness-2026-10-31.json';
  const original = JSON.parse(await readFile(new URL('../static/evidence/' + older, import.meta.url), 'utf8'));
  const historical = composeStatus(inventory, [[older, original], releaseFile]);
  assert.equal(historical.models.find(m => m.identifier === 'OMI-SPEC-220').implementation, 'historical');
  for (const id of ['OMI-SPEC-220', 'OMI-SPEC-310']) {
    assert.equal(releaseOnly.models.find(m => m.identifier === id).implementation, 'related');
  }
});

test('the two PR suites add bounded evidence separately from the original release totals', async () => {
  const {models} = await collectStatus();
  const expanded = models.filter(m => m.evidence.some(e => e.pullRequest === 1665));
  assert.deepEqual(expanded.map(m => m.identifier), ['OMI-SPEC-220', 'OMI-SPEC-310']);
  for (const [i, model] of expanded.entries()) {
    const release = model.evidence.find(e => e.studioVersion === '1.0.0');
    const followUp = model.evidence.find(e => e.pullRequest === 1665);
    assert.equal(model.implementation, 'partial');
    assert.equal(release.kind, 'related');
    assert.equal(release.cases.pass, [10, 1][i]);
    assert.equal(followUp.kind, 'bounded');
    assert.equal(followUp.sourceMatch, true);
    assert.equal(followUp.studioVersion, undefined);
    assert.equal(followUp.cases.pass, [17, 9][i]);
    assert.deepEqual(followUp.files.slice(0, 1), release.files);
    assert.ok(followUp.requirements.length);
    assert.notEqual(followUp.commit, release.commit);
    assert.notEqual(followUp.job, release.job);
  }
});

test('the PR results cannot cover a later source with the same version label', async () => {
  const followUp = JSON.parse(await readFile(new URL('../' + followUpPath, import.meta.url), 'utf8'));
  const changed = inventory.filter(m => followUp.models.some(row => row.identifier === m.identifier))
    .map(m => ({...m, sourceSha256: '0'.repeat(64)}));
  const result = composeStatus(changed, [[followUpPath.split('/').pop(), followUp]]);
  assert.deepEqual(result.models.map(m => m.implementation), ['historical', 'historical']);
  assert.ok(result.models.every(m => m.evidence[0].sourceMatch === false));
});

test('a later Draft keeps release counts historical and leaves new models unverified', async () => {
  const review = JSON.parse(await readFile(new URL('../' + releasePath, import.meta.url), 'utf8'));
  const next = [{...spec, sourceSha256: '0'.repeat(64)}, {...spec, identifier: 'OMI-SPEC-999', requirements: []}];
  const [changed, added] = composeStatus(next, [[releasePath.split('/').pop(), review]]).models;
  assert.equal(changed.implementation, 'historical');
  assert.equal(changed.evidence[0].sourceMatch, false);
  assert.equal(added.implementation, 'unverified');
  assert.deepEqual(added.evidence, []);
});
