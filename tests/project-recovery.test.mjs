import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { reviewCaseCoverage } from '../scripts/review-case-coverage.mjs';
import { collectRequirementInventory } from '../scripts/spec-requirement-inventory.mjs';
import { checkReopen, makePlan, scope } from './project-recovery/run.mjs';

const read = file => readFileSync(new URL(file, import.meta.url), 'utf8');
const inventory = await collectRequirementInventory();
const pin = JSON.parse(read('project-recovery/studio.json'));
const published = JSON.parse(read('../static/evidence/project-recovery-2026-12-21.json'));
const fixture = JSON.parse(read('../static/examples/research-project/mechanics-1.json'));

function verify(evidence) {
  assert.equal(evidence.format, 'omi-studio-project-recovery');
  assert.equal(evidence.completeConformance, false);
  assert.equal(evidence.studioCommit, pin.commit);
  assert.match(evidence.node, /^v24\./);
  const plan = makePlan(inventory);
  assert.equal(evidence.planText, JSON.stringify(plan));
  const result = reviewCaseCoverage(inventory, Buffer.from(evidence.planText),
    Buffer.from(JSON.stringify(evidence.run)), 'studio-' + pin.commit, scope);
  assert.deepEqual(evidence.report, result);
  assert.deepEqual(evidence.run.results, plan.cases.map(c => ({ caseId: c.id, status: 'pass' })));
  assert.equal(result.coverage, 'incomplete');
  assert.deepEqual(result.requirements.filter(r => r.outcome === 'reported-pass').map(r => r.id).sort(),
    ['REQ-PRJ-011', 'REQ-PRJ-026', 'REQ-PRJ-027']);
}

test('SPEC-350 binds the published recovery report to the reviewed adapter, plan and scope', () => {
  verify(published);
  assert.equal(published.run.results.length, 13);
  assert.ok(read('../.github/workflows/core-model-review.yml').includes('ref: ' + pin.commit));
});

test('reject a stale or inflated recovery report, a different environment and incomplete reruns', () => {
  for (const change of [
    e => e.completeConformance = true,
    e => e.studioCommit = '0'.repeat(40),
    e => e.planText += ' ',
    e => e.run.scope.environment = 'android',
    e => e.run.build = 'unrelated',
    e => e.run.results.pop(),
    e => e.run.results[0].status = 'skip',
    e => e.report.coverage = 'all-mapped-cases-passed',
  ]) {
    const changed = structuredClone(published);
    change(changed);
    assert.throws(() => verify(changed));
  }
});

test('a valid-looking returned project cannot mask a bad selector, lost data or invalid stored bytes', () => {
  const clean = { id: fixture.projectId, stored: JSON.stringify(fixture), opened: fixture };
  checkReopen(clean, fixture);
  for (const change of [
    r => r.id = 'foreign',
    r => r.stored = null,
    r => r.stored = '{"projectId":"other",' + r.stored.slice(1),
    r => r.stored = JSON.stringify({ ...fixture, resources: fixture.resources.slice(0, 1) }),
    r => r.opened.resources[1].inline.title = 'other',
    r => delete r.opened.extensions,
    r => r.opened.resources[2].inline.unrecognized.reverse(),
  ]) {
    const altered = structuredClone(clean);
    change(altered);
    assert.throws(() => checkReopen(altered, fixture));
  }
});
