import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { collectRequirementInventory } from '../scripts/spec-requirement-inventory.mjs';
import { december14Inventory, evidencePath, inspectReconciliation, verifyReconciliation, releasePath, inspectReleaseReview, followUpPath, inspectFollowUp } from '../scripts/validate-studio-spec-reconciliation.mjs';

const reportUrl = new URL('../' + evidencePath, import.meta.url);

test('historical Studio review keeps its original scope after SPEC-311 activation', async () => {
  const result = await verifyReconciliation();
  assert.equal(result.reviewedDrafts, 26);
  assert.deepEqual(result.outsideSnapshot, []);
  assert.equal(result.historical['2026-12-14'].reviewedDrafts, 25);
  assert.deepEqual(result.historical['2026-12-14'].outsideSnapshot, ['OMI-SPEC-311']);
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

const readRelease = async () => JSON.parse(await readFile(new URL('../' + releasePath, import.meta.url), 'utf8'));

test('Studio 1.0.0 records all active Drafts including SPEC-311 and keeps exchange checks separate', async () => {
  const inventory = await collectRequirementInventory();
  const report = await readRelease();
  assert.deepEqual(inspectReleaseReview(report, inventory), { version: '1.0.0', reviewedDrafts: 26, tests: 389, exchangeTests: 63 });
  // Pin the original file-to-Draft mapping and results separately from the
  // multilingual review notes. Matching totals alone cannot detect swapped suites.
  const digest = value => createHash('sha256').update(JSON.stringify(value)).digest('hex');
  assert.equal(digest(report.models.map(({identifier, version, sourceSha256, suite}) =>
    [identifier, version, sourceSha256, suite])), 'b720c1cd7087b4ed2fa3e8951a7139e87877a5280e74effa94c629f0d72b4585');
  assert.equal(digest(report.publicationExchange.report), 'bbc9e35a97a2b0f8830854041d5a157d561c4771eb12abeea147e8c0749e6a2c');
  assert.equal(report.models.find(m => m.identifier === 'OMI-SPEC-311').suite.counts.pass, 8);
  assert.deepEqual(report.models.filter(m => m.classification === 'related').map(m => m.identifier),
    ['OMI-SPEC-220', 'OMI-SPEC-310']);
  assert.equal(report.models.filter(m => m.classification === 'bounded').length, 24);
});

test('rejects mixed builds, wrong Drafts, missing or double-counted cases and inflated claims', async () => {
  const inventory = await collectRequirementInventory();
  const original = await readRelease();
  for (const change of [
    r => r.models.pop(),
    r => r.models[0].suite.commit = '1'.repeat(40),
    r => r.models[0].sourceSha256 = 'a'.repeat(64),
    r => r.models[0].requirements = ['REQ-OCI-027'],
    r => r.models[0].suite.counts.skipped++,
    r => r.models[0].suite.status = 'failed',
    r => r.models[0].suite.files.push(r.models[1].suite.files[0]),
    r => r.publicationExchange.report.omiCommit = 'a'.repeat(40),
    r => r.publicationExchange.report.cases[0].status = 'not-run',
    r => r.publicationExchange.report.cases.pop(),
    r => r.completeConformance = true,
    r => r.independent = true,
  ]) {
    const report = structuredClone(original);
    change(report);
    assert.throws(() => inspectReleaseReview(report, inventory));
  }
});

test('the post-release supplement binds two suites to one PR run and their respective Drafts', async () => {
  const inventory = await collectRequirementInventory();
  const original = JSON.parse(await readFile(new URL('../' + followUpPath, import.meta.url), 'utf8'));
  assert.deepEqual(inspectFollowUp(original, inventory), {pullRequest: 1665, tests: 26});
  for (const change of [
    r => r.studioVersion = '1.0.0',
    r => r.models.pop(),
    r => r.models[0].suite.commit = r.studioCommit,
    r => r.models[0].requirements = ['REQ-API-004'],
    r => r.models[0].sourceSha256 = 'a'.repeat(64),
    r => r.models[0].suite.files.reverse(),
    r => r.models[0].suite.counts.skipped++,
    r => r.models[1].suite.status = 'failed',
    r => r.models[1].suite.counts.tests = r.models[1].suite.counts.pass = 10,
    r => r.completeConformance = true,
  ]) {
    const changed = structuredClone(original);
    change(changed);
    assert.throws(() => inspectFollowUp(changed, inventory));
  }
});
