import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { evaluateRenderingProfile } from '../static/tools/rendering-profile-review-0.1.mjs';
import { limitedFile, pdfLimit, profileLimit, reviewPdfPageBoxes } from './review-pdf-page-boxes.mjs';
import { dpi, reviewMarkPages } from './review-pdf-mark-pages.mjs';

const toleranceUm = 200;
const darkLimit = 190;

// The proof uses a single thin, closed frame as its outermost artwork inside
// trim. Ordinary body text does not identify a content area's physical edges.
function measureFrame(image, g) {
  const { width, height, pixels } = image;
  const sx = width / g.width, sy = height / g.height;
  const left = Math.ceil(g.x * sx - .5), top = Math.ceil(g.y * sy - .5);
  const right = Math.ceil(g.right * sx - .5), bottom = Math.ceil(g.bottom * sy - .5);
  let x0 = right, x1 = -1, y0 = bottom, y1 = -1;
  for (let y = top; y < bottom; y++) {
    for (let x = left; x < right; x++) {
      if (pixels[y * width + x] > darkLimit) continue;
      if (x < x0) x0 = x;
      if (x > x1) x1 = x;
      if (y < y0) y0 = y;
      y1 = y;
    }
  }
  if (x1 - x0 < 16 || y1 - y0 < 16 || x0 <= left || x1 >= right - 1 || y0 <= top || y1 >= bottom - 1)
    return null;

  // Allow one pixel of antialiasing at the edge. Require an unbroken dark
  // rule and a clear sixth pixel inward, outside the four corner junctions.
  function narrowRule(start, inward, junction) {
    return (pixels[start] <= darkLimit || pixels[start + inward] <= darkLimit)
      && (junction || pixels[start + 5 * inward] > darkLimit);
  }
  for (let x = x0; x <= x1; x++) {
    const junction = x < x0 + 5 || x > x1 - 5;
    if (!narrowRule(y0 * width + x, width, junction) || !narrowRule(y1 * width + x, -width, junction)) return null;
  }
  for (let y = y0; y <= y1; y++) {
    const junction = y < y0 + 5 || y > y1 - 5;
    if (!narrowRule(y * width + x0, 1, junction) || !narrowRule(y * width + x1, -1, junction)) return null;
  }
  return { left: x0 / sx - g.x, right: g.right - (x1 + 1) / sx,
    top: y0 / sy - g.y, bottom: g.bottom - (y1 + 1) / sy };
}

export function reviewPdfFacingMargins(profileBytes, pdfBytes) {
  const boxes = reviewPdfPageBoxes(profileBytes, pdfBytes);
  const binding = { reviewProfile: 'urn:omi:profile:pdf-facing-margin-review:0.1.0',
    profileSha256: boxes.profileSha256, pdfSha256: boxes.pdfSha256, dpi, toleranceUm };
  const stop = code => ({ ...binding, outcome: 'indeterminate', code });
  if (boxes.outcome !== 'matched') return stop(boxes.code ?? 'PAGE_BOXES_DO_NOT_MATCH');
  const profile = JSON.parse(new TextDecoder().decode(profileBytes));
  const margins = profile.page.margins;
  if (margins.mode !== 'facing' || boxes.pages.length < 2) return stop('FACING_PAIR_REQUIRED');
  if (Math.abs(margins.inner - margins.outer) <= 2 * toleranceUm) return stop('MIRROR_NOT_DISTINGUISHABLE');
  const { pageMargins } = evaluateRenderingProfile(profile);
  const reviewed = reviewMarkPages(boxes, pdfBytes, (image, geometry, _, pageNumber) => {
    const { parity, ...expectedUm } = pageMargins[(pageNumber - 1) % 2];
    const actual = measureFrame(image, geometry);
    if (!actual) return { parity, expectedUm, outcome: 'indeterminate', code: 'FRAME_NOT_RESOLVED' };
    const differences = Object.keys(expectedUm).filter(edge => Math.abs(actual[edge] - expectedUm[edge]) > toleranceUm);
    const measuredUm = Object.fromEntries(Object.entries(actual).map(([edge, value]) => [edge, Math.round(value)]));
    return { parity, expectedUm, measuredUm, differences, outcome: differences.length ? 'mismatched' : 'matched' };
  });
  return { ...binding, binding: margins.binding, ...reviewed };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [profilePath, pdfPath] = process.argv.slice(2);
  if (!profilePath || !pdfPath) throw new Error('Usage: node scripts/review-pdf-facing-margins.mjs PROFILE.json OUTPUT.pdf');
  try {
    const report = reviewPdfFacingMargins(await limitedFile(profilePath, profileLimit), await limitedFile(pdfPath, pdfLimit));
    console.log(JSON.stringify(report, null, 2));
    process.exitCode = { matched: 0, mismatched: 1, indeterminate: 2 }[report.outcome];
  } catch (error) {
    console.log(JSON.stringify({ outcome: 'indeterminate', code: error.message === 'INPUT_LIMIT' ? 'INPUT_LIMIT' : 'INPUT_UNAVAILABLE' }));
    process.exitCode = 2;
  }
}
