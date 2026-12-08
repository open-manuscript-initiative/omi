import { spawnSync } from 'node:child_process';

export const dpi = 360;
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

export function reviewMarkPages(boxes, pdfBytes, inspectPage) {
  const version = spawnSync('pdftoppm', ['-v'], { encoding: 'utf8', timeout: 2000, maxBuffer: 4096, windowsHide: true });
  const rasterizerVersion = /pdftoppm version ([0-9][0-9.]+)/.exec(version.stderr ?? '')?.[1];
  if (version.status !== 0 || !rasterizerVersion) return { outcome: 'indeterminate', code: 'RASTERIZER_UNAVAILABLE' };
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
    pages.push({ pageNumber: page.pageNumber, ...inspectPage(image, g, page.measuredUm, page.pageNumber) });
  }
  return { rasterizer: { name: 'pdftoppm', version: rasterizerVersion }, outcome: summarize(pages), pages };
}

export function summarize(rows) {
  if (rows.some(r => r.outcome === 'mismatched')) return 'mismatched';
  return rows.some(r => r.outcome === 'indeterminate') ? 'indeterminate' : 'matched';
}
