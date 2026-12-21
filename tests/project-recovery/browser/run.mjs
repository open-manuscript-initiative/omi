import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createInterface } from 'node:readline';
import { build } from 'esbuild';
import { chromium } from 'playwright-core';
import { collectRequirementInventory } from '../../../scripts/spec-requirement-inventory.mjs';
import { checkReopen } from '../run.mjs';
import { accept, assessment, before, edited, expected, pin, sha, suites } from './contract.mjs';

const [phase, studio, output, input, digest, length] = process.argv.slice(2);
if (!['send', 'receive'].includes(phase) || !studio || !output || (phase === 'receive' && !input))
  throw new Error('Usage: node run.mjs send|receive STUDIO OUTPUT [PROJECT.json DIGEST SIZE]');
const temp = mkdtempSync(join(tmpdir(), 'spec-360-browser-'));
const inventory = await collectRequirementInventory();
const receipt = bytes => ({ digest: sha(bytes), size: bytes.length });
const key = 'account:a:workspace:one';
const other = 'account:b:workspace:one';
const alternate = { ...before, title: 'Separate account' };
const json = value => Buffer.from(JSON.stringify(value));
const localCandidate = { ...before, title: 'Offline changes' };
const proof = { format: 'omi-project-portability', version: '0.1.0', studio: pin.commit,
  completeConformance: false, phase, receipt: receipt(expected), suites: {} };
if (process.env.GITHUB_ACTIONS === 'true') {
  proof.ci = { repository: process.env.GITHUB_REPOSITORY, run: process.env.GITHUB_RUN_ID,
    attempt: process.env.GITHUB_RUN_ATTEMPT, job: process.env.GITHUB_JOB, sha: process.env.GITHUB_SHA };
}
const checks = {};
let context, page, server, origin, bundle;

async function compile() {
  // Only copy verified bytes to an isolated build root. Never run Studio install scripts.
  for (const [file, hash] of Object.entries(pin.sha256)) {
    assert.match(file, /^src\/(?:[a-zA-Z]+\/)+[a-zA-Z]+\.(ts|js)$/);
    const bytes = readFileSync(join(studio, file));
    assert.equal(sha(bytes), hash, file);
    mkdirSync(dirname(join(temp, file)), { recursive: true });
    writeFileSync(join(temp, file), bytes);
  }
  const result = await build({ entryPoints: [join(temp, 'src/modules/mechanics/project.ts')],
    bundle: true, write: false, platform: 'browser', format: 'iife', globalName: 'mechanics',
    alias: { 'ajv2020/dist/runtime/ucs2length.js': fileURLToPath(import.meta.resolve('ajv/dist/runtime/ucs2length.js')) } });
  return result.outputFiles[0].text;
}

async function startServer() {
  server = spawn('python3', [fileURLToPath(new URL('dav.py', import.meta.url)), temp],
    { stdio: ['ignore', 'pipe', 'inherit'] });
  const reader = createInterface({ input: server.stdout });
  const timer = setTimeout(() => server.kill(), 10000);
  try {
    const { value } = await reader[Symbol.asyncIterator]().next();
    assert.match(value ?? '', /^\d+$/, 'WebDAV server failed to start');
    return 'http://127.0.0.1:' + value;
  } finally { clearTimeout(timer); reader.close(); }
}

async function launch(profile) {
  await context?.close();
  context = await chromium.launchPersistentContext(join(temp, profile), {
    executablePath: process.env.CHROME_BIN || '/usr/bin/google-chrome', headless: true,
    args: ['--disable-gpu'], acceptDownloads: true,
  });
  proof.chromium = context.browser().version();
  page = context.pages()[0];
  await page.goto(origin);
  await page.addScriptTag({ content: bundle });
}
async function save(project, name = key) {
  await page.evaluate(([k, p]) => mechanics.saveMechanicsProject(localStorage, k, p), [name, project]);
}
async function reopen(project, name = key) {
  const observation = await page.evaluate(([k, id]) => ({
    id: localStorage.getItem(k + ':active-project'),
    stored: localStorage.getItem(k + ':project:' + encodeURIComponent(id)),
    opened: mechanics.readMechanicsProject(localStorage, k),
  }), [name, project.projectId]);
  checkReopen(observation, project);
}
async function restore(data, trusted) {
  accept(data, trusted);
  await page.evaluate(([k, raw]) => {
    const project = mechanics.parseMechanicsProject(raw);
    mechanics.saveMechanicsProject(localStorage, k, project);
  }, [key, data.toString('utf8')]);
}
async function check(id, fn) {
  await fn();
  assert.ok(!checks[id], id);
  checks[id] = { caseId: id, status: 'pass' };
  console.log('PASS', id);
}

