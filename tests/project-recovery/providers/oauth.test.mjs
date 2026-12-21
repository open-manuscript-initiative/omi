// Real Studio adapters with offline HTTP responses. These tests are not live assessments.
import assert from 'node:assert/strict';
import test from 'node:test';
import { expected } from '../browser/contract.mjs';
import { liveRead, verifyAndReopen, withStudio } from './adapter.mjs';

const targets = {
  onedrive: ['https://graph.microsoft.com/v1.0/me/drive/items/file-id/content', 'GET'],
  'google-drive': ['https://www.googleapis.com/drive/v3/files/file-id?alt=media', 'GET'],
  dropbox: ['https://content.dropboxapi.com/2/files/download', 'POST'],
};
const config = { ACCESS_TOKEN: 'synthetic-only', OBJECT_ID: 'file-id' };
process.env.NODE_ENV = 'production';
const run = callback => withStudio(process.env.STUDIO_SOURCE, callback);

for (const [provider, [url, method]] of Object.entries(targets)) {
  test(provider + ' offline response · verify adapter request and reopen in a second process', async t => {
    const fetch = t.mock.method(globalThis, 'fetch', async (actual, options) => {
      assert.equal(actual, url);
      assert.equal(options.method ?? 'GET', method);
      const headers = new Headers(options.headers);
      assert.equal(headers.get('authorization'), 'Bearer synthetic-only');
      if (provider === 'dropbox') assert.deepEqual(JSON.parse(headers.get('Dropbox-API-Arg')), { path: config.OBJECT_ID });
      assert.equal(options.body, undefined);
      return new Response(expected);
    });
    await run(async studio => verifyAndReopen(studio.root, await liveRead(studio, provider, config)));
    assert.equal(fetch.mock.callCount(), 1);
  });

  test(provider + ' offline response · changed and incomplete downloads cannot become active', async t => {
    const changed = Buffer.from(expected);
    changed[changed.length - 2] ^= 1;
    const queue = [changed, expected.subarray(0, -1)];
    t.mock.method(globalThis, 'fetch', async () => new Response(queue.shift()));
    await run(async studio => {
      for (let i = 0; i < 2; i++) {
        const bytes = await liveRead(studio, provider, config);
        assert.throws(() => verifyAndReopen(studio.root, bytes), /TRANSFER_MISMATCH/);
      }
    });
  });

  test(provider + ' offline response · missing permission, expired token and missing object stop recovery', async t => {
    const responses = [401, 403, 404];
    t.mock.method(globalThis, 'fetch', async () => new Response('', { status: responses.shift() }));
    await run(async studio => {
      for (const code of ['CLOUD_AUTH_FAILED', 'CLOUD_PERMISSION_DENIED', 'CLOUD_OBJECT_NOT_FOUND'])
        await assert.rejects(liveRead(studio, provider, config), { code });
    });
  });
}

test('external read requires explicit credentials and an accepted provider', async t => {
  const fetch = t.mock.method(globalThis, 'fetch', async () => { throw new Error('unexpected network call'); });
  await run(async studio => {
    await assert.rejects(liveRead(studio, 'onedrive', {}), /MISSING_CONFIGURATION/);
    await assert.rejects(liveRead(studio, 'google-drive', { ...config, OBJECT_ID: '..' }), /INVALID_OBJECT_ID/);
    await assert.rejects(liveRead(studio, 'nextcloud', { DAV_URL: 'http://example.org/' }), /INVALID_DAV_ROOT/);
    await assert.rejects(liveRead(studio, 'other', config), /INVALID_LIVE_SCOPE/);
  });
  assert.equal(fetch.mock.callCount(), 0);
});
