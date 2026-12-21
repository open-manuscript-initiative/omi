import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { reviewInlineEdit } from '../../scripts/review-inline-edit.mjs';
import { reviewResearchProject } from '../../scripts/review-research-project.mjs';
import { reviewCaseCoverage } from '../../scripts/review-case-coverage.mjs';
import { collectRequirementInventory } from '../../scripts/spec-requirement-inventory.mjs';

const read = file => readFileSync(new URL(file, import.meta.url));
const pin = JSON.parse(read('studio.json'));
const fixture = read('../../static/examples/research-project/mechanics-1.json');
const digest = value => createHash('sha256').update(value).digest('hex');
const bytes = value => Buffer.from(JSON.stringify(value));
const worker = fileURLToPath(new URL('adapter.mjs', import.meta.url));
const first = JSON.parse(fixture);
const second = { ...first, projectId: 'urn:example:mechanics:2' };
const key = 'account:a:workspace:one';
const otherAccount = 'account:b:workspace:one';
const otherWorkspace = 'account:a:workspace:two';
export const scope = {
  module: 'org.omi.mechanics', schemaVersion: '1', operation: 'local-project-recovery',
  role: 'project-consumer', environment: 'node-24-linux-webstorage', placement: 'local', evidence: 'synthetic',
};

// Compare the raw stored envelope and the adapter's independent read against a trusted expected project.
export function checkReopen(observation, expected) {
  assert.equal(observation.id, expected.projectId);
  assert.equal(observation.reason, undefined);
  assert.equal(typeof observation.stored, 'string');
  assert.equal(reviewResearchProject(Buffer.from(observation.stored)).outcome, 'valid-within-scope');
  assert.deepEqual(JSON.parse(observation.stored), expected);
  assert.deepEqual(observation.opened, expected);
}

function session(root, path) {
  return (op, options = {}) => {
    const request = { op, key, project: first, fallback: second, ...options };
    const child = spawnSync(process.execPath, [
      '--experimental-webstorage', '--localstorage-file=' + path, worker, root,
    ], { input: bytes(request), encoding: 'utf8', timeout: 15000, maxBuffer: 1024 * 1024 });
    if (child.error) throw child.error;
    if (options.fault === 'stop-after-entry') {
      assert.equal(child.signal, 'SIGKILL');
      return;
    }
    assert.equal(child.status, 0, child.stderr);
    return JSON.parse(child.stdout);
  };
}

const cases = [];
function scenario(id, requirement, exercise) {
  cases.push({ id, requirement: 'REQ-PRJ-' + requirement, exercise });
}
scenario('switch-and-reopen', '027', call => {
  assert.deepEqual(call('save', { project: second }), { saved: true, writes: ['entry', 'selector'] });
  checkReopen(call('open', { project: second, fallback: first }), second);
  assert.deepEqual(JSON.parse(call('open').stored), first);
});
scenario('same-id-different-account-and-workspace', '011', call => {
  const a = { ...first, title: 'Separate account' };
  const b = { ...first, title: 'Separate workspace' };
  assert.ok(call('save', { key: otherAccount, project: a }).saved);
  assert.ok(call('save', { key: otherWorkspace, project: b }).saved);
  checkReopen(call('open', { key: otherAccount }), a);
  checkReopen(call('open', { key: otherWorkspace }), b);
  checkReopen(call('open'), first);
});
scenario('inline-edit-and-reopen', '026', call => {
  assert.ok(call('edit').saved);
  const expected = structuredClone(first);
  expected.updatedAt = '2026-12-21T00:00:00.000Z';
  expected.resources[0].inline.cases[0].tables[2][0][2] = '-9';
  const after = call('open');
  checkReopen(after, expected);
  const verdict = reviewInlineEdit(fixture, Buffer.from(after.stored), {
    projectId: first.projectId, resourceId: 'beam-set', resourceType: scope.module,
    mediaType: 'application/json', schemaVersion: scope.schemaVersion,
  });
  assert.equal(verdict.outcome, 'valid-within-scope');
});
scenario('invalid-before-selection', '027', call => {
  const invalid = structuredClone(second);
  invalid.resources[0].inline.selected = 'missing-case';
  assert.deepEqual(call('save', { project: invalid }), { saved: false, writes: [], reason: 'invalid resource' });
  checkReopen(call('open'), first);
  assert.equal(call('open', { project: second }).stored, null);
});
for (const fault of ['reject-entry', 'reject-selector', 'stop-after-entry']) {
  scenario(fault, '027', call => {
    const result = call('save', { project: second, fault });
    if (fault !== 'stop-after-entry') {
      assert.equal(result.saved, false);
      assert.deepEqual(result.writes, fault === 'reject-entry' ? ['entry'] : ['entry', 'selector']);
    }
    checkReopen(call('open'), first);
    const candidate = call('open', { project: second });
    assert.equal(candidate.stored, fault === 'reject-entry' ? null : JSON.stringify(second));
    assert.deepEqual(candidate.opened, first);
  });
}
for (const [id, raw, reason] of [
  ['missing-entry', null, 'missing project'],
  ['truncated-entry', '{"format":', 'malformed'],
  ['wrong-project', JSON.stringify(second), 'wrong project'],
  ['case-only', JSON.stringify(first.resources[0].inline.cases[0]), 'invalid project'],
  ['invalid-workspace', JSON.stringify({
    ...first, resources: [{ ...first.resources[0], inline: { selected: 'absent', cases: [] } }],
  }), 'invalid resource'],
  ['unsupported-resource', JSON.stringify({ ...first, resources: first.resources.slice(1) }), 'invalid project'],
]) {
  scenario(id, '027', call => {
    assert.ok(call('damage', { raw }).damaged);
    assert.deepEqual(call('open'), { id: first.projectId, stored: raw, reason });
  });
}

