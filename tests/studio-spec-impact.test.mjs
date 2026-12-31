import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, writeFileSync, renameSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { createHash } from 'node:crypto';
import { assess, scan, routes, snapshot, summary } from '../scripts/studio-spec-impact.mjs';
import { github, publish, publicationSummary } from '../scripts/publish-studio-spec.mjs';

const base = '1'.repeat(40);
const head = '2'.repeat(40);
const main = '3'.repeat(40);
const report = (files, markers = []) => assess(base, [{ commit: head, files, markers }]);
const hits = (r, id) => r.models.find(m => m.identifier === 'OMI-SPEC-' + id).hits;

test('all registered models have routes and path hints can overlap', async () => {
  const r = await report(['src/modules/mechanics/model.ts', 'tests/mechanics.test.ts', 'src/components/code/runtime/liveRun.ts']);
  assert.deepEqual(r.models.map(m => m.identifier.slice(-3)).sort(), Object.keys(routes).sort());
  assert.equal(hits(r, '360')[0].paths.length, 3);
  assert.deepEqual(hits(r, '360')[0].tests, ['tests/mechanics.test.ts']);
  assert.equal(hits(r, '300')[0].paths.length, 2);
  assert.deepEqual(hits(r, '350')[0].tests, ['tests/mechanics.test.ts']);
  assert.equal(hits(r, '311')[0].paths.length, 1);
  assert.equal(hits(r, '320').length, 0);
});

test('references map to the owner, dependencies only propagate one step, cycles terminate', async () => {
  const r = await report(['misc/a.md'], ['REQ-API-001', 'OMI-SPEC-210', 'OMI-SPEC-999', 'REQ-ZZ-999']);
  assert.deepEqual(hits(r, '310')[0].references, ['REQ-API-001']);
  assert.deepEqual(hits(r, '311')[0].via, ['OMI-SPEC-310']);
  assert.deepEqual(hits(r, '221')[0].via, ['OMI-SPEC-210']);
  assert.deepEqual(r.revisions[0].unknown, ['OMI-SPEC-999', 'REQ-ZZ-999']);
  assert.deepEqual(r.revisions[0].unmatched, ['misc/a.md']);
});

test('unclassified changes are visible without rendering filenames in Markdown', async () => {
  const file = 'abc/| <img src=x>\n::warning::foo';
  const r = await report([file]);
  assert.deepEqual(r.revisions[0].unmatched, [file]);
  assert.ok(!summary(r).includes('::warning'));
  assert.ok(!summary(r).includes('<img'));
  assert.ok(r.models.every(m => !m.hits.length));
});

