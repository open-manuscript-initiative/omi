import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { createReadStream, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import Ajv2020 from 'ajv/dist/2020.js';
import { evaluateRenderingProfile } from '../static/tools/rendering-profile-review-0.1.mjs';
import { parseUniqueJson } from './parse-unique-json.mjs';

const schema = JSON.parse(readFileSync(new URL('../static/schemas/omi-rendering-profile-0.1.schema.json', import.meta.url)));
const validate = new Ajv2020({ strict: true }).compile(schema);
const parser = fileURLToPath(new URL('./read-pdf-page-boxes.mjs', import.meta.url));
export const profileLimit = 2 * 1024 * 1024;
export const pdfLimit = 32 * 1024 * 1024;
const toleranceUm = 50;
const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');

function physicalBox(box, { rotation, unit }) {
  if (!box) return null;
  const [x0, y0, x1, y1] = box;
  const rotated = {
    0: box, 90: [y0, -x1, y1, -x0], 180: [-x1, -y1, -x0, -y0], 270: [-y1, x0, -y0, x1],
  }[rotation];
  return rotated.map(value => value * unit * 25400 / 72);
}

function distances(inner, outer) {
  return { left: inner[0] - outer[0], bottom: inner[1] - outer[1],
    right: outer[2] - inner[2], top: outer[3] - inner[3] };
}

function compare(page, settings, pageNumber) {
  const differences = [];
  const unavailable = [];
  const measuredUm = {};
  const result = { pageNumber, measuredUm, differences, unavailable };
  if (page.code) { unavailable.push(page.code); return result; }
  const trim = physicalBox(page.trim, page);
  const bleed = physicalBox(page.bleed, page);
  const media = physicalBox(page.media, page);
  if (!trim) unavailable.push('EXPLICIT_TRIM_BOX_MISSING');
  if (!bleed) unavailable.push('EXPLICIT_BLEED_BOX_MISSING');
  if (!media) unavailable.push('MEDIA_BOX_MISSING');
  function measure(field, actual, expected) {
    if (!Number.isSafeInteger(Math.round(actual))) {
      unavailable.push('MEASUREMENT_OUT_OF_RANGE');
      return;
    }
    measuredUm[field] = Math.round(actual);
    // Compare before rounding. Allow arithmetic noise only at the tolerance boundary.
    if (actual < -0.000001 || Math.abs(actual - expected) > toleranceUm + 0.000001)
      differences.push({ field, expectedUm: expected, measuredUm: measuredUm[field] });
  }
  if (trim) {
    measure('trimWidth', trim[2] - trim[0], settings.trimWidthUm);
    measure('trimHeight', trim[3] - trim[1], settings.trimHeightUm);
  }
  for (const [prefix, inner, outer, expected] of [
    ['bleed', trim, bleed, settings.bleedUm], ['mediaAllowance', bleed, media, settings.mediaAllowanceUm],
  ]) {
    if (!inner || !outer) continue;
    for (const [edge, actual] of Object.entries(distances(inner, outer))) measure(prefix + '.' + edge, actual, expected[edge]);
  }
  return result;
}

export function reviewPdfPageBoxes(profileBytes, pdfBytes) {
  if (!(profileBytes instanceof Uint8Array) || !(pdfBytes instanceof Uint8Array)) throw new TypeError('Expected byte arrays');
  if (profileBytes.length > profileLimit || pdfBytes.length > pdfLimit) return { outcome: 'indeterminate', code: 'INPUT_LIMIT' };
  const binding = { profileSha256: sha256(profileBytes), pdfSha256: sha256(pdfBytes), toleranceUm };
  const stop = code => ({ ...binding, outcome: 'indeterminate', code });
  let profile;
  try { profile = parseUniqueJson(profileBytes, { maxInputBytes: profileLimit }); }
  catch { return stop('INVALID_PROFILE'); }
  if (!validate(profile) || profile.target !== 'pdf-print' || !profile.page) return stop('INVALID_PRINT_PROFILE');
  const reviewed = evaluateRenderingProfile(profile);
  if (reviewed.outcome === 'invalid' || reviewed.diagnostics.some(d => d.code !== 'TRUSTED_CAPABILITIES_UNAVAILABLE'))
    return stop('PROFILE_REVIEW_FAILED');

  const child = spawnSync(process.execPath, ['--max-old-space-size=128', parser], {
    input: pdfBytes, timeout: 10000, killSignal: 'SIGKILL', maxBuffer: 1024 * 1024, windowsHide: true,
  });
  if (child.error || child.status !== 0) return stop('PDF_PARSER_UNAVAILABLE_OR_LIMIT');
  let observed;
  try { observed = JSON.parse(child.stdout); } catch { return stop('PDF_PARSER_UNAVAILABLE_OR_LIMIT'); }
  if (observed.code) return stop(observed.code);
  const pages = observed.pages.map((page, i) => compare(page, profile.page, i + 1));
  let outcome = 'matched';
  if (pages.some(p => p.differences.length)) outcome = 'mismatched';
  else if (pages.some(p => p.unavailable.length)) outcome = 'indeterminate';
  return { ...binding, outcome, pages };
}

export async function limitedFile(path, limit) {
  const chunks = [];
  let size = 0;
  for await (const chunk of createReadStream(path)) {
    size += chunk.length;
    if (size > limit) throw new Error('INPUT_LIMIT');
    chunks.push(chunk);
  }
  return Buffer.concat(chunks, size);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [profilePath, pdfPath] = process.argv.slice(2);
  if (!profilePath || !pdfPath) throw new Error('Usage: node scripts/review-pdf-page-boxes.mjs PROFILE.json OUTPUT.pdf');
  try {
    const report = reviewPdfPageBoxes(await limitedFile(profilePath, profileLimit), await limitedFile(pdfPath, pdfLimit));
    console.log(JSON.stringify(report, null, 2));
    process.exitCode = { matched: 0, mismatched: 1, indeterminate: 2 }[report.outcome];
  } catch (error) {
    console.log(JSON.stringify({ outcome: 'indeterminate', code: error.message === 'INPUT_LIMIT' ? 'INPUT_LIMIT' : 'INPUT_UNAVAILABLE' }));
    process.exitCode = 2;
  }
}
