import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { collectRequirementInventory } from '../scripts/spec-requirement-inventory.mjs';
import { evidencePath, supplementPath, inspectReviews } from '../scripts/validate-studio-spec-reconciliation.mjs';

const read = file => readFileSync(new URL('../' + file, import.meta.url), 'utf8');

test('ADR-041 keeps JATS, 042 keeps GitHub, and 043 identifies local execution in both registers', () => {
  for (const base of ['docs', 'i18n/hu/docusaurus-plugin-content-docs/current']) {
    const register = read(base + '/governance/studio-1.0-architecture/adr-register.md');
    const entries = [...register.matchAll(/^\*\*(?:Proposed )?ADR-(04[123]) — (.+)$/gm)];
    assert.deepEqual(entries.map(m => m[1]).sort(), ['041', '042', '043']);
    const titles = new Map(entries.map(m => [m[1], m[2]]));
    assert.match(titles.get('041'), /^JATS/);
    assert.match(titles.get('042'), /^GitHub/);
    assert.match(titles.get('043'), /^(local code authoring|Helyi kódszerkesztés)/);
  }
});

test('the copy-ready template retains 23 ordered sections and extractable requirement slots', () => {
  const template = read('docs/governance/specification-template.md');
  const body = template.split('````markdown\n')[1].split('\n````')[0];
  const headings = [...body.matchAll(/^## (\d+)\. /gm)].map(m => Number(m[1]));
  assert.deepEqual(headings, Array.from({ length: 23 }, (_, i) => i + 1));
  assert.match(body, /### 9\.5 Execution and data boundaries/);
  assert.match(body, /### 20\.1 Reproducible evidence/);
  const slots = [...body.matchAll(/^\*\*REQ-<CODE>-(\d{3}):\*\* /gm)].map(m => m[1]);
  assert.ok(slots.length > 0);
  assert.equal(new Set(slots).size, body.match(/REQ-<CODE>-/g).length);
});

test('historical observations cannot cover a stale, incomplete or inflated module review', async () => {
  const inventory = await collectRequirementInventory();
  const report = JSON.parse(read(evidencePath));
  const supplement = JSON.parse(read(supplementPath));
  inspectReviews(report, supplement, inventory);
  for (const row of supplement.models) {
    for (const change of [{ version: '0.2.0' }, { sourceSha256: '0'.repeat(64) },
      { addedRequirements: [] }, { classification: 'bounded' }]) {
      const altered = structuredClone(supplement);
      Object.assign(altered.models.find(m => m.identifier === row.identifier), change);
      assert.throws(() => inspectReviews(report, altered, inventory));
    }
  }
});
