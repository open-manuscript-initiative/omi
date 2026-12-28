import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import {collectRequirementInventory} from './spec-requirement-inventory.mjs';
import path from 'node:path';
import { releasePath } from './validate-studio-spec-reconciliation.mjs';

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

const inventoryName = 'current-spec-requirements.json';
const inventory = JSON.parse(await readFile(path.join('build', 'evidence', inventoryName), 'utf8'));
assert.deepEqual(inventory, await collectRequirementInventory(), 'Published requirement inventory differs from the active registry');
for (const locale of ['', 'hu']) {
  const html = await readFile(path.join('build', locale, 'docs/governance/specification-registry/index.html'), 'utf8');
  const article = html.match(/<article\b[^>]*>([\s\S]*?)<\/article>/i)?.[1];
  assert.ok(article, 'Missing registry article for ' + locale);
  const links = new Set(anchorHrefs(article));
  assert.ok(links.has('https://openmanuscript.org/evidence/' + inventoryName));
  for (const model of inventory) {
    const route = (locale ? '/' + locale : '') + model.url;
    assert.ok(links.has(route), 'Missing registry link to ' + route);
    await readFile(path.join('build', route, 'index.html'));
  }
}

// Every registered specification must have the same accepted evidence summary
// in the deployed English, Hungarian and German pages, independent of translation.
const releaseName = path.basename(releasePath);
const release = await readFile(releasePath);
assert.deepEqual(await readFile(path.join('build', 'evidence', releaseName)), release);
const {run, job} = JSON.parse(release);
const releaseJob = 'https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/' + run + '/job/' + job;
const status = JSON.parse(await readFile(path.join('build', 'evidence', 'current-spec-status.json'), 'utf8'));
assert.equal(status.format, 'omi-spec-status/1');
assert.ok(status.generatedAt);
assert.deepEqual(status.models.map(m => [m.identifier, m.sourceSha256]), inventory.map(m => [m.identifier, m.sourceSha256]));
if (process.env.GITHUB_SHA) assert.equal(status.commit, process.env.GITHUB_SHA);
for (const locale of ['', 'hu', 'de']) {
  for (const [url, id] of [
    ['/docs/governance/specification-registry/', 'all'],
    ['/docs/governance/implementation-status-matrix/', 'all'],
    ...inventory.map(m => [m.url, m.identifier]),
  ]) {
    const html = await readFile(path.join('build', locale, url, 'index.html'), 'utf8');
    assert.ok(new RegExp('data-omi-spec-status=["\\\']?' + id + '(?:["\\\']|[\\s>])').test(html), 'Missing status: ' + locale + url);
    const links = anchorHrefs(html);
    assert.ok(links.includes('https://openmanuscript.org/evidence/current-spec-status.json'), 'Missing status JSON link: ' + locale + url);
    assert.ok(links.includes('https://openmanuscript.org/evidence/' + releaseName), 'Missing release review: ' + locale + url);
    assert.ok(links.includes(releaseJob), 'Missing Studio release tests: ' + locale + url);
  }
}
console.log('Per-specification status panels and JSON verified.');

// Check the ecosystem and live Studio observation surface in the rendered site.
// The operational JSON is deliberately NOT a managed build artifact.
for (const locale of ['', 'hu', 'de']) {
  const home = await readFile(path.join('build', locale, 'index.html'), 'utf8');
  assert.match(home, /data-omi-ecosystem=(?:"true"|true)/, 'Ecosystem missing: ' + locale);
  const registry = await readFile(path.join('build', locale, 'docs/governance/specification-registry/index.html'), 'utf8');
  assert.match(registry, /data-omi-studio-ci=(?:"true"|true)/, 'Studio observation panel missing: ' + locale);
}
