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

// The published observations bind the exact plans from run 50729652418.
// Rebuilding them from today's lockfiles would silently change their environment.
const archivedDigests = {
  browser: '19fe0066d08e37c1226ed8d37225200e1a7de38ca2198359c56d33dbc4bfb1dc',
  webdav: '9fc760f8e0202d335f62dc0aaa0329bd93af2497f81cef33b3c9d3b775b3b6b1',
  transfer: 'e6b23ca73acb81760e607479899393d8a07648769014e80373025bd31989b85d',
};

test('new portability plans bind the dependencies actually selected for the run', () => {
  const plan = JSON.parse(assessment(inventory, 'webdav', 'test', [], 'fixture').planText);
  assert.equal(plan.python, sha(read('requirements.txt')));
  assert.equal(plan.dependencies, sha(read('package-lock.json')));
});

function verifyPair(send, receive) {
  for (const [phase, record, job, names] of [
    ['send', send, 'sender', ['browser', 'webdav']],
    ['receive', receive, 'recipient', ['transfer']],
  ]) {
    assert.equal(record.phase, phase);
    assert.equal(record.studio, pin.commit);
    assert.equal(record.format, 'omi-project-portability');
    assert.equal(record.completeConformance, false);
    assert.equal(record.chromium, '159.0.8154.58');
    assert.equal(record.ci.repository, 'open-manuscript-initiative/omi');
    assert.equal(record.ci.run, '50729652418');
    assert.equal(record.ci.job, job);
    assert.equal(record.ci.attempt, '1');
    assert.equal(record.ci.sha, 'b15c4e66d1236793e5d2e7757d30d984fce24bdc');
    assert.deepEqual(record.receipt, receipt(expected));
    assert.deepEqual(Object.keys(record.suites), names);
    for (const name of names) {
      const transport = { browser: 'profile', webdav: 'loopback-wsgidav', transfer: 'actions-artifact' }[name];
      const results = suites[name].map(([caseId]) => ({ caseId, status: 'pass' }));
      const { planText, run, report } = record.suites[name];
      assert.equal(sha(planText), archivedDigests[name]);
      const scope = { module: 'org.omi.mechanics', schemaVersion: '1', operation: name + '-project-recovery',
        role: 'project-consumer', environment: 'chromium-' + record.chromium + '-' + transport,
        placement: 'local', evidence: 'synthetic' };
      assert.deepEqual(run.results, results);
      const reviewed = reviewCaseCoverage(inventory, Buffer.from(planText), bytes(run), 'studio-' + pin.commit, scope);
      assert.equal(reviewed.coverage, 'incomplete');
      assert.deepEqual(report, reviewed);
    }
  }
}

test('published sender and recipient evidence must describe the same hosted transfer and complete plans', () => {
  const load = phase => JSON.parse(read('../../../static/evidence/project-portability-' + phase + '-2026-12-21.json'));
  const sender = load('send');
  const recipient = load('receive');
  verifyPair(sender, recipient);
  for (const change of [
    r => r.suites.transfer.planText += ' ',
    r => r.ci.run = '1',
    r => r.ci.job = 'sender',
    r => r.receipt.size--,
    r => r.suites.transfer.run.scope.environment = 'local-replay',
    r => r.suites.transfer.run.results.pop(),
    r => r.suites.transfer.report.coverage = 'all-mapped-cases-passed',
    r => r.completeConformance = true,
  ]) {
    const changed = structuredClone(recipient);
    change(changed);
    assert.throws(() => verifyPair(sender, changed));
  }
});
