import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { pathToFileURL } from 'node:url';
import { resumeCheckpoint, saveCheckpoint } from '../../../scripts/graph-review-checkpoint.mjs';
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
  async function checkpoint() {
    const event = page.waitForEvent('download');
    await click('#checkpoint');
    const file = await event;
    assert.equal(file.suggestedFilename(), 'OMI-dontesek.json');
    return readFile(await file.path());
  }
  async function inspect(buffer, reject = false) {
    await click('#resume');
    await page.setInputFiles('#resumeFile', { name: 'review.json', mimeType: 'application/json', buffer });
    await page.waitForFunction(() => document.querySelector('#resumeError').textContent ||
      !document.querySelector('#accept').disabled);
    assert.equal(await page.isDisabled('#accept'), reject, await text('#resumeError'));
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
  await page.setViewportSize({ width: 360, height: 800 });
  await click('#verifyReceipt');
  const projectBytes = Buffer.from(JSON.stringify(base, null, 2) + '\n');
  const confirmation = encode({
    profile: 'urn:omi:profile:linked-project-readback:0.1.0',
    placement: 'selected-file', sizeBytes: projectBytes.length, sha256: sha(projectBytes),
  });
  const putFile = (selector, buffer) => page.setInputFiles(selector,
    { name: 'test.json', mimeType: 'application/json', buffer });
  await putFile('#savedProject', projectBytes);
  assert(await page.isDisabled('#receiptCheck'));
  await putFile('#savedReceipt', confirmation);
  async function checkReceipt(message) {
    assert.equal(await text('#receiptResult'), '');
    await click('#receiptCheck');
    await page.waitForSelector('#receiptResult.ready, #receiptResult.error');
    assert.match(await text('#receiptResult'), message);
    assert(await page.locator('#receiptDialog').evaluate(el => el.scrollWidth <= el.clientWidth + 1));
  }
  await checkReceipt(/mérete és lenyomata egyezik/);
  assert((await text('#receiptResult')).includes(sha(projectBytes)));
  await putFile('#savedOriginal', encode(base));
  await checkReceipt(/eredeti eltér/);
  await putFile('#savedOriginal', projectBytes);
  await checkReceipt(/eredetivel is/);
  await putFile('#savedProject', Buffer.from(projectBytes.toString().replace(/\n$/, ' ')));
  await checkReceipt(/Csak a külön megőrzött eredeti/);
  assert(await page.locator('#receiptResult.error').isVisible());
  await putFile('#savedOriginal', encode(base));
  await checkReceipt(/Egyik fájl sem/);
  await page.setInputFiles('#savedOriginal', []);
  await checkReceipt(/eltér az igazolásban/);
  await putFile('#savedReceipt', Buffer.from('{}'));
  await checkReceipt(/sérült/);
  await click('#receiptClose');
  await click('#verifyReceipt');
  assert(await page.isDisabled('#receiptCheck'));
  assert.equal(await text('#receiptResult'), '');
  await click('#receiptClose');
  assert.equal(await text('#counter'), '0 / 3');
  await page.setViewportSize({ width: 1280, height: 720 });
  console.log('PASS offline linked-file receipt, original, changed bytes, invalid receipt and mobile layout');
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

  const savedDemo = await checkpoint();
  assert.doesNotMatch(savedDemo.toString(), /Fekete|Sárospatak|birthDate|alternateNames/);
  await page.reload();
  await inspect(savedDemo);
  assert.match(await text('#totals'), /0 \/ 3 döntés/);
  await click('#accept');
  await blocked();
  await click('#undo');
  assert.equal((await download()).toString(), complete);
  await click('#undo');
  const pending = await checkpoint();
  await click('#reset');
  await inspect(pending);
  assert.match(await text('#totals'), /2 \/ 3 döntés/);
  assert.match(await text('#totals'), /2 megismételhető/);
  await click('#leave');
  assert.equal(await text('#counter'), '0 / 3');
  await inspect(pending);
  await click('#accept');
  assert.equal(await text('#counter'), '2 / 3');
  assert.equal(await text('#field'), 'Bizonyosság');
  await blocked();
  await click('#redo');
  assert.equal((await download()).toString(), complete);
  const tampered = JSON.parse(pending);
  tampered.actions[0][1] = 'remote';
  await inspect(encode(tampered), true);
  assert.match(await text('#resumeError'), /CHECKPOINT_DAMAGED/);
  await click('#leave');
  assert.equal((await download()).toString(), complete);
  console.log('PASS resume after reload, undo and redo across reset, cancellation and damaged checkpoint');

  await page.setViewportSize({ width: 360, height: 800 });
  // The incoming file has a different first choice, an answer to the
  // second question and no third choice. Its redo contains a reset.
  await page.reload();
  await click('.remote button');
  await click('#next');
  await click('#next');
  await click('.local button');
  const originalReview = await checkpoint();
  await inspect(pending);
  await click('#compare');
  assert.match(await text('#breakdown'), /Eltérő: 1 .*Új válasz: 1 .*Csak itt eldöntött: 1/);
  assert.equal(await page.locator('#proposals input').count(), 2);
  assert(await page.isDisabled('#take'));
  await click('#fill');
  assert.deepEqual(await page.locator('#proposals input').evaluateAll(nodes => nodes.map(n => n.checked)), [false, true]);
  assert(await page.locator('#restore').evaluate(d => d.scrollWidth <= d.clientWidth + 1));
  await click('#leave');
  assert.deepEqual(await checkpoint(), originalReview);
  await inspect(pending);
  await click('#compare');
  await click('#fill');
  await page.locator('#proposals input').first().check();
  await click('#take');
  assert.equal((await download()).toString(), complete);
  assert(await page.isDisabled('#redo'));
  const joint = await checkpoint();
  await page.reload();
  await inspect(joint);
  await click('#accept');
  await click('#undo');
  await blocked();
  await click('#undo');
  assert.equal(await text('#counter'), '2 / 3');
  assert.equal(await page.getAttribute('.remote button', 'aria-pressed'), 'true');
  await click('#redo');
  await click('#redo');
  assert.equal((await download()).toString(), complete);
  await inspect(pending);
  await click('#compare');
  assert.equal(await page.locator('#proposals input').count(), 0);
  assert(await page.isDisabled('#take'));
  await click('#back');
  await click('#leave');
  console.log('PASS selective decisions, opt-in disagreement, cancellation, save, reopen and undo');

  async function group(buffers, error = false) {
    await click('#resume');
    await page.setInputFiles('#resumeFile', buffers.map(buffer => ({
      name: 'same.json', mimeType: 'application/json', buffer,
    })));
    if (error) await page.waitForFunction(() => !!document.querySelector('#resumeError').textContent);
    else await page.waitForSelector('#selective');
    assert.equal(await page.isVisible('#selective'), !error);
    assert(await page.isDisabled('#accept'));
  }
  await page.reload();
  await group([joint, encode(tampered)], true);
  assert.match(await text('#resumeError'), /CHECKPOINT_DAMAGED/);
  await click('#leave');
  await group(Array(9).fill(joint), true);
  assert.match(await text('#resumeError'), /FILE_COUNT/);
  await click('#leave');
  assert.equal(await text('#counter'), '0 / 3');
  await group([joint, originalReview, originalReview]);
  assert.equal(await page.locator('#fileNames li').count(), 3);
  assert.match(await text('#breakdown'), /Egyenként eldöntendő: 2 .*nyitott kérdésre: 1/);
  assert.match(await text('#proposals'), /Fájl 2, 3 · Nyitott/);
  assert(await page.isDisabled('#take'));
  assert(await page.isHidden('#accept'));
  assert(await page.isHidden('#back'));
  const selectedButtons = page.locator('#proposals button[aria-pressed=true]');
  const choice = (i, side) => '#proposals button[data-index="' + i + '"][data-side="' + side + '"]';
  await click(choice(0, 'remote'));
  await click(choice(0, 'local'));
  assert.equal(await selectedButtons.count(), 1);
  await click('#fill');
  assert.equal(await selectedButtons.count(), 1);
  assert.equal(await selectedButtons.getAttribute('data-index'), '2');
  await click(choice(0, 'local'));
  await click('#proposals button[data-index="1"]');
  assert.match(await text('#selected'), /Érvényes gráf/);
  assert(await page.locator('#restore').evaluate(d => d.scrollWidth <= d.clientWidth + 1));
  await click('#take');
  assert.equal((await download()).toString(), complete);
  const groupFile = await checkpoint();
  assert.doesNotMatch(groupFile.toString(), /same.json/);
  assert.deepEqual(JSON.parse(groupFile).actions.map(a => a[0]), [0, 1, 2]);
  await click('#undo');
  const beforeCancel = await checkpoint();
  await group([originalReview, joint]);
  await click('#leave');
  assert.deepEqual(await checkpoint(), beforeCancel);
  await click('#redo');
  assert.equal((await download()).toString(), complete);
  console.log('PASS multiple files, no majority override, abstentions, undo, cancellation and atomic rejection');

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
  const portable = await checkpoint();
  const { resourceId, resourceType, schemaVersion, mediaType } = base.resources[0];
  const selection = { projectId: base.projectId, resourceId, resourceType, schemaVersion, mediaType };
  const ctx = { ...reviewGraphItems({ base: versions[0], baseSha256: sha(versions[0]), revision: sha(versions[2]),
    local: { bytes: versions[1], selection }, remote: { bytes: versions[2], selection } }, studio, { sourceLines: true }),
    sourceLines: true };
  const resumed = resumeCheckpoint(ctx, portable);
  assert.deepEqual(resumed.choices, ['remote', 'local', 'local']);
  const nodeFile = saveCheckpoint(ctx, resumed);
  assert.deepEqual(Buffer.from(nodeFile), portable);
  await load(versions, true);
  await inspect(Buffer.from(nodeFile));
  await click('#accept');
  assert.deepEqual(await download(), expected(versions, ['remote', 'local', 'local'], true));
  await load([versions[0], versions[2], versions[1]], true);
  await inspect(portable, true);
  assert.match(await text('#resumeError'), /REVIEW_MISMATCH/);
  await click('#leave');
  await load(versions);
  await inspect(portable, true);
  assert.match(await text('#resumeError'), /SOURCE_MODE_MISMATCH/);
  await click('#leave');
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
  assert(await page.isHidden('#session'));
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

  const many = inputs(batch, g => g.nodes.forEach(n => n.notes = 'A'), g => g.nodes.forEach(n => n.notes = 'B'));
  await load(many);
  const large = JSON.parse(await checkpoint());
  large.slots.forEach(slot => slot[1] = 'local');
  large.checksum = sha(JSON.stringify([large.format, large.version, large.reviewId, large.sourceLines,
    large.slots, large.actions, large.position, large.cursor]));
  await inspect(encode(large));
  await click('#compare');
  await click('#fill');
  await click('#following');
  await page.locator('#proposals input').first().uncheck();
  await click('#following');
  assert.equal(await page.locator('#proposals input').count(), 2);
  assert.match(await text('#selected'), /41 .*Nyitva marad: 1/);
  await click('#take');
  await blocked();
  await click('#next');
  await click('.remote button');
  const combined = graph(JSON.parse(await download()));
  assert(combined.nodes.every((node, i) => node.notes === (i === 20 ? 'B' : 'A')));
  console.log('PASS selection across three pages with one manual exception');

  const mixed = await checkpoint();
  await load(many);
  await group([mixed, encode(large)]);
  await click(choice(20, 'remote'));
  await click('#following');
  await click('#following');
  await click('#fill');
  assert.match(await text('#selected'), /41 .*Nyitva marad: 1/);
  await click('#previous');
  await click('#previous');
  assert.equal(await page.getAttribute(choice(20, 'remote'), 'aria-pressed'), 'false');
  await click(choice(20, 'remote'));
  await click('#take');
  assert.deepEqual(graph(JSON.parse(await download())), combined);
  console.log('PASS group selection discards an off-page manual choice until explicitly restored');

  async function revision(buffer) {
    await click('#refresh');
    await page.setInputFiles('#revisionFile', { name: 'new.json', mimeType: 'application/json', buffer });
    await page.waitForFunction(() => document.querySelector('#revisionError').textContent ||
      document.querySelector('#revisionSummary').textContent);
  }
  const oldFile = await checkpoint();
  page.once('dialog', d => d.accept());
  const copyEvent = page.waitForEvent('download');
  await click('#saveCopy');
  const copyDownload = await copyEvent;
  assert.equal(copyDownload.suggestedFilename(), 'OMI-remote.json');
  const copyBytes = await readFile(await copyDownload.path());
  assert.deepEqual(copyBytes, many[2]);
  await revision(many[2]);
  assert.match(await text('#revisionSummary'), /nem módosult/);
  assert(await page.isDisabled('#revisionAccept'));
  await click('#revisionCancel');
  await revision(Buffer.from('{}'));
  assert(await text('#revisionError'));
  assert(await page.isDisabled('#revisionAccept'));
  await click('#revisionCancel');
  const later = JSON.parse(many[2]);
  graph(later).nodes[0].notes = 'C';
  graph(later).nodes[1].notes = 'A';
  graph(later).nodes[2].source = 'Independent';
  later.updatedAt = '2026-12-21T11:00:00Z';
  await revision(encode(later));
  assert.match(await text('#revisionSummary'), /Ütközések: 41 .*válaszok: 40 .*kérdések: 2/);
  await click('#revisionCancel');
  assert.deepEqual(await checkpoint(), oldFile);
  await revision(encode(later));
  await click('#revisionAccept');
  assert.equal(await text('#counter'), '0 / 41');
  await blocked();
  assert(await page.isDisabled('#undo'));
  await inspect(oldFile, true);
  assert.match(await text('#resumeError'), /REVIEW_MISMATCH/);
  await click('#leave');
  await click('#previousAnswers');
  assert(await page.isHidden('#accept'));
  assert(await page.isHidden('#back'));
  assert(await page.isDisabled('#take'));
  assert.match(await text('#proposals'), /Korábbi válasz/);
  await click('#fill');
  assert.match(await text('#selected'), /40 .*Nyitva marad: 1/);
  await click('#leave');
  assert.equal(await text('#counter'), '0 / 41');
  await click('#previousAnswers');
  await click('#fill');
  await click('#take');
  assert.equal(await text('#counter'), '40 / 41');
  await click('#undo');
  assert.equal(await text('#counter'), '39 / 41');
  await click('#redo');
  await click('#next');
  await click('.remote button');
  const refreshed = graph(JSON.parse(await download()));
  assert.equal(refreshed.nodes[2].source, 'Independent');
  assert(refreshed.nodes.every((node, i) => node.notes === (i === 0 ? 'C' : i === 20 ? 'B' : 'A')));
  const newFile = await checkpoint();
  assert.notEqual(JSON.parse(oldFile).reviewId, JSON.parse(newFile).reviewId);
  await inspect(newFile);
  await click('#accept');
  assert.deepEqual(graph(JSON.parse(await download())), refreshed);
  console.log('PASS refresh, cancellation, removed and changed questions, identity checks and independent undo');

  // Reload removes the live suggestions. Rebuild the old comparison
  // separately without replacing the newly opened remote file.
  await page.reload();
  await load([many[0], many[1], encode(later)]);
  assert(await page.isHidden('#previousAnswers'));
  await click('.local button');
  await click('#undo');
  const untouched = await checkpoint();
  async function recover(copy, checkpoints, fail = false) {
    await click('#recover');
    const input = buffer => ({ name: 'same.json', mimeType: 'application/json', buffer });
    await page.setInputFiles('#recoveryCopy', input(copy));
    await page.setInputFiles('#recoveryFiles', checkpoints.map(input));
    assert(await page.locator('#recovery').evaluate(d => d.scrollWidth <= d.clientWidth + 1));
    await click('#recoveryCheck');
    if (fail) {
      await page.waitForFunction(() => !!document.querySelector('#recoveryError').textContent);
      assert(await page.isVisible('#recovery'));
      await click('#recoveryCancel');
    } else {
      await page.waitForSelector('#recovered');
      assert(await page.isHidden('#accept'));
      assert(await page.isHidden('#back'));
      assert(await page.isDisabled('#take'));
    }
  }
  await recover(encode(later), [oldFile], true);
  await recover(copyBytes, [oldFile, newFile], true);
  await recover(copyBytes, Array(9).fill(oldFile), true);
  await recover(copyBytes, [oldFile]);
  assert.match(await text('#recovered'), /válaszok: 40 .*kérdések: 2/);
  await click('#fill');
  assert.match(await text('#selected'), /40 .*Nyitva marad: 1/);
  await click('#leave');
  assert.deepEqual(await checkpoint(), untouched);
  assert(!(await page.isDisabled('#redo')));
  await recover(copyBytes, [oldFile, encode(large)]);
  assert.match(await text('#recovered'), /válaszok: 40 .*kérdések: 2/);
  await click('#fill');
  assert.match(await text('#selected'), /39 .*Nyitva marad: 2/);
  await click(choice(19, 'remote'));
  await click('#take');
  assert(await page.isDisabled('#redo'));
  await click('#undo');
  assert.equal(await text('#counter'), '39 / 41');
  await click('#redo');
  await click('#next');
  await click('.remote button');
  assert.deepEqual(await checkpoint(), newFile);
  assert.deepEqual(graph(JSON.parse(await download())), refreshed);
  console.log('PASS restart with a separate remote copy, single and group recovery, rollback and byte parity');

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
  const invalidGraph = await checkpoint();
  await click('#reset');
  await inspect(invalidGraph);
  assert.match(await text('#restoredStatus'), /PARENT_CYCLE/);
  await click('#accept');
  assert.match(await text('#status'), /PARENT_CYCLE/);
  await blocked();
  await click('#undo');
  await blocked();
  await click('.remote button');
  assert.deepEqual(await download(), expected(sides, ['remote', 'remote'], false));
  await inspect(invalidGraph);
  await click('#compare');
  await page.locator('#proposals input').check();
  assert.match(await text('#selected'), /PARENT_CYCLE/);
  assert(await page.isDisabled('#take'));
  await click('#leave');
  assert.deepEqual(await download(), expected(sides, ['remote', 'remote'], false));
  await group([invalidGraph, invalidGraph]);
  assert(await page.isDisabled('#fill'));
  await click('#proposals button[data-side=local]');
  assert.match(await text('#selected'), /PARENT_CYCLE/);
  assert(await page.isDisabled('#take'));
  await click('#leave');
  assert.deepEqual(await download(), expected(sides, ['remote', 'remote'], false));
  assert.deepEqual(requests, []);
  assert.deepEqual(errors, []);
  console.log('PASS cycle blocked, stale preview cleared, undo recovery and offline execution');
  // Two real pages share the same origin. Only the first writer may commit.
  const profile = await browser.newContext({ offline: true, viewport: { width: 360, height: 860 } });
  async function reopen() {
    const tab = await profile.newPage();
    tab.setDefaultTimeout(5000);
    tab.on('pageerror', e => errors.push(e.message));
    await tab.goto(pathToFileURL(html).href);
    await tab.waitForFunction(() => !document.querySelector('#autosave').textContent.includes('keresése'));
    return tab;
  }
  async function committed(tab) {
    await tab.waitForFunction(() => document.querySelector('#autosave').textContent.includes('Döntések mentve'));
  }
  const firstTab = await reopen();
  const secondTab = await reopen();
  await firstTab.click('.local button');
  await firstTab.click('#next');
  await firstTab.click('.remote button');
  await firstTab.click('#undo');
  await committed(firstTab);
  const focus = await firstTab.textContent('#field');
  await firstTab.close({ runBeforeUnload: false });
  await secondTab.click('.remote button');
  await secondTab.waitForFunction(() => document.querySelector('#autosave').textContent.includes('Másik ablakban'));
  await secondTab.close();
  const recoveredTab = await reopen();
  assert.equal(await recoveredTab.textContent('#counter'), '0 / 3');
  await recoveredTab.click('#inspectLocal');
  await recoveredTab.waitForSelector('#summary');
  assert.match(await recoveredTab.textContent('#totals'), /1 \/ 3 döntés.*1 megismételhető/);
  await recoveredTab.click('#leave');
  await recoveredTab.click('.remote button');
  assert.match(await recoveredTab.textContent('#autosave'), /szünetel/);
  await recoveredTab.click('#inspectLocal');
  await recoveredTab.click('#accept');
  await recoveredTab.waitForSelector('#restore', { state: 'hidden' });
  assert.equal(await recoveredTab.textContent('#field'), focus);
  await recoveredTab.click('#redo');
  assert.equal(await recoveredTab.textContent('#counter'), '2 / 3');
  await committed(recoveredTab);
  const staleTab = await reopen();
  await staleTab.click('#inspectLocal');
  await staleTab.waitForSelector('#summary');
  await recoveredTab.click('#reset');
  await committed(recoveredTab);
  await staleTab.click('#accept');
  await staleTab.waitForSelector('#resumeError');
  assert.equal(await staleTab.textContent('#counter'), '0 / 3');
  assert(await staleTab.isDisabled('#undo'));
  await staleTab.close();
  recoveredTab.once('dialog', d => d.accept());
  await recoveredTab.click('#deleteLocal');
  await recoveredTab.waitForSelector('#deleteLocal', { state: 'hidden' });
  await recoveredTab.click('#undo');
  await committed(recoveredTab);
  async function alterRow(operation) {
    return recoveredTab.evaluate(action => new Promise((resolve, reject) => {
      const request = indexedDB.open('omi-graph-decision-autosaves');
      request.onsuccess = () => {
        const db = request.result;
        const tx = db.transaction('decisions', 'readwrite');
        const cursor = tx.objectStore('decisions').openCursor();
        let data;
        cursor.onsuccess = () => {
          if (!cursor.result) return;
          const row = cursor.result.value;
          data = row.data;
          if (action === 'expire') row.time -= 8 * 86400000;
          else row.data = '{}';
          cursor.result.update(row);
        };
        tx.oncomplete = () => { db.close(); resolve(data); };
        tx.onabort = () => reject(tx.error);
      };
    }), operation);
  }
  const originalData = await alterRow('corrupt');
  assert.doesNotMatch(originalData, /Fekete|Sárospatak|birthDate|alternateNames/);
  assert.equal(JSON.parse(originalData).format, 'omi-graph-review-checkpoint');
  const corrupt = await reopen();
  await corrupt.click('#inspectLocal');
  await corrupt.waitForSelector('#resumeError');
  assert(await corrupt.isDisabled('#accept'));
  assert.equal(await corrupt.textContent('#counter'), '0 / 3');
  await alterRow('expire');
  const expired = await reopen();
  assert(await expired.isHidden('#inspectLocal'));
  assert.equal(await alterRow('expire'), undefined);
  await profile.close();
  assert.deepEqual(errors, []);
  console.log('PASS local autosave, abrupt close, stale tabs, focus, redo, cancellation, deletion, damage and expiry');
} finally { await browser.close(); }