test('replay retains intermediate and removed references, both sides of renames and reverts', async t => {
  const dir = mkdtempSync(join(tmpdir(), 'spec-test-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const git = (...args) => execFileSync('git', ['-C', dir, ...args], { encoding: 'utf8' }).trim();
  git('init', '-q', '-b', 'main');
  const save = () => {
    git('add', '.');
    git('-c', 'user.name=Test', '-c', 'user.email=test@example.org', '-c', 'commit.gpgsign=false', 'commit', '-qm', 'test');
    return git('rev-parse', 'HEAD');
  };
  writeFileSync(join(dir, 'x'), 'REQ-OCI-001\n');
  const start = save();
  renameSync(join(dir, 'x'), join(dir, 'pdf-export.ts'));
  writeFileSync(join(dir, 'pdf-export.ts'), 'OMI-SPEC-320\n');
  const middle = save();
  renameSync(join(dir, 'pdf-export.ts'), join(dir, 'x'));
  writeFileSync(join(dir, 'x'), 'REQ-OCI-001\n');
  const end = save();
  const r = await assess(start, scan(dir, start, end, true));
  assert.deepEqual(r.revisions.map(r => r.commit), [middle, end]);
  assert.deepEqual(r.revisions[0].unmatched, ['x']);
  for (const id of ['240', '311', '320', '340']) assert.equal(hits(r, id).length, 2);
  assert.deepEqual(scan(dir, start, end)[0].files, []);
  assert.throws(() => scan(dir, end, start, true));
  assert.throws(() => scan(dir, '--all', end));
});

function fixture({ edited = false, reject = false } = {}) {
  const writes = [];
  let branch, pr, file = { sha: 'old' };
  const api = async (path, body, method) => {
    if (body) writes.push({ path, body, method });
    if (path === 'git/ref/heads/main') return { object: { sha: main } };
    if (path.startsWith('git/matching-refs/')) return branch ? [branch] : [];
    if (path === 'git/refs') return branch = { ref: body.ref, object: { sha: head } };
    if (path.startsWith('contents/') && !body) return file;
    if (path.startsWith('commits/')) return { sha: head, commit: { message: edited ? 'manual' : 'Sync Studio review through ' + head }, files: [{ filename: snapshot }] };
    if (path === 'contents/' + snapshot) {
      const buf = Buffer.from(body.content, 'base64');
      assert.equal(body.sha, file.sha);
      assert.equal(method, 'PUT');
      assert.match(body.branch, /^automation\/studio-spec-/);
      file = { sha: createHash('sha1').update('blob ' + buf.length + '\0').update(buf).digest('hex') };
      return {};
    }
    if (path.startsWith('pulls?')) return pr ? [pr] : [];
    if (path === 'pulls') {
      if (reject) throw new Error('Forbidden');
      return pr = { ...body, number: 42, head: { ref: body.head, repo: { full_name: 'open-manuscript-initiative/omi' } } };
    }
    if (path === 'pulls/42') return pr = { ...pr, ...body };
    throw new Error(path);
  };
  return { api, writes };
}

test('one review branch per accepted interval, idempotent retry, update in place', async () => {
  const { api, writes } = fixture();
  const first = JSON.stringify(await report(['a']));
  assert.equal((await publish(api, main, base, first)).number, 42);
  await publish(api, main, base, first);
  const next = await report(['a', 'b']);
  next.through = '4'.repeat(40);
  await publish(api, main, base, JSON.stringify(next));
  assert.deepEqual(writes.map(w => w.path), ['git/refs', 'contents/' + snapshot, 'pulls', 'contents/' + snapshot, 'pulls/42']);
  assert.equal(writes[2].body.base, 'main');
  assert.equal(writes[4].method, 'PATCH');
});

test('a stale base, manual edit or missing permission fails visibly', async () => {
  const { api, writes } = fixture({ edited: true });
  const first = JSON.stringify(await report(['a']));
  await assert.rejects(publish(api, head, base, first), /advanced/);
  await assert.rejects(publish(api, main, head, first), /interval/);
  assert.equal(writes.length, 0);
  await publish(api, main, base, first);
  await assert.rejects(publish(api, main, base, JSON.stringify(await report(['b']))), /edited/);
  await assert.rejects(publish(fixture({ reject: true }).api, main, base, first), /Forbidden/);
});

test('superseded schedules do not write, and a fresh run can still open the PR', async () => {
  const { api, writes } = fixture();
  const content = JSON.stringify(await report(['a']));
  const scheduled = { scheduled: true };
  const stale = await publish(api, head, base, content, scheduled);
  assert.equal(stale.outcome, 'superseded');
  assert.match(publicationSummary(stale), /No changes were written/);
  await assert.rejects(publish(async () => ({ object: {} }), main, base, content, scheduled), /Invalid OMI/);
  await assert.rejects(publish(api, head, head, content, scheduled), /interval/);
  assert.deepEqual(writes, []);
  assert.equal((await publish(api, main, base, content, scheduled)).number, 42);
});

const policyDenial = 'GitHub Actions is not permitted to create or approve pull requests.';

test('a PR creation policy refusal leaves a reviewable branch and retries without another commit', async t => {
  const { api, writes } = fixture();
  const content = JSON.stringify(await report(['a']));
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    assert.equal(url, 'https://api.github.com/repos/open-manuscript-initiative/omi/pulls');
    assert.equal(options.method, 'POST');
    return Response.json({ message: policyDenial }, { status: 403 });
  });
  const restricted = (path, ...args) => (path === 'pulls' ? github : api)(path, ...args);
  const result = await publish(restricted, main, base, content, { scheduled: true });
  assert.equal(result.outcome, 'manual');
  const message = publicationSummary(result);
  assert.ok(message.includes('https://github.com/open-manuscript-initiative/omi/compare/main...automation/studio-spec-' + base.slice(0, 16)));
  assert.doesNotMatch(message, /PR #|undefined/);
  assert.deepEqual(writes.map(w => w.path), ['git/refs', 'contents/' + snapshot]);
  const opened = await publish(api, main, base, content);
  assert.equal(opened.number, 42);
  assert.match(publicationSummary({ ...opened, html_url: 'https://example.org/42' }), /PR #42/);
  assert.deepEqual(writes.map(w => w.path), ['git/refs', 'contents/' + snapshot, 'pulls']);
});

test('unrelated API failures and rate limits cannot be reported as a manual handoff', async t => {
  const content = JSON.stringify(await report(['a']));
  const { api } = fixture();
  const dir = mkdtempSync(join(tmpdir(), 'spec-summary-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const summaryFile = join(dir, 'summary.md');
  let response;
  t.mock.method(globalThis, 'fetch', async () => response);
  const restricted = (path, ...args) => (path === 'pulls' ? github : api)(path, ...args);
  for (const [status, message, headers] of [
    [403, 'Resource not accessible by integration'], [403, 'API rate limit exceeded'],
    [403, policyDenial, { 'retry-after': '60' }], [403, policyDenial, { 'x-ratelimit-remaining': '0' }],
    [422, policyDenial], [500, policyDenial], [403, null],
  ]) {
    response = message ? Response.json({ message }, { status, headers }) : new Response('invalid', { status });
    await assert.rejects(publish(restricted, main, base, content, { scheduled: true, summaryFile }),
      { message: 'POST pulls returned ' + status });
  }
  const message = readFileSync(summaryFile, 'utf8');
  assert.match(message, /PR creation failed.*compare\/main\.\.\.automation/);
  assert.doesNotMatch(message, /Resource not accessible|rate limit|not permitted/);
  assert.throws(() => publicationSummary({}), /Invalid review PR response/);
  for (const [method, path] of [['PUT', 'contents/' + snapshot], ['PATCH', 'pulls/42'], ['GET', 'pulls']]) {
    response = Response.json({ message: policyDenial }, { status: 403 });
    await assert.rejects(github(path, undefined, method), { constructor: Error, message: method + ' ' + path + ' returned 403' });
  }
});

test('reviewed sources contribute candidate requirements separately from diff references', async () => {
  const r = await report(['src/modules/mechanics/model.ts', 'docs/architecture/lcc-program-review.md']);
  assert.deepEqual(hits(r, '350')[0].candidates, ['REQ-CON-039', 'REQ-CON-040', 'REQ-CON-041']);
  assert.deepEqual(hits(r, '360')[0].candidates, ['REQ-PRJ-025', 'REQ-PRJ-026', 'REQ-PRJ-027']);
  assert.deepEqual(hits(r, '360')[0].references, []);
  assert.equal(hits(r, '160')[0].paths.length, 1);
  assert.match(summary(r), /REQ-CON-041/);
  const preview = await report(['src/printPreview.ts']);
  assert.equal(hits(preview, '200').length, 0);
  assert.equal(hits(preview, '240').length, 1);
});

test('changes to pinned recovery inputs request new observations even for unclassified files', async () => {
  for (const path of ['src/modules/mechanics/project.ts', 'src/services/schemaFormats.ts']) {
    assert.match(summary(await report([path])), /Ismételt helyreállítási vizsgálat szükséges/);
  }
  assert.doesNotMatch(summary(await report(['docs/mechanics.hu.md'])), /Ismételt helyreállítási/);
});

test('cloud adapter changes request a scoped SPEC-360 rerun', async () => {
  for (const path of ['server/src/cloud/providers/oauth/OAuthCloudProvider.ts',
    'server/src/cloud/security/connectionPinnedHttp.ts']) {
    const r = await report([path]);
    assert.deepEqual(hits(r, '360')[0].paths, [path]);
    assert.match(summary(r), /felhőadapter helyreállítási próbáját/);
  }
  assert.doesNotMatch(summary(await report(['docs/cloud-storage.md'])), /felhőadapter helyreállítási próbáját/);
});

test('graph model and project reader changes request a scoped SPEC-360 rerun', async () => {
  for (const path of ['src/modules/genealogy/model.ts', 'src/modules/genealogy/projectFile.ts',
    'src/schemas/generated/researchProject.js', 'src/services/schemaFormats.ts']) {
    assert.match(summary(await report([path])), /gráfmódosítások összevezetését/);
  }
  assert.doesNotMatch(summary(await report(['docs/genealogy-networks.md'])), /gráfmódosítások összevezetését/);
});

test('Studio 1.0 exchange paths and previously observed test files trigger review without transferring verdicts', async () => {
  const files = ['src/editor/latexNotePairs.ts', 'tests/latex-native.test.ts', 'src/services/wordCellMedia.ts',
    'src/services/exchangeSession.ts', 'tests/notes-model.test.ts', 'src/i18n/latex.ts'];
  const r = await report(files);
  assert.deepEqual(hits(r, '340')[0].paths, files.slice(0, 4));
  assert.deepEqual(hits(r, '130')[0].paths, [files[0], files[4]]);
  assert.deepEqual(hits(r, '130')[0].candidates, []);
  assert.deepEqual(r.revisions[0].unmatched, [files[5]]);
});
