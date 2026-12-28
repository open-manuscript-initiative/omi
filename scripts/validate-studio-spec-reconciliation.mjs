import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { collectRequirementInventory } from './spec-requirement-inventory.mjs';

export const evidencePath = 'static/evidence/studio-spec-reconciliation-2026-12-14.json';
export const followUpPath = 'static/evidence/studio-spec-220-310-2026-12-28.json';
export const releasePath = 'static/evidence/studio-spec-reconciliation-2026-12-28.json';
export const supplementPath = 'static/evidence/module-review-2026-12-20.json';
export const matrixPaths = {
  en: 'docs/governance/implementation-status-matrix.md',
  hu: 'i18n/hu/docusaurus-plugin-content-docs/current/governance/implementation-status-matrix.md',
};
const labels = {
  en: { bounded: 'Bounded evidence', related: 'Related only', unchanged: 'No new claim' },
  hu: { bounded: 'Korlátozott bizonyíték', related: 'Kapcsolódó változás', unchanged: 'Nincs új állítás' },
};
const headings = {
  en: '| Specification | Evidence level | Current boundary or next check |',
  hu: '| Specifikáció | Bizonyíték szintje | Határ vagy következő próba |',
};
const root = new URL('../', import.meta.url);

export function renderReviewTable(report, locale) {
  return [headings[locale], '|---|---|---|', ...report.models.map(entry => {
    const link = entry.studioSource
      ? ' [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/' + report.studioCommit + '/' + entry.studioSource + ')'
      : '';
    return '| `' + entry.identifier + '` | ' + labels[locale][entry.classification] + ' | ' + entry.note[locale] + link + ' |';
  })].join('\n');
}

export function inspectReconciliation(report, inventory, { release = false } = {}) {
  assert.equal(report.format, 'omi-studio-specification-reconciliation');
  assert.equal(report.revision, release ? '0.2.0' : '0.1.0');
  assert.match(report.reviewDate, /^\d{4}-\d{2}-\d{2}$/);
  assert.match(report.studioCommit, /^[a-f0-9]{40}$/);
  assert.equal(report.independent, false);
  assert.equal(report.completeConformance, false);
  assert.deepEqual(report.models.map(row => row.identifier), inventory.map(model => model.identifier));
  for (const [i, row] of report.models.entries()) {
    const spec = inventory[i];
    assert.equal(row.version, spec.version, row.identifier + ' review version differs from inventory');
    assert.match(row.version, /^\d+\.\d+\.\d+$/);
    for (const locale of Object.keys(labels)) {
      assert.ok(Object.hasOwn(labels[locale], row.classification));
      assert.ok(typeof row.note[locale] === 'string' && row.note[locale].trim().length > 15);
      assert.doesNotMatch(row.note[locale], /[|\n\r]/);
    }
    if (row.classification === 'bounded') {
      if (release) assert.ok(row.suite.files.includes(row.studioSource), row.identifier + ' missing test source');
      else assert.match(row.studioSource, /^docs\/architecture\/[a-z0-9.-]+\.md$/);
      assert.ok(row.requirements.length);
      assert.equal(new Set(row.requirements).size, row.requirements.length);
      for (const requirement of row.requirements) assert.ok(spec.requirements.includes(requirement), requirement);
    } else {
      assert.equal(row.studioSource, undefined);
      assert.equal(row.requirements, undefined);
    }
  }
}

// December 14 reviewed the previous drafts. Never relabel that evidence as
// covering later requirements, even when the original IDs are still present.
const additions = new Map([
  ['OMI-SPEC-350', ['REQ-CON-039', 'REQ-CON-040', 'REQ-CON-041']],
  ['OMI-SPEC-360', ['REQ-PRJ-025', 'REQ-PRJ-026', 'REQ-PRJ-027']],
]);

// The December 14 review predates the activation of SPEC-311. Exclude only
// this known later addition and require an explicit decision for future models.
export function december14Inventory(inventory) {
  return inventory.filter(spec => spec.identifier !== 'OMI-SPEC-311').map(spec => {
    const ids = additions.get(spec.identifier);
    return ids ? { ...spec, version: '0.2.0', requirements: spec.requirements.filter(id => !ids.includes(id)) } : spec;
  });
}

