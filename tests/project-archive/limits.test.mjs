import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync, truncateSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import { reviewProjectArchive, reviewLocalRestore } from '../../scripts/review-project-archive.mjs';

const script = file => fileURLToPath(new URL(file, import.meta.url));
const dir = mkdtempSync(join(tmpdir(), 'spec-360-cli-'));
test.after(() => rmSync(dir, { recursive: true, force: true }));
execFileSync('python3', ['-I', script('fixtures.py'), dir]);
const original = readFileSync(join(dir, 'mixed.zip'));

function cli(status, ...names) {
  const result = spawnSync(process.execPath, [script('../../scripts/review-project-archive.mjs'), ...names], {
    cwd: dir, encoding: 'utf8', timeout: 15000,
  });
  assert.equal(result.status, status, result.stderr);
  return JSON.parse(result.stdout);
}

test('oversized input, missing file or unverified original cannot establish a restore', () => {
  writeFileSync(join(dir, 'large.zip'), '');
  truncateSync(join(dir, 'large.zip'), 16 * 1024 * 1024 + 1);
  assert.equal(cli(1, 'large.zip').code, 'RESOURCE_LIMIT');
  assert.equal(cli(1, 'missing.zip').code, 'INPUT_UNAVAILABLE');
  assert.equal(reviewProjectArchive(Buffer.alloc(16 * 1024 * 1024 + 1)).code, 'RESOURCE_LIMIT');
  const proof = Buffer.alloc(65537);
  assert.equal(reviewLocalRestore(reviewProjectArchive(original), proof, original).code, 'RESOURCE_LIMIT');
  assert.equal(reviewLocalRestore(reviewProjectArchive(Buffer.alloc(0)), proof, original).code, 'ORIGINAL_NOT_VERIFIED');
});

test('a failed exclusive write returns no receipt and retains the previous file', () => {
  const store = input => spawnSync('python3', ['-I', script('store.py'), dir], { input, timeout: 15000 });
  const first = store(original);
  assert.equal(first.status, 0);
  const retry = store(readFileSync(join(dir, 'stale.zip')));
  assert.equal(retry.status, 1);
  assert.equal(retry.stdout.length, 0);
  assert.deepEqual(readFileSync(join(dir, 'stored.zip')), original);
  writeFileSync(join(dir, 'receipt.json'), first.stdout);
  assert.equal(cli(0, 'mixed.zip', 'receipt.json', 'stored.zip').code, 'LOCAL_READBACK_VERIFIED');
  assert.equal(cli(1, 'mixed.zip', 'receipt.json', 'stale.zip').code, 'REVISION_MISMATCH');
});

test('invalid packages never echo resource contents or private paths', () => {
  assert.deepEqual(cli(1, 'wrong-digest.zip'), { outcome: 'invalid', code: 'MEMBER_DIGEST_MISMATCH' });
  assert.deepEqual(cli(1, 'traversal.zip'), { outcome: 'invalid', code: 'PATH_UNSAFE' });
});
