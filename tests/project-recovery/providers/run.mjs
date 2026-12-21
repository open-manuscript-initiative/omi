import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { accept, expected, sha } from '../browser/contract.mjs';
import { liveRead, manifest, object, providers, receipt, verifyAndReopen, withStudio } from './adapter.mjs';
import { collectRequirementInventory } from '../../../scripts/spec-requirement-inventory.mjs';
import { reviewCaseCoverage } from '../../../scripts/review-case-coverage.mjs';

const encode = data => Buffer.from(JSON.stringify(data));
const common = [
  ['provider-readback', '010'], ['preserve-mixed-project', '026'], ['cold-reopen', '027'],
];
const isolated = [
  ['save-verified-bytes', '010'], ['other-account-isolated', '011'], ['read-after-service-restart', '010'],
  ['reject-truncated-object', '010'], ['reject-foreign-project', '027'],
];

export async function makeReport(provider, mode, results, serverVersion) {
  assert.ok(providers.includes(provider));
  assert.ok(mode === 'external-read' || (provider === 'nextcloud' && mode === 'isolated'));
  const inventory = await collectRequirementInventory();
  const model = inventory.find(m => m.identifier === 'OMI-SPEC-360');
  const scope = { module: 'org.omi.mechanics', schemaVersion: '1', role: 'project-consumer',
    operation: 'provider-recovery', placement: 'local', evidence: 'synthetic',
    environment: provider + '-' + mode + '-node24' };
  const profile = 'urn:omi:profile:case-coverage-review:0.2.0';
  const build = 'studio-' + manifest.commit;
  const cases = (mode === 'isolated' ? [...isolated, ...common] : common)
    .map(([id, suffix]) => ({ id, requirement: 'REQ-PRJ-' + suffix }));
  assert.deepEqual(results, cases.map(c => ({ caseId: c.id, status: 'pass' })));
  const files = ['adapter.mjs', 'run.mjs', 'studio.json', '../studio.json', '../adapter.mjs',
    '../browser/contract.mjs', 'nextcloud.sh'];
  const inputs = Object.fromEntries(files.map(path => [path, sha(readFileSync(new URL(path, import.meta.url)))]));
  const planText = JSON.stringify({ profile, specification: model.identifier, version: model.version,
    sourceSha256: model.sourceSha256, role: scope.role, scope, serverVersion, receipt, inputs, cases });
  const run = { profile, build, scope, planSha256: sha(planText), results };
  const report = reviewCaseCoverage(inventory, Buffer.from(planText), encode(run), build, scope);
  assert.equal(report.coverage, 'incomplete');
  return { format: 'omi-provider-recovery', version: '0.1.0', provider, mode, completeConformance: false,
    studio: manifest.commit, planText, run, report };
}

const damaged = expected.subarray(0, -1);
const foreign = encode({ ...JSON.parse(expected), projectId: 'urn:example:mechanics:2' });

function disposable(studio, user) {
  const port = process.env.TEST_PORT;
  assert.equal(process.env.NODE_ENV, 'test');
  assert.match(port, /^\d{1,5}$/);
  assert.ok(process.env.TEST_PASSWORD);
  return new studio.WebDavProvider({ username: user, password: process.env.TEST_PASSWORD, rootPath: '',
    baseUrl: 'http://127.0.0.1:' + port + '/remote.php/dav/files/' + user + '/' }, 'nextcloud');
}

async function seed(studio) {
  const account = disposable(studio, 'sender');
  for (const [path, data] of [[object, expected], ['short.json', damaged], ['foreign.json', foreign]]) {
    const uploaded = await account.upload({ path, data, contentType: 'application/json' });
    assert.equal(uploaded.id, path);
    assert.deepEqual(await account.download(path), data);
  }
  const other = disposable(studio, 'other');
  await assert.rejects(other.download(object), { code: 'CLOUD_OBJECT_NOT_FOUND' });
  await other.upload({ path: object, data: foreign, contentType: 'application/json' });
  assert.deepEqual(await other.download(object), foreign);
  assert.deepEqual(await account.download(object), expected);
  // Only successful setup creates the handoff for the independent reader.
  writeFileSync('prepared.json', encode({ digest: receipt.digest, isolated: true }), { flag: 'wx' });
}

async function recover(studio, mode, provider) {
  const results = [];
  function pass(caseId) { results.push({ caseId, status: 'pass' }); }
  let bytes, serverVersion;
  if (mode === 'isolated') {
    assert.equal(provider, 'nextcloud');
    serverVersion = process.env.SERVER_VERSION;
    assert.match(serverVersion, /^\d+(?:\.\d+){2,3}$/);
    assert.deepEqual(JSON.parse(readFileSync('prepared.json')), { digest: receipt.digest, isolated: true });
    pass('save-verified-bytes');
    const otherBytes = await disposable(studio, 'other').download(object);
    assert.deepEqual(otherBytes, foreign);
    pass('other-account-isolated');
    const account = disposable(studio, 'sender');
    bytes = await account.download(object);
    accept(bytes, receipt);
    pass('read-after-service-restart');
    const short = await account.download('short.json');
    assert.deepEqual(short, damaged);
    assert.throws(() => accept(short, receipt), /TRANSFER_MISMATCH/);
    pass('reject-truncated-object');
    const wrong = await account.download('foreign.json');
    assert.deepEqual(wrong, foreign);
    assert.throws(() => accept(wrong, { size: wrong.length, digest: sha(wrong) }), /PROJECT_MISMATCH/);
    pass('reject-foreign-project');
  } else {
    assert.equal(mode, 'external-read');
    bytes = await liveRead(studio, provider, process.env);
  }
  assert.equal(bytes.length, receipt.size);
  assert.equal(sha(bytes), receipt.digest);
  pass('provider-readback');
  accept(bytes, receipt);
  pass('preserve-mixed-project');
  verifyAndReopen(studio.root, bytes);
  pass('cold-reopen');
  const evidence = await makeReport(provider, mode, results, serverVersion);
  if (process.env.GITHUB_ACTIONS === 'true') evidence.ci = {
    run: process.env.GITHUB_RUN_ID, job: process.env.GITHUB_JOB, sha: process.env.GITHUB_SHA,
  };
  writeFileSync('provider-report.json', JSON.stringify(evidence, null, 2) + '\n', { flag: 'wx' });
  console.log(provider, mode, results.length, 'cases passed');
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [mode, provider, source] = process.argv.slice(2);
  try {
    assert.equal(process.versions.node.split('.')[0], '24');
    if (mode === 'fixture') writeFileSync(object, expected, { flag: 'wx' });
    else await withStudio(source, studio => mode === 'seed' ? seed(studio) : recover(studio, mode, provider));
  } catch (error) {
    // Never print provider responses, tokens, file identifiers or user content.
    if (mode === 'external-read') console.error('External read was not verified. Check test credentials, object and revision.');
    else console.error('Disposable recovery test failed', error.code ?? error.name, error.stack?.match(/at [^\n]*run\.mjs:\d+:\d+/)?.[0]);
    process.exitCode = 1;
  }
}
