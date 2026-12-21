import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
import { chromium } from 'playwright-core';
import { loadStudio } from '../load-studio.mjs';
import { reviewGraphItems } from '../../../scripts/review-graph-conflict.mjs';

const [checkout, html] = process.argv.slice(2);
const studio = await loadStudio(checkout);
const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const person = id => ({ ...studio.newGraphNode(id), label: 'Személy ' + id });
const base = studio.createResearchProjectFile({
  projectId: 'urn:example:visual-test', schema: 'omi-research-graph/1', title: 'Vizsgálat',
  nodes: ['a', 'b', 'c'].map(person), edges: [], imports: [],
}, '2026-12-20T08:00:00Z');
const graph = project => project.resources[0].inline;
const encode = project => Buffer.from(JSON.stringify(project));
function inputs(original, local, remote) {
  const versions = [original, structuredClone(original), structuredClone(original)];
  local(graph(versions[1]));
  remote(graph(versions[2]));
  versions[1].updatedAt = '2026-12-21T07:00:00Z';
  versions[2].updatedAt = '2026-12-21T08:00:00Z';
  return versions.map(encode);
}
function expected([bytes, left, right], picks, sourceLines) {
  const { resourceId, resourceType, schemaVersion, mediaType } = base.resources[0];
  const selection = { projectId: base.projectId, resourceId, resourceType, schemaVersion, mediaType };
  const request = { base: bytes, baseSha256: sha(bytes), revision: sha(right),
    local: { bytes: left, selection }, remote: { bytes: right, selection } };
  const initial = reviewGraphItems(request, studio, { sourceLines });
  assert.equal(initial.code, 'ITEM_CHOICE_REQUIRED');
  assert.equal(initial.conflicts.length, picks.length);
  const decision = { reviewId: initial.reviewId, choices: initial.conflicts.map((c, i) => ({ ...c, choice: picks[i] })) };
  const result = reviewGraphItems({ ...request, decision }, studio, { sourceLines });
  assert.equal(result.outcome, 'proposed', result.code);
  return result.bytes;
}

