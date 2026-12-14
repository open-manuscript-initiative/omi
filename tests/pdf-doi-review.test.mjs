import assert from 'node:assert/strict';
import test from 'node:test';
import { PDFDocument, PDFString } from 'pdf-lib';
import { reviewPdfDoi } from '../scripts/review-pdf-doi.mjs';

const A = '10.1234/Article.A';
const B = '10.1234/Article.B';
const url = doi => 'https://doi.org/' + doi;
const plan = (...doi) => Buffer.from(JSON.stringify({
  profile: 'urn:omi:profile:pdf-doi-review:0.1.0',
  pages: doi.map((value, i) => ({ page: i + 1, doi: value })),
}));

async function example(...pages) {
  const pdf = await PDFDocument.create();
  for (const [label, target] of pages) {
    const page = pdf.addPage();
    if (label !== undefined) page.drawText(label === null ? 'An article without a DOI' : 'DOI: ' + label);
    if (target) page.node.addAnnot(pdf.context.register(pdf.context.obj({
      Type: 'Annot', Subtype: 'Link', Rect: [10, 10, 200, 30],
      A: { S: 'URI', URI: PDFString.of(target) },
    })));
  }
  return pdf.save();
}

test('reads mixed per-article DOI targets and a no-DOI opening', async () => {
  const pdf = await example([A, url(A)], [B, url(B)], [null, null]);
  const result = reviewPdfDoi(plan(A, B, null), pdf);
  assert.equal(result.outcome, 'matched');
  assert.match(result.pdfSha256, /^[0-9a-f]{64}$/);
  assert.equal(result.pages.length, 3);
});

test('wrong visible text and wrong annotation are distinct findings', async () => {
  const pdf = await example([B, url(A)], [B, url(A)], [null, url(B)]);
  const result = reviewPdfDoi(plan(A, B, null), pdf);
  assert.equal(result.outcome, 'mismatched');
  assert.deepEqual(result.pages.map(p => p.findings), [
    ['DOI_LABEL_MISMATCH'], ['DOI_LINK_MISMATCH'], ['UNEXPECTED_DOI_LINK'],
  ]);
  assert.doesNotMatch(JSON.stringify(result), /10\.1234/);
});

test('does not count a lookalike or HTTP redirect as the exact link', async () => {
  const pdf = await example([A, 'https://doi.org.example/' + A], [B, 'http://doi.org/' + B]);
  assert.deepEqual(reviewPdfDoi(plan(A, B), pdf).pages.map(p => p.findings), [
    ['DOI_LINK_MISMATCH'], ['DOI_LINK_MISMATCH'],
  ]);
});

test('indeterminate for image-only text, malformed bytes and duplicate page expectations', async () => {
  const pdf = await example([undefined, url(A)]);
  assert.equal(reviewPdfDoi(plan(A), pdf).outcome, 'indeterminate');
  assert.equal(reviewPdfDoi(plan(A, B), pdf).code, 'PAGE_OUTSIDE_PDF');
  assert.equal(reviewPdfDoi(plan(A), Buffer.from('not PDF')).outcome, 'indeterminate');
  const duplicate = JSON.parse(plan(A, B));
  duplicate.pages[1].page = 1;
  assert.equal(reviewPdfDoi(Buffer.from(JSON.stringify(duplicate)), pdf).code, 'INVALID_PLAN');
});


test('verify a sliced article against the new physical page position', async () => {
  const parent = await PDFDocument.load(await example([A, url(A)], [B, url(B)]));
  const child = await PDFDocument.create();
  const [copied] = await child.copyPages(parent, [1]);
  child.addPage(copied);
  const bytes = await child.save();
  assert.equal(reviewPdfDoi(plan(B), bytes).outcome, 'matched');
  assert.equal(reviewPdfDoi(plan(A), bytes).outcome, 'mismatched');
});
