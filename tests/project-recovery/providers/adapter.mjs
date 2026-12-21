import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { stripTypeScriptTypes } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { checkReopen } from '../run.mjs';
import { accept, before, edited, expected, pin, sha } from '../browser/contract.mjs';

export const manifest = JSON.parse(readFileSync(new URL('studio.json', import.meta.url)));
export const receipt = { size: expected.length, digest: sha(expected) };
export const object = 'omi-spec-360-recovery.json';

function emit(root, path, data) {
  const target = join(root, path);
  mkdirSync(dirname(target), { recursive: true });
  writeFileSync(target, data, { flag: 'wx' });
}

export async function withStudio(source, action) {
  assert.equal(manifest.commit, pin.commit);
  const root = mkdtempSync(join(tmpdir(), 'omi-provider-'));
  try {
    for (const [file, hash] of Object.entries({ ...manifest.sha256, ...pin.sha256 })) {
      assert.match(file, /^(?:server\/)?src\/(?:[a-zA-Z]+\/)+[a-zA-Z]+\.(ts|js)$/);
      const data = readFileSync(join(source, file));
      assert.equal(sha(data), hash, 'Unexpected Studio source ' + file);
      if (file.startsWith('server/')) {
        emit(root, file.replace(/\.ts$/, '.js'), stripTypeScriptTypes(data.toString('utf8'), { mode: 'transform' }));
      } else emit(root, file, data);
    }
    emit(root, 'package.json', '{"type":"module"}');
    // Only NODE_ENV is consumed by the reviewed URL policy. No Studio server configuration is loaded.
    emit(root, 'server/src/config/env.js', 'export const env = { NODE_ENV: process.env.NODE_ENV };');
    emit(root, 'server/src/cloud/oauth/cloudOAuth.js',
      'export function refreshCloudOAuthCredentials() { throw new Error("Refresh outside scope"); }');
    const load = name => import(pathToFileURL(join(root, 'server/src/cloud/providers/' + name + '.js')));
    const { OAuthCloudProvider } = await load('oauth/OAuthCloudProvider');
    const { WebDavProvider } = await load('webdav/WebDavProvider');
    return await action({ root, OAuthCloudProvider, WebDavProvider });
  } finally { rmSync(root, { force: true, recursive: true }); }
}

export function verifyAndReopen(root, bytes) {
  // Check all bytes against the independent fixture before creating a local selection.
  accept(bytes, receipt);
  const db = join(mkdtempSync(join(root, 'cache-')), 'profile.sqlite');
  const worker = fileURLToPath(new URL('../adapter.mjs', import.meta.url));
  function call(op) {
    const input = JSON.stringify({ op, project: JSON.parse(bytes), key: 'synthetic:a:workspace', fallback: before });
    return JSON.parse(execFileSync(process.execPath, [
      '--experimental-webstorage', '--localstorage-file=' + db, worker, root,
    ], { input, env: { NODE_ENV: 'test' }, timeout: 15000, stdio: ['pipe', 'pipe', 'pipe'] }));
  }
  assert.deepEqual(call('save'), { saved: true, writes: ['entry', 'selector'] });
  checkReopen(call('open'), edited);
}

export const providers = ['onedrive', 'dropbox', 'google-drive', 'nextcloud'];

// Live runs read only a pre-positioned public synthetic fixture in a dedicated account.
export async function liveRead(studio, provider, config) {
  if (!providers.includes(provider) || process.env.NODE_ENV !== 'production') throw new Error('INVALID_LIVE_SCOPE');
  const required = name => {
    const value = config[name];
    if (!value?.trim()) throw new Error('MISSING_CONFIGURATION');
    return value;
  };
  if (provider === 'nextcloud') {
    const base = new URL(required('DAV_URL'));
    if (base.protocol !== 'https:' || base.username || base.password || base.search || base.hash ||
        !/\/remote\.php\/dav\/files\/[^/]+\/?$/.test(base.pathname)) throw new Error('INVALID_DAV_ROOT');
    const dav = new studio.WebDavProvider({ username: required('DAV_USER'), password: required('DAV_PASSWORD'),
      rootPath: '', baseUrl: base.href }, 'nextcloud');
    return dav.download(object);
  }
  const id = required('OBJECT_ID');
  if (id.length > 256 || !/^[a-zA-Z0-9_!:.-]+$/.test(id) || id === '.' || id === '..')
    throw new Error('INVALID_OBJECT_ID');
  const drive = new studio.OAuthCloudProvider({ provider, rootPath: '', accessToken: required('ACCESS_TOKEN') });
  return drive.download(id);
}
