import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { collectRequirementInventory } from '../scripts/spec-requirement-inventory.mjs';
import { december14Inventory, evidencePath, inspectReconciliation, verifyReconciliation } from '../scripts/validate-studio-spec-reconciliation.mjs';

const reportUrl = new URL('../' + evidencePath, import.meta.url);

test('historical Studio review keeps its original scope after SPEC-311 activation', async () => {
  const result = await verifyReconciliation();
  assert.equal(result.reviewedDrafts, 25);
  assert.deepEqual(result.outsideSnapshot, ['OMI-SPEC-311']);
  assert.ok(result.sourceBoundObservations > 0);
});

test('missing models, wrong-owner requirement IDs and conformance inflation are rejected', async () => {
  const inventory = december14Inventory(await collectRequirementInventory());
  const report = JSON.parse(await readFile(reportUrl, 'utf8'));
  const missing = structuredClone(report);
  missing.models.pop();
  assert.throws(() => inspectReconciliation(missing, inventory));
  const overstated = { ...report, completeConformance: true };
  assert.throws(() => inspectReconciliation(overstated, inventory));
  const wrongOwner = structuredClone(report);
  wrongOwner.models.find(x => x.identifier === 'OMI-SPEC-230').requirements = ['REQ-TRN-084'];
  assert.throws(() => inspectReconciliation(wrongOwner, inventory), /REQ-TRN-084/);
});

test('a stale publication or rendering review cannot cover a newer draft', async () => {
  const inventory = december14Inventory(await collectRequirementInventory());
  for (const id of ['OMI-SPEC-230', 'OMI-SPEC-240']) {
    const report = JSON.parse(await readFile(reportUrl, 'utf8'));
    report.models.find(row => row.identifier === id).version = '0.3.0';
    assert.throws(() => inspectReconciliation(report, inventory), new RegExp(id + ' review version'));
  }
});