export function inspectReviews(report, supplement, inventory) {
  assert.equal(report.reviewDate, '2026-12-14');
  assert.equal(supplement.reviewDate, '2026-12-20');
  const revised = inventory.filter(spec => additions.has(spec.identifier));
  assert.equal(revised.length, additions.size);
  inspectReconciliation(report, december14Inventory(inventory));
  inspectReconciliation(supplement, revised);
  for (const [i, row] of supplement.models.entries()) {
    assert.equal(row.classification, 'related');
    assert.equal(row.sourceSha256, revised[i].sourceSha256, row.identifier + ' source changed');
    assert.deepEqual(row.addedRequirements, additions.get(row.identifier));
    for (const id of row.addedRequirements) assert.ok(revised[i].requirements.includes(id), id);
  }
}

function inspectSuites(report, inventory, testedCommit) {
  let tests = 0;
  const files = new Set();
  for (const [i, row] of report.models.entries()) {
    assert.equal(row.sourceSha256, inventory[i].sourceSha256, row.identifier + ' source changed');
    assert.ok(row.note.de?.trim().length > 15);
    const { suite } = row;
    assert.equal(suite.format, 'omi-studio-suite/1');
    assert.equal(suite.commit, testedCommit);
    assert.equal(suite.status, 'passed');
    assert.ok(suite.files.length);
    for (const path of suite.files) {
      assert.match(path, /^tests\/[a-z0-9-]+\.test\.ts$/);
      assert.ok(!files.has(path), 'Duplicate Studio test file ' + path);
      files.add(path);
    }
    const n = suite.counts.tests;
    assert.ok(Number.isSafeInteger(n) && n > 0);
    assert.deepEqual(suite.counts, {tests: n, pass: n, fail: 0, cancelled: 0, skipped: 0, todo: 0});
    tests += n;
  }
  return tests;
}

// GitHub tests the temporary PR merge. Preserve its exact suite metadata
// while linking to the durable head commit with the same source tree.
export function inspectFollowUp(report, inventory) {
  const selected = inventory.filter(m => ['OMI-SPEC-220', 'OMI-SPEC-310'].includes(m.identifier));
  inspectReconciliation(report, selected, { release: true });
  assert.equal(report.studioVersion, undefined);
  assert.equal(report.reviewDate, '2026-12-28');
  assert.equal(report.studioCommit, '49e9abe1ee8cda9af07e89351d679b1faa33d317');
  assert.equal(report.testedMerge, '82998c076275cd5a1666dae36ea502f718940467');
  assert.equal(report.sourceTree, 'c5fe17f005a69c65d56ccd6add45d3822e195ba1');
  assert.deepEqual([report.pullRequest, report.run, report.attempt, report.job, report.artifact],
    [1665, 52363165270, 1, 161960050761, 18077199844]);
  assert.equal(report.artifactSha256, 'fa21211804ca1982ae1f1b3e43ea92977e1698ef4cf6ed798f37789a82ec2b87');
  const tests = inspectSuites(report, selected, report.testedMerge);
  assert.deepEqual(report.models.map(m => [m.identifier, m.classification, m.suite.files, m.suite.counts.tests]), [
    ['OMI-SPEC-220', 'bounded', ['tests/bibliographic-lookup.test.ts', 'tests/omi-spec-220-local-records.test.ts'], 17],
    ['OMI-SPEC-310', 'bounded', ['tests/studio-api-transport.test.ts', 'tests/omi-spec-310-authorization.test.ts'], 9],
  ]);
  for (const row of report.models) assert.equal(row.studioSource, row.suite.files[1]);
  return { pullRequest: report.pullRequest, tests };
}

// Preserve the two older reviews. The release pairs an editorial review with
// the original CI results, including the precise test files and zero counters.
export function inspectReleaseReview(report, inventory) {
  inspectReconciliation(report, inventory, { release: true });
  assert.equal(report.reviewDate, '2026-12-28');
  assert.equal(report.studioVersion, '1.0.0');
  assert.equal(report.studioCommit, '43a6f6363984c995edee4d226112ac8c0cc394f7');
  assert.deepEqual([report.run, report.attempt, report.job, report.artifact],
    [52279513833, 1, 161676025861, 18044540346]);
  assert.equal(report.artifactSha256, '3d3583cd10999e8703fe1e67f0e73520be19cf92dcf89f60fb8a19d2b0516c1e');
  const tests = inspectSuites(report, inventory, report.studioCommit);
  const {job, artifact, artifactSha256, rowOrderV1, report: exchange} = report.publicationExchange;
  assert.deepEqual([job, artifact, rowOrderV1], [161676349363, 18042349992, 'passed']);
  assert.equal(artifactSha256, '2517ed0d2348b2c0a89e119d28a30db6e7f605a08a6326a33cdb60a2cefdd4d2');
  assert.equal(exchange.format, 'omi-publication-exchange/1');
  assert.equal(exchange.studioCommit, report.studioCommit);
  assert.equal(exchange.omiCommit, '8cde89d70a73264e264c3cbd3123f220d013a599');
  assert.equal(exchange.scope, 'synthetic self-assessment');
  assert.equal(exchange.coverage, 'partial');
  assert.deepEqual(exchange.requirements, ['REQ-PRJ-021', 'REQ-PRJ-022']);
  assert.equal(exchange.passed, true);
  assert.equal(exchange.cases.length, 63);
  assert.equal(new Set(exchange.cases.map(item => item.id)).size, 63);
  assert.ok(exchange.cases.every(item => item.status === 'pass'));
  return {version: report.studioVersion, reviewedDrafts: report.models.length, tests, exchangeTests: exchange.cases.length};
}

