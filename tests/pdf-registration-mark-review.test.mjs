import assert from 'node:assert/strict';
import test from 'node:test';
import { readFile } from 'node:fs/promises';
import { PDFDocument, degrees, rgb } from 'pdf-lib';
import { reviewPdfRegistrationMarks } from '../scripts/review-pdf-registration-marks.mjs';

const root = new URL('../static/examples/omi-spec-240/registration-mark-review/', import.meta.url);
const profile = await readFile(new URL('a5-registration-profile.json', root));
const pdf = await readFile(new URL('a5-registration-proof.pdf', root));
const inspect = (data, input = profile) => reviewPdfRegistrationMarks(input, data, 1100);
const pt = mm => mm * 72 / 25.4;

test('Studio preparation proof has a ring and crosshairs at all four edges on both pages', () => {
  const r = inspect(pdf);
  assert.equal(r.outcome, 'matched', JSON.stringify(r));
  assert.equal(r.pages.length, 2);
  assert.ok(r.rasterizer.version);
  for (const p of r.pages) {
    assert.deepEqual(p.targets.map(t => t.edge), ['top', 'bottom', 'left', 'right']);
    assert.ok(p.targets.every(t => t.outcome === 'matched'));
  }
});

async function replaceRightTarget(mode) {
  const doc = await PDFDocument.load(pdf);
  const page = doc.getPages()[1];
  const trim = page.getTrimBox(), bleed = page.getBleedBox();
  let x = bleed.x + bleed.width + pt(4.1);
  const y = trim.y + trim.height / 2;
  const radius = pt(3), black = rgb(0,0,0);
  page.drawRectangle({ x: x - pt(3.6), y: y - pt(3.6), width: pt(7.2), height: pt(7.2),
    color: mode === 'obscured' ? black : rgb(1,1,1) });
  if (mode === 'absent' || mode === 'obscured') return doc.save();
  if (mode === 'displaced') x += pt(.25);
  if (mode !== 'missing ring')
    page.drawCircle({ x, y, size: radius, borderColor: black, borderWidth: .25 });
  if (mode !== 'missing horizontal')
    page.drawLine({ start: { x: x-radius,y }, end: { x: x+radius,y }, color: black, thickness: .25 });
  if (mode !== 'missing vertical')
    page.drawLine({ start: { x,y: y-radius }, end: { x,y: y+radius }, color: black, thickness: .25 });
  if (mode === 'extra ink')
    page.drawLine({ start: { x: x + pt(.8), y: y + pt(1) }, end: { x: x + pt(1.5), y: y + pt(1) },
      color: black, thickness: .25 });
  return doc.save();
}

for (const [mode, expected] of Object.entries({
  absent: 'mismatched',
  'missing ring': 'mismatched',
  'missing horizontal': 'mismatched',
  'missing vertical': 'mismatched',
  displaced: 'mismatched',
  obscured: 'indeterminate',
  'extra ink': 'indeterminate',
  redrawn: 'matched',
})) {
  test('right target on second page: ' + mode, async () => {
    const r = inspect(await replaceRightTarget(mode));
    assert.equal(r.outcome, expected);
    assert.equal(r.pages[0].outcome, 'matched');
    for (const target of r.pages[1].targets)
      assert.equal(target.outcome, target.edge === 'right' ? expected : 'matched');
  });
}

test('rotated output reports a missing target at its displayed bottom edge', async () => {
  const doc = await PDFDocument.load(await replaceRightTarget('absent'));
  for (const p of doc.getPages()) p.setRotation(degrees(90));
  const s = JSON.parse(profile);
  [s.page.trimWidthUm, s.page.trimHeightUm] = [s.page.trimHeightUm, s.page.trimWidthUm];
  const r = inspect(await doc.save(), Buffer.from(JSON.stringify(s)));
  assert.equal(r.pages[0].outcome, 'matched');
  assert.deepEqual(r.pages[1].targets.filter(t => t.outcome !== 'matched'), [{ edge: 'bottom', outcome: 'mismatched' }]);
});

test('rejects out-of-scope offsets, unrequested targets and incompatible page boxes', () => {
  for (const offset of [0, 1300, NaN])
    assert.equal(reviewPdfRegistrationMarks(profile, pdf, offset).code, 'TARGET_GEOMETRY_OUT_OF_SCOPE');
  const s = JSON.parse(profile);
  s.press.marks = ['crop'];
  assert.equal(inspect(pdf, Buffer.from(JSON.stringify(s))).code, 'REGISTRATION_MARKS_NOT_REQUESTED');
  s.page.trimWidthUm += 1000;
  assert.equal(inspect(pdf, Buffer.from(JSON.stringify(s))).code, 'PAGE_BOXES_DO_NOT_MATCH');
});
