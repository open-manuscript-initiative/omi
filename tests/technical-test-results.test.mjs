import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {getTechnicalTestCopy} from '../src/i18n/technicalTests.mjs';

const read = path => readFileSync(new URL('../' + path, import.meta.url), 'utf8');
const data = JSON.parse(read('src/content/technical-test-results.json'));
test('technical evidence is bound to an exact candidate, not latest distributions', () => {
  assert.match(data.candidate.sha, /^[a-f0-9]{40}$/);
  assert.match(data.candidate.version, /^\d+\.\d+\.\d+-rc\.\d+$/);
  assert.match(data.candidate.date, /^\d{4}-\d{2}-\d{2}$/);
  assert.equal(data.e02.status, 'ready-for-manual-review');
  assert.equal(data.workflows.length, data.e02.workflowTotal);
  assert.equal(data.e02.workflowPassed, data.e02.workflowTotal);
  assert.equal(new Set(data.workflows.map(w => w.id)).size, data.workflows.length);
  assert.equal(new Set(data.workflows.map(w => w.run)).size, data.workflows.length);
  assert.equal(data.e02.archivesVerified, data.e02.archivesTotal);
  assert.equal(data.e02.installerHashesMatched, data.e02.installerHashesTotal);
  for (const w of data.workflows) assert.ok(Number.isSafeInteger(w.run) && w.run > 0);
});
test('benchmark data preserves units, positive times, model scope and source runs', () => {
  assert.equal(data.docx.run, data.workflows.find(w => w.id === 'ci').run);
  assert.equal(data.pagination.run, data.docx.run);
  assert.deepEqual(data.docx.rows.map(r => r.targetWords), [10000, 120000, 500000]);
  for (const r of data.docx.rows) {
    for (const n of [r.bytes, r.importMs, r.firstModelMs, r.rssMiB]) assert.ok(Number.isFinite(n) && n > 0);
    assert.ok(r.firstModelMs >= r.importMs);
    assert.equal(r.semanticRoundtrip, true);
  }
  assert.equal(data.pagination.rows.length, 6);
  assert.equal(data.pagination.cacheHits, data.pagination.repeatCount);
  for (const blocks of [300, 2000, 10000]) {
    const rows = data.pagination.rows.filter(r => r.blocks === blocks);
    assert.deepEqual(rows.map(r => r.notes), [false, true]);
    for (const r of rows) for (const n of [r.pages, r.coldMs, r.warmMs, r.incrementalMs]) assert.ok(Number.isFinite(n) && n > 0);
  }
});
test('translations retain the full evidence and acceptance scope; other locales fall back to English', () => {
  const en = getTechnicalTestCopy('en');
  for (const locale of ['en', 'hu', 'de']) {
    const copy = getTechnicalTestCopy(locale);
    assert.deepEqual(Object.keys(copy).sort(), Object.keys(en).sort());
    assert.deepEqual(Object.keys(copy.workflows).sort(), data.workflows.map(w => w.id).sort());
    assert.equal(copy.limits.length, en.limits.length);
    for (const [key, value] of Object.entries(copy)) {
      if (typeof value === 'string') assert.ok(value.trim(), key);
      else if (Array.isArray(value)) assert.ok(value.every(v => v.trim()), key);
      else for (const [id, pair] of Object.entries(value)) assert.ok(pair.length === 2 && pair.every(v => v.trim()), id);
    }
  }
  assert.equal(getTechnicalTestCopy('fr'), en);
  assert.notEqual(getTechnicalTestCopy('hu').title, en.title);
  assert.notEqual(getTechnicalTestCopy('de').title, en.title);
});
test('the evidence page is discoverable and explicitly separates current release status', () => {
  for (const page of ['index', 'studio', 'status']) assert.match(read('src/pages/' + page + '.tsx'), /to="\/technical-tests"/);
  const page = read('src/pages/technical-tests.tsx');
  assert.match(page, /to="\/status"/);
  assert.match(page, /candidate\.sha/);
  assert.match(page, /t\.wordNote/);
  assert.match(page, /t\.limits\.map/);
  assert.match(read('package.json'), /tests\/technical-test-results\.test\.mjs/);
});

