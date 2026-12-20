import assert from 'node:assert/strict';
import test from 'node:test';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { collectRequirementInventory } from '../scripts/spec-requirement-inventory.mjs';
import { reviewComputeTrace } from '../scripts/review-compute-trace.mjs';

const read = path => readFileSync(new URL('../' + path, import.meta.url), 'utf8');

test('the 311 package manifest matches the distributed bytes, including the review notice', () => {
  const root = new URL('../proposals/open-compute-interface/', import.meta.url);
  const manifest = readFileSync(new URL('SHA256SUMS', root), 'utf8');
  const files = new Set();
  for (const line of manifest.trimEnd().split('\n')) {
    assert.match(line, /^[a-f0-9]{64}  [A-Za-z0-9_-][A-Za-z0-9_./-]*$/);
    const [expected, path] = line.split('  ');
    assert.ok(!files.has(path) && !path.includes('..'));
    files.add(path);
    const bytes = readFileSync(new URL(path, root));
    assert.equal(createHash('sha256').update(bytes).digest('hex'), expected, path);
  }
  for (const path of ['README.md', 'draft.md', 'conformance/requirement-coverage.json'])
    assert.ok(files.has(path), path);
});

test('311 review covers every proposal clause once and references active parent versions only', async () => {
  const inventory = await collectRequirementInventory();
  const map = JSON.parse(read('static/examples/open-compute/role-map-1.json'));
  const proposal = 'proposals/open-compute-interface/';
  const coverage = JSON.parse(read(proposal + 'conformance/requirement-coverage.json'));
  const ids = [...read(proposal + 'draft.md').matchAll(/^\*\*(OCI-[A-Z]+\.\d+)/gm)].map(m => m[1]).sort();
  assert.equal(new Set(ids).size, 39);
  assert.deepEqual(map.clauses.map(x => x.clause).sort(), ids);
  assert.deepEqual(coverage.requirements.map(x => x.requirement).sort(), ids);
  assert.equal(coverage.requirements.filter(x => x.offlineStatus === 'partial-offline').length, 26);
  assert.equal(map.proposalVersion, coverage.proposalVersion);
  assert.equal(map.conformanceSuiteApproved, false);
  assert.equal(map.allocation, 'Active');
  assert.equal(map.lifecycle, 'Draft');
  assert.equal(map.specification, 'OMI-SPEC-311');
  const draft = inventory.find(m => m.identifier === map.specification);
  assert.equal(draft.status, map.lifecycle);
  assert.equal(draft.version, map.specificationVersion);
  assert.equal(draft.version, '0.1.0');
  const canonical = read(draft.path);
  const pairs = [...canonical.matchAll(/^\*\*(REQ-OCI-\d{3}):\*\* `(OCI-[A-Z]+\.\d+)`/gm)];
  assert.deepEqual(pairs.map(m => m[1]), draft.requirements);
  const crosswalk = map.clauses.map(row => [row.requirement, row.clause]);
  assert.deepEqual(pairs.map(m => [m[1], m[2]]), crosswalk);
  const historical = [...read(proposal + 'draft.md').matchAll(/^\*\*(OCI-[A-Z]+\.\d+)/gm)];
  assert.deepEqual(crosswalk, historical.map((m, i) => [
    'REQ-OCI-' + String(i + 1).padStart(3, '0'), m[1],
  ]));
  const parents = new Set();
  for (const [id, version] of Object.entries(map.dependencies)) {
    const parent = inventory.find(m => m.identifier === id);
    assert.equal(parent.version, version);
    for (const requirement of parent.requirements) parents.add(requirement);
  }
  for (const row of map.clauses) {
    assert.ok(row.roles.length && row.related.length);
    for (const role of row.roles) assert.ok(['client','provider','issuer','reviewer','verifier','publisher'].includes(role));
    for (const requirement of row.related) assert.ok(parents.has(requirement), requirement);
  }
});
const check = (...steps) => reviewComputeTrace(steps.map(step => ({
  attempt: 'a', ...(typeof step === 'string' ? { action: step } : step),
})));
const cleanup = { action: 'cleanup', result: 'confirmed' };
const receipt = state => ({ action: 'receipt', state });
const deliver = { action: 'deliver', current: true };
test('OCI-JOB.1/3: unavailable recovery stays unknown after cleanup, with no second upload', () => {
  const lost = ['submit', 'ambiguous', 'unavailable'];
  assert.deepEqual(check(...lost, cleanup), { execution: 'unknown', cleanup: 'confirmed', delivered: false });
  assert.throws(() => check(...lost, 'submit', cleanup), /RESUBMISSION/);
  assert.throws(() => check(...lost, receipt('completed'), cleanup), /INVALID_TRANSITION/);
  assert.throws(() => check('submit', { ...cleanup, attempt: 'b' }), /ATTEMPT_CHANGED/);
});
test('OCI-JOB.4: recovered progress is monotone and terminal states cannot restart', () => {
  assert.throws(() => check('submit', receipt('running'), receipt('queued'), cleanup), /INVALID_RECEIPT/);
  for (const terminal of ['completed', 'failed', 'cancelled'])
    assert.throws(() => check('submit', receipt(terminal), receipt('running'), cleanup), /INVALID_TRANSITION/);
  for (const state of ['failed', 'cancelled'])
    assert.throws(() => check('submit', receipt(state), 'verified', cleanup), /INVALID_TRANSITION/);
});
test('OCI-APPROVAL.4 and OCI-CLEANUP.1: delivery requires current authority and separate cleanup reporting', () => {
  const done = ['submit', 'ambiguous', receipt('running'), receipt('completed'), 'verified'];
  assert.deepEqual(check(...done, { ...cleanup, result: 'unconfirmed' }, deliver),
    { execution: 'completed', cleanup: 'unconfirmed', delivered: true });
  assert.throws(() => check(...done), /CLEANUP_MISSING/);
  assert.throws(() => check(...done, cleanup, { ...deliver, current: false }), /DELIVERY_WITHHELD/);
  assert.throws(() => check(...done, cleanup, 'cancel', deliver), /DELIVERY_WITHHELD/);
  assert.throws(() => check('submit', 'cancel'), /CLEANUP_MISSING/);
  assert.equal(check('submit', 'cancel', cleanup).delivered, false);
});
