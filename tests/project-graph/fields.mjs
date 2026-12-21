import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { connect, sha } from '../project-concurrency/store.mjs';
import { reviewGraphConflict, reviewGraphFields } from '../../scripts/review-graph-conflict.mjs';

export function registerFieldCases({ add, studio, request, check, both, removeNode, removeEdge, addEdge }) {
  const review = input => reviewGraphFields(input, studio);
  const person = patch => g => { g.nodes[0] = { ...g.nodes[0], ...patch }; };
  const link = patch => g => Object.assign(g.edges.find(e => e.id === 'cd'), patch);
  const born = person({ birthDate: '1652-03-17' });
  const source = person({ source: 'Anyakönyv, 7. fólió' });
  const relation = ['from', 'to', 'kind', 'directed', 'pedigree', 'familyId'];
  const nodeChoice = (field, choice) => ({ group: 'nodes', id: 'a', fields: [field], choice });
  const edgeChoice = (fields, choice) => ({ group: 'edges', id: 'cd', fields, choice });

  function merge(id, a, b) {
    add(id, '026', () => {
      const input = request(a, b);
      const reverse = { ...input, local: input.remote, remote: input.local };
      const expected = both(a, b);
      const forward = review(input), backward = review(reverse);
      check(input, forward, expected);
      check(reverse, backward, expected);
      assert.deepEqual(forward.bytes, backward.bytes);
    });
  }
  function stop(input, code, outcome = 'conflict') {
    const snapshots = [input.base, input.local.bytes, input.remote.bytes].map(v => Buffer.from(v));
    const result = review(input);
    assert.equal(result.outcome, outcome, result.code);
    assert.equal(result.code, code);
    assert.ok(!('bytes' in result) && !('ifMatch' in result));
    assert.deepEqual([input.base, input.local.bytes, input.remote.bytes], snapshots);
    return result;
  }
  function resolve(input, choices) {
    const { reviewId } = stop(input, 'FIELD_CHOICE_REQUIRED');
    return { ...input, decision: { reviewId, choices } };
  }

  merge('birth-and-source', born, source);
  merge('birth-date-and-place', born, person({ birthPlace: 'Sárospatak' }));
  merge('given-and-family-names', person({ givenName: 'Őrs' }), person({ familyName: 'Kis' }));
  merge('same-value-plus-independent-fields', person({ notes: 'Ő', label: 'Anna' }),
    person({ notes: 'Ő', sex: 'F' }));
  merge('aliases-and-source', person({ alternateNames: ['Johannes', 'János'] }), source);
  merge('tree-and-network-coordinates', person({ treePosition: { x: 1, y: 2 } }),
    person({ networkPosition: { x: 3, y: 4 } }));
  merge('gephi-and-label', person({ gephi: { attributes: { origin: 'archive' } } }), person({ label: 'A' }));
  merge('edge-certainty-and-source', link({ certainty: 'probable' }), link({ source: 'Levéltár' }));
  merge('edge-dates', link({ startDate: '1671' }), link({ endDate: '1673' }));
  merge('edge-direction-and-place', link({ directed: false }), link({ place: 'Kassa' }));
  merge('edge-rewire-and-notes', link({ from: 'a' }), link({ notes: '📜' }));
  merge('fields-on-both-record-types', both(born, link({ startDate: '1690' })),
    both(source, link({ place: 'Bécs' })));
  merge('escaped-extension-key', person({ 'a~/b': null, '': false }), born);
  merge('special-property-name', person({ ['__proto__']: { keep: true } }), source);

  add('clear-value-preserve-source', '026', () => {
    const input = request(person({ label: '' }), source);
    check(input, review(input), both(person({ label: '' }), source));
  });
  function withPosition(input, ...sides) {
    const extend = bytes => {
      const value = JSON.parse(bytes);
      value.resources[1].inline.nodes[0].treePosition = { x: 4, y: 5 };
      return Buffer.from(JSON.stringify(value));
    };
    input.base = extend(input.base);
    input.baseSha256 = sha(input.base);
    for (const side of sides) input[side].bytes = extend(input[side].bytes);
    return input;
  }
  add('remove-optional-field', '026', () => {
    const input = withPosition(request(g => {}, source), 'remote');
    check(input, review(input), source);
  });
  add('remove-versus-move', '014', () => {
    const move = person({ treePosition: { x: 7, y: 9 } });
    const input = withPosition(request(born, both(move, source)));
    for (const choice of ['local', 'remote']) {
      const result = review(resolve(input, [nodeChoice('treePosition', choice)]));
      check(input, result, choice === 'local' ? both(born, source) : both(born, source, move));
    }
  });
  add('both-remove-optional-field', '026', () => {
    const input = withPosition(request(born, source));
    check(input, review(input), both(born, source));
  });
  add('conflicting-edge-sources-retain-dates', '014', () => {
    const input = request(link({ source: 'Letter', startDate: '1671' }), link({ source: 'Diary', endDate: '1674' }));
    const result = review(resolve(input, [edgeChoice(['source'], 'remote')]));
    check(input, result, link({ source: 'Diary', startDate: '1671', endDate: '1674' }));
  });
  add('preserve-opaque-decimal-in-edited-node', '026', () => {
    const input = request(born, source);
    const exact = bytes => Buffer.from(bytes.toString().replace('"id":"a"', '"id":"a","x/y~":0.20000000000000001'));
    input.base = exact(input.base);
    input.baseSha256 = sha(input.base);
    for (const side of [input.local, input.remote]) side.bytes = exact(side.bytes);
    const result = review(input);
    assert.deepEqual(result.bytes, exact(request(both(born, source), both(born, source)).remote.bytes));
    studio.parseResearchProjectFile(result.bytes.toString());
  });

  for (const [id, a, b, field] of [
    ['same-field', born, person({ birthDate: '1653' }), 'birthDate'],
    ['atomic-alias-list', person({ alternateNames: ['A'] }), person({ alternateNames: ['B'] }), 'alternateNames'],
    ['atomic-position', person({ treePosition: { x: 2, y: 3 } }), person({ treePosition: { x: 3, y: 2 } }), 'treePosition'],
    ['atomic-gephi', person({ gephi: { rawId: '4' } }), person({ gephi: { temporal: 'T' } }), 'gephi'],
    ['atomic-extension', person({ 'a~/b': { a: 1 } }), person({ 'a~/b': { b: 2 } }), 'a~/b'],
  ]) add(id, '014', () => {
    const input = request(a, b);
    const result = stop(input, 'FIELD_CHOICE_REQUIRED');
    assert.deepEqual(result.conflicts, [{ group: 'nodes', id: 'a', fields: [field], reason: 'edit-edit' }]);
    assert.ok(!JSON.stringify(result).includes('1652-03-17'));
    check(input, review(resolve(input, [nodeChoice(field, 'local')])), a);
  });

  const competing = () => request(
    both(born, person({ notes: 'A', givenName: 'Anna' }), link({ certainty: 'probable', notes: 'B' })),
    both(source, person({ birthDate: '1653', notes: 'C' }), link({ certainty: 'uncertain', place: 'Pest' })));
  const choices = () => [nodeChoice('birthDate', 'local'), nodeChoice('notes', 'remote'),
    edgeChoice(['certainty'], 'local')];
  add('multiple-choices-preserve-independent-fields', '014', () => {
    const input = competing();
    const result = review(resolve(input, choices().reverse()));
    check(input, result, both(born, source, person({ givenName: 'Anna', notes: 'C' }),
      link({ certainty: 'probable', notes: 'B', place: 'Pest' })));
  });
  for (const [id, mutate] of [
    ['missing-field', d => d.choices.pop()],
    ['wrong-field', d => { d.choices[0].fields = ['deathDate']; }],
    ['duplicate-field', d => { d.choices[1] = d.choices[0]; }],
    ['whole-record-override', d => { d.choices[1].fields = []; }],
    ['stale-revision', (d, input) => { input.revision = '3'; }],
    ['other-candidate', (d, input) => { input.local = request(born, source).local; }],
    ['record-review-id', (d, input) => { d.reviewId = reviewGraphConflict({ ...input, decision: undefined }, studio).reviewId; }],
  ]) add(id, '014', () => {
    const input = resolve(competing(), choices());
    mutate(input.decision, input);
    stop(input, 'DECISION_MISMATCH', 'invalid');
  });
  add('retain-current-no-write', '014', () => {
    const input = request(born, person({ birthDate: '1653' }));
    stop(resolve(input, [nodeChoice('birthDate', 'remote')]), 'ALREADY_APPLIED', 'unchanged');
  });
  add('no-invented-edge', '014', () => {
    const input = request(link({ from: 'a', notes: 'A' }), link({ to: 'b', place: 'B' }));
    const result = stop(input, 'FIELD_CHOICE_REQUIRED');
    assert.deepEqual(result.conflicts[0].fields, relation);
    check(input, review(resolve(input, [edgeChoice(relation, 'remote')])), link({ to: 'b', place: 'B', notes: 'A' }));
    stop(resolve(input, [edgeChoice(['to'], 'local')]), 'DECISION_MISMATCH', 'invalid');
  });
  add('delete-edit-and-field-decision', '014', () => {
    const input = request(both(removeEdge('cd'), born), both(link({ place: 'Kassa' }), person({ birthDate: '1653' }), source));
    const result = review(resolve(input, [nodeChoice('birthDate', 'local'), edgeChoice([], 'local')]));
    check(input, result, both(removeEdge('cd'), born, source));
  });
  add('revalidate-endpoint-after-choice', '014', () => {
    const input = request(link({ from: 'a' }), both(removeNode('a'), link({ from: 'b' })));
    stop(resolve(input, [edgeChoice(relation, 'local')]), 'DANGLING_EDGE');
  });
  add('revalidate-cycle-after-choice', '014', () => {
    const input = request(link({ kind: 'parent' }), both(link({ kind: 'teacher' }), addEdge('dc', 'd', 'c')));
    stop(resolve(input, [edgeChoice(relation, 'local')]), 'PARENT_CYCLE');
  });
  add('revalidate-duplicate-relation', '014', () => {
    const input = request(link({ label: 'X' }), both(link({ notes: 'Y' }), g => {
      g.edges.push({ ...g.edges[1], id: 'new', label: 'X' });
    }));
    stop(input, 'DUPLICATE_RELATION');
  });
  add('field-save-reopen-stale-replay', '014', () => {
    const input = request(born, source);
    const dir = mkdtempSync(join(tmpdir(), 'spec-graph-field-'));
    const path = join(dir, 'graph.sqlite');
    let db;
    try {
      db = connect(path, input.base);
      for (const side of ['remote', 'local']) {
        const status = db.write(side, { bytes: input[side].bytes, ifMatch: '1', remoteSha256: input.baseSha256 });
        assert.equal(status, side === 'remote' ? 'written' : 'conflict');
      }
      const result = review(input);
      check(input, result, both(born, source));
      assert.equal(db.write('accepted', result), 'written');
      assert.equal(db.write('replay', result), 'conflict');
      db.close();
      db = connect(path);
      for (const side of ['local', 'remote']) assert.deepEqual(db.retained(side), input[side].bytes);
      assert.equal(db.read().revision, '3');
      assert.deepEqual(studio.parseResearchProjectFile(db.read().bytes.toString()), JSON.parse(result.bytes));
    } finally {
      db?.close();
      rmSync(dir, { recursive: true, force: true });
    }
  });
}
