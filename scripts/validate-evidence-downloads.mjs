import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import path from 'node:path';

// The optimized HTML serializer can omit attribute quotes. Compare the
// extracted href values, not a particular serialization of an anchor.
function anchorHrefs(html) {
  return [...html.matchAll(/<a\b[^>]*?\s+href\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+))[^>]*>/gi)]
    .map(match => match[1] ?? match[2] ?? match[3]);
}
const sampleUrl = 'https://openmanuscript.org/evidence/studio-remaining-2026-11-11.json';
assert.deepEqual(anchorHrefs('<a href="' + sampleUrl + '">a</a><a href=' + sampleUrl + '>b</a><a href=\'' + sampleUrl + '\'>c</a>'), [sampleUrl, sampleUrl, sampleUrl]);
assert.deepEqual(anchorHrefs('<div data-href="' + sampleUrl + '"></div><a data-href="' + sampleUrl + '">not a link</a>'), []);

// Evidence files are static downloads, not localized Docusaurus routes.
// Check the deployed root bytes and actual generated HTML, not just Markdown.
const names = ['studio-remaining-2026-11-11.json', 'core-remaining-2026-11-11.json'];
for (const name of names) {
  const original = await readFile(path.join('static', 'evidence', name));
  const deployed = await readFile(path.join('build', 'evidence', name));
  assert.deepEqual(deployed, original, name + ': published evidence bytes differ');
  assert.ok(JSON.parse(deployed.toString('utf8')).format);
}
for (const locale of ['', 'hu', 'de']) {
  for (const doc of ['core-model-readiness', 'implementation-status-matrix']) {
    const file = path.join('build', locale, 'docs', 'governance', doc, 'index.html');
    const html = await readFile(file, 'utf8');
    const hrefs = anchorHrefs(html);
    for (const name of names) {
      const canonical = 'https://openmanuscript.org/evidence/' + name;
      assert.ok(hrefs.includes(canonical), file + ': missing canonical link to ' + name + '; found: ' + hrefs.filter(href => href.includes('remaining-2026-11-11')).join(', '));
    }
  }
}
console.log('Canonical evidence files and links verified for English, Hungarian and German.');
