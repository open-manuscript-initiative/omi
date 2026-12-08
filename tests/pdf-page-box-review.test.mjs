import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import test from 'node:test';
import { PDFDocument, PDFName } from 'pdf-lib';
import { reviewPdfPageBoxes } from '../scripts/review-pdf-page-boxes.mjs';

const fixture = new URL('../static/examples/omi-spec-240/page-box-review/', import.meta.url);
const profile = await readFile(new URL('a5-profile.json', fixture));
const pdf = await readFile(new URL('a5-proof.pdf', fixture));
const hash = data => createHash('sha256').update(data).digest('hex');
const revised = mutate => {
  const snapshot = JSON.parse(profile);
  mutate(snapshot);
  return Buffer.from(JSON.stringify(snapshot));
};
async function editPdf(mutate) {
  const document = await PDFDocument.load(pdf);
  mutate(document.getPages());
  return document.save();
}

test('two independently generated A5 pages match the print profile and exact byte bindings', () => {
  const report = reviewPdfPageBoxes(profile, pdf);
  assert.equal(report.outcome, 'matched');
  assert.equal(report.pdfSha256, hash(pdf));
  assert.equal(report.profileSha256, hash(profile));
  assert.deepEqual(report.pages.map(x => x.pageNumber), [1, 2]);
  for (const page of report.pages) {
    assert.equal(page.measuredUm.trimWidth, 148000);
    assert.equal(page.measuredUm.trimHeight, 210000);
    assert.equal(page.measuredUm['bleed.top'], 3000);
    assert.equal(page.measuredUm['mediaAllowance.right'], 5000);
    assert.deepEqual(page.differences, []);
  }
});

test('missing explicit boxes are indeterminate; a mismatch on another page takes precedence', async () => {
  const noTrim = await editPdf(([first]) => first.node.delete(PDFName.of('TrimBox')));
  const absent = reviewPdfPageBoxes(profile, noTrim);
  assert.equal(absent.outcome, 'indeterminate');
  assert.deepEqual(absent.pages[0].unavailable, ['EXPLICIT_TRIM_BOX_MISSING']);
  const mixed = await editPdf(([first, second]) => {
    first.node.delete(PDFName.of('BleedBox'));
    const { x, y, width, height } = second.getTrimBox();
    second.setTrimBox(x, y, width - 2, height);
  });
  const result = reviewPdfPageBoxes(profile, mixed);
  assert.equal(result.outcome, 'mismatched');
  assert.deepEqual(result.pages[0].unavailable, ['EXPLICIT_BLEED_BOX_MISSING']);
  assert.deepEqual(result.pages[1].differences.map(x => x.field), ['trimWidth', 'bleed.right']);
});

test('inherited media and rotation, nonzero origins and UserUnit preserve physical edge orientation', async () => {
  const pointsUm = 25400 / 72;
  const document = await PDFDocument.create();
  const page = document.addPage();
  const parent = page.node.Parent();
  const num = n => document.context.obj(n);
  parent.set(PDFName.of('MediaBox'), num([10, 20, 125, 246]));
  page.node.delete(PDFName.of('MediaBox'));
  parent.set(PDFName.of('Rotate'), num(-270));
  page.node.set(PDFName.of('UserUnit'), num(2));
  page.setBleedBox(11, 22, 111, 220);
  page.setTrimBox(16, 28, 99, 206);
  const um = n => Math.round(n * 2 * pointsUm);
  const settings = revised(p => Object.assign(p.page, {
    trimWidthUm: um(206), trimHeightUm: um(99),
    bleedUm: { left: um(6), bottom: um(7), right: um(8), top: um(5) },
    mediaAllowanceUm: { left: um(2), bottom: um(3), right: um(4), top: um(1) },
  }));
  assert.equal(reviewPdfPageBoxes(settings, await document.save()).outcome, 'matched');
});

test('round-off tolerance does not hide an out-of-tolerance edge or non-nested boxes', async () => {
  assert.equal(reviewPdfPageBoxes(revised(p => p.page.trimWidthUm += 49), pdf).outcome, 'matched');
  assert.equal(reviewPdfPageBoxes(revised(p => p.page.trimWidthUm += 51), pdf).outcome, 'mismatched');
  const overlapping = await editPdf(([first]) => {
    const { x, y, width, height } = first.getTrimBox();
    first.setBleedBox(x + 0.01, y, width, height);
  });
  const r = reviewPdfPageBoxes(revised(p => p.page.bleedUm.left = 0), overlapping);
  assert.ok(r.pages[0].differences.some(d => d.field === 'bleed.left'));
});

test('invalid inputs, unsupported coordinates and limits never produce a match', async () => {
  const rotated = await editPdf(([first]) => first.node.set(PDFName.of('Rotate'), first.doc.context.obj(45)));
  assert.equal(reviewPdfPageBoxes(profile, rotated).outcome, 'indeterminate');
  assert.equal(reviewPdfPageBoxes(profile, Buffer.from('not a PDF')).outcome, 'indeterminate');
  assert.equal(reviewPdfPageBoxes(revised(p => p.page.trimWidthUm = -7), pdf).code, 'INVALID_PRINT_PROFILE');
  assert.equal(reviewPdfPageBoxes(Buffer.from('{}'), pdf).outcome, 'indeterminate');
  assert.equal(reviewPdfPageBoxes(profile, Buffer.alloc(32 * 1024 * 1024 + 1)).code, 'INPUT_LIMIT');
});
