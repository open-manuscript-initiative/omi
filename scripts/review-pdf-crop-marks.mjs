import { spawnSync } from 'node:child_process';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { limitedFile, pdfLimit, profileLimit, reviewPdfPageBoxes } from './review-pdf-page-boxes.mjs';

const dpi = 360;
const pixelsPerUm = dpi / 25400;
const maxPixels = 24_000_000;
const maxTotalPixels = 160_000_000;

function pageGeometry(m) {
  const x = m['mediaAllowance.left'] + m['bleed.left'];
  const y = m['mediaAllowance.top'] + m['bleed.top'];
  const right = x + m.trimWidth;
  const bottom = y + m.trimHeight;
  return { x, y, right, bottom, width: right + m['bleed.right'] + m['mediaAllowance.right'],
    height: bottom + m['bleed.bottom'] + m['mediaAllowance.bottom'] };
}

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

function renderPage(pdf, number, geometry, longest, timeout) {
  const result = spawnSync('pdftoppm', ['-f', String(number), '-l', String(number),
    '-singlefile', '-scale-to', String(longest), '-gray', '-aaVector', 'yes', '-hide-annotations', '-'], {
    input: pdf, timeout, killSignal: 'SIGKILL', maxBuffer: maxPixels + 4096, windowsHide: true,
  });
  if (result.error || result.status !== 0 || result.stderr.length) return null;
  const head = /^P5\n(\d+) (\d+)\n255\n/.exec(result.stdout.subarray(0, 80).toString('ascii'));
  if (!head) return null;
  const width = Number(head[1]), height = Number(head[2]);
  const pixels = result.stdout.subarray(head[0].length);
  if (width * height !== pixels.length || Math.abs(width - geometry.width * pixelsPerUm) > 2
      || Math.abs(height - geometry.height * pixelsPerUm) > 2) return null;
  return { width, height, pixels };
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

  const version = spawnSync('pdftoppm', ['-v'], { encoding: 'utf8', timeout: 2000, maxBuffer: 4096, windowsHide: true });
  const rasterizerVersion = /pdftoppm version ([0-9][0-9.]+)/.exec(version.stderr ?? '')?.[1];
  if (version.status !== 0 || !rasterizerVersion) return stop('RASTERIZER_UNAVAILABLE');
  const pages = [];
  let remaining = maxTotalPixels;
  const deadline = Date.now() + 30000;
  for (const page of boxes.pages) {
    const g = pageGeometry(page.measuredUm);
    const longest = Math.round(Math.max(g.width, g.height) * pixelsPerUm);
    const count = Math.ceil(g.width * pixelsPerUm) * Math.ceil(g.height * pixelsPerUm);
    const timeout = Math.min(5000, deadline - Date.now());
    let image;
    if (count <= Math.min(remaining, maxPixels) && longest <= 6000 && timeout > 0) {
      remaining -= count;
      image = renderPage(pdfBytes, page.pageNumber, g, longest, timeout);
    }
    if (!image) {
      pages.push({ pageNumber: page.pageNumber, outcome: 'indeterminate', code: 'RASTER_UNAVAILABLE_OR_LIMIT' });
      continue;
    }
    const strokes = expectedStrokes(g, page.measuredUm, offsetUm).map(s => ({
      id: s.id, outcome: inspectStroke(s, lengthUm, image, g),
    }));
    pages.push({ pageNumber: page.pageNumber, outcome: summarize(strokes), strokes });
  }
  return { ...binding, rasterizer: { name: 'pdftoppm', version: rasterizerVersion }, outcome: summarize(pages), pages };
}

function summarize(rows) {
  if (rows.some(r => r.outcome === 'mismatched')) return 'mismatched';
  return rows.some(r => r.outcome === 'indeterminate') ? 'indeterminate' : 'matched';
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
