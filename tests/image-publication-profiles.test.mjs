import assert from 'node:assert/strict';
import test from 'node:test';
import { readFileSync } from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';

const json = path => JSON.parse(readFileSync(new URL('../static/' + path, import.meta.url), 'utf8'));
const validator = name => new Ajv2020({ strict: true }).compile(json('schemas/' + name + '.schema.json'));

test('authoring v1 accepts legacy sparse recipes and traces, rejects lossy reinterpretation', () => {
  const valid = validator('studio-image-authoring-1');
  const source = { assetId: 'original', width: 10, height: 8, mediaType: 'image/png' };
  const state = { version: 1, source, recipe: {}, renderedAssetId: 'output' };
  const vector = { version: 1, svg: '<svg xmlns="http://www.w3.org/2000/svg" width="10" height="8"/>' };
  assert.ok(valid(state));
  assert.ok(valid({ ...state, vector, recipe: { flipX: true, rotation: 90 } }));
  assert.ok(valid({ ...state, source: { ...source, mediaType: 'image/svg+xml', width: 1.25 } }));
  for (const patch of [
    { version: 2 }, { vector: { ...vector, version: 2 } }, { recipe: { unknown: true } },
    { source: { ...source, width: 1.25 } }, { source: { ...source, wordPicture: { cx: 1, cy: 1, originalRaster: 'duplicate' } } },
    { recipe: { outputWidth: 16385 } }, { recipe: { crop: { x: 0, y: 0, width: 0, height: 1 } } },
  ]) assert.equal(valid({ ...state, ...patch }), false, JSON.stringify(patch));
});

test('both adapters share an inspect example, a bounded static policy and positive and negative SVG cases', () => {
  const valid = validator('omi-jats-images-1');
  const example = json('examples/omi-jats-images-1.json');
  const profile = json('profiles/omi-svg-static-v1.json');
  const fixtures = json('examples/omi-svg-static-v1.json');
  assert.ok(valid(example));
  assert.ok(valid({ ...example, svg: undefined, mediaTypes: ['image/png'] }));
  assert.equal(example.svg.profile, profile.profile);
  assert.equal(example.svg.maxBytes, profile.limits.maxBytes);
  assert.equal(fixtures.profile, profile.profile);
  for (const accepted of [true, false]) assert.ok(fixtures.cases.some(c => c.accepted === accepted));
  for (const patch of [
    { protocol: 'omi-jats-images/2' }, { maxImages: 0 }, { mediaTypes: ['image/png', 'image/png'] },
    { svg: { profile: profile.profile } }, { svg: { profile: profile.profile, maxBytes: -1 } },
  ]) assert.equal(valid({ ...example, ...patch }), false);
});
