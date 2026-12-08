import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { limitedFile, pdfLimit, profileLimit, reviewPdfPageBoxes } from './review-pdf-page-boxes.mjs';

import { dpi, reviewMarkPages, summarize } from './review-pdf-mark-pages.mjs';

function expectedStrokes(g, m, offsetUm) {
  const strokes = [];
  for (const [horizontalEdge, x] of [['left', g.x], ['right', g.right]]) {
    for (const [verticalEdge, y] of [['top', g.y], ['bottom', g.bottom]]) {
      const dx = horizontalEdge === 'left' ? -1 : 1;
      const dy = verticalEdge === 'top' ? -1 : 1;
      const id = verticalEdge + '-' + horizontalEdge;
      strokes.push({ id: id + '-horizontal', alongX: true, center: y, sign: dx,
        start: x + dx * (m['bleed.' + horizontalEdge] + offsetUm) });
      strokes.push({ id: id + '-vertical', alongX: false, center: x, sign: dy,
        start: y + dy * (m['bleed.' + verticalEdge] + offsetUm) });
    }
  }
  return strokes;
}

// Sample a short clear interval at either end as well as the entire rule. Each
// cross-section must show a single narrow run centred on the physical trim edge.
function inspectStroke(stroke, lengthUm, image, geometry) {
  const { width, height, pixels } = image;
  const sx = width / geometry.width;
  const sy = height / geometry.height;
  const along = stroke.alongX ? sx : sy;
  const across = stroke.alongX ? sy : sx;
  const center = stroke.center * across - 0.5;
  const inner = (stroke.start * along) - 0.5;
  const outer = (stroke.start + stroke.sign * lengthUm) * along - 0.5;
  const lo = Math.min(inner, outer), hi = Math.max(inner, outer);
  const a = Math.ceil(lo - 4), b = Math.floor(hi + 4);
  const c = Math.floor(center) - 6, d = Math.ceil(center) + 6;
  if (a < 0 || c < 0 || b >= (stroke.alongX ? width : height) || d >= (stroke.alongX ? height : width))
    return 'indeterminate';
  let missing = false, clutter = false;
  for (let k = a; k <= b; k++) {
    const interior = k >= lo + 1.5 && k <= hi - 1.5;
    const exterior = k < lo - 2 || k > hi + 2;
    if (!interior && !exterior) continue;
    const hits = [];
    for (let t = c; t <= d; t++) {
      if (pixels[stroke.alongX ? t * width + k : k * width + t] <= 190) hits.push(t);
    }
    if (!hits.length) { if (interior) missing = true; continue; }
    const first = hits[0], last = hits[hits.length - 1];
    if (hits.length !== last - first + 1 || hits.length > 5 || first === c || last === d) clutter = true;
    else if (exterior || Math.abs((first + last) / 2 - center) > 1.5) missing = true;
  }
  if (clutter) return 'indeterminate';
  return missing ? 'mismatched' : 'matched';
}

export function reviewPdfCropMarks(profileBytes, pdfBytes, { offsetUm, lengthUm }) {
  const boxes = reviewPdfPageBoxes(profileBytes, pdfBytes);
  const binding = { reviewProfile: 'urn:omi:profile:pdf-crop-mark-review:0.1.0', profileSha256: boxes.profileSha256, pdfSha256: boxes.pdfSha256, offsetUm, lengthUm, dpi };
  const stop = code => ({ ...binding, outcome: 'indeterminate', code });
  if (boxes.outcome !== 'matched') return stop(boxes.code ?? 'PAGE_BOXES_DO_NOT_MATCH');
  const profile = JSON.parse(new TextDecoder().decode(profileBytes));
  if (!profile.press?.marks.includes('crop')) return stop('CROP_MARKS_NOT_REQUESTED');
  if (![offsetUm, lengthUm].every(Number.isSafeInteger) || offsetUm < 400 || lengthUm < 1000
      || offsetUm + lengthUm > profile.press.marksExtentUm) return stop('STROKE_GEOMETRY_OUT_OF_SCOPE');

  const reviewed = reviewMarkPages(boxes, pdfBytes, (image, g, m) => {
    const strokes = expectedStrokes(g, m, offsetUm).map(s => ({
      id: s.id, outcome: inspectStroke(s, lengthUm, image, g),
    }));
    return { outcome: summarize(strokes), strokes };
  });
  return { ...binding, ...reviewed };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [profilePath, pdfPath, offset, length] = process.argv.slice(2);
  if (!profilePath || !pdfPath || !offset || !length)
    throw new Error('Usage: node scripts/review-pdf-crop-marks.mjs PROFILE.json OUTPUT.pdf OFFSET_UM LENGTH_UM');
  try {
    const report = reviewPdfCropMarks(await limitedFile(profilePath, profileLimit), await limitedFile(pdfPath, pdfLimit),
      { offsetUm: Number(offset), lengthUm: Number(length) });
    console.log(JSON.stringify(report, null, 2));
    process.exitCode = { matched: 0, mismatched: 1, indeterminate: 2 }[report.outcome];
  } catch (error) {
    console.log(JSON.stringify({ outcome: 'indeterminate', code: error.message === 'INPUT_LIMIT' ? 'INPUT_LIMIT' : 'INPUT_UNAVAILABLE' }));
    process.exitCode = 2;
  }
}
