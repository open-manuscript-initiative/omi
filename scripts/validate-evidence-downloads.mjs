import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import path from 'node:path';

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
    for (const name of names) {
      const canonical = 'href="https://openmanuscript.org/evidence/' + name + '"';
      assert.ok(html.includes(canonical), file + ': missing canonical link to ' + name + '; found: ' + [...html.matchAll(/href="([^"<>]*remaining-2026-11-11[^"<>]*)"/g)].map(match => match[1]).join(', '));
    }
  }
}
console.log('Canonical evidence files and links verified for English, Hungarian and German.');
