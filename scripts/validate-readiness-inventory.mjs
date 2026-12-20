import { readFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { dirname, resolve, join } from 'node:path';
import { fileURLToPath } from 'node:url';
const root = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const inventory = JSON.parse(await readFile(join(root, 'static/evidence/readiness-2026-10-31.json'), 'utf8'));
const registry = await readFile(join(root, 'docs/governance/specification-registry.md'), 'utf8');
const rows = [...registry.matchAll(/^\| `(OMI-SPEC-\d+)` \| ([^|]+) \| Active \| Draft \| ([^|]+) \| `([^`]+)` \|/gm)];
const registryIds = rows.map(([, id]) => id);
const snapshotIds = inventory.models.map(item => item.id);
// Explicit post-baseline Draft evolution; dated evidence stays immutable.
const draftRevisions = new Map([['OMI-SPEC-000', { from: '0.2.0', to: '0.3.0' }], ['OMI-SPEC-110', { from: '0.1.0', to: '0.2.0' }], ['OMI-SPEC-130', { from: '0.2.0', to: '0.3.0' }], ['OMI-SPEC-150', { from: '0.1.0', to: '0.2.0' }], ['OMI-SPEC-160', { from: '0.1.0', to: '0.2.0' }], ['OMI-SPEC-180', { from: '0.1.0', to: '0.2.0' }], ['OMI-SPEC-170', { from: '0.1.0', to: '0.3.0' }], ['OMI-SPEC-190', { from: '0.1.0', to: '0.2.0' }], ['OMI-SPEC-200', { from: '0.1.0', to: '0.2.0' }], ['OMI-SPEC-210', { from: '0.2.0', to: '0.3.0' }], ['OMI-SPEC-220', { from: '0.1.0', to: '0.2.0' }], ['OMI-SPEC-221', { from: '0.1.0', to: '0.2.0' }], ['OMI-SPEC-225', { from: '0.2.0', to: '0.3.0' }], ['OMI-SPEC-230', { from: '0.1.0', to: '0.4.0' }], ['OMI-SPEC-240', { from: '0.1.0', to: '0.4.0' }], ['OMI-SPEC-300', { from: '0.1.0', to: '0.2.0' }], ['OMI-SPEC-310', { from: '0.1.0', to: '0.2.0' }], ['OMI-SPEC-330', { from: '0.1.0', to: '0.2.0' }], ['OMI-SPEC-340', { from: '0.1.0', to: '0.8.0' }], ['OMI-SPEC-350', { from: '0.1.0', to: '0.3.0' }]]);
if (inventory.models.length !== 24 || new Set(snapshotIds).size !== snapshotIds.length
  || new Set(registryIds).size !== registryIds.length) throw new Error('Missing or duplicate readiness models.');
// This inventory is an immutable 2026-10-31 snapshot. New Draft models may be
// registered later and must not be backfilled into that dated evidence file.
for (const item of inventory.models) {
  const row = rows.find(([, id]) => id === item.id);
  if (!row) throw new Error(`Snapshot model is missing from the current registry: ${item.id}`);
  const [, id, , version, path] = row;
  const evolution = draftRevisions.get(id);
  const currentVersion = evolution?.to ?? item.version;
  if ((evolution && evolution.from !== item.version) || currentVersion !== version.trim() || item.canonicalPath !== path || item.status !== 'Draft' || item.promotion !== 'not-requested') throw new Error(`Registry/inventory drift: ${id}`);
  const text = await readFile(join(root, path), 'utf8');
  const sourceVersion = /\| Version \| `?([0-9.]+)`? \|/.exec(text)?.[1]
    ?? /\*\*Version:\*\*\s*([0-9.]+)/.exec(text)?.[1]
    ?? /^Version:\s*([0-9.]+)/m.exec(text)?.[1];
  if (sourceVersion !== currentVersion) throw new Error(`Registry/source version drift: ${id}: ${sourceVersion} vs ${currentVersion}`);
  if (!item.evidence.length || item.evidence.some(evidence => !/^[a-f0-9]{64}$/.test(evidence.sha256) || evidence.path.startsWith('/') || evidence.path.includes('..'))) throw new Error(`Invalid pinned evidence: ${id}`);
}
const manifest = JSON.parse(await readFile(join(root, 'static/examples/omi-core/0.1.0/manifest.json'), 'utf8'));
// Preserve the dated 31 October fixture baseline; behavioral evidence has its own dated supplement.
if (inventory.coreReview.requirements !== manifest.requirements.length || inventory.coreReview.fixtures !== manifest.fixtures.length
  || inventory.coreReview.partial !== manifest.requirements.filter(item => item.fixtures.length > 0).length
  || inventory.coreReview.untested !== manifest.requirements.filter(item => item.fixtures.length === 0).length
  || inventory.lifecyclePromotions.length !== 0 || inventory.coreReview.approved !== false) throw new Error('Invalid core evidence summary or unauthorized promotion.');
const supplement = JSON.parse(await readFile(join(root, 'static/evidence/core-validation-2026-11-04.json'), 'utf8'));
const summary = supplement.coreReview;
const newPartial = manifest.requirements.filter(item => item.status === 'partial' && item.fixtures.length === 0).map(item => item.id);
const digest = async path => createHash('sha256').update(await readFile(join(root, path))).digest('hex');
if (supplement.baselineInventory !== '/evidence/readiness-2026-10-31.json'
  || supplement.suiteVersion !== manifest.suiteVersion
  || supplement.manifestSha256 !== await digest('static/examples/omi-core/0.1.0/manifest.json')
  || supplement.validatorSha256 !== await digest('static/tools/core-snapshot-validator-0.1.mjs')
  || summary.requirements !== manifest.requirements.length || summary.fixtures !== manifest.fixtures.length
  || summary.behaviors !== manifest.behaviors.length
  || summary.partial !== manifest.requirements.filter(item => item.status === 'partial').length
  || summary.untested !== manifest.requirements.filter(item => item.status === 'untested').length
  || JSON.stringify(supplement.newPartialRequirements) !== JSON.stringify(newPartial)
  || summary.approved !== false || summary.outcome !== 'indeterminate'
  || supplement.independent !== false || supplement.lifecyclePromotions.length !== 0) throw new Error('Invalid behavioral evidence supplement or unauthorized promotion.');
console.log(`Readiness inventory: all ${inventory.models.length} dated snapshot models reconcile with the current registry; ${rows.length - inventory.models.length} later registry models are outside this snapshot; no promotions within the dated snapshot.`);
console.log(`Core validation supplement: ${summary.behaviors} behavioral cases; ${summary.partial} partial and ${summary.untested} untested requirements.`);

// Current website tables must not silently drift from the canonical registry.
const current = new Map(rows.map(([, id, , version, path]) => [id, [version.trim(), path]]));
function assertCurrent(tableRows, label, withPath = false) {
  if (tableRows.length !== current.size || new Set(tableRows.map(r => r[1])).size !== current.size)
    throw new Error('Missing or duplicate current website versions: ' + label);
  for (const [, id, version, path] of tableRows) {
    const expected = current.get(id);
    if (!expected || version.trim() !== expected[0] || (withPath && path !== expected[1]))
      throw new Error('Current website version drift: ' + label + ' ' + id);
  }
}
for (const locale of ['bg','cs','da','de','hu']) {
  const label = 'i18n/' + locale + '/docusaurus-plugin-content-docs/current/governance/specification-registry.md';
  const localized = await readFile(join(root, label), 'utf8');
  const section = localized.slice(localized.search(/^## 6\./m), localized.search(/^## 7\./m));
  assertCurrent([...section.matchAll(/^\| \x60(OMI-SPEC-\d+)\x60 \| [^|]+ \| [^|]+ \| [^|]+ \| ([0-9.]+) \| \x60([^\x60]+)\x60 \|/gm)], label, true);
}
for (const locale of ['en','hu','de']) {
  const label = (locale === 'en' ? 'docs/' : 'i18n/' + locale + '/docusaurus-plugin-content-docs/current/') + 'governance/implementation-status-matrix.md';
  const matrix = await readFile(join(root, label), 'utf8');
  const section = matrix.split('{/* current-draft-versions:start */}')[1]?.split('{/* current-draft-versions:end */}')[0] ?? '';
  assertCurrent([...section.matchAll(/^\| \x60(OMI-SPEC-\d+)\x60 \| [^|]+ \| ([0-9.]+) \|/gm)], label);
}
console.log('Current website version tables reconcile with the canonical registry.');
