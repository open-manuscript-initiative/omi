import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import Ajv2020 from 'ajv/dist/2020.js';
import { parseUniqueJson } from './parse-unique-json.mjs';
import { limitedFile } from './read-limited-file.mjs';

const schema = JSON.parse(readFileSync(new URL('../static/schemas/omi-pdf-doi-review-0.1.schema.json', import.meta.url)));
const validate = new Ajv2020({ strict: true, allowUnionTypes: true }).compile(schema);
const parser = fileURLToPath(new URL('./read-pdf-uri-annotations.mjs', import.meta.url));
const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');
const planLimit = 64 * 1024;
const pdfLimit = 32 * 1024 * 1024;

function observe(command, args, bytes, maxBuffer) {
  const child = spawnSync(command, args, {
    input: bytes, timeout: 10000, maxBuffer, killSignal: 'SIGKILL', windowsHide: true,
  });
  return !child.error && child.status === 0 ? child.stdout : null;
}

export function reviewPdfDoi(planBytes, pdfBytes) {
  if (!(planBytes instanceof Uint8Array) || !(pdfBytes instanceof Uint8Array))
    throw new TypeError('Expected byte arrays');
  if (planBytes.length > planLimit || pdfBytes.length > pdfLimit)
    return { outcome: 'indeterminate', code: 'INPUT_LIMIT' };
  const binding = { planSha256: sha256(planBytes), pdfSha256: sha256(pdfBytes) };
  const stop = code => ({ ...binding, outcome: 'indeterminate', code });
  let plan;
  try { plan = parseUniqueJson(planBytes, { maxInputBytes: planLimit }); }
  catch { return stop('INVALID_PLAN'); }
  if (!validate(plan) || new Set(plan.pages.map(p => p.page)).size !== plan.pages.length)
    return stop('INVALID_PLAN');

  const pdf = observe(process.execPath, ['--max-old-space-size=128', parser], pdfBytes, 1024 * 1024);
  let links;
  try { links = JSON.parse(pdf?.toString('utf8') ?? 'null'); }
  catch { return stop('LINK_INSPECTION_UNAVAILABLE'); }
  if (!links?.pages) return stop(links?.code ?? 'LINK_INSPECTION_UNAVAILABLE');
  if (plan.pages.some(({ page }) => page > links.pages.length)) return stop('PAGE_OUTSIDE_PDF');
  const text = observe('pdftotext', ['-layout', '-enc', 'UTF-8', '-', '-'], pdfBytes, 4 * 1024 * 1024);
  if (!text) return stop('TEXT_INSPECTION_UNAVAILABLE');
  const pages = text.toString('utf8').split('\f');
  if (pages.pop() !== '' || pages.length !== links.pages.length) return stop('PAGE_COUNT_DISAGREEMENT');

  const results = plan.pages.map(({ page, doi }) => {
    const source = pages[page - 1];
    const uris = links.pages[page - 1];
    const findings = [];
    if (!source.trim() || uris === null) return { page, outcome: 'indeterminate', findings: ['PAGE_INSPECTION_INCOMPLETE'] };
    // This profile deliberately requires a single-line DOI footer, not bibliography parsing.
    const labels = [...source.matchAll(/^[ \t]*DOI:[ \t]*([^\s]+)?/gim)].map(m => m[1]?.toLowerCase());
    if (doi === null) {
      if (labels.length) findings.push('UNEXPECTED_DOI_LABEL');
      if (uris.length) findings.push('UNEXPECTED_DOI_LINK');
    } else {
      const target = doi.toLowerCase();
      if (labels.length !== 1 || labels[0] !== target) findings.push('DOI_LABEL_MISMATCH');
      if (!uris.some(uri => uri.toLowerCase() === 'https://doi.org/' + target))
        findings.push('DOI_LINK_MISMATCH');
    }
    return { page, outcome: findings.length ? 'mismatched' : 'matched', findings };
  });
  return { ...binding, outcome: results.some(p => p.outcome === 'mismatched') ? 'mismatched'
    : results.some(p => p.outcome === 'indeterminate') ? 'indeterminate' : 'matched', pages: results };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [plan, pdf, extra] = process.argv.slice(2);
  if (!plan || !pdf || extra) {
    console.error('Usage: node scripts/review-pdf-doi.mjs PLAN.json OUTPUT.pdf');
    process.exitCode = 2;
  } else {
    let report;
    try { report = reviewPdfDoi(await limitedFile(plan, planLimit), await limitedFile(pdf, pdfLimit)); }
    catch (error) {
      report = { outcome: 'indeterminate', code: error.message === 'INPUT_LIMIT' ? 'INPUT_LIMIT' : 'INPUT_UNAVAILABLE' };
    }
    console.log(JSON.stringify(report, null, 2));
    process.exitCode = { matched: 0, mismatched: 1, indeterminate: 2 }[report.outcome];
  }
}
