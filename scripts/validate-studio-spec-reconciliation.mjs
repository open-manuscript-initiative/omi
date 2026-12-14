import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { collectRequirementInventory } from './spec-requirement-inventory.mjs';

export const evidencePath = 'static/evidence/studio-spec-reconciliation-2026-12-14.json';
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

export async function verifyReconciliation(studioCheckout) {
  const report = JSON.parse(await readFile(new URL(evidencePath, root), 'utf8'));
  const inventory = await collectRequirementInventory();
  inspectReconciliation(report, inventory);
  for (const [locale, file] of Object.entries(matrixPaths)) {
    const contents = await readFile(new URL(file, root), 'utf8');
    assert.equal(contents.split('{/* studio-spec-review:start */}\n\n')[1]?.split('\n\n{/* studio-spec-review:end */}')[0],
      renderReviewTable(report, locale), 'Bilingual Studio reconciliation table drift: ' + locale);
  }
  if (studioCheckout) {
    for (const path of new Set(report.models.flatMap(r => r.studioSource ? [r.studioSource] : []))) {
      execFileSync('git', ['-C', studioCheckout, 'cat-file', '-e', report.studioCommit + ':' + path], { stdio: 'pipe' });
    }
  }
  return { reviewedDrafts: report.models.length, sourceBoundObservations: report.models.filter(row => row.studioSource).length,
    activeRequirementIds: inventory.reduce((n, spec) => n + spec.requirements.length, 0) };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  console.log(JSON.stringify(await verifyReconciliation(process.argv[2])));
}