async function browserCases() {
  await launch('author');
  await save(before);
  await save(alternate, other);
  await check('restart-and-reopen', async () => {
    await launch('author');
    await reopen(before);
  });
  await check('same-id-separate-keys', async () => {
    await reopen(alternate, other);
    await reopen(before);
  });
  await check('quota-failure', async () => {
    const outcome = await page.evaluate(([k, project]) => {
      const block = 'a'.repeat(256 * 1024);
      const keys = [];
      try {
        for (let n = 0; n < 64; n++) {
          const filler = 'quota-' + n;
          try { localStorage.setItem(filler, block); keys.push(filler); }
          catch (error) {
            if (error.name !== 'QuotaExceededError') throw error;
            break;
          }
        }
        try {
          mechanics.saveMechanicsProject(localStorage, k, {
            ...project, projectId: 'new-project', extensions: { data: block + block },
          });
        } catch (error) { return error.name; }
      } finally { keys.forEach(name => localStorage.removeItem(name)); }
    }, [key, before]);
    assert.equal(outcome, 'QuotaExceededError');
    await launch('author');
    await reopen(before);
    assert.equal(await page.evaluate(k => localStorage.getItem(k + ':project:new-project'), key), null);
  });
  await check('corrupt-no-fallback', async () => {
    await page.evaluate(([k, p]) => {
      localStorage.setItem(k, JSON.stringify(p.resources[0].inline));
      localStorage.setItem(k + ':project:' + encodeURIComponent(p.projectId), '{"version":');
    }, [other, alternate]);
    await launch('author');
    const error = await page.evaluate(([k, p]) => {
      try { mechanics.loadMechanicsProject(localStorage, k, p); }
      catch (err) { return err.name; }
    }, [other, before]);
    assert.equal(error, 'SyntaxError');
    await reopen(before);
  });
  await check('edit-export-preserves-resources', async () => {
    const pending = page.waitForEvent('download');
    await page.evaluate(([k, timestamp]) => {
      const current = mechanics.readMechanicsProject(localStorage, k);
      const workspace = structuredClone(mechanics.projectWorkspace(current));
      workspace.cases[0].tables[2][0][2] = '-9';
      mechanics.saveMechanicsProject(localStorage, k, mechanics.updateMechanicsProject(current, workspace, timestamp));
      const data = JSON.stringify(mechanics.readMechanicsProject(localStorage, k));
      const link = document.createElement('a');
      link.href = URL.createObjectURL(new Blob([data], { type: 'application/json' }));
      link.download = 'project.json';
      link.click();
    }, [key, edited.updatedAt]);
    const file = join(output, 'project.json');
    await (await pending).saveAs(file);
    accept(readFileSync(file), receipt(expected));
    await launch('author');
    await reopen(edited);
  });
}

