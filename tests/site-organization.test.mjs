import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import test from 'node:test';
import {selectArchiveEntries} from '../src/content/archive.mjs';
const entries = JSON.parse(
  readFileSync(new URL('../src/content/site-archive.json', import.meta.url)),
);

test('archive sorts newest first without mutating preserved records', () => {
  const reversed = [...entries].reverse();
  const original = JSON.stringify(reversed);
  const result = selectArchiveEntries(reversed);
  assert.ok(result.length >= 25);
  for (let i = 1; i < result.length; i++)
    assert.ok(result[i - 1].date >= result[i].date);
  assert.equal(JSON.stringify(reversed), original);
  assert.notEqual(result, reversed);
});
test('archive search accepts dates, release versions and translated titles', () => {
  assert.ok(
    selectArchiveEntries(entries, {query: '  2026-12-03  '}).some(
      (e) => e.id === 'studio/updates/2026-12-03',
    ),
  );
  assert.ok(
    selectArchiveEntries(entries, {query: '1.0.0-rc.2'}).some(
      (e) => e.id === 'studio/releases/1.0.0-rc.2',
    ),
  );
  assert.ok(
    selectArchiveEntries(entries, {query: 'ÁLLAPOT', locale: 'hu'}).some(
      (e) => e.kind === 'snapshots',
    ),
  );
  assert.ok(
    selectArchiveEntries(entries, {query: 'MONITOR', locale: 'de'}).some(
      (e) => e.id === 'studio/updates/2026-12-03',
    ),
  );
  assert.equal(
    selectArchiveEntries(entries, {query: 'no-such-record-xyz'}).length,
    0,
  );
});
test('archive combines category filters with search and falls back to English titles', () => {
  assert.equal(
    selectArchiveEntries(entries, {kind: 'updates', query: '1.0.0-rc.2'})
      .length,
    0,
  );
  assert.ok(
    selectArchiveEntries(entries, {kind: 'releases', query: '1.0.0-rc.2'})
      .length > 0,
  );
  assert.ok(
    selectArchiveEntries(entries, {locale: 'fr', query: 'recovery'}).length > 0,
  );
});

test('isolated locale builds retain the public language URL prefixes', async () => {
  const {default: config} = await import('../docusaurus.config.js');
  for (const locale of config.i18n.locales) {
    assert.equal(config.i18n.localeConfigs[locale].baseUrl, locale === config.i18n.defaultLocale ? '/' : `/${locale}/`);
  }
});

test('English and Hungarian Studio profiles cover the current SPEC-240 draft', () => {
  const read = path => readFileSync(new URL('../' + path, import.meta.url), 'utf8');
  const spec = read('docs/specifications/rendering-publication-profile-model.md');
  const version = spec.match(/^\| Version \| `([^`]+)` \|$/m)[1];
  const required = Array.from(spec.matchAll(/^\*\*(REQ-RPP-\d+):\*\*/gm), m => m[1]).sort();
  assert.ok(required.length > 0);
  for (const dir of ['docs', 'i18n/hu/docusaurus-plugin-content-docs/current']) {
    const profile = read(dir + '/governance/studio-omi-spec-240-implementation-profile.md');
    const target = profile.match(/^\| (?:Target specification|Vizsgált specifikáció) \| `OMI-SPEC-240@([^`]+)`/m);
    assert.equal(target?.[1], version, dir);
    const mapped = Array.from(profile.matchAll(/^\| `(REQ-RPP-\d+)` \|/gm), m => m[1]).sort();
    assert.deepEqual(mapped, required, dir);
  }
});
