import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { connect, sha } from '../project-concurrency/store.mjs';
import { reviewGraphFields, reviewGraphItems } from '../../scripts/review-graph-conflict.mjs';

export function registerItemCases({ add, studio, request, check, both }) {
  const lines = { sourceLines: true };
  const review = (input, mode) => reviewGraphItems(input, studio, mode);
  const person = patch => g => { g.nodes[0] = { ...g.nodes[0], ...patch }; };
  const edge = patch => g => Object.assign(g.edges[1], patch);
  const names = (...alternateNames) => person({ alternateNames });
  const geo = gephi => person({ gephi });
  const source = source => person({ source });
  const imported = (id, originalText = id) => g =>
    g.imports.push({ id, originalText, fileName: 'same.graphml', format: 'graphml' });
  const update = originalText => g => { g.imports[0].originalText = originalText; };
  const clear = g => { g.imports = []; };
  const noop = () => {};
  function setup(initial, left, right) {
    const input = request(both(initial, left), both(initial, right));
    const base = JSON.parse(input.base);
    initial(base.resources[1].inline);
    input.base = Buffer.from(JSON.stringify(base));
    input.baseSha256 = sha(input.base);
    return input;
  }
  function merge(id, initial, a, b, expected, mode) {
    add(id, '026', () => {
      const input = setup(initial, a, b);
      const reverse = { ...input, local: input.remote, remote: input.local };
      const x = review(input, mode), y = review(reverse, mode);
      check(input, x, both(initial, expected));
      check(reverse, y, both(initial, expected));
      assert.deepEqual(x.bytes, y.bytes);
    });
  }
  function blocked(input, mode, code = 'ITEM_CHOICE_REQUIRED', outcome = 'conflict') {
    const original = [input.base, input.local.bytes, input.remote.bytes].map(b => Buffer.from(b));
    const result = review(input, mode);
    assert.equal(result.outcome, outcome, result.code);
    assert.equal(result.code, code);
    assert.ok(!('bytes' in result) && !('ifMatch' in result));
    assert.deepEqual([input.base, input.local.bytes, input.remote.bytes], original);
    return result;
  }
  function choose(input, path, mode, choice = 'local', reason = 'edit-edit') {
    const { reviewId, conflicts } = blocked(input, mode);
    assert.deepEqual(conflicts, [{ group: 'nodes', id: 'a', fields: path, reason }]);
    return { ...input, decision: { reviewId, choices: [{ ...conflicts[0], choice }] } };
  }
  const abc = names('A', 'B', 'C');
  merge('independent-name-additions', noop, names('Johannes'), names('János'), names('Johannes', 'János'));
  merge('distinct-insertion-positions', abc, names('A', 'X', 'B', 'C'), names('A', 'B', 'Y', 'C'),
    names('A', 'X', 'B', 'Y', 'C'));
  merge('shared-addition-once', abc, names('A', 'B', 'C', 'X', 'Z'), names('A', 'B', 'C', 'Y', 'Z'),
    names('A', 'B', 'C', 'X', 'Y', 'Z'));
  merge('exact-unicode-identity', noop, names('Ő'), names('O\u030b'), names('O\u030b', 'Ő'));
  merge('independent-corrections', abc, names('Á', 'B', 'C'), names('A', 'B', 'Cs'), names('Á', 'B', 'Cs'));
  merge('remove-and-append', abc, names('A', 'C'), names('A', 'B', 'C', 'D'), names('A', 'C', 'D'));
  merge('independent-removals', abc, names('A', 'B'), names('B', 'C'), names('B'));
  merge('remove-and-edit-other-name', abc, names('B', 'C'), names('A', 'B', 'Cs'), names('B', 'Cs'));
  add('name-choice-retains-other-changes', '014', () => {
    const input = setup(abc, names('A', 'Bee', 'C', 'D'), names('Á', 'A', 'Bé', 'C'));
    check(input, review(choose(input, ['alternateNames', '1'])), names('Á', 'A', 'Bee', 'C', 'D'));
  });
  add('delete-edit-name', '014', () => {
    const input = setup(abc, names('A', 'C'), names('A', 'Bé', 'C', 'D'));
    const resolved = choose(input, ['alternateNames', '1'], undefined, 'local', 'delete-edit');
    check(input, review(resolved), names('A', 'C', 'D'));
  });
  for (const [id, initial, a, b] of [
    ['duplicate-base', names('B', 'B'), names('B'), names('B', 'C')],
    ['duplicate-addition', abc, names('A', 'B', 'C', 'C'), names('A', 'B', 'C', 'D')],
    ['reorder', abc, names('B', 'A', 'C'), names('A', 'B', 'C', 'D')],
    ['adjacent-replacements', abc, names('A', 'Bee', 'C', 'D'), names('Á', 'Bé', 'C')],
    ['ambiguous-run', abc, names('X', 'C'), names('A', 'B', 'Cs')],
    ['opposed-insertion-order', noop, names('A', 'B'), names('B', 'A')],
    ['same-name-different-position', abc, names('X', 'A', 'B', 'C'), names('A', 'B', 'C', 'X')],
  ]) add(id, '014', () => choose(setup(initial, a, b), ['alternateNames']));
  add('name-limit-after-combination', '015', () => {
    const a = Array.from({ length: 99 }, (_, i) => String(i));
    blocked(setup(names(...a), names(...a, 'X'), names(...a, 'Y')), undefined, 'INVALID_COMBINATION');
  });

  merge('source-line-additions', noop, source('A, 12; 13'), source('B · 45'), source('A, 12; 13\nB · 45'), lines);
  merge('source-line-corrections', source('A\nB\nC'), source('Á\nB\nC'), source('A\nB\nCs'), source('Á\nB\nCs'), lines);
  merge('edge-source-crlf', edge({ source: 'A\r\nB' }), edge({ source: 'X\r\nA\r\nB' }),
    edge({ source: 'A\r\nB\r\nY' }), edge({ source: 'X\r\nA\r\nB\r\nY' }), lines);
  add('free-text-requires-choice', '014', () =>
    choose(request(source('A\nB'), source('C\nD')), ['source']));
  add('mixed-line-endings', '014', () =>
    choose(request(source('A\r\nB'), source('C\nD')), ['source'], lines));
  add('blank-source-line', '014', () =>
    choose(request(source('A\n\nB'), source('C\nD')), ['source'], lines));
  add('line-choice-and-mode-binding', '014', () => {
    const input = setup(source('A\nB'), source('X\nB'), source('Y\nB\nC'));
    const resolved = choose(input, ['source', '0'], lines);
    check(input, review(resolved, lines), source('X\nB\nC'));
    blocked(resolved, undefined, 'DECISION_MISMATCH', 'invalid');
  });

  merge('separate-attributes', noop, geo({ attributes: { year: '1652' } }), geo({ attributes: { city: 'Pest' } }),
    geo({ attributes: { year: '1652', city: 'Pest' } }));
  merge('visual-and-attribute', noop, geo({ visual: { color: 'red' } }), geo({ attributes: { color: 'blue' } }),
    geo({ visual: { color: 'red' }, attributes: { color: 'blue' } }));
  merge('edge-visual-properties', noop, edge({ gephi: { visual: { size: '2' } } }),
    edge({ gephi: { visual: { color: 'blue' } } }), edge({ gephi: { visual: { color: 'blue', size: '2' } } }));
  merge('attribute-deletion', geo({ attributes: { a: '1', b: '2' } }),
    geo({ attributes: { b: '2' } }), geo({ attributes: { a: '1', b: '3' } }), geo({ attributes: { b: '3' } }));
  merge('gephi-key-escaping', noop, geo({ attributes: { ['__proto__']: '1' } }),
    geo({ attributes: { 'a/b~': '2' } }), geo({ attributes: { ['__proto__']: '1', 'a/b~': '2' } }));
  add('type-and-value-are-paired', '014', () => {
    const initial = geo({ attributes: { a: '1' }, attributeTypes: { a: 'int' } });
    const input = setup(initial, geo({ attributes: { a: '2' }, attributeTypes: { a: 'int' } }),
      geo({ attributes: { a: '1', b: 'extra' }, attributeTypes: { a: 'double' } }));
    const result = review(choose(input, ['gephi', 'attributes', 'a']));
    check(input, result, geo({ attributes: { a: '2', b: 'extra' }, attributeTypes: { a: 'int' } }));
  });
  add('visual-delete-edit', '014', () => {
    const input = setup(geo({ visual: { x: '1' } }), geo({ visual: {} }), geo({ visual: { x: '2', y: '3' } }));
    const resolved = choose(input, ['gephi', 'visual', 'x'], undefined, 'local', 'delete-edit');
    check(input, review(resolved), geo({ visual: { y: '3' } }));
  });
  add('keep-gephi-opaque-decimal', '026', () => {
    const input = request(geo({ visual: { x: '1' } }), geo({ attributes: { a: '2' } }));
    for (const side of [input.local, input.remote])
      side.bytes = Buffer.from(side.bytes.toString().replace('"gephi":{', '"gephi":{"extra":0.20000000000000001,'));
    const result = review(input);
    assert.equal(result.outcome, 'proposed');
    assert.ok(result.bytes.toString().includes('"extra":0.20000000000000001'));
    studio.parseResearchProjectFile(result.bytes.toString());
  });

  merge('imports-with-same-filename', noop, imported('b'), imported('a'), both(imported('a'), imported('b')));
  merge('remove-and-add-import', noop, clear, imported('a'), both(clear, imported('a')));
  merge('separate-import-edits', imported('a'), update('edited'), g => { g.imports[1].originalText = 'second'; },
    both(update('edited'), g => { g.imports[1].originalText = 'second'; }));
  add('same-import-id-different-content', '014', () =>
    blocked(request(imported('a', 'one'), imported('a', 'two')), undefined, 'NEW_ID_COLLISION'));
  add('import-delete-edit', '014', () => {
    const input = request(clear, both(update('changed'), imported('a')));
    const { reviewId, conflicts } = blocked(input);
    assert.deepEqual(conflicts, [{ group: 'imports', id: 'source', fields: [], reason: 'delete-edit' }]);
    check(input, review({ ...input, decision: { reviewId, choices: [{ ...conflicts[0], choice: 'local' }] } }),
      both(clear, imported('a')));
  });
  add('import-original-stays-whole', '014', () => {
    const input = request(update('new'), g => { g.imports[0].originalBase64 = 'YWJj'; });
    const { conflicts } = blocked(input);
    assert.deepEqual(conflicts, [{ group: 'imports', id: 'source', fields: [], reason: 'edit-edit' }]);
  });
  add('mixed-element-choices', '014', () => {
    const input = setup(abc,
      both(names('A', 'X', 'C'), geo({ visual: { color: 'red' } }), update('local')),
      both(names('A', 'Y', 'C'), geo({ visual: { color: 'blue' } }), update('remote')));
    const { reviewId, conflicts } = blocked(input);
    assert.equal(conflicts.length, 3);
    const choices = conflicts.map(c => ({ ...c, choice: c.fields[0] === 'gephi' ? 'remote' : 'local' }));
    check(input, review({ ...input, decision: { reviewId, choices } }),
      both(names('A', 'X', 'C'), geo({ visual: { color: 'blue' } }), update('local')));
  });
  add('import-limit-after-combination', '015', () => {
    const addMany = prefix => g => { for (let i = 0; i < 25; i++) imported(prefix + i)(g); };
    blocked(request(addMany('l'), addMany('r')), undefined, 'INVALID_COMBINATION');
  });
  const conflict = () => setup(abc, names('A', 'X', 'C'), names('A', 'Y', 'C'));
  for (const [id, mutate] of [
    ['stale-revision', d => { d.revision = '3'; }],
    ['wrong-index', d => { d.decision.choices[0].fields[1] = '2'; }],
    ['repeated-choice', d => d.decision.choices.push(d.decision.choices[0])],
    ['field-decision-replay', d => { d.decision.reviewId = reviewGraphFields(conflict(), studio).reviewId; }],
  ]) add(id, '014', () => {
    const resolved = choose(conflict(), ['alternateNames', '1']);
    mutate(resolved);
    blocked(resolved, undefined, 'DECISION_MISMATCH', 'invalid');
  });
  add('item-save-and-reopen', '014', () => {
    const input = request(both(names('A'), imported('a')), both(names('B'), imported('b')));
    const dir = mkdtempSync(join(tmpdir(), 'spec-items-'));
    const file = join(dir, 'project.sqlite');
    let db;
    try {
      db = connect(file, input.base);
      for (const side of ['remote', 'local']) {
        const status = db.write(side, { bytes: input[side].bytes, ifMatch: '1', remoteSha256: sha(input.base) });
        assert.equal(status, side === 'remote' ? 'written' : 'conflict');
      }
      const result = review(input);
      check(input, result, both(names('A', 'B'), imported('a'), imported('b')));
      assert.equal(db.write('accepted', result), 'written');
      assert.equal(db.write('replay', result), 'conflict');
      db.close();
      db = connect(file);
      for (const side of ['remote', 'local']) assert.deepEqual(db.retained(side), input[side].bytes);
      assert.deepEqual(studio.parseResearchProjectFile(db.read().bytes.toString()), JSON.parse(result.bytes));
    } finally {
      db?.close();
      rmSync(dir, { recursive: true, force: true });
    }
  });
}
