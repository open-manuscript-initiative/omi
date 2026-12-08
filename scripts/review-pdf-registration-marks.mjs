import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { limitedFile, pdfLimit, profileLimit, reviewPdfPageBoxes } from './review-pdf-page-boxes.mjs';
import { dpi, reviewMarkPages, summarize } from './review-pdf-mark-pages.mjs';

const radiusUm = 3000;
const umPerPixel = 25400 / dpi;

function inspectTarget(image, geometry, xUm, yUm) {
  const { width, height, pixels } = image;
  const sx = width / geometry.width, sy = height / geometry.height;
  const pad = 5 * umPerPixel;
  const x0 = Math.floor((xUm - radiusUm - pad) * sx), x1 = Math.ceil((xUm + radiusUm + pad) * sx);
  const y0 = Math.floor((yUm - radiusUm - pad) * sy), y1 = Math.ceil((yUm + radiusUm + pad) * sy);
  if (x0 < 0 || y0 < 0 || x1 >= width || y1 >= height) return 'indeterminate';

  // Thick, solid ink cannot resolve a fine ring or crosshair. Extra thin marks
  // are also ambiguous when all expected strokes are visible in the window.
  let extraInk = false;
  const solidRows = new Uint16Array(x1 - x0 + 1);
  for (let y = y0; y <= y1; y++) {
    let run = 0;
    for (let x = x0; x <= x1; x++) {
      const dark = pixels[y * width + x] <= 190;
      run = dark ? run + 1 : 0;
      const column = x - x0;
      solidRows[column] = run >= 7 ? solidRows[column] + 1 : 0;
      if (solidRows[column] >= 7) return 'indeterminate';
      if (!dark) continue;
      const dx = (x + .5) / sx - xUm, dy = (y + .5) / sy - yUm;
      const ring = Math.abs(Math.hypot(dx, dy) - radiusUm);
      const horizontal = Math.hypot(Math.max(0, Math.abs(dx) - radiusUm), dy);
      const vertical = Math.hypot(dx, Math.max(0, Math.abs(dy) - radiusUm));
      if (Math.min(ring, horizontal, vertical) > 2.5 * umPerPixel) extraInk = true;
    }
  }

  function hasInk(dx, dy) {
    const x = (xUm + dx) * sx - .5, y = (yUm + dy) * sy - .5;
    for (let j = Math.ceil(y - 1.6); j <= y + 1.6; j++)
      for (let i = Math.ceil(x - 1.6); i <= x + 1.6; i++)
        if (Math.hypot(i - x, j - y) <= 1.6 && pixels[j * width + i] <= 190) return true;
    return false;
  }

  const arcSteps = Math.ceil(2 * Math.PI * radiusUm / umPerPixel);
  for (let i = 0; i < arcSteps; i++) {
    const angle = 2 * Math.PI * i / arcSteps;
    if (!hasInk(radiusUm * Math.cos(angle), radiusUm * Math.sin(angle))) return 'mismatched';
  }
  const diameterSteps = Math.ceil(2 * radiusUm / umPerPixel);
  for (let i = 0; i <= diameterSteps; i++) {
    const d = radiusUm * (2 * i / diameterSteps - 1);
    if (!hasInk(d, 0) || !hasInk(0, d)) return 'mismatched';
  }
  return extraInk ? 'indeterminate' : 'matched';
}

export function reviewPdfRegistrationMarks(profileBytes, pdfBytes, offsetUm) {
  const boxes = reviewPdfPageBoxes(profileBytes, pdfBytes);
  const binding = { reviewProfile: 'urn:omi:profile:pdf-registration-mark-review:0.1.0',
    profileSha256: boxes.profileSha256, pdfSha256: boxes.pdfSha256, radiusUm, offsetUm, dpi };
  const stop = code => ({ ...binding, outcome: 'indeterminate', code });
  if (boxes.outcome !== 'matched') return stop(boxes.code ?? 'PAGE_BOXES_DO_NOT_MATCH');
  const profile = JSON.parse(new TextDecoder().decode(profileBytes));
  if (!profile.press?.marks.includes('registration')) return stop('REGISTRATION_MARKS_NOT_REQUESTED');
  if (!Number.isSafeInteger(offsetUm) || offsetUm < 400 || offsetUm + 2 * radiusUm > profile.press.marksExtentUm)
    return stop('TARGET_GEOMETRY_OUT_OF_SCOPE');

  const reviewed = reviewMarkPages(boxes, pdfBytes, (image, g, m) => {
    const cx = (g.x + g.right) / 2, cy = (g.y + g.bottom) / 2;
    const inset = offsetUm + radiusUm;
    const targets = [
      ['top', cx, g.y - m['bleed.top'] - inset],
      ['bottom', cx, g.bottom + m['bleed.bottom'] + inset],
      ['left', g.x - m['bleed.left'] - inset, cy],
      ['right', g.right + m['bleed.right'] + inset, cy],
    ].map(([edge, x, y]) => ({ edge, outcome: inspectTarget(image, g, x, y) }));
    return { outcome: summarize(targets), targets };
  });
  return { ...binding, ...reviewed };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [profilePath, pdfPath, offset] = process.argv.slice(2);
  if (!profilePath || !pdfPath || !offset)
    throw new Error('Usage: node scripts/review-pdf-registration-marks.mjs PROFILE.json OUTPUT.pdf OFFSET_UM');
  try {
    const report = reviewPdfRegistrationMarks(await limitedFile(profilePath, profileLimit),
      await limitedFile(pdfPath, pdfLimit), Number(offset));
    console.log(JSON.stringify(report, null, 2));
    process.exitCode = { matched: 0, mismatched: 1, indeterminate: 2 }[report.outcome];
  } catch (error) {
    console.log(JSON.stringify({ outcome: 'indeterminate', code: error.message === 'INPUT_LIMIT' ? 'INPUT_LIMIT' : 'INPUT_UNAVAILABLE' }));
    process.exitCode = 2;
  }
}
