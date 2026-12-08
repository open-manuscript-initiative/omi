import assert from 'node:assert/strict';
import test from 'node:test';
import { readFile } from 'node:fs/promises';
import { PDFDocument, degrees, rgb } from 'pdf-lib';
import { reviewPdfCropMarks } from '../scripts/review-pdf-crop-marks.mjs';

const root = new URL('../static/examples/omi-spec-240/crop-mark-review/', import.meta.url);
const profile = await readFile(new URL('a5-crop-profile.json', root));
const pdf = await readFile(new URL('a5-crop-proof.pdf', root));
const settings = { offsetUm: 1100, lengthUm: 4200 };
const inspect = (data, input = profile) => reviewPdfCropMarks(input, data, settings);
const pt = mm => mm * 72 / 25.4;

test('Studio preparation output shows all eight requested strokes on both A5 pages', () => {
  const r = inspect(pdf);
  assert.equal(r.outcome, 'matched', JSON.stringify(r));
  assert.equal(r.pages.length, 2);
  assert.ok(r.rasterizer.version);
  for (const p of r.pages) {
    assert.equal(new Set(p.strokes.map(s => s.id)).size, 8);
    assert.ok(p.strokes.every(s => s.outcome === 'matched'));
  }
});

async function alterSecondPage(mode) {
  const doc = await PDFDocument.load(pdf);
  const page = doc.getPages()[1];
  const trim = page.getTrimBox();
  const bleed = page.getBleedBox();
  const x = trim.x, y = bleed.y + bleed.height + pt(1.1);
  // Cover just the upper left vertical stroke. The PDF dictionaries stay intact.
  page.drawRectangle({ x: x - pt(1), y: y - pt(.5), width: pt(2), height: pt(5.2), color: rgb(1,1,1) });
  if (mode === 'displaced' || mode === 'short') {
    const shift = mode === 'displaced' ? pt(.25) : 0;
    page.drawLine({ start: { x: x + shift, y }, end: { x: x + shift, y: y + pt(mode === 'short' ? 2 : 4.2) },
      thickness: .25, color: rgb(0,0,0) });
  } else if (mode === 'clutter') {
    page.drawRectangle({ x: x - pt(1), y, width: pt(2), height: pt(4.2), color: rgb(0,0,0) });
  }
  return doc.save();
}

for (const mode of ['covered','displaced','short','clutter']) {
  test('identifies only the affected stroke on page two: ' + mode, async () => {
    const r = inspect(await alterSecondPage(mode));
    assert.equal(r.outcome, mode === 'clutter' ? 'indeterminate' : 'mismatched', JSON.stringify(r));
    assert.equal(r.pages[0].outcome, 'matched');
    assert.deepEqual(r.pages[1].strokes.filter(s => s.outcome !== 'matched'), [
      { id: 'top-left-vertical', outcome: r.outcome },
    ]);
  });
}

test('rotated proof uses the displayed page orientation', async () => {
  const doc = await PDFDocument.load(pdf);
  for (const page of doc.getPages()) page.setRotation(degrees(90));
  const s = JSON.parse(profile);
  [s.page.trimWidthUm, s.page.trimHeightUm] = [s.page.trimHeightUm, s.page.trimWidthUm];
  assert.equal(inspect(await doc.save(), Buffer.from(JSON.stringify(s))).outcome, 'matched');
});

test('wrong dimensions, invalid offset or unrequested marks cannot yield a match', () => {
  const s = JSON.parse(profile);
  s.page.trimWidthUm += 1000;
  assert.equal(inspect(pdf, Buffer.from(JSON.stringify(s))).code, 'PAGE_BOXES_DO_NOT_MATCH');
  const plain = JSON.parse(profile);
  delete plain.press;
  assert.equal(inspect(pdf, Buffer.from(JSON.stringify(plain))).code, 'CROP_MARKS_NOT_REQUESTED');
  assert.equal(reviewPdfCropMarks(profile, pdf, {offsetUm: 0, lengthUm: 4200}).code, 'STROKE_GEOMETRY_OUT_OF_SCOPE');
});
