import assert from 'node:assert/strict';
import {readFile, readdir} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import sidebars from '../sidebars.js';

const read = (path) => readFile(new URL(`../${path}`, import.meta.url), 'utf8');
const status = JSON.parse(await read('src/content/studio-status.json'));
const archive = JSON.parse(await read('src/content/site-archive.json'));
const date = /^\d{4}-\d{2}-\d{2}$/;
const semver = /^\d+\.\d+\.\d+(?:-[\w.]+)?$/;
assert.match(status.checkedAt, date);
for (const channel of ['source', 'web', 'android', 'desktop'])
  assert.match(status[channel].version, semver, channel);
const repo = 'https://github.com/open-manuscript-initiative/open-manuscript-studio';
const {source, web, desktop, android, candidateReview: review} = status;
const build = /^https:\/\/github\.com\/open-manuscript-initiative\/open-manuscript-studio\/actions\/runs\/\d+$/;
const job = /^https:\/\/github\.com\/open-manuscript-initiative\/open-manuscript-studio\/actions\/runs\/\d+\/job\/\d+$/;
const positive = n => Number.isSafeInteger(n) && n > 0;
const checked = stamp => assert.ok(Date.parse(stamp) <= Date.parse(status.checkedAt + 'T23:59:59Z'), stamp);

assert.match(source.sha, /^[a-f0-9]{40}$/);
assert.equal(source.url, repo + '/tree/' + source.sha);
assert.equal(review.sha, source.sha);
for (const key of ['readiness', 'native', 'pkp', 'localTools', 'press', 'spec320', 'codeql', 'manuscripts'])
  assert.match(review[key], build, key);
for (const key of ['windows', 'android', 'containers', 'strictReadiness']) assert.match(review[key], job, key);
for (const key of ['windows', 'android']) assert.ok(review[key].startsWith(review.native + '/job/'));
assert.ok(review.strictReadiness.startsWith(review.readiness + '/job/'));
assert.ok(positive(review.apkVersionCode));
assert.equal(web.version, source.version);
assert.equal(status.ios.marketingVersion, source.version);
assert.equal(web.sha, review.sha);
assert.match(web.deploymentUrl, job);
assert.equal(review.containers.split('/job/')[0], web.deploymentUrl.split('/job/')[0]);
assert.match(web.build, /^\d+$/);
checked(web.deployedAt);
assert.match(status.ios.marketingVersion, semver);
assert.ok(positive(status.ios.build));
assert.match(status.ios.webkitUrl, build);
assert.ok(positive(status.ios.webkitChecks));

assert.match(desktop.version, /^\d+\.\d+\.\d+$/, 'Direct downloads must use the stable release');
// The public APK, MSI and E02 checks belong to the tagged GitHub release.
assert.match(desktop.sha, /^[a-f0-9]{40}$/);
assert.match(desktop.native, build);
assert.match(desktop.e02, build);
assert.match(desktop.publication, build);
assert.equal(new Set([desktop.native, desktop.e02, desktop.publication]).size, 3,
  'Build, E02 and publication must link to distinct runs');
assert.notEqual(desktop.e02, review.readiness);
assert.match(desktop.windowsVersion, /^\d+\.\d+\.\d+\.0$/);
assert.equal(android.buildUrl, desktop.native);
assert.equal(android.sha, desktop.sha);
assert.equal(android.version, desktop.version);
if (source.version !== desktop.version) {
  assert.notEqual(source.sha, desktop.sha);
  assert.notEqual(review.native, desktop.native);
}
if (source.sha === desktop.sha) {
  assert.equal(android.versionCode, review.apkVersionCode, 'Published APK must match the reviewed build');
}
assert.equal(desktop.releaseUrl, repo + '/releases/tag/v' + desktop.version);
checked(desktop.publishedAt);
const checksumsUrl = repo + '/releases/download/v' + desktop.version + '/' + desktop.assets.checksums;
const readme = await read('README.md');
assert.ok(readme.includes(desktop.releaseUrl) && readme.includes(checksumsUrl), 'README release and checksums');
const files = {
  windowsExe: 'Windows-x64-Setup.exe', windowsMsi: 'Windows-x64.msi',
  macArm: 'macOS-Apple-Silicon.dmg', macIntel: 'macOS-Intel.dmg',
  linuxAppImage: 'Linux-x64.AppImage', linuxDeb: 'Linux-x64.deb',
  androidApk: 'Android-universal.apk',
};
const downloads = await read('src/pages/studio.tsx');
assert.equal(Object.keys(desktop.assets).length, Object.keys(files).length + 1);
for (const [key, name] of Object.entries(files))
  assert.equal(desktop.assets[key], 'Open-Manuscript-Studio-' + name);
