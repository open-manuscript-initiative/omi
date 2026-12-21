import assert from 'node:assert/strict';
import test from 'node:test';
import { collectRequirementInventory } from '../scripts/spec-requirement-inventory.mjs';
import { reviewCaseCoverage } from '../scripts/review-case-coverage.mjs';
import { accept, assessment, before, edited, expected, pin, read, sha, suites } from './project-recovery/browser/contract.mjs';

const inventory = await collectRequirementInventory();
const bytes = value => Buffer.from(JSON.stringify(value));
const receipt = data => ({ size: data.length, digest: sha(data) });

test('a complete, independently selected project and revision must match the transport receipt', () => {
  const valid = receipt(expected);
  accept(expected, valid);
  assert.throws(() => accept(expected, { ...valid, size: valid.size - 1 }), /TRANSFER_MISMATCH/);
  assert.throws(() => accept(expected, { ...valid, digest: '0'.repeat(64) }), /TRANSFER_MISMATCH/);
  for (const [candidate, reason] of [
    [bytes({ ...edited, projectId: 'other' }), /PROJECT_MISMATCH/],
    [bytes({ ...edited, resources: edited.resources.slice(0, 1) }), /UNRELATED_CHANGE/],
    [bytes(before), /REVISION_MISMATCH/],
    [bytes(edited.resources[0].inline.cases[0]), /INVALID_ENVELOPE/],
    [Buffer.from('{"version":"9",' + expected.toString().slice(1)), /INVALID_ENVELOPE/],
    [Buffer.alloc(2 * 1024 * 1024 + 1), /LIMIT/],
  ]) assert.throws(() => accept(candidate, receipt(candidate)), reason);
});

test('WebDAV, browser and transfer results cannot substitute for each other', () => {
  const scopes = Object.entries(suites).map(([suite, cases]) =>
    assessment(inventory, suite, 'test', cases.map(([caseId]) => ({ caseId, status: 'pass' })), 'fixture'));
  for (const a of scopes) {
    for (const b of scopes.filter(s => s !== a)) {
      assert.throws(() => reviewCaseCoverage(inventory, Buffer.from(a.planText), bytes(a.run),
        a.run.build, b.run.scope), /SCOPE_MISMATCH/);
    }
    assert.equal(a.report.coverage, 'incomplete');
  }
  assert.ok(read('../../../.github/workflows/spec-360-portability.yml').toString().includes('ref: ' + pin.commit));
});
