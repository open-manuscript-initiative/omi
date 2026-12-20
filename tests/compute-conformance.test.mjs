import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { reviewComputeObservation } from '../scripts/review-compute-observation.mjs';
import { coverageIndex, runComputeCoverage } from '../scripts/run-compute-coverage.mjs';
import { computeChallenges } from './fixtures/compute-observations.mjs';

const read = path => JSON.parse(readFileSync(new URL('../' + path, import.meta.url)));
const original = read('proposals/open-compute-interface/conformance/requirement-coverage.json');
const { clauses } = read('static/examples/open-compute/role-map-1.json');
const cases = computeChallenges();

test('the supplemental suite targets exactly the 13 review-only clauses in the original package', () => {
  const gaps = original.requirements.filter(row => row.offlineStatus === 'review-required');
  assert.equal(gaps.length, 13);
  assert.equal(new Set(cases.map(c => c.id)).size, cases.length);
  const target = new Set(gaps.map(gap => clauses.find(row => row.clause === gap.requirement).requirement));
  assert.deepEqual(new Set(cases.map(c => c.requirement)), target);
  for (const id of target) {
    const group = cases.filter(c => c.requirement === id);
    assert.ok(group.some(c => c.expected === 'MATCH'), id);
    assert.ok(group.some(c => c.expected !== 'MATCH'), id);
    const roles = clauses.find(row => row.requirement === id).roles;
    for (const c of group) assert.ok(roles.includes(c.role), c.id);
  }
});

for (const c of cases) {
  test(c.requirement + ' ' + c.id + ' → ' + c.expected, () => {
    assert.equal(reviewComputeObservation(c.requirement, c.bytes, c.trusted), c.expected);
  });
}

test('invalid inputs never count as a policy rejection or an accepted observation', () => {
  const check = bytes => reviewComputeObservation('REQ-OCI-034', bytes, {});
  assert.equal(check(Buffer.from('{"protocol":"a","protocol":"b"}')), 'DUPLICATE_KEY');
  assert.equal(check(Buffer.from([0xff])), 'INVALID_UTF8');
  assert.equal(check(Buffer.alloc(65_537)), 'RESOURCE_LIMIT');
  assert.equal(check(Buffer.from('['.repeat(14) + ']'.repeat(14))), 'RESOURCE_LIMIT');
  assert.equal(check(Buffer.from('null')), 'INVALID_OBSERVATION');
  assert.throws(() => reviewComputeObservation('REQ-OCI-999', Buffer.from('{}'), {}), /UNSUPPORTED_REQUIREMENT/);
});

test('coverage preserves historical gaps, case identity and separate synthetic role assessments', async () => {
  const result = await runComputeCoverage('fixture-1');
  assert.deepEqual(coverageIndex(result), read('static/examples/open-compute/coverage-1.json'));
  assert.deepEqual(result.totals, { pass: cases.length, fail: 0, error: 0 });
  assert.equal(result.independent, false);
  assert.equal(result.completeConformance, false);
  assert.equal(result.historicalSuiteRerun, false);
  assert.equal(result.index.length, 39);
  assert.equal(result.index.filter(row => row.detachedCases.length).length, 13);
  for (const row of result.index) {
    assert.ok(row.externalReviewRequired && row.remainingEvidence);
    assert.ok(row.historicalTestNames.length || row.detachedCases.length, row.requirement);
    assert.equal(row.historicalStatus === 'review-required', row.detachedCases.length > 0);
  }
  assert.deepEqual(new Set(result.assessments.map(a => a.run.scope.role)), new Set(cases.map(c => c.role)));
  for (const { planText, run, report } of result.assessments) {
    assert.equal(createHash('sha256').update(planText).digest('hex'), run.planSha256);
    assert.equal(report.scope.evidence, 'synthetic');
    assert.equal(report.scope.placement, 'local');
    assert.equal(report.coverage, 'incomplete');
    assert.equal(report.build, 'fixture-1');
    assert.equal(report.requirements.length, 39);
    const mapped = report.requirements.filter(r => r.outcome !== 'unmapped');
    assert.ok(mapped.every(row => row.outcome === 'reported-pass'));
    const expected = cases.filter(c => c.role === report.role);
    assert.deepEqual(new Set(mapped.map(r => r.id)), new Set(expected.map(c => c.requirement)));
    assert.deepEqual(run.results.map(r => r.caseId), expected.map(c => c.id));
  }
});