export async function verifyReconciliation(studioCheckout) {
  const report = JSON.parse(await readFile(new URL(evidencePath, root), 'utf8'));
  const inventory = await collectRequirementInventory();
  const supplement = JSON.parse(await readFile(new URL(supplementPath, root), 'utf8'));
  inspectReviews(report, supplement, inventory);
  const release = JSON.parse(await readFile(new URL(releasePath, root), 'utf8'));
  const releaseReview = inspectReleaseReview(release, inventory);
  const followUp = JSON.parse(await readFile(new URL(followUpPath, root), 'utf8'));
  const followUpReview = inspectFollowUp(followUp, inventory);
  for (const [locale, file] of Object.entries(matrixPaths)) {
    const contents = await readFile(new URL(file, root), 'utf8');
    assert.ok(contents.includes('file="' + supplementPath.split('/').pop() + '"'), 'Missing review supplement: ' + locale);
    assert.equal(contents.split('{/* studio-spec-review:start */}\n\n')[1]?.split('\n\n{/* studio-spec-review:end */}')[0],
      renderReviewTable(report, locale), 'Bilingual Studio reconciliation table drift: ' + locale);
  }
  if (studioCheckout) {
    const git = (...args) => execFileSync('git', ['-C', studioCheckout, ...args], {encoding: 'utf8'});
    assert.equal(git('rev-parse', followUp.studioCommit + '^{tree}').trim(), followUp.sourceTree);
    for (const row of followUp.models) {
      const source = git('show', followUp.studioCommit + ':' + row.studioSource);
      assert.deepEqual([...new Set(source.match(/REQ-[A-Z]+-\d{3}/g))].sort(), row.requirements);
    }
    const readStudio = path => execFileSync('git', ['-C', studioCheckout, 'show', release.studioCommit + ':' + path], {encoding: 'utf8'});
    assert.equal(JSON.parse(readStudio('package.json')).version, release.studioVersion);
    const workflow = readStudio('.github/workflows/omi-spec-observations.yml');
    for (const {identifier, suite} of release.models) {
      const names = suite.files.map(file => file.slice('tests/'.length, -'.test.ts'.length));
      assert.ok(workflow.includes("name: '" + identifier + ' | ' + names.join(',') + "'"), identifier);
      for (const path of suite.files) assert.ok(readStudio(path).length, path);
    }
    for (const path of supplement.reviewedPaths) {
      execFileSync('git', ['-C', studioCheckout, 'cat-file', '-e', supplement.studioCommit + ':' + path], { stdio: 'pipe' });
    }
    for (const path of new Set(report.models.flatMap(r => r.studioSource ? [r.studioSource] : []))) {
      execFileSync('git', ['-C', studioCheckout, 'cat-file', '-e', report.studioCommit + ':' + path], { stdio: 'pipe' });
    }
  }
  const scope = review => {
    const reviewed = new Set(review.models.map(row => row.identifier));
    return { reviewedDrafts: review.models.length,
      outsideSnapshot: inventory.map(spec => spec.identifier).filter(id => !reviewed.has(id)),
      sourceBoundObservations: review.models.filter(row => row.studioSource).length };
  };
  return { ...releaseReview, ...scope(release), followUp: followUpReview, historical: { [report.reviewDate]: scope(report) },
    activeRequirementIds: inventory.reduce((n, spec) => n + spec.requirements.length, 0) };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  console.log(JSON.stringify(await verifyReconciliation(process.argv[2])));
}
