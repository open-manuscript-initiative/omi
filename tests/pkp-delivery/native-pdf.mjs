// Run from the pinned Studio checkout in the disposable PKP workflow.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
import { reviewPkpPdfDelivery } from '../../scripts/review-pkp-pdf-delivery.mjs';

const studio = path => import(pathToFileURL(resolve(path)).href);
const { chromium } = createRequire(resolve('package.json'))('playwright');
const { createVersionedTestManuscript } = await studio('tests/testManuscriptFixture.ts');
const { createPublicationBuildManifest } = await studio('src/services/publicationBuildManifest.ts');
const { resolvePublicationProfile } = await studio('src/model/publicationProfile.ts');
const platform = process.env.PKP_PLATFORM;
assert.ok(['ojs', 'omp'].includes(platform));
const fixture = JSON.parse(readFileSync(`tests/pkp-integration/runtime/fixture-${platform}-3_5_0-6.json`, 'utf8'));
assert.equal(fixture.platform, platform);
assert.equal(fixture.publicBaseUrl, 'http://pkp.test:8080');
const context = fixture.publicBaseUrl + '/index.php/' + fixture.context.path;
const pdf = readFileSync(new URL('../../static/examples/omi-spec-240/page-box-review/a5-proof.pdf', import.meta.url));
const manuscript = createVersionedTestManuscript();
const output = {format: 'pdf-print', mediaType: 'application/pdf', fileName: 'spec-230-proof.pdf'};
const build = createPublicationBuildManifest({manuscript, artifact: pdf, profile: resolvePublicationProfile(manuscript),
  output, generator: {applicationVersion: 'spec-230-test', renderer: 'reference-pdf-fixture', rendererVersion: '1'}});
function ompFixture(action, ...proofIds) {
  const args = ['compose', '-p', process.env.PKP_COMPOSE_PROJECT_NAME, '-f', 'tests/pkp-integration/compose.yml',
    'exec', '-T', 'pkp', 'php', 'tools/omiSpec230Fixture.php', action, fixture.context.id, fixture.submission.id,
    ...proofIds.map(String)];
  return JSON.parse(execFileSync('docker', args, {encoding: 'utf8'}));
}

const destination = platform === 'ojs' ? fixture.epubTarget : ompFixture('prepare');
const browser = await chromium.launch({args: ['--host-resolver-rules=MAP pkp.test 127.0.0.1']});
try {
  const page = await browser.newPage();
  await page.goto(context + '/login');
  await page.locator('input[name="username"]').fill(fixture.users.editor.username);
  await page.locator('input[name="password"]').fill(fixture.users.editor.password);
  await Promise.all([page.waitForNavigation(), page.locator('button[type="submit"], input[type="submit"]').first().click()]);
  await page.goto(context + '/submissions');
  const post = (body, expectedStatus = 200) => page.evaluate(async ({url, body, expectedStatus}) => {
    const response = await fetch(url, {method: 'POST', headers: {'Content-Type':'application/json',
      Accept:'application/json', 'X-Csrf-Token': window.pkp.currentUser.csrfToken}, body: JSON.stringify(body)});
    if (response.status !== expectedStatus) {
      const problem = await response.json().catch(() => null);
      // PKP may return its own error string instead of the plugin's structured error.
      const detail = typeof problem?.error === 'string' ? problem.error : problem?.error?.message;
      const message = String(detail ?? '').split(/\n|\(Connection:|\(SQL:/, 1)[0].slice(0, 250);
      throw new Error('Local PKP fixture returned HTTP ' + response.status + ' on ' + body.action + ' ' + message);
    }
    return response.json();
  }, {url: context + '/api/v1/omi-integration/publication-artifact', body, expectedStatus});

  const bound = {...destination, manuscriptId: manuscript.id, expectedInstallationId: fixture.installationId};
  const inspect = () => post({...bound, action: 'inspect'});
  const target = await inspect();
  assert.equal(target.contextId, Number(fixture.context.id));
  assert.equal(target.publicationId, bound.publicationId);
  assert.equal(target.submissionId, bound.submissionId);
  const genreId = target.genres[0].id, locale = target.locales[0];
  const proof = {...bound, ...output, build, artifactBase64: pdf.toString('base64'), action:'transfer', confirmed:true, genreId, locale};
  const binding = {platform, installationId:fixture.installationId, contextId:target.contextId,
    submissionId:bound.submissionId, publicationId:bound.publicationId, issueId:bound.expectedIssueId ?? null, locale, genreId,
    operationId:'test-transfer', releaseId:'test-release', releaseRevisionId:build.manuscript.revisionId,
    artifactId:'print', format:output.format, fileName:output.fileName, buildId:build.id, sha256:build.output.digest.value};
  if (platform === 'omp') {
    const {confirmed, ...unconfirmed} = {...proof, expectedWorkflowToken: target.workflowToken};
    const rejected = await post(unconfirmed, 422);
    assert.deepEqual(rejected.error.fields, ['confirmed']);
    const preflight = await post({...unconfirmed, action: 'validate'});
    assert.equal(preflight.validated, true);
    assert.equal(preflight.published, false);
  }
  const first = await post({...proof, expectedWorkflowToken:target.workflowToken});
  assert.equal(first.unchanged, false);
  // Keep the first receipt only in the observer. The simulated sender lost it.
  const evidence = {profile:'urn:omi:profile:pkp-pdf-delivery-review:0.1.0', expected:binding, attempts:[{binding,receipt:null}]};
  assert.equal(reviewPkpPdfDelivery(evidence,pdf).outcome,'indeterminate');
  const fresh = await inspect();
  const retry = await post({...proof, expectedWorkflowToken:fresh.workflowToken});
  evidence.attempts.push({binding, receipt:retry});
  assert.deepEqual(reviewPkpPdfDelivery(evidence,pdf),{outcome:'received',continuity:'reuse-reported'});
  evidence.attempts[0].receipt = first;
  assert.deepEqual(reviewPkpPdfDelivery(evidence,pdf),{outcome:'received',continuity:'same-proof-observed'});
  if (platform === 'omp') {
    for (const receipt of [first, retry]) {
      assert.equal(receipt.formatApproved, false);
      assert.equal(receipt.formatAvailable, false);
      assert.equal(receipt.proofViewable, false);
    }
    const stored = ompFixture('verify', bound.publicationId);
    assert.deepEqual(stored, [{publicationFormatId: retry.publicationFormatId, submissionFileId: retry.submissionFileId}]);
  }
  console.log(platform.toUpperCase() + ' 3.5.0-6 returned the same representation and submission file after the simulated lost PDF receipt.');
} finally {
  await browser.close();
}