// Reference transport, restricted to the disposable same-origin WebDAV collection.
async function dav(method = 'GET', body, condition = {}) {
  return page.evaluate(async ([method, body, headers]) => {
    const response = await fetch('/project.json', {
      method, body: body ?? undefined, headers, cache: 'no-store', redirect: 'error',
      signal: AbortSignal.timeout(10000),
    });
    return { status: response.status, tag: response.headers.get('etag'),
      bytes: Array.from(new Uint8Array(await response.arrayBuffer())) };
  }, [method, body, condition]);
}
async function webdavCases() {
  let tag;
  await check('write-readback-digest', async () => {
    assert.equal((await dav('PUT', JSON.stringify(before), { 'If-None-Match': '*' })).status, 201);
    const initial = await dav();
    assert.equal(initial.status, 200);
    assert.deepEqual(receipt(Buffer.from(initial.bytes)), receipt(json(before)));
    assert.match(initial.tag, /^".+"$/);
    tag = initial.tag;
  });
  await check('offline-retains-local-copy', async () => {
    await save(localCandidate);
    await context.setOffline(true);
    try {
      await assert.rejects(dav('PUT', JSON.stringify(localCandidate), { 'If-Match': tag }), /Failed to fetch/);
    } finally { await context.setOffline(false); }
    await reopen(localCandidate);
    assert.deepEqual(Buffer.from((await dav()).bytes), json(before));
  });
  await check('conditional-update', async () => {
    const remote = readFileSync(join(output, 'project.json'));
    assert.ok([200, 204].includes((await dav('PUT', remote.toString(), { 'If-Match': tag })).status));
    const updated = await dav();
    assert.equal(updated.status, 200);
    assert.match(updated.tag, /^".+"$/);
    assert.notEqual(updated.tag, tag);
    accept(Buffer.from(updated.bytes), receipt(expected));
  });
  await check('stale-write-keeps-both-candidates', async () => {
    const rejected = await dav('PUT', JSON.stringify(localCandidate), { 'If-Match': tag });
    assert.equal(rejected.status, 412);
    await reopen(localCandidate);
    assert.deepEqual(Buffer.from((await dav()).bytes), expected);
  });
  await check('restore-verified-revision', async () => {
    await launch('webdav-reader');
    assert.equal(await page.evaluate(() => localStorage.length), 0);
    const remote = await dav();
    assert.equal(remote.status, 200);
    await restore(Buffer.from(remote.bytes), receipt(expected));
    await launch('webdav-reader');
    await reopen(edited);
    await launch('author');
    await reopen(localCandidate);
  });
}

async function transferCases() {
  const trusted = { digest, size: Number(length) };
  assert.deepEqual(trusted, receipt(expected));
  assert.equal(statSync(input).size, trusted.size);
  const bytes = readFileSync(input);
  await check('verify-received-bytes', async () => accept(bytes, trusted));
  await launch('guard');
  await save(localCandidate);
  const changed = Buffer.from(bytes);
  changed[changed.indexOf('-9') + 1] = 56;
  const foreign = json({ ...edited, projectId: 'other' });
  for (const [id, candidate, record, error] of [
    ['reject-truncated', bytes.subarray(0, -1), trusted, /TRANSFER_MISMATCH/],
    ['reject-byte-change', changed, trusted, /TRANSFER_MISMATCH/],
    ['reject-wrong-project', foreign, receipt(foreign), /PROJECT_MISMATCH/],
    ['reject-stale-revision', json(before), receipt(json(before)), /REVISION_MISMATCH/],
  ]) {
    await check(id, async () => {
      await assert.rejects(restore(candidate, record), error);
      await reopen(localCandidate);
    });
  }
  await check('restore-in-empty-profile', async () => {
    await launch('recipient');
    assert.equal(await page.evaluate(() => localStorage.length), 0);
    await restore(bytes, trusted);
    await reopen(edited);
  });
  await check('restart-restored-profile', async () => {
    await launch('recipient');
    await reopen(edited);
  });
}

try {
  mkdirSync(output, { recursive: true });
  bundle = await compile();
  origin = await startServer();
  if (phase === 'send') {
    await browserCases();
    await webdavCases();
  } else await transferCases();
  for (const suite of phase === 'send' ? ['browser', 'webdav'] : ['transfer']) {
    const results = suites[suite].map(([id]) => {
      assert.ok(checks[id], 'Unexecuted case ' + id);
      return checks[id];
    });
    const transport = suite === 'browser' ? 'profile' : suite === 'webdav' ? 'loopback-wsgidav'
      : process.env.GITHUB_ACTIONS === 'true' ? 'actions-artifact' : 'local-replay';
    proof.suites[suite] = assessment(inventory, suite, proof.chromium, results, transport);
  }
  writeFileSync(join(output, phase + '.json'), JSON.stringify(proof, null, 2) + '\n');
} finally {
  await context?.close().catch(error => console.error(error));
  if (server && server.exitCode === null && server.signalCode === null) {
    const stopped = once(server, 'exit');
    server.kill();
    await stopped;
  }
  rmSync(temp, { recursive: true, force: true });
}
