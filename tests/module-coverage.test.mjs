import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { collectRequirementInventory } from '../scripts/spec-requirement-inventory.mjs';
import { reviewCaseCoverage } from '../scripts/review-case-coverage.mjs';

const inventory = await collectRequirementInventory();
const model = inventory.find(m => m.identifier === 'OMI-SPEC-360');
const scope = JSON.parse(readFileSync(new URL('../static/examples/module-assessment/scope-1.json', import.meta.url)));
const profile = 'urn:omi:profile:case-coverage-review:0.2.0';
const bytes = x => Buffer.from(JSON.stringify(x));
function check(change = () => {}, expected = scope) {
  const plan = { profile, specification: model.identifier, version: model.version,
    sourceSha256: model.sourceSha256, role: scope.role, scope: { ...scope },
    cases: [{ id: 'beam', requirement: 'REQ-PRJ-026' }] };
  const run = { profile, build: 'fixture-1', scope: { ...scope }, results: [{ caseId: 'beam', status: 'pass' }] };
  change(plan, run);
  run.planSha256 = createHash('sha256').update(bytes(plan)).digest('hex');
  return reviewCaseCoverage(inventory, bytes(plan), bytes(run), 'fixture-1', expected);
}
test('REQ-CON-039/041: a scoped pass is partial, skip remains incomplete and failure is retained', () => {
  const result = check();
  assert.deepEqual(result.scope, scope);
  assert.equal(result.coverage, 'incomplete');
  const status = value => check((p, r) => r.results[0].status = value).requirements.find(x => x.id === 'REQ-PRJ-026').outcome;
  assert.equal(status('pass'), 'reported-pass');
  assert.equal(status('skip'), 'incomplete');
  assert.equal(status('fail'), 'reported-failure');
});
test('REQ-CON-040: the trusted selection, plan and observation must each match', () => {
  for (const [k, v] of Object.entries({ module: 'org.omi.genealogy', schemaVersion: '2', operation: 'export',
    role: 'producer', environment: 'android', placement: 'delegated', evidence: 'observed' })) {
    assert.throws(() => check((p, r) => r.scope[k] = v), /SCOPE_MISMATCH/);
    assert.throws(() => check((p, r) => p.scope[k] = r.scope[k] = v), /SCOPE_MISMATCH/);
    assert.throws(() => check(undefined, { ...scope, [k]: v }), /SCOPE_MISMATCH/);
  }
  assert.throws(() => check(p => p.role = 'producer'), /SCOPE_MISMATCH/);
  assert.throws(() => check((p, r) => delete r.scope), /SCOPE_MISMATCH/);
  assert.throws(() => check(undefined, null), /SCOPE_MISMATCH/);
  const extended = { ...scope, certified: true };
  assert.throws(() => check((p, r) => p.scope = r.scope = extended, extended), /SCOPE_MISMATCH/);
});
test('module scope cannot fall back to a legacy or mixed profile', () => {
  const legacy = 'urn:omi:profile:case-coverage-review:0.1.0';
  assert.throws(() => check(p => p.profile = legacy), /PROFILE_MISMATCH/);
  assert.throws(() => check((p, r) => {
    p.profile = r.profile = legacy;
    delete p.scope;
    delete r.scope;
  }), /SCOPED_PROFILE_REQUIRED/);
});
