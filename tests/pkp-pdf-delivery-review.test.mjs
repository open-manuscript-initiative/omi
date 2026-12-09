import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { test } from 'node:test';
import { reviewPkpPdfDelivery } from '../scripts/review-pkp-pdf-delivery.mjs';

const bytes = Buffer.from('%PDF-1.7\nSynthetic receipt fixture\n%%EOF');
const sha256 = createHash('sha256').update(bytes).digest('hex');
function fixture(platform) {
  const expected = { platform, installationId: 'repository', contextId: 7, submissionId: 12, publicationId: 13,
    issueId: platform === 'ojs' ? 41 : null, locale: 'hu', genreId: 2, operationId: 'transfer-1',
    releaseId: 'release', releaseRevisionId: 'r1', artifactId: 'print', format: 'pdf-print',
    fileName: 'proof.pdf', buildId: 'urn:omi:publication-build:sha256:' + 'b'.repeat(64), sha256 };
  const receipt = { protocol: 'omi-publication-artifact/1', submissionId: 12, publicationId: 13, submissionFileId: 21,
    format: 'pdf-print', mediaType: 'application/pdf', artifactFileName: 'proof.pdf', sha256, buildId: expected.buildId,
    provenanceVerified: true, published: false, unchanged: false,
    ...(platform === 'ojs' ? {galleyId: 19, issueId: 41} : {publicationFormatId: 19, installationId: 'repository',
      contextId: 7, formatApproved: false, formatAvailable: false, proofViewable: false}) };
  const attempt = receipt => ({binding: {...expected}, receipt});
  return {profile: 'urn:omi:profile:pkp-pdf-delivery-review:0.1.0', expected,
    attempts: [attempt(receipt), attempt({...receipt, unchanged: true})]};
}

for (const platform of ['ojs', 'omp']) {
  test(platform + ' distinguishes lost responses, recovered receipts and corroborated native proof identity', () => {
    const evidence = fixture(platform);
    const before = structuredClone(evidence);
    assert.deepEqual(reviewPkpPdfDelivery(evidence, bytes), {outcome:'received', continuity:'same-proof-observed'});
    assert.deepEqual(evidence, before);
    evidence.attempts[0].receipt = null;
    assert.equal(reviewPkpPdfDelivery(evidence, bytes).continuity, 'reuse-reported');
    evidence.attempts[1].receipt.unchanged = false;
    assert.equal(reviewPkpPdfDelivery(evidence, bytes).continuity, 'prior-identity-unverified');
    evidence.attempts[1].receipt = null;
    assert.equal(reviewPkpPdfDelivery(evidence, bytes).outcome, 'indeterminate');
    evidence.attempts[0].receipt = before.attempts[0].receipt;
    assert.equal(reviewPkpPdfDelivery(evidence, bytes).outcome, 'indeterminate');
  });
  test(platform + ' flags a different proof, a repeated write or a changed release under the same operation', () => {
    for (const [field, value] of [['submissionFileId', 22], [platform === 'ojs' ? 'galleyId' : 'publicationFormatId', 20],
      ['unchanged', false], ['submissionId', 10], ['buildId','urn:omi:publication-build:sha256:'+'1'.repeat(64)],
      ['sha256','e'.repeat(64)], ['format','pdf-interactive'], [platform === 'ojs' ? 'issueId' : 'contextId', 88]]) {
      const evidence = fixture(platform);
      evidence.attempts[1].receipt[field] = value;
      assert.equal(reviewPkpPdfDelivery(evidence, bytes).outcome, 'conflict', field);
    }
    for (const field of ['operationId','releaseRevisionId','artifactId','installationId','locale','releaseId']) {
      const evidence = fixture(platform);
      evidence.attempts[1].binding[field] += '-other';
      assert.equal(reviewPkpPdfDelivery(evidence,bytes).reason, 'REQUEST_BINDING_CHANGED', field);
    }
    assert.equal(reviewPkpPdfDelivery(fixture(platform), Buffer.from('other')).reason,'ARTIFACT_BYTES_CHANGED');
  });
}
test('missing evidence, invalid receipts and chapter proofs cannot establish receipt of a PDF', () => {
  for (const mutate of [s => s.attempts = [], s => s.attempts[1].receipt.published = true,
    s => s.attempts[1].receipt.provenanceVerified = false, s => s.attempts[1].receipt.chapterId = 11,
    s => s.attempts[1].receipt.submissionFileId = 0]) {
    const s = fixture('omp'); mutate(s);
    assert.equal(reviewPkpPdfDelivery(s,bytes).outcome, 'indeterminate');
  }
  const s = fixture('ojs'); s.attempts[1].receipt = fixture('omp').attempts[1].receipt;
  assert.equal(reviewPkpPdfDelivery(s,bytes).reason,'RECEIPT_DESTINATION_CHANGED');
});
test('documented CLI example reconciles the supplied PDF and distinguishes changed bytes from unreadable input', async () => {
  const {spawnSync} = await import('node:child_process');
  const {fileURLToPath} = await import('node:url');
  const path = relative => fileURLToPath(new URL('../' + relative, import.meta.url));
  const evidence = path('static/examples/omi-spec-230/lost-ojs-receipt.json');
  const pdf = path('static/examples/omi-spec-240/page-box-review/a5-proof.pdf');
  const run = (input, bytes) => spawnSync(process.execPath, [path('scripts/review-pkp-pdf-delivery.mjs'), input, bytes], {encoding:'utf8'});
  const valid = run(evidence, pdf);
  assert.equal(valid.status, 0);
  assert.deepEqual(JSON.parse(valid.stdout), {outcome:'received', continuity:'reuse-reported'});
  assert.equal(run(evidence, evidence).status, 1);
  assert.equal(run(pdf, pdf).status, 2);
});
