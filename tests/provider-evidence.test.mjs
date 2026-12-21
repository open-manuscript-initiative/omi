import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import { makeReport } from './project-recovery/providers/run.mjs';
import { manifest, object, receipt } from './project-recovery/providers/adapter.mjs';
import { accept, expected, pin } from './project-recovery/browser/contract.mjs';

const read = file => readFileSync(new URL('../' + file, import.meta.url));
const historical = JSON.parse(read('static/evidence/project-provider-nextcloud-2026-12-21.json'));
const cases = ['save-verified-bytes', 'other-account-isolated', 'read-after-service-restart',
  'reject-truncated-object', 'reject-foreign-project', 'provider-readback', 'preserve-mixed-project', 'cold-reopen'];
const results = cases.map(caseId => ({ caseId, status: 'pass' }));

test('Nextcloud restart binds the published cases to the adapter sources and isolated server', async () => {
  const reproduced = await makeReport('nextcloud', 'isolated', results, '33.0.12.2');
  assert.deepEqual(historical, { ...reproduced, ci: {
    run: '50738389166', job: 'isolated', sha: 'b84a3fdb0809fd61c6f0c734e84aec5746a3ced8',
  } });
  assert.equal(historical.report.coverage, 'incomplete');
  assert.equal(manifest.commit, pin.commit);
  assert.ok(read('.github/workflows/spec-360-providers.yml').toString().includes('ref: ' + manifest.commit));
});

test('a provider, role or result cannot be silently promoted to wider coverage', async () => {
  await assert.rejects(makeReport('onedrive', 'isolated', results, '33.0.12.2'));
  await assert.rejects(makeReport('nextcloud', 'external-read', results));
  await assert.rejects(makeReport('nextcloud', 'isolated', results.slice(1), '33.0.12.2'));
  const failed = structuredClone(results);
  failed[2].status = 'fail';
  await assert.rejects(makeReport('nextcloud', 'isolated', failed, '33.0.12.2'));
  for (const provider of ['dropbox', 'onedrive', 'google-drive', 'nextcloud']) {
    const external = await makeReport(provider, 'external-read', results.slice(-3));
    assert.equal(external.report.scope.environment, provider + '-external-read-node24');
    assert.equal(external.report.coverage, 'incomplete');
    assert.equal(external.run.results.length, 3);
  }
});

test('published provider fixture matches the trusted 1,127-byte revision exactly', () => {
  const data = read('static/examples/project-recovery/' + object);
  assert.equal(data.length, 1127);
  assert.deepEqual(data, expected);
  accept(data, receipt);
});
