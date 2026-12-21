import assert from 'node:assert/strict';
import test from 'node:test';
import { mergeGraphFields } from '../../scripts/merge-graph-fields.mjs';

test('1,024 three-way field combinations distinguish a missing property from explicit values', () => {
  const values = [undefined, null, false, '', 'Anna', 'Bálint', ['x'], { x: 1.5, y: 2 }];
  const raw = field => JSON.stringify({ id: 'a', field });
  let count = 0;
  for (const base of values) for (const local of values) for (const remote of values) {
    for (const choice of ['local', 'remote']) {
      let calls = 0;
      const merged = mergeGraphFields('nodes', raw(base), raw(local), raw(remote), keys => {
        assert.deepEqual(keys, ['field']);
        calls++;
        return choice;
      });
      const conflict = local !== base && remote !== base && remote !== local;
      assert.equal(calls, Number(conflict));
      const result = conflict ? (choice === 'local' ? local : remote) : (remote === base ? local : remote);
      assert.deepEqual(JSON.parse(merged), JSON.parse(raw(result)));
      count++;
    }
  }
  assert.equal(count, 1024);
});
