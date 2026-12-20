import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { collectRequirementInventory } from './spec-requirement-inventory.mjs';

export const evidencePath = 'static/evidence/studio-spec-reconciliation-2026-12-14.json';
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

export function inspectReconciliation(report, inventory) {
  assert.equal(report.format, 'omi-studio-specification-reconciliation');
  assert.equal(report.revision, '0.1.0');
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
      assert.match(row.studioSource, /^docs\/architecture\/[a-z0-9.-]+\.md$/);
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

export async function verifyReconciliation(studioCheckout) {
  const report = JSON.parse(await readFile(new URL(evidencePath, root), 'utf8'));
  const inventory = await collectRequirementInventory();
  const supplement = JSON.parse(await readFile(new URL(supplementPath, root), 'utf8'));
  inspectReviews(report, supplement, inventory);
  for (const [locale, file] of Object.entries(matrixPaths)) {
    const contents = await readFile(new URL(file, root), 'utf8');
    assert.ok(contents.includes('file="' + supplementPath.split('/').pop() + '"'), 'Missing review supplement: ' + locale);
    assert.equal(contents.split('{/* studio-spec-review:start */}\n\n')[1]?.split('\n\n{/* studio-spec-review:end */}')[0],
      renderReviewTable(report, locale), 'Bilingual Studio reconciliation table drift: ' + locale);
  }
  if (studioCheckout) {
    for (const path of supplement.reviewedPaths) {
      execFileSync('git', ['-C', studioCheckout, 'cat-file', '-e', supplement.studioCommit + ':' + path], { stdio: 'pipe' });
    }
    for (const path of new Set(report.models.flatMap(r => r.studioSource ? [r.studioSource] : []))) {
      execFileSync('git', ['-C', studioCheckout, 'cat-file', '-e', report.studioCommit + ':' + path], { stdio: 'pipe' });
    }
  }
  const reviewed = new Set(report.models.map(row => row.identifier));
  return { reviewedDrafts: report.models.length,
    outsideSnapshot: inventory.map(spec => spec.identifier).filter(id => !reviewed.has(id)),
    sourceBoundObservations: report.models.filter(row => row.studioSource).length,
    activeRequirementIds: inventory.reduce((n, spec) => n + spec.requirements.length, 0) };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  console.log(JSON.stringify(await verifyReconciliation(process.argv[2])));
}
