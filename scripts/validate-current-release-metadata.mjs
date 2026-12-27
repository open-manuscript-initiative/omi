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
assert.match(status.source.sha, /^[a-f0-9]{7,40}$/);
assert.ok(status.source.url.endsWith(`/tree/${status.source.sha}`));
assert.equal(
  status.candidateReview.sha, status.source.sha,
  'Recheck the roadmap evidence when the Studio source revision changes',
);
const review = status.candidateReview;
// The current candidate's ordinary evidence must not imply strict acceptance.
// Changing these statuses requires reviewing the exact candidate and its evidence.
assert.equal(review.strictReadiness, 'skipped');
assert.equal(review.e02Acceptance, 'not-verified');
const build = /^https:\/\/github\.com\/open-manuscript-initiative\/open-manuscript-studio\/actions\/runs\/\d+$/;
const job = /^https:\/\/github\.com\/open-manuscript-initiative\/open-manuscript-studio\/actions\/runs\/\d+\/job\/\d+$/;
for (const key of ['readiness', 'native', 'pkp', 'localTools', 'press', 'spec320', 'codeql'])
  assert.match(review[key], build, key);
for (const key of ['windows', 'android', 'containers']) assert.match(review[key], job, key);
for (const key of ['windows', 'android']) assert.ok(review[key].startsWith(review.native + '/job/'));
assert.equal(status.desktop.candidate.buildUrl, review.native);
assert.equal(status.android.buildUrl, review.native);
assert.equal(status.android.sha, review.sha);
assert.equal(status.android.version, status.desktop.candidate.version);
assert.match(status.web.deploymentUrl, job);
assert.equal(review.containers.split('/job/')[0], status.web.deploymentUrl.split('/job/')[0]);
assert.match(status.desktop.candidate.version, semver);
assert.match(status.desktop.candidate.windowsVersion, /^\d+\.\d+\.\d+\.\d+$/);
assert.match(status.ios.marketingVersion, semver);
assert.ok(Number.isSafeInteger(status.ios.build) && status.ios.build > 0);
assert.match(status.ios.webkitUrl, build);
assert.ok(Number.isSafeInteger(status.ios.webkitChecks) && status.ios.webkitChecks > 0);
assert.ok((await read('README.md')).includes(
  `/blob/${status.source.sha}/docs/release/${status.source.version}.md`,
), 'README must point to the source candidate release notes');
assert.match(status.web.sha, /^[a-f0-9]{40}$/);
assert.match(status.web.build, /^\d+$/);
assert.ok(
  Date.parse(status.web.deployedAt) <= Date.parse(`${status.checkedAt}T23:59:59Z`),
);
const desktop = status.desktop.candidate;
assert.match(desktop.buildUrl, /\/actions\/runs\/\d+$/);
assert.match(desktop.expiresAt, date);
assert.ok(desktop.expiresAt > status.checkedAt);
const ids = ['windows', 'linux', 'macArm', 'macIntel'].map(key => desktop.artifacts[key]);
assert.ok(ids.every(id => Number.isSafeInteger(id) && id > 0));
assert.equal(new Set(ids).size, ids.length, 'Each desktop architecture needs its own archive');
const {production, internal, marketCount, checkedAt} = status.googlePlay;
assert.match(checkedAt, date);
assert.match(internal.uploadedAt, date);
assert.match(internal.buildUrl, build);
assert.ok(checkedAt <= status.checkedAt);
assert.ok(internal.uploadedAt <= status.checkedAt);
assert.ok(Number.isSafeInteger(marketCount) && marketCount > 0);
for (const channel of [production, internal]) assert.match(channel.version, semver);
for (const path of ['src/pages/studio.tsx', 'src/components/CurrentStudioStatus/index.tsx']) {
  const page = await read(path);
  for (const field of ['windowsStore.production.version', 'windowsStore.production.checkedAt', 'windowsStore.url', 'ios.webkitUrl', 'candidateReview.containers'])
    assert.ok(page.includes('status.' + field), path + ': missing ' + field);
  for (const track of ['production', 'internal']) {
    for (const field of ['version', 'versionCode'])
      assert.ok(page.includes('status.googlePlay.' + track + '.' + field + '}'), path + ': missing ' + track + ' ' + field);
  }
}
for (const channel of [status.android, production, internal])
  assert.ok(Number.isSafeInteger(channel.versionCode) && channel.versionCode > 0);
assert.match(status.android.sha, /^[a-f0-9]{40}$/);
assert.match(status.android.buildUrl, /\/actions\/runs\/\d+$/);
assert.ok(
  status.android.artifactUrl.startsWith(
    `${status.android.buildUrl}/artifacts/`,
  ),
);
assert.match(status.android.expiresAt, date);
assert.ok(status.android.expiresAt > status.android.builtAt);
assert.ok(
  status.desktop.releaseUrl.endsWith(`/tag/v${status.desktop.version}`),
);
assert.ok(
  !Object.hasOwn(status.windowsStore, 'version'),
  'Track the submitted MSIX separately from the live Store listing',
);
const storeRelease = status.windowsStore.production;
assert.match(storeRelease.version, /^\d+\.\d+\.\d+\.0$/);
assert.match(storeRelease.checkedAt, date);
assert.ok(storeRelease.checkedAt <= status.checkedAt);
const msix = status.windowsStore.package;
assert.match(msix.version, /^\d+\.\d+\.\d+\.0$/);
assert.match(msix.submittedAt, date);
assert.ok(msix.submittedAt <= status.checkedAt);
if (storeRelease.version === msix.version)
  assert.ok(msix.submittedAt <= storeRelease.checkedAt, 'Verify the Store release after submission');
assert.match(msix.buildUrl, build);
assert.notEqual(msix.buildUrl, review.native);
for (const key of ['packaging', 'receiver', 'native'])
  assert.ok(Number.isSafeInteger(msix.checks[key]) && msix.checks[key] > 0);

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
for (const identity of [
  'desktop.version',
  'source.version',
  'web.version',
  'android.version',
  'windowsStore.url',
  'android.artifactUrl',
  'checkedAt',
]) {
  assert.ok(
    derivedVersions.includes(`status.${identity}`),
    `Missing shared identity: ${identity}`,
  );
}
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