assert.equal(desktop.assets.checksums, 'SHA256SUMS.txt');
for (const key of Object.keys(desktop.assets))
  assert.ok(downloads.includes("studioDownload('" + key + "')"), 'Missing public download: ' + key);
assert.doesNotMatch(downloads, /\/artifacts\/|expiresAt|desktop\.candidate/);
const {production, bundle, marketCount, checkedAt} = status.googlePlay;
assert.match(checkedAt, date);
checked(checkedAt);
assert.ok(positive(marketCount));
assert.equal(production.version, source.version);
// An internal upload identifies the tested bundle, not the public Play version code.
assert.equal(bundle.sha, source.sha);
assert.match(bundle.buildUrl, build);
assert.ok(positive(bundle.versionCode) && positive(android.versionCode));
assert.ok(bundle.versionCode > review.apkVersionCode);
assert.notEqual(bundle.versionCode, android.versionCode);
assert.equal(status.googlePlay.url, 'https://play.google.com/store/apps/details?id=org.openmanuscript.studio');
assert.ok(downloads.includes('<GooglePlayBadge locale={i18n.currentLocale} label={play.button} />'));
assert.ok(downloads.includes('<Link to={status.googlePlay.url} className={styles.googlePlayBadge}>'));
assert.ok(downloads.includes('<Link to={status.googlePlay.url}>{play.button}</Link>'), 'Keep the direct Play link available without the badge image');
assert.ok(downloads.includes('GOOGLE_PLAY_BADGE_LOCALES.has(locale) ? locale : \'en\''));
assert.ok(downloads.includes('https://play.google.com/intl/en_us/badges/static/images/badges/${badgeLocale}_badge_web_generic.png'));
assert.ok(downloads.includes('alt={label}'));
for (const path of ['src/pages/studio.tsx', 'src/components/CurrentStudioStatus/index.tsx']) {
  const page = await read(path);
  assert.ok(page.includes('windowsStoreVersion') && page.includes('c.storeUpdate'));
  assert.doesNotMatch(page, /googlePlay\.bundle|candidateReview\.apkVersionCode/);
  for (const field of ['windowsStore.package.buildUrl', 'windowsStore.url', 'ios.webkitUrl',
    'candidateReview.containers', 'googlePlay.production.version', 'android.versionCode'])
    assert.ok(page.includes('status.' + field), path + ': missing ' + field);
}
// The package number identifies the submitted MSIX. Its build date cannot establish a Store publication date.
const msix = status.windowsStore.package;
assert.match(msix.version, /^\d+\.\d+\.\d+\.0$/);
assert.equal(msix.studioVersion, source.version);
assert.equal(msix.sha, source.sha);
assert.ok(['submitted', 'published'].includes(msix.availability));
if (msix.availability === 'published') {
  assert.match(msix.verifiedAt, date);
  checked(msix.verifiedAt);
  assert.ok(msix.verifiedAt >= msix.submittedAt);
}
assert.match(msix.submittedAt, date);
checked(msix.submittedAt);
assert.match(msix.buildUrl, build);
assert.notEqual(msix.buildUrl, review.native);
for (const key of ['packaging', 'receiver', 'native']) assert.ok(positive(msix.checks[key]));

