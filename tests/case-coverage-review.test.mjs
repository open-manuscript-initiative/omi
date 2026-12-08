import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import test from 'node:test';
import { collectRequirementInventory } from '../scripts/spec-requirement-inventory.mjs';
import { reviewCaseCoverage } from '../scripts/review-case-coverage.mjs';

const inventory = await collectRequirementInventory();
const model = inventory.find(m => m.identifier === 'OMI-SPEC-360');
const profile = 'urn:omi:profile:case-coverage-review:0.1.0';
const build = 'reference-build-42';
const encode = value => Buffer.from(JSON.stringify(value));
function records() {
  const cases = model.requirements.map(id => ({ id: 'check-' + id, requirement: id }));
  const plan = { profile, specification: model.identifier, version: model.version, sourceSha256: model.sourceSha256, role: 'project-consumer', cases };
  const run = { profile, build, results: cases.map(c => ({ caseId: c.id, status: 'pass' })) };
  return { plan, run };
}
function evaluate({ plan, run }) {
  const bytes = encode(plan);
  run.planSha256 ??= createHash('sha256').update(bytes).digest('hex');
  return reviewCaseCoverage(inventory, bytes, encode(run), build);
}

test('coverage enumerates all canonical requirements and keeps results within the named build and role', () => {
  const r = evaluate(records());
  assert.equal(r.coverage, 'all-mapped-cases-passed');
  assert.equal(r.build, build);
  assert.deepEqual(r.requirements.map(row => row.id), model.requirements);
  assert.equal(model.requirements.length, 24);
});

test('missing mappings and cases stay visible alongside skip, error and explicit not-run', () => {
  const { plan, run } = records();
  plan.cases.pop();
  run.results.pop();
  run.results.shift();
  for (const [i, status] of ['skip', 'error', 'not-run'].entries()) run.results[i].status = status;
  const r = evaluate({ plan, run });
  assert.equal(r.coverage, 'incomplete');
  assert.deepEqual(r.requirements.slice(0, 4).map(row => row.cases[0].status), ['not-run', 'skip', 'error', 'not-run']);
  assert.equal(r.requirements.at(-1).outcome, 'unmapped');
});

test('reported failure takes precedence within one requirement and across an incomplete plan', () => {
  const { plan, run } = records();
  plan.cases.push({ id: 'second-case', requirement: plan.cases[0].requirement });
  run.results.push({ caseId: 'second-case', status: 'fail' });
  run.results.shift();
  run.results.shift();
  const r = evaluate({ plan, run });
  assert.equal(r.coverage, 'reported-failure');
  assert.equal(r.requirements[0].outcome, 'reported-failure');
  assert.equal(r.requirements[1].outcome, 'incomplete');
});

test('stale bindings and duplicate or foreign observations are rejected', () => {
  for (const [change, code] of [
    [x => x.plan.version = '0.1.0', 'SPECIFICATION_MISMATCH'],
    [x => x.plan.sourceSha256 = '0'.repeat(64), 'SPECIFICATION_MISMATCH'],
    [x => x.run.planSha256 = '0'.repeat(64), 'PLAN_DIGEST_MISMATCH'],
    [x => x.run.build = 'other', 'BUILD_MISMATCH'],
    [x => x.plan.cases.push(x.plan.cases[0]), 'INVALID_CASE_MAPPING'],
    [x => x.plan.cases[0].requirement = 'REQ-CON-001', 'INVALID_CASE_MAPPING'],
    [x => x.run.results.push(x.run.results[0]), 'INVALID_CASE_RESULT'],
    [x => x.run.results[0].caseId = 'unknown', 'INVALID_CASE_RESULT'],
    [x => x.run.results[0].status = 'approved', 'INVALID_CASE_RESULT'],
  ]) {
    const x = records();
    change(x);
    assert.throws(() => evaluate(x), new RegExp(code));
  }
});

test('invalid input, duplicate JSON members and oversized plans cannot yield coverage', () => {
  const { plan } = records();
  const bytes = '{"role":"duplicate",' + JSON.stringify(plan).slice(1);
  assert.throws(() => reviewCaseCoverage(inventory, Buffer.from(bytes), Buffer.alloc(0), build), { code: 'DUPLICATE_KEY' });
  assert.throws(() => reviewCaseCoverage(inventory, Buffer.alloc(1024 * 1024 + 1), Buffer.alloc(0), build), /INPUT_LIMIT/);
});
