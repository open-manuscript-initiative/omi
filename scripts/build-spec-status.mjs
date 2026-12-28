import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { spawnSync, execFileSync } from 'node:child_process';
import { readFile, readdir, mkdir, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { collectRequirementInventory } from './spec-requirement-inventory.mjs';
import { releasePath, followUpPath } from './validate-studio-spec-reconciliation.mjs';
import { compareReferenceStatus } from './compare-reference-status.mjs';
import { suitesBySpec } from './spec-status-suites.mjs';

const root = fileURLToPath(new URL('../', import.meta.url));
const sha = value => typeof value === 'string' && /^[a-f0-9]{40}$/.test(value);
const specId = value => typeof value === 'string' && /^OMI-SPEC-\d{3}$/.test(value);
const date = value => typeof value === 'string' && /^\d{4}-\d{2}-\d{2}/.test(value) ? value.slice(0, 10) : null;
const filePath = name => 'static/evidence/' + name;
const testPath = suite => 'tests/' + suite + '.test.mjs';
const resultKeys = ['tests', 'pass', 'fail', 'cancelled', 'skipped', 'todo'];

export function interpretTap(output, exitCode, interrupted = false) {
  if (interrupted) return { status: 'error', counts: null };
  // Only accept the runner's terminal TAP summary, never assertions' output.
  const tail = output.trimEnd().split(/\r?\n/).slice(-12);
  const counters = Object.fromEntries(resultKeys.map(key => {
    const matches = tail.filter(line => new RegExp('^# ' + key + ' \\d+$').test(line));
    return [key, matches.length === 1 ? Number(matches[0].split(' ').pop()) : NaN];
  }));
  if (!Object.values(counters).every(n => Number.isSafeInteger(n) && n >= 0) ||
      counters.tests !== counters.pass + counters.fail + counters.cancelled + counters.skipped + counters.todo ||
      counters.tests === 0) return { status: 'error', counts: null };
  const status = counters.fail ? 'failed' :
    exitCode !== 0 || counters.cancelled ? 'error' :
    counters.skipped || counters.todo || !counters.pass ? 'incomplete' : 'passed';
  return { status, counts: counters };
}

export function executeSuite(suite) {
  const path = testPath(suite);
  const run = spawnSync(process.execPath, ['--test', '--test-reporter=tap', path], {
    cwd: root, encoding: 'utf8', timeout: 180_000, maxBuffer: 8 * 1024 * 1024,
  });
  const result = interpretTap(run.stdout || '', run.status, Boolean(run.error || run.signal));
  console.log(path + ': ' + result.status + ' ' + JSON.stringify(result.counts));
  if (result.status === 'failed' || result.status === 'error') {
    // Keep diagnostics in the CI log; the public file contains only counts.
    console.error(run.stdout || '', run.stderr || '', run.error?.message || '');
  }
  return { path, ...result };
}

function getCommit() {
  try {
    const value = execFileSync('git', ['rev-parse', 'HEAD'], { cwd: root, encoding: 'utf8', stdio: ['ignore', 'pipe', 'ignore'] }).trim();
    return sha(value) ? value : null;
  } catch { return null; }
}

export function composeStatus(inventory, documents, results = {}, { commit = null, run = null, generatedAt = null } = {}) {
  const ownership = new Map(inventory.flatMap(model => model.requirements.map(id => [id, model.identifier])));
  const modelSet = new Set(inventory.map(model => model.identifier));
  const evidence = new Map(inventory.map(model => [model.identifier, []]));
  const add = (identifier, item) => { if (modelSet.has(identifier)) evidence.get(identifier).push(item); };
  let studioThrough = null;
  let changed = new Set();
  for (const [file, doc] of documents) {
    if (file === 'studio-spec-sync.json' && sha(doc.through)) {
      studioThrough = doc.through;
      changed = new Set((doc.models || []).filter(m => m.hits?.length).map(m => m.identifier));
    }
    if (doc.format === 'omi-readiness-evidence' && sha(doc.studioBaseCommit)) {
      for (const m of doc.models || []) if (['architectural', 'partial'].includes(m.studioEvidence))
        add(m.id, { kind: m.studioEvidence, file, version: m.version, commit: doc.studioBaseCommit, date: date(doc.reviewDate) });
    }
    if (doc.format === 'omi-studio-specification-reconciliation' && sha(doc.studioCommit) && doc.completeConformance === false) {
      const release = filePath(file) === releasePath;
      const followUp = filePath(file) === followUpPath;
      // Validate the frozen review in the reconciliation suite. A newer
      // source in the registry must remain renderable with sourceMatch=false.
      for (const m of doc.models || []) if (['bounded', 'related', 'unchanged'].includes(m.classification))
        add(m.identifier, { kind: m.classification, file, version: m.version, sourceSha256: m.sourceSha256 || null,
          commit: doc.studioCommit, date: date(doc.reviewDate), note: m.note || null,
          ...(release ? { studioVersion: doc.studioVersion } : {}),
          ...(followUp ? { pullRequest: doc.pullRequest } : {}),
          ...(release || followUp ? { run: doc.run, job: doc.job,
            files: m.suite.files, cases: m.suite.counts, requirements: m.requirements || [] } : {}) });
    }
    if (doc.format === 'omi-studio-core-implementation-evidence' && sha(doc.sourceCommit) && doc.approved === false) {
      // The old core reports identify requirements but not their current source
      // fingerprint. Display dated observations, never current requirement coverage.
      for (const identifier of Array.isArray(doc.specifications) ? doc.specifications : Object.keys(doc.specifications || {})) {
        const observed = (doc.results || []).filter(result =>
          result.requirements?.some(req => ownership.get(req) === identifier));
        if (observed.length) add(identifier, { kind: 'core-observation', file, version: Array.isArray(doc.specifications) ? null : doc.specifications[identifier] || null,
          commit: doc.sourceCommit, date: date(doc.createdAt), cases: countCases(observed) });
      }
    }
    if (doc.format === 'omi-311-loopback/1' && doc.independentConformance === false && sha(doc.studioRevision))
      add(doc.specification, { kind: 'scoped-observation', file, version: doc.draft,
        sourceSha256: doc.sources?.['open-compute-interface.md'] || null, commit: doc.studioRevision,
        date: date(doc.startedUtc), scope: doc.transport });
    // Role-scoped reports can be top-level or nested (e.g. graph record/field/item
    // bundles). A report alone is not a full implementation verdict.
    if (doc.completeConformance === false) {
      for (const part of [doc, ...Object.values(doc).filter(x => x && typeof x === 'object' && !Array.isArray(x))]) {
        const {report, run: observation, planText} = part;
        if (!report || !observation || typeof planText !== 'string' || !specId(report.specification)) continue;
        const plan = JSON.parse(planText);
        if (plan.specification !== report.specification || plan.version !== report.version ||
          plan.sourceSha256 !== report.sourceSha256 || report.planSha256 !== observation.planSha256 ||
          createHash('sha256').update(planText).digest('hex') !== report.planSha256 ||
          !Array.isArray(observation.results)) continue;
        const revision = plan.studio || part.studio || doc.studio;
        if (!sha(revision)) continue;
        add(report.specification, { kind: 'scoped-observation', file, version: report.version,
          sourceSha256: report.sourceSha256, commit: revision, date: date(file.match(/\d{4}-\d{2}-\d{2}/)?.[0]),
          scope: report.scope?.operation || report.role, cases: countCases(observation.results) });
      }
    }
  }
  return {
    format: 'omi-spec-status/1', generatedAt, commit, run, studioThrough,
    models: inventory.map(model => {
      const records = evidence.get(model.identifier).map(row => ({
        ...row,
        // Missing fingerprints are not equivalent to exact current-source proof.
        sourceMatch: row.sourceSha256 ? row.sourceSha256 === model.sourceSha256 && row.version === model.version : null,
      })).sort((a, b) => (b.date || '').localeCompare(a.date || '') || a.file.localeCompare(b.file));
      const bounded = records.filter(r => ['partial', 'bounded', 'core-observation', 'scoped-observation'].includes(r.kind));
      const state = bounded.length ? (bounded.some(r => r.sourceMatch === true || r.version === model.version && r.sourceMatch === null) ? 'partial' : 'historical') :
        records.some(r => ['related', 'architectural'].includes(r.kind)) ? 'related' : 'unverified';
      const suites = (suitesBySpec[model.identifier] || []).map(name => ({
        ...(results[name] || { path: testPath(name), status: 'not-run', counts: null }),
        shared: Object.values(suitesBySpec).filter(names => names.includes(name)).length > 1,
      }));
      return {
        identifier: model.identifier, title: model.title, version: model.version, status: model.status,
        sourceSha256: model.sourceSha256, url: model.url, requirementCount: model.requirements.length,
        implementation: state, changedInLatestInterval: changed.has(model.identifier),
        evidence: records, suites,
      };
    }),
  };
}

function countCases(results) {
  const counts = {};
  for (const row of results) {
    const status = ['pass', 'fail', 'skip', 'error', 'not-run'].includes(row.status) ? row.status : 'unknown';
    counts[status] = (counts[status] || 0) + 1;
  }
  return counts;
}

export async function collectStatus({ execute = false } = {}) {
  const inventory = await collectRequirementInventory();
  const documents = [];
  for (const name of (await readdir(resolve(root, 'static/evidence'))).sort()) {
    if (/^[a-z0-9-]+\.json$/.test(name)) {
      const doc = JSON.parse(await readFile(resolve(root, filePath(name)), 'utf8'));
      documents.push([name, doc]);
    }
  }
  const results = {};
  if (execute) {
    for (const name of new Set(inventory.flatMap(model => suitesBySpec[model.identifier] || [])))
      results[name] = executeSuite(name);
  }
  const snapshot = composeStatus(inventory, documents, results, {
    commit: getCommit(), generatedAt: execute ? new Date().toISOString() : null,
    run: execute && /^\d+$/.test(process.env.GITHUB_RUN_ID || '') ? process.env.GITHUB_RUN_ID : null,
  });
  if (execute && process.env.OMI_PREVIOUS_SPEC_STATUS) {
    try {
      const previous = JSON.parse(await readFile(process.env.OMI_PREVIOUS_SPEC_STATUS, 'utf8'));
      snapshot.referenceComparison = compareReferenceStatus(snapshot, previous);
    } catch {
      console.warn('Prior deployed reference snapshot unavailable; comparison omitted.');
    }
  }
  return snapshot;
}

export async function readStatusSnapshot(path) {
  const snapshot = JSON.parse(await readFile(path, 'utf8'));
  const current = await collectStatus();
  assert.equal(snapshot.format, current.format);
  assert.equal(snapshot.commit, current.commit);
  assert.equal(snapshot.studioThrough, current.studioThrough);
  assert.deepEqual(snapshot.models.map(m => ({...m, suites: m.suites.map(s => ({path: s.path, shared: s.shared, status: 'not-run', counts: null}))})), current.models,
    'Specification status snapshot does not match this checkout');
  for (const model of snapshot.models) for (const suite of model.suites) {
    assert.ok(['passed', 'failed', 'incomplete', 'error', 'not-run'].includes(suite.status), suite.path);
    if (suite.counts === null) assert.ok(['not-run', 'error'].includes(suite.status), suite.path);
    else {
      const expected = interpretTap(resultKeys.map(key => '# ' + key + ' ' + suite.counts[key]).join('\n'),
        suite.status === 'error' || suite.status === 'failed' ? 1 : 0);
      assert.equal(expected.status, suite.status, suite.path);
      assert.deepEqual(expected.counts, suite.counts, suite.path);
    }
  }
  return snapshot;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  if (process.argv[2] === '--plugin-json') {
    // Read-only, native-ESM bridge for Docusaurus's synchronous plugin loader.
    // CI snapshots still pass the full checkout and result validation.
    const snapshot = process.argv[3] ? await readStatusSnapshot(process.argv[3]) : await collectStatus();
    process.stdout.write(JSON.stringify(snapshot) + '\n');
  } else {
    const output = resolve(process.argv[2] || '.generated/spec-status.json');
    const snapshot = await collectStatus({execute: process.argv.includes('--execute')});
    await mkdir(dirname(output), {recursive: true});
    await writeFile(output, JSON.stringify(snapshot, null, 2) + '\n');
  }
}
