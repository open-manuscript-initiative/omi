import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import test from 'node:test';
import { reviewOjsJatsDelivery } from '../scripts/review-ojs-jats-delivery.mjs';

const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const buf = v => Buffer.from(v);
function fixture() {
  const a = buf('<article>one</article>'), b = buf('<article>two</article>');
  const images = [buf('illustration-one'), buf('illustration-two'), buf('illustration-three')];
  const articles = [a, b].map((xml, i) => {
    const article = { submissionId: 1 + i, publicationId: 10 + i, buildId: 'build-' + i,
      fileName: 'article.xml', sha256: hash(xml), imageDigests: (i ? images.slice(2) : images.slice(0, 2)).map(hash) };
    return { ...article, receipt: {
      protocol: 'omi-publication-artifact/1', format: 'jats', issueId: 51, submissionId: article.submissionId,
      publicationId: article.publicationId, buildId: article.buildId, sha256: article.sha256,
      artifactFileName: article.fileName, mediaType: 'application/xml', provenanceVerified: true,
      published: false, galleyId: 20 + i, submissionFileId: 30 + i, nativeJatsFileId: 40 + i,
      jatsImageDigests: [...article.imageDigests],
    } };
  });
  const plan = { profile: 'urn:omi:profile:ojs-jats-delivery-observation:0.1.0', installationId: 'example-ojs', issueId: 51, articles };
  const files = [a, images[0], images[1], b, images[2]];
  return { plan, files, run: () => reviewOjsJatsDelivery(buf(JSON.stringify(plan)), files) };
}

test('same filename in two article scopes can match distinct native receipts', () => {
  const { run } = fixture();
  assert.equal(run().outcome, 'matched');
});

test('missing second response leaves first receipt matched and batch indeterminate', () => {
  const { plan, run } = fixture();
  plan.articles[1].receipt = null;
  assert.equal(run().outcome, 'indeterminate');
  assert.deepEqual(run().articles.map(a => a.outcome), ['matched', 'unconfirmed']);
});

test('swapped bytes, article receipt or native ID are conflicts', () => {
  const { plan, files, run } = fixture();
  [files[1], files[2]] = [files[2], files[1]];
  assert.deepEqual(run().articles[0].findings, ['IMAGE_DIGEST_OR_ORDER_MISMATCH']);
  const receipt = plan.articles[1].receipt;
  plan.articles[1].receipt = plan.articles[0].receipt;
  assert.deepEqual(run().articles[1].findings, ['RECEIPT_BINDING_MISMATCH']);
  plan.articles[1].receipt = { ...receipt, galleyId: plan.articles[0].receipt.galleyId };
  assert.deepEqual(run().articles[1].findings, ['NATIVE_ID_REUSED_ACROSS_ARTICLES']);
});

test('a changed XML or claim of publication cannot silently pass', () => {
  const { plan, files, run } = fixture();
  files[0] = buf('<article>changed</article>');
  plan.articles[0].receipt.published = true;
  assert.deepEqual(run().articles[0].findings, ['XML_DIGEST_MISMATCH', 'RECEIPT_BINDING_MISMATCH']);
});

test('duplicate scopes and incomplete artifact set are rejected', () => {
  const { plan, files, run } = fixture();
  files.pop();
  assert.equal(run().code, 'INCOMPLETE_ARTIFACT_SET');
  plan.articles[1].submissionId = plan.articles[0].submissionId;
  plan.articles[1].publicationId = plan.articles[0].publicationId;
  assert.equal(run().code, 'DUPLICATE_ARTICLE_SCOPE');
});


test('a not-attempted article is distinct from a lost receipt and cannot have a receipt', () => {
  const { plan, run } = fixture();
  const receipt = plan.articles[1].receipt;
  plan.articles[1].receipt = null;
  plan.articles[1].attempted = false;
  assert.equal(run().outcome, 'indeterminate');
  assert.deepEqual(run().articles.map(a => a.outcome), ['matched', 'not-attempted']);
  plan.articles[1].receipt = receipt;
  assert.equal(run().code, 'INVALID_PLAN');
});