assert.equal(status.windowsStore.productId, '9n3m18z50vm5');
assert.equal(
  status.windowsStore.url,
  `https://apps.microsoft.com/detail/${status.windowsStore.productId}`,
  'The Store badge and its direct link must identify the same Studio listing',
);
for (const platform of ['ojs', 'omp']) {
  const plugin = status.plugins[platform];
  assert.match(plugin.version, semver);
  assert.ok(
    plugin.url.endsWith(
      `/omi-${platform}-plugin/releases/tag/v${plugin.version}`,
    ),
  );
}
const derivedVersions = await read('src/studioReleaseVersions.ts');
for (const identity of ['windowsStore.package.studioVersion', 'windowsStore.package.version', 'windowsStore.package.availability', 'desktop.version', 'desktop.assets'])
  assert.ok(derivedVersions.includes('status.' + identity), 'Missing shared identity: ' + identity);
assert.ok(derivedVersions.includes(repo + '/releases/download/v${status.desktop.version}'));
const compact = await read('src/components/StudioReleaseStatus/index.tsx');
const detailed = await read('src/components/CurrentStudioStatus/index.tsx');
for (const [name, content] of [
  ['compact', compact],
  ['detailed', detailed],
]) {
  assert.ok(
    content.includes('studio-status.json'),
    `${name} status must use the shared inventory`,
  );
  assert.ok(
    content.includes('getSiteOrganization'),
    `${name} status must use shared translated copy`,
  );
}
assert.ok(
  (await read('src/pages/index.tsx')).includes('to={status.windowsStore.url}'),
  'The homepage must link to the verified Store listing',
);
for (const path of ['src/pages/index.tsx', 'src/pages/studio.tsx']) {
  const page = await read(path);
  assert.equal(
    page.split('<StudioReleaseStatus />').length - 1,
    1,
    `${path}: exactly one current summary`,
  );
  assert.doesNotMatch(
    page,
    /STUDIO_UPDATE|CURRENT_UPDATE|\/docs\/studio\/updates\/2026-|1\.0\.0-rc\.[126]/,
    `${path}: dated announcements belong in the archive`,
  );
}
const archiveIds = new Set(archive.map((x) => x.id));
assert.equal(archiveIds.size, archive.length, 'Archive IDs must be unique');
assert.equal(
  new Set(archive.map((x) => x.url)).size,
  archive.length,
  'Archive URLs must be unique',
);
function docIds(items) {
  return items.flatMap((item) =>
    typeof item === 'string'
      ? [item]
      : item.type === 'doc'
        ? [item.id]
        : item.items
          ? docIds(item.items)
          : [],
  );
}
const currentIds = new Set(docIds(sidebars.tutorialSidebar));
const historicalIds = new Set(docIds(sidebars.archiveSidebar));
assert.deepEqual(
  historicalIds,
  archiveIds,
  'Archive navigation and index must agree',
);
const localeDirs = await readdir(new URL('../i18n/', import.meta.url));
assert.ok(currentIds.has('studio/installation-and-updates'));
for (const root of ['docs', ...localeDirs.map(locale => `i18n/${locale}/docusaurus-plugin-content-docs/current`)]) {
  const path = `${root}/foundations/ios-ipados-studio.md`;
  const guide = await read(path).catch(error => {
    if (root !== 'docs' && error.code === 'ENOENT') return null;
    throw error;
  });
  if (guide === null) continue;
  for (const value of [status.ios.marketingVersion, status.ios.build, status.source.version]) {
    assert.ok(guide.includes('| `' + value + '` |'), `${path}: stale iOS identity ${value}`);
  }
}
for (const entry of archive) {
  assert.ok(
    !currentIds.has(entry.id),
    `${entry.id}: historical document in current navigation`,
  );
  assert.ok(['updates', 'releases', 'snapshots'].includes(entry.kind));
  assert.match(entry.date, date);
  assert.ok(entry.date <= status.checkedAt);
  assert.equal(
    entry.url,
    `/docs/${entry.id}`,
    'Existing document URLs must remain stable',
  );
  const source = await read(`docs/${entry.id}.md`);
  assert.match(source, /^archived: true$/m);
  assert.ok(source.includes(`archived_date: "${entry.date}"`));
  const body = source.replace(/^---\n.*?\n---\n/s, '');
  assert.equal(
    createHash('sha256').update(body).digest('hex'),
    entry.bodySha256,
    `${entry.id}: historical body changed; review its preserved record`,
  );
  for (const locale of localeDirs) {
    const path = `i18n/${locale}/docusaurus-plugin-content-docs/current/${entry.id}.md`;
    let content;
    try {
      content = await read(path);
    } catch (error) {
      if (error.code === 'ENOENT') continue;
      throw error;
    }
    assert.match(
      content,
      /^archived: true$/m,
      `${path}: missing archive notice`,
    );
    assert.ok(content.includes(`archived_date: "${entry.date}"`));
  }
}
for (const folder of ['updates', 'releases']) {
  for (const file of await readdir(
    new URL(`../docs/studio/${folder}/`, import.meta.url),
  )) {
    if (file.endsWith('.md'))
      assert.ok(
        archiveIds.has(`studio/${folder}/${file.slice(0, -3)}`),
        `Unindexed historical record: ${folder}/${file}`,
      );
  }
}
for (const locale of ['en', 'hu', 'de']) {
  const root =
    locale === 'en'
      ? 'docs'
      : `i18n/${locale}/docusaurus-plugin-content-docs/current`;
  const guide = await read(`${root}/studio/installation-and-updates.md`);
  assert.ok(guide.includes('{/* #studio-update */}') && guide.includes(source.version), locale);
  assert.ok(guide.includes(desktop.releaseUrl) && guide.includes(String(android.versionCode)), locale);
  assert.ok(guide.includes(checksumsUrl), locale + ': checksums must match the tagged download');
  assert.ok(guide.includes(msix.version) && guide.includes(desktop.windowsVersion), locale);
  for (const [doc, anchor] of [['publication-editor', 'offline-print'], ['research-projects', 'android-graphml']]) {
    assert.ok(guide.includes(`/docs/studio/${doc}#${anchor}`));
    assert.ok((await read(`${root}/studio/${doc}.md`)).includes(`{/* #${anchor} */}`));
  }
  for (const [name, component] of [
    ['studio-implementation-status', 'CurrentStudioStatus'],
    ['roadmap-to-omi-1.0', 'CurrentStudioRoadmap'],
  ]) {
    const content = await read(`${root}/governance/${name}.md`);
    assert.ok(
      content.includes(`<${component} />`),
      `${locale}/${name}: current guide must use shared current data`,
    );
    assert.ok(
      archiveIds.has(`archive/${name}-2026-12-02`),
      'Missing superseded snapshot',
    );
  }
}
for (const platform of ['ojs', 'omp']) {
  const plugin = status.plugins[platform];
  assert.match(plugin.packageVersion, /^\d+\.\d+\.\d+\.\d+$/);
  for (const root of ['docs', ...localeDirs.map(locale => `i18n/${locale}/docusaurus-plugin-content-docs/current`)]) {
    const path = `${root}/integrations/${platform}-plugin.md`;
    let file;
    try {
      file = await read(path);
    } catch (error) {
      if (root !== 'docs' && error.code === 'ENOENT') continue;
      throw error;
    }
    const base = `https://github.com/open-manuscript-initiative/omi-${platform}-plugin/releases/download/v${plugin.version}/`;
    const archiveName = `studioIntegration-${platform}-3.5-v${plugin.version}`;
    for (const asset of [archiveName + '.zip', archiveName + '.tar.gz', 'SHA256SUMS.txt'])
      assert.ok(file.includes(`](${base}${asset})`), `${path}: missing release asset ${asset}`);
    assert.ok(file.includes(`PKP \`${plugin.packageVersion}\``), `${path}: stale package identity`);
  }
}
const wrapper = await read('src/theme/DocItem/Content/index.js');
assert.ok(
  wrapper.includes('frontMatter.archived === true') &&
    wrapper.includes('<ArchiveNotice'),
);
const config = await read('docusaurus.config.js');
for (const url of ['/status', '/archive'])
  assert.ok(config.includes(`to: '${url}'`));
console.log(
  `Verified current channel identities, preserved archive bodies and ${archive.length} historical routes.`,
);
