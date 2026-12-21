import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { reviewCaseCoverage } from '../../../scripts/review-case-coverage.mjs';
import { reviewResearchProject } from '../../../scripts/review-research-project.mjs';
import { reviewInlineEdit } from '../../../scripts/review-inline-edit.mjs';

export const read = path => readFileSync(new URL(path, import.meta.url));
export const sha = bytes => createHash('sha256').update(bytes).digest('hex');
export const pin = JSON.parse(read('../studio.json'));
export const source = read('../../../static/examples/research-project/mechanics-1.json');
export const before = JSON.parse(source);
export const edited = structuredClone(before);
edited.resources[0].inline.cases[0].tables[2][0][2] = '-9';
edited.updatedAt = '2026-12-21T00:00:00.000Z';
export const expected = Buffer.from(JSON.stringify(edited));

// The transfer receipt comes from a distinct job output, never from the restored file.
export function accept(bytes, receipt) {
  if (bytes.length > 2 * 1024 * 1024) throw new Error('LIMIT');
  if (bytes.length !== receipt.size || sha(bytes) !== receipt.digest) throw new Error('TRANSFER_MISMATCH');
  if (reviewResearchProject(bytes).outcome !== 'valid-within-scope') throw new Error('INVALID_ENVELOPE');
  const selection = { projectId: before.projectId, resourceId: 'beam-set', resourceType: 'org.omi.mechanics',
    mediaType: 'application/json', schemaVersion: '1' };
  const verdict = reviewInlineEdit(source, bytes, selection);
  if (verdict.outcome !== 'valid-within-scope') throw new Error(verdict.code);
  // A stale but well-formed project is not the selected backup.
  if (sha(bytes) !== sha(expected)) throw new Error('REVISION_MISMATCH');
}

export const suites = {
  browser: [
    ['restart-and-reopen', '027'], ['same-id-separate-keys', '011'], ['quota-failure', '027'],
    ['corrupt-no-fallback', '027'], ['edit-export-preserves-resources', '026'],
  ],
  webdav: [
    ['write-readback-digest', '010'], ['offline-retains-local-copy', '013'],
    ['conditional-update', '014'], ['stale-write-keeps-both-candidates', '014'],
    ['restore-verified-revision', '027'],
  ],
  transfer: [
    ['verify-received-bytes', '010'], ['reject-truncated', '010'], ['reject-byte-change', '010'],
    ['reject-wrong-project', '027'], ['reject-stale-revision', '027'],
    ['restore-in-empty-profile', '026'], ['restart-restored-profile', '027'],
  ],
};

export function assessment(inventory, suite, browser, results, transport) {
  const spec = inventory.find(m => m.identifier === 'OMI-SPEC-360');
  const profile = 'urn:omi:profile:case-coverage-review:0.2.0';
  const scope = { module: 'org.omi.mechanics', schemaVersion: '1', operation: suite + '-project-recovery',
    role: 'project-consumer', environment: 'chromium-' + browser + '-' + transport,
    placement: 'local', evidence: 'synthetic' };
  const plan = { profile, specification: spec.identifier, version: spec.version, sourceSha256: spec.sourceSha256,
    scope, role: scope.role, fixture: sha(source), revision: sha(expected), manifest: sha(read('../studio.json')),
    runner: sha(read('run.mjs')), contract: sha(read('contract.mjs')), server: sha(read('dav.py')),
    dependencies: sha(read('package-lock.json')), python: sha(read('requirements.txt')),
    cases: suites[suite].map(([id, suffix]) => ({ id, requirement: 'REQ-PRJ-' + suffix })) };
  const planText = JSON.stringify(plan);
  const build = 'studio-' + pin.commit;
  const run = { profile, scope, build, planSha256: sha(planText), results };
  const report = reviewCaseCoverage(inventory, Buffer.from(planText), Buffer.from(JSON.stringify(run)), build, scope);
  assert.equal(report.coverage, 'incomplete');
  return { planText, run, report };
}
