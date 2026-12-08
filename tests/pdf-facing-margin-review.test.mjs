import assert from 'node:assert/strict';
import test from 'node:test';
import { readFile } from 'node:fs/promises';
import { PDFDocument, degrees, rgb } from 'pdf-lib';
import { reviewPdfFacingMargins } from '../scripts/review-pdf-facing-margins.mjs';

const root = new URL('../static/examples/omi-spec-240/facing-margin-review/', import.meta.url);
const profile = await readFile(new URL('a5-facing-profile.json', root));
const pdf = await readFile(new URL('a5-facing-proof.pdf', root));
const pt = mm => mm * 72 / 25.4;
function inspect(bytes, configure) {
  const s = JSON.parse(profile);
  if (configure) configure(s.page);
  return reviewPdfFacingMargins(Buffer.from(JSON.stringify(s)), bytes);
}

test('Writer mirrors the 26 and 16 mm margins over three physical pages', () => {
  const r = reviewPdfFacingMargins(profile, pdf);
  assert.equal(r.outcome, 'matched', JSON.stringify(r));
  assert.deepEqual(r.pages.map(p => p.parity), ['odd','even','odd']);
  assert.ok(r.pages.every(p => p.differences.length === 0));
  for (const [i, p] of r.pages.entries()) {
    assert.ok(Math.abs(p.measuredUm.left - [26000,16000,26000][i]) <= 200);
    assert.ok(Math.abs(p.measuredUm.right - [16000,26000,16000][i]) <= 200);
    assert.ok(Math.abs(p.measuredUm.top - 20000) <= 200 && Math.abs(p.measuredUm.bottom - 24000) <= 200);
  }
});

test('wrong binding or starting parity swaps the expected sides', () => {
  for (const change of [{binding: 'right'}, {startParity: 'even'}]) {
    const r = inspect(pdf, p => Object.assign(p.margins, change));
    assert.equal(r.outcome, 'mismatched');
    assert.ok(r.pages.every(p => p.differences.join() === 'left,right'));
  }
  const r = inspect(pdf, p => Object.assign(p.margins, {binding: 'right', startParity: 'even'}));
  assert.equal(r.outcome, 'matched');
  assert.deepEqual(r.pages.map(p => p.parity), ['even','odd','even']);
});

test('repeating the recto artwork on the verso is localized to page two', async () => {
  const doc = await PDFDocument.load(pdf);
  const [copy] = await doc.copyPages(doc, [0]);
  doc.removePage(1);
  doc.insertPage(1, copy);
  const r = inspect(await doc.save());
  assert.deepEqual(r.pages.map(p => p.differences), [[], ['left','right'], []]);
});

test('a vertical movement in the artwork is distinguished from a binding error', async () => {
  const doc = await PDFDocument.load(pdf);
  doc.getPages()[2].translateContent(0, pt(1));
  const r = inspect(await doc.save());
  assert.deepEqual(r.pages.map(p => p.differences), [[], [], ['top','bottom']]);
});

test('blank pages, a broken border and extra margin ink do not establish a frame', async () => {
  const doc = await PDFDocument.load(pdf);
  const [one,two,three] = doc.getPages();
  one.drawRectangle({x:0, y:0, width:one.getWidth(), height:one.getHeight(), color:rgb(1,1,1)});
  two.drawRectangle({x:pt(15), y:pt(50), width:pt(3), height:pt(4), color:rgb(1,1,1)});
  three.drawCircle({x:pt(5), y:pt(40), size:pt(1), color:rgb(0,0,0)});
  const r = inspect(await doc.save());
  assert.equal(r.outcome, 'indeterminate');
  assert.ok(r.pages.every(p => p.code === 'FRAME_NOT_RESOLVED'));
});

test('180 degree display rotation reverses both axes of asymmetric margins', async () => {
  const doc = await PDFDocument.load(pdf);
  for (const p of doc.getPages()) p.setRotation(degrees(180));
  const r = inspect(await doc.save(), p => Object.assign(p.margins, {binding:'right',top:24000,bottom:20000}));
  assert.equal(r.outcome, 'matched');
});

test('a single page or indistinguishable margins cannot establish mirroring', async () => {
  const doc = await PDFDocument.load(pdf);
  doc.removePage(2); doc.removePage(1);
  assert.equal(inspect(await doc.save()).code, 'FACING_PAIR_REQUIRED');
  assert.equal(inspect(pdf, p => {p.margins.outer=25800;}).code, 'MIRROR_NOT_DISTINGUISHABLE');
  assert.equal(inspect(pdf, p => {p.margins={mode:'single',left:26000,right:16000,top:20000,bottom:24000};}).code, 'FACING_PAIR_REQUIRED');
});

test('margins are measured from trim even when the media box is offset and contains printer marks', async () => {
  const doc = await PDFDocument.load(pdf);
  for (const p of doc.getPages()) {
    const { width, height } = p.getTrimBox();
    p.setMediaBox(-pt(5), -pt(7), width + pt(12), height + pt(16));
    p.drawCircle({ x: -pt(2), y: pt(50), size: pt(1), color: rgb(0,0,0) });
  }
  const r = inspect(await doc.save(), p => {p.mediaAllowanceUm = {left:5000,bottom:7000,right:7000,top:9000};});
  assert.equal(r.outcome, 'matched', JSON.stringify(r));
});

test('a known mismatch remains visible when another page lacks a measurable frame', async () => {
  const doc = await PDFDocument.load(pdf);
  const [first, second] = doc.getPages();
  first.drawRectangle({ x:0, y:0, width:first.getWidth(), height:first.getHeight(), color:rgb(1,1,1) });
  second.translateContent(pt(1), 0);
  const r = inspect(await doc.save());
  assert.equal(r.outcome, 'mismatched');
  assert.deepEqual(r.pages.map(p => p.outcome), ['indeterminate','mismatched','matched']);
});