test('current platform runs and the previous E02 report keep separate identities', () => {
  const page = read('src/pages/technical-tests.tsx');
  const current = JSON.parse(read('src/content/studio-status.json'));
  const [latest, previous] = page.split('id="previous"');
  assert.ok(latest.includes('status.source.version') && latest.includes('review.sha'));
  assert.ok(previous.includes('candidate.version') && previous.includes('candidate.sha'));
  assert.ok(previous.includes('e02.run') && !latest.includes('e02.run'));
  assert.match(latest, /status\.windowsStore\.package/);
  assert.match(latest, /status\.ios\.webkitUrl/);
  assert.match(latest, /review\.readiness/);
  assert.notEqual(current.windowsStore.package.buildUrl.split('/').at(-1), String(data.msix.run));
  assert.ok(current.checkedAt >= data.candidate.date);
});

test('current readiness and manuscript checks stay separate from the tagged downloads and E02', () => {
  const {source, desktop, candidateReview: review} = JSON.parse(read('src/content/studio-status.json'));
  const currentChecks = read('src/pages/technical-tests.tsx').split('id="previous"')[0];
  assert.equal(review.sha, source.sha);
  assert.notEqual(review.sha, data.candidate.sha);
  assert.notEqual(desktop.e02.split('/').at(-1), String(data.e02.run));
  assert.ok(review.strictReadiness.startsWith(review.readiness + '/job/'));
  assert.ok(currentChecks.includes('review.strictReadiness') && currentChecks.includes('review.manuscripts'));
  assert.ok(currentChecks.includes('status.desktop.e02') && currentChecks.includes('status.desktop.sha'));
  assert.ok(currentChecks.includes('status.desktop.publication') && currentChecks.includes('status.desktop.publishedAt'));
  assert.doesNotMatch(currentChecks, /review\.e02|status\.android\.versionCode/);
  assert.ok(desktop.releaseUrl.endsWith('/releases/tag/v' + desktop.version));
  assert.doesNotMatch(read('src/i18n/siteOrganization.ts'), /Stable 1\.0 has not|stabil 1\.0 még nem|stabile Version 1\.0 wurde noch nicht|Strict readiness was skipped/);
});

test('public downloads use seven release assets and a checksum list, with distinct store records', () => {
  const {desktop, googlePlay, android, windowsStore} = JSON.parse(read('src/content/studio-status.json'));
  const page = read('src/pages/studio.tsx');
  const keys = [...page.matchAll(/studioDownload\('([a-zA-Z]+)'\)/g)].map(match => match[1]);
  assert.deepEqual(keys.sort(), Object.keys(desktop.assets).sort());
  assert.equal(new Set(Object.values(desktop.assets)).size, 8);
  assert.equal(desktop.assets.checksums, 'SHA256SUMS.txt');
  assert.notEqual(android.versionCode, googlePlay.bundle.versionCode);
  assert.notEqual(windowsStore.package.buildUrl, desktop.releaseUrl);
  assert.ok(page.includes('status.windowsStore.url') && page.includes('status.googlePlay.url'));
  assert.ok(page.includes('MicrosoftStoreBadge locale='));
  assert.doesNotMatch(page, /\/artifacts\/|\.expiresAt|\.internal\./);
});

test('web and store releases can move ahead without changing public GitHub assets', () => {
  const {source, web, desktop, android, googlePlay, windowsStore} = JSON.parse(read('src/content/studio-status.json'));
  assert.equal(web.version, source.version);
  assert.equal(googlePlay.production.version, source.version);
  assert.equal(windowsStore.package.studioVersion, source.version);
  assert.equal(android.sha, desktop.sha);
  const page = read('src/pages/studio.tsx');
  assert.match(page, /<h1>Open Manuscript Studio \{status\.source\.version\}<\/h1>/);
  assert.match(page, /c\.desktopTitle.*status\.desktop\.version/);
  assert.match(page, /EXE \/ MSI.*status\.desktop\.windowsVersion/);
  assert.doesNotMatch(page, /bundle\.versionCode|review\.apkVersionCode/);
  const summary = read('src/components/StudioReleaseStatus/index.tsx');
  assert.match(summary, /STUDIO_UPDATE_NOTES/);
  assert.doesNotMatch(summary, /desktop\.publishedAt|desktop\.releaseUrl/);
  assert.match(read('src/studioReleaseVersions.ts'), /availability === 'published'/);
});
