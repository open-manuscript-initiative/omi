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

test('all pairs of ordered additions preserve both orders or request a decision', () => {
  function lists(values) {
    return [[], ...values.flatMap(v => lists(values.filter(x => x !== v)).map(tail => [v, ...tail]))];
  }
  const inputs = lists(['A', 'B', 'C', 'D']);
  const raw = alternateNames => JSON.stringify({ id: 'a', alternateNames });
  let count = 0;
  for (const a of inputs) for (const b of inputs) {
    const compatible = a.filter(v => b.includes(v)).join() === b.filter(v => a.includes(v)).join();
    const merge = (x, y) => {
      let asked = false;
      const result = mergeGraphFields('nodes', raw([]), raw(x), raw(y), path => {
        assert.deepEqual(path, ['alternateNames']);
        asked = true;
        return 'local';
      }, { sourceLines: false });
      assert.equal(asked, !compatible);
      return JSON.parse(result).alternateNames;
    };
    const merged = merge(a, b);
    if (compatible) {
      assert.deepEqual(merged.filter(v => a.includes(v)), a);
      assert.deepEqual(merged.filter(v => b.includes(v)), b);
      assert.equal(merged.length, new Set([...a, ...b]).size);
      assert.deepEqual(merged, merge(b, a));
    } else assert.deepEqual(merged, a);
    count++;
  }
  assert.equal(count, 4225);
});