export function makePlan(inventory) {
  const model = inventory.find(m => m.identifier === 'OMI-SPEC-360');
  const profile = 'urn:omi:profile:case-coverage-review:0.2.0';
  return {
    profile, specification: model.identifier, version: model.version, sourceSha256: model.sourceSha256,
    scope, role: scope.role, fixtureSha256: digest(fixture), adapterManifestSha256: digest(read('studio.json')),
    runnerSha256: digest(read('run.mjs')), workerSha256: digest(read('adapter.mjs')),
    cases: cases.map(({ id, requirement }) => ({ id, requirement })),
  };
}

async function run(source) {
  if (process.platform !== 'linux' || process.versions.node.split('.')[0] !== '24')
    throw new Error('The declared scope requires Linux and Node 24');
  const inventory = await collectRequirementInventory();
  const plan = makePlan(inventory);
  const profile = plan.profile;
  const build = 'studio-' + pin.commit;
  const results = [];
  const temp = mkdtempSync(join(tmpdir(), 'omi-recovery-'));
  try {
    // Execute only the reviewed byte set, not a checkout's hooks, package scripts or dependencies.
    const root = join(temp, 'studio');
    for (const [file, hash] of Object.entries(pin.sha256)) {
      assert.match(file, /^src\/(?:[a-zA-Z]+\/)+[a-zA-Z]+\.(ts|js)$/);
      const data = readFileSync(join(source, file));
      assert.equal(digest(data), hash, 'Unexpected Studio source ' + file);
      mkdirSync(dirname(join(root, file)), { recursive: true });
      writeFileSync(join(root, file), data);
    }
    writeFileSync(join(root, 'package.json'), '{"type":"module"}');
    for (const { id, exercise } of cases) {
      const call = session(root, join(temp, id + '.sqlite'));
      try {
        assert.deepEqual(call('save'), { saved: true, writes: ['entry', 'selector'] });
        exercise(call);
        results.push({ caseId: id, status: 'pass' });
      } catch (error) {
        console.error(id, error);
        results.push({ caseId: id, status: error instanceof assert.AssertionError ? 'fail' : 'error' });
      }
    }
  } finally {
    rmSync(temp, { recursive: true, force: true });
  }
  const observation = { profile, build, scope, planSha256: digest(bytes(plan)), results };
  const report = reviewCaseCoverage(inventory, bytes(plan), bytes(observation), build, scope);
  console.log(JSON.stringify({
    format: 'omi-studio-project-recovery', revision: '0.1.0', studioCommit: pin.commit,
    node: process.version, completeConformance: false, planText: JSON.stringify(plan), run: observation, report,
  }, null, 2));
  if (results.some(r => r.status !== 'pass')) process.exitCode = 1;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  if (!process.argv[2]) throw new Error('Usage: node tests/project-recovery/run.mjs STUDIO_CHECKOUT');
  await run(resolve(process.argv[2]));
}