const browser = await chromium.launch({ executablePath: process.env.CHROME_BIN || '/usr/bin/chromium' });
try {
  const page = await browser.newPage({ offline: true });
  const errors = [], requests = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('request', r => { if (!/^(file|blob):/.test(r.url())) requests.push(r.url()); });
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  page.setDefaultTimeout(5000);
  const click = selector => page.click(selector);
  const text = selector => page.textContent(selector);
  const blocked = async () => assert.equal(await page.isDisabled('#save'), true);
  async function load(data, lines = false, reject = false) {
    await click('#open');
    for (const [i, buffer] of data.entries())
      await page.locator('input[type=file]').nth(i).setInputFiles({ name: i + '.json', mimeType: 'application/json', buffer });
    if (lines) await page.check('#lines');
    await click('button[type=submit]');
    await page.waitForFunction(() => !document.querySelector('#files').open || document.querySelector('#error').textContent);
    assert.equal(await page.isVisible('#files'), reject, await text('#error'));
  }
  async function download() {
    const event = page.waitForEvent('download');
    await click('#save');
    const file = await event;
    const bytes = await readFile(await file.path());
    studio.parseResearchProjectFile(new TextDecoder().decode(bytes));
    return bytes;
  }
  await page.goto(pathToFileURL(html).href);
  assert.deepEqual(errors, []);
  assert.equal(await text('#counter'), '0 / 3');
  assert.equal(await text('.local mark'), '4');
  assert.match(await text('#changes'), /Sárospatak/);
  assert.equal(await page.locator('.pending').count(), 3);
  await blocked();
  const original = await text('#changes');
  await click('.local button');
  const first = await text('#changes');
  assert.notEqual(first, original);
  await page.keyboard.press('Control+z');
  assert.equal(await text('#changes'), original);
  await page.keyboard.press('Control+Shift+z');
  assert.equal(await text('#changes'), first);
  await click('#clear');
  await click('#undo');
  assert.equal(await text('#changes'), first);
  await click('#next');
  await click('.remote button');
  assert(await page.isDisabled('#redo'));
  await blocked();
  await click('#next');
  await click('.local button');
  await click('#full');
  const complete = await text('#raw');
  await click('#close');
  await click('#reset');
  await blocked();
  assert.equal(await text('#changes'), original);
  await click('#undo');
  assert.equal((await download()).toString(), complete);
  await click('#redo');
  await blocked();
  console.log('PASS sample, highlighting, provisional preview, history and download');

  await page.setViewportSize({ width: 360, height: 800 });
  const source = structuredClone(base);
  Object.assign(graph(source).nodes[0], { alternateNames: ['A', 'B', 'C'], source: 'I\nII\nIII',
    gephi: { attributes: { year: '1652' }, attributeTypes: { year: 'int' } } });
  const edit = patch => g => Object.assign(g.nodes[0], patch);
  const versions = inputs(source,
    edit({ alternateNames: ['X', 'A', 'Balázs', 'C'], source: 'I\nII\nLevéltár',
      gephi: { attributes: { year: '1654' }, attributeTypes: { year: 'int' } } }),
    edit({ alternateNames: ['A', 'Boldizsár', 'C'], source: 'I\nII',
      gephi: { attributes: { year: '1652' }, attributeTypes: { year: 'double' } } }));
  await load(versions, true);
  assert(await page.isDisabled('#undo') && await page.isDisabled('#redo'));
  assert.equal(await text('#counter'), '0 / 3');
  assert.equal(await text('#field'), 'Forrássor · 3.');
  assert.match(await text('.remote button'), /Törlés/);
  await click('.remote button');
  await click('#next');
  assert.equal(await text('.local .value'), 'Balázs');
  await click('.local button');
  await click('#next');
  assert.match(await text('.remote .value'), /double/);
  await click('.local button');
  assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  assert.deepEqual(await download(), expected(versions, ['remote', 'local', 'local'], true));
  await load(versions);
  assert.equal(await text('#field'), 'Forrás');
  await blocked();
  console.log('PASS mobile, shifted item, citation opt-in, deletion, Gephi type and Node byte parity');

  const records = inputs(base, g => g.nodes.shift(), edit({ label: '<img src=x onerror=alert(1)>' }));
  await load(records);
  assert.match(await text('.local button'), /Törlés/);
  assert.equal(await page.locator('img').count(), 0);
  await click('.local button');
  assert.equal(graph(JSON.parse(await download())).nodes.length, 2);
  await click('.remote button');
  assert.deepEqual(await download(), records[2]);
  const invalid = [...records];
  invalid[0] = Buffer.from('{"id":"a","id":"b"}');
  await load(invalid, false, true);
  await click('#cancel');
  assert.deepEqual(await download(), records[2]);
  await load([records[0], records[0], records[0]]);
  assert.equal(await text('#counter'), '0 / 0');
  assert.deepEqual(await download(), records[0]);
  console.log('PASS record deletion, inert markup, duplicate keys, unchanged and cancelled replacement');

  const numeric = inputs(base, edit({ gephi: { extra: 'left' } }), edit({ gephi: { extra: 'right' } }));
  numeric[1] = Buffer.from(numeric[1].toString().replace('"left"', '0.20000000000000001'));
  numeric[2] = Buffer.from(numeric[2].toString().replace('"right"', '0.20000000000000002'));
  await load(numeric);
  assert.equal(await text('.local .value'), '0.20000000000000001');
  assert.equal(await text('.remote .value'), '0.20000000000000002');
  await click('.local button');
  assert.deepEqual(await download(), expected(numeric, ['local'], false));

  const batch = structuredClone(base);
  graph(batch).nodes = Array.from({ length: 42 }, (_, i) => person('id' + i));
  const edits = inputs(batch, g => g.nodes.forEach(n => n.notes = 'A'), g => g.nodes[0].source = 'B');
  await load(edits);
  assert.equal(await page.locator('tbody tr').count(), 40);
  await click('#more');
  assert.equal(await page.locator('tbody tr').count(), 43);
  const automatic = graph(JSON.parse(await download()));
  assert.equal(automatic.nodes[0].source, 'B');
  assert(automatic.nodes.every(n => n.notes === 'A'));
  console.log('PASS exact decimals, pagination and automatic merge');

  const edge = (id, from, to) => studio.newGraphEdge(id, from, to, 'parent');
  const tree = structuredClone(base);
  graph(tree).edges.push(edge('ab', 'a', 'b'), edge('bc', 'b', 'c'));
  const sides = inputs(tree, g => {
    g.edges.shift();
    g.edges[0].notes = 'Edit';
    g.edges.push(edge('ca', 'c', 'a'));
  }, g => {
    g.edges.pop();
    g.edges[0].notes = 'Edit';
  });
  await load(sides);
  await click('.remote button');
  await click('#next');
  await click('.local button');
  await blocked();
  assert.match(await text('#status'), /PARENT_CYCLE/);
  assert(await page.isDisabled('#full'));
  assert.equal(await text('#changes'), '');
  await click('#undo');
  await blocked();
  await click('.remote button');
  assert.deepEqual(await download(), expected(sides, ['remote', 'remote'], false));
  assert.deepEqual(requests, []);
  assert.deepEqual(errors, []);
  console.log('PASS cycle blocked, stale preview cleared, undo recovery and offline execution');
} finally { await browser.close(); }
