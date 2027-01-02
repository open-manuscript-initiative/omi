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

test('the Community footer links directly to the Studio LinkedIn page', async () => {
  const {default: config} = await import('../docusaurus.config.js');
  const community = config.themeConfig.footer.links.find(({title}) => title === 'Community');
  const link = community.items.find(({label}) => label === 'LinkedIn');
  assert.equal(link?.href, 'https://www.linkedin.com/company/open-manuscript-studio');
  assert.match(link['aria-label'], /Open Manuscript Studio/);
  assert.equal(link.className, 'omi-studio-linkedin');
});

test('the Community footer links the local approval badge to Studio on SaaSHub', async () => {
  const {default: config} = await import('../docusaurus.config.js');
  const community = config.themeConfig.footer.links.find(({title}) => title === 'Community');
  const badges = community.items.filter(({html}) => html?.includes('src="/img/saashub-approved.png"'));
  assert.equal(badges.length, 1);
  const {html} = badges[0];
  const href = html.match(/\shref="([^"]+)"/)?.[1];
  assert.equal(
    href?.replaceAll('&amp;', '&'),
    'https://www.saashub.com/open-manuscript-studio?utm_source=badge&utm_campaign=badge&utm_content=open-manuscript-studio&badge_variant=color&badge_kind=approved',
  );
  assert.match(html, /target="_blank"/);
  assert.match(html, /rel="noopener noreferrer"/);
  assert.match(html, /alt="Open Manuscript Studio – Approved on SaaSHub"/);
  assert.ok(readFileSync(new URL('../static/img/saashub-approved.png', import.meta.url)).length > 0);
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

test('research guides keep every module in one table and expose the same workflow links', () => {
  const read = path => readFileSync(new URL('../' + path, import.meta.url), 'utf8');
  const copy = read('src/i18n/siteOrganization.ts');
  for (const locale of ['en', 'hu', 'de']) {
    const root = locale === 'en' ? 'docs' : 'i18n/' + locale + '/docusaurus-plugin-content-docs/current';
    const guide = read(root + '/studio/research-modules.md');
    const table = guide.match(/^(?:\| \*\*[^\n]+\n)+/m)?.[0] ?? '';
    const names = [...table.matchAll(/^\| \*\*(.+?)\*\* \|/gm)].map(m => m[1]);
    assert.equal(new Set(names).size, 20, locale);
    assert.equal(guide.match(/^\| \*\*/gm)?.length, names.length, locale);
    for (const section of ['mechanics', 'code-results', 'latex', 'readcube']) {
      assert.ok(guide.includes('{/* #' + section + ' */}'), locale + ' ' + section);
      assert.equal(copy.split("'/docs/studio/research-modules#" + section + "'").length - 1, 3);
    }
    if (locale === 'hu') {
      assert.match(guide, /<iframe[^>]+src="\/hu\/kutatasi-modulok\/"/);
      const html = read('static/kutatasi-modulok/index.html');
      for (const file of ['modulok.js', 'modulok.css', 'omi.svg']) {
        assert.ok(html.includes('./' + file));
        assert.ok(read('static/kutatasi-modulok/' + file).length > 0);
      }
    }
  }
});

test('footer share controls wait for the committed route on first load and navigation', async (t) => {
  const share = await import('../src/client/socialShare.js');
  const frames = [];
  const original = Object.getOwnPropertyDescriptor(globalThis, 'window');
  t.after(() => {
    if (original) Object.defineProperty(globalThis, 'window', original);
    else delete globalThis.window;
  });
  globalThis.window = {requestAnimationFrame: (fn) => frames.push(fn)};
  let previousLocation = null;
  for (const pathname of ['/', '/studio/']) {
    const location = {pathname};
    share.onRouteUpdate?.({previousLocation, location});
    assert.equal(frames.length, 0, 'React still owns the server-rendered or previous footer');
    share.onRouteDidUpdate({previousLocation, location});
    assert.equal(frames.length, 1);
    assert.equal(typeof frames.shift(), 'function');
    previousLocation = location;
  }
});
