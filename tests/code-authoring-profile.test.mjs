import assert from 'node:assert/strict';
import test from 'node:test';
import { readFile } from 'node:fs/promises';
import Ajv2020 from 'ajv/dist/2020.js';
const json = async path => JSON.parse(await readFile(new URL(path, import.meta.url), 'utf8'));
test('experimental code-authoring profile validates supported persisted fields and rejects malformed known metadata', async () => {
  const schema = await json('../static/schemas/studio-code-authoring-1.schema.json');
  const source = await json('../static/examples/studio-code-authoring/1.json');
  const validate = new Ajv2020({ strict: true }).compile(schema);
  assert.ok(validate(source));
  assert.ok(validate({ kind: 'source', value: { omiSourceName: 'src/main.py', omiHideFromPublication: true } }));
  assert.ok(!validate({ kind: 'source', value: { omiHideFromPublication: 'true' } }));
  assert.ok(!validate({ kind: 'result', value: { ...source.value, sourceCodeDigest: 'not-a-digest' } }));
  assert.ok(!validate({ kind: 'result', value: { ...source.value, resultHistory: { previous: Array(11).fill({ cells: [['x']] }) } } }));
  assert.ok(!validate({ kind: 'result', value: { ...source.value, sourceCodeRun: { ...source.value.sourceCodeRun, inputs: [{}] } } }));
  assert.ok(validate({ kind: 'result', value: { ...source.value, extension: { opaque: true } } }));
});
