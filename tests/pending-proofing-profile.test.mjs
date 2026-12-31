import assert from 'node:assert/strict';
import test from 'node:test';
import { readFile } from 'node:fs/promises';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
const json = async path => JSON.parse(await readFile(new URL(path, import.meta.url), 'utf8'));

test('experimental pending proofing profile retains unresolved private threads without claiming a live anchor', async () => {
  const schema = await json('../static/schemas/studio-pending-proofing-1.schema.json');
  const example = await json('../static/examples/studio-pending-proofing/1.json');
  const validate = addFormats(new Ajv2020({ strict: true })).compile(schema);
  assert.ok(validate(example));
  assert.ok(validate([]));
  assert.ok(validate([{ ...example[0], future: { opaque: true }, createdAt: '2026-12-31T08:00:00Z' }]));
  for (const invalid of [null, {}, [null], [{ ...example[0], id: ' ' }],
    [{ ...example[0], body: {} }], [{ ...example[0], anchorStatus: 'resolved' }],
    [{ ...example[0], targetBlockId: 'live-block' }], [{ ...example[0], targetRange: { from: 0, to: 1 } }],
    [{ ...example[0], visibility: 'public' }], [{ ...example[0], createdAt: 'yesterday' }]]) {
    assert.equal(validate(invalid), false, JSON.stringify(invalid));
  }
});
