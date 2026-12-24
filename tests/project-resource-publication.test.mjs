import { compareStudioSourceImpact, checkSourceFingerprint, checkStudioSourceFingerprint, checkCurrentStudioSource, reviewStudioPublication } from '../scripts/review-studio-publication.mjs';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, mkdtempSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import test from 'node:test';
import { profile, reviewProjectResourcePublication, compareReviewedProjectResourcePublication } from '../scripts/review-project-resource-publication.mjs';

const encode = value => Buffer.from(JSON.stringify(value));
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const original = JSON.parse(readFileSync(new URL('../static/examples/research-project/0.1.json', import.meta.url)));
const privateNode = (id, kind, label) => ({
  id, kind, label, givenName: '', familyName: '', sex: 'U', birthDate: '', birthPlace: '',
  deathDate: '', deathPlace: '', notes: 'SYNTHETIC PRIVATE NOTE', source: 'private archival item',
  externalId: 'private external key', alternateNames: ['private alternate name'],
});
const privateEdge = (id, from, to, kind, label, extra = {}) => ({
  id, from, to, kind, label, directed: true, pedigree: 'unspecified', certainty: 'probable',
  startDate: '', endDate: '', place: '', source: 'private archival item',
  notes: 'SYNTHETIC PRIVATE EDGE NOTE', familyId: 'private family key', ...extra,
});
const graphScope = {
  resourceId: 'urn:uuid:47e047d9-e0be-4f27-9309-ef3becb74e37',
  resourceType: 'org.omi.genealogy', schemaVersion: 'omi-research-graph/1', mediaType: 'application/json',
};
const tableScope = {
  resourceId: 'private-table-id', resourceType: 'org.example.result-table',
  schemaVersion: '1', mediaType: 'application/json',
};
function fixture() {
  const project = structuredClone(original);
  Object.assign(project.resources[0].inline, {
    projectId: project.projectId,
    nodes: [
      privateNode('person-private-A', 'person', 'Kiss Ágnes'),
      privateNode('person-private-B', 'person', 'Kiss Márton'),
      privateNode('institution-private-C', 'organization', 'Kollégium'),
      privateNode('person-private-D', 'person', 'Unselected name'),
    ],
    edges: [
      privateEdge('parent-private-1', 'person-private-A', 'person-private-B', 'parent', 'szülő',
        { pedigree: 'adopted', certainty: 'uncertain' }),
      privateEdge('membership-private-2', 'person-private-B', 'institution-private-C', 'membership', 'tagság',
        { certainty: 'documented' }),
      privateEdge('unselected-private-3', 'person-private-A', 'institution-private-C', 'patronage', 'unselected edge'),
      privateEdge('unselected-private-4', 'person-private-D', 'institution-private-C', 'membership', 'unselected endpoint'),
    ],
    imports: [{ id: 'private-import-id', fileName: 'private-file.ged', format: 'gedcom', originalText: 'SYNTHETIC ORIGINAL IMPORT' }],
  });
  project.resources.push({ ...tableScope, inline: {
    columns: [
      { id: 'internal-x', label: 'Távolság', unit: 'm' },
      { id: 'internal-y', label: 'Számított érték', unit: 'kN' },
      { id: 'internal-note', label: 'Private notes', unit: '' },
    ],
    rows: [
      { id: 'internal-r1', values: { 'internal-x': 0, 'internal-y': 6, 'internal-note': 'private cell' } },
      { id: 'internal-r2', values: { 'internal-x': 3, 'internal-y': -6, 'internal-note': 'private cell' } },
      { id: 'internal-r3', values: { 'internal-x': 6, 'internal-y': null, 'internal-note': 'private cell' } },
      { id: 'internal-r4', values: { 'internal-x': 8, 'internal-y': 100, 'internal-note': 'private case' } },
    ],
    sourceCode: 'SYNTHETIC PRIVATE SOURCE CODE',
    runHistory: [{ privateInput: 'SYNTHETIC PRIVATE INPUT' }],
    providerUrl: 'https://storage.invalid/private?token=SYNTHETIC',
  } });
  return project;
}
const graphSelection = () => ({
  kind: 'graph',
  nodes: [
    { id: 'person-private-B', includeLabel: false },
    { id: 'person-private-A', includeLabel: true },
    { id: 'institution-private-C', includeLabel: true },
  ],
  edges: [
    { id: 'membership-private-2', includeLabel: true },
    { id: 'parent-private-1', includeLabel: false },
  ],
});
const tableSelection = () => ({
  kind: 'result-table', columns: ['internal-y', 'internal-x'], rows: ['internal-r2', 'internal-r1', 'internal-r3'],
});
const graphExpected = () => ({
  kind: 'graph',
  nodes: [
    { id: 'n1', kind: 'person' },
    { id: 'n2', kind: 'person', label: 'Kiss Ágnes' },
    { id: 'n3', kind: 'organization', label: 'Kollégium' },
  ],
  edges: [
    { id: 'e1', from: 'n1', to: 'n3', kind: 'membership', directed: true,
      pedigree: 'unspecified', certainty: 'documented', label: 'tagság' },
    { id: 'e2', from: 'n2', to: 'n1', kind: 'parent', directed: true,
      pedigree: 'adopted', certainty: 'uncertain' },
  ],
});
const tableExpected = () => ({
  kind: 'result-table',
  columns: [{ label: 'Számított érték', unit: 'kN' }, { label: 'Távolság', unit: 'm' }],
  rows: [[-6, 3], [6, 0], [null, 6]],
});
function decisionFor(source, output, resource, selection) {
  return {
    profile, projectId: JSON.parse(source).projectId, sourceSha256: hash(source), outputSha256: hash(output),
    audience: 'public', disposition: 'approve', resource: structuredClone(resource), selection: structuredClone(selection),
  };
}
function scenario({ type = 'graph', changeSource = () => {}, changeOutput = () => {}, changeDecision = () => {} } = {}) {
  const source = fixture();
  changeSource(source);
  const output = {
    format: 'omi-public-project-resource', version: '0.1.0',
    projection: type === 'graph' ? graphExpected() : tableExpected(),
  };
  changeOutput(output);
  const a = encode(source);
  const b = encode(output);
  const decision = decisionFor(a, b, type === 'graph' ? graphScope : tableScope,
    type === 'graph' ? graphSelection() : tableSelection());
  changeDecision(decision);
  return [a, b, encode(decision)];
}
const evaluate = options => reviewProjectResourcePublication(...scenario(options));
const rejected = (options, code) => assert.deepEqual(evaluate(options), { outcome: 'invalid', code });
const graph = project => project.resources[0].inline;
const table = project => project.resources[2].inline;

test('REQ-PRJ-021/022: a reviewed graph slice is separate, retains semantics and uses local identifiers', () => {
  const inputs = scenario();
  const copies = inputs.map(bytes => Buffer.from(bytes));
  assert.deepEqual(reviewProjectResourcePublication(...inputs), { outcome: 'valid-within-scope', code: 'MATCH' });
  assert.deepEqual(inputs, copies);
  assert.deepEqual(JSON.parse(inputs[1]).projection, graphExpected());
  for (const hidden of ['person-private', 'membership-private', 'urn:uuid:', 'Kiss Márton', 'Unselected name',
    'SYNTHETIC', 'private archival item', 'private family key', 'unselected edge', 'szülő'])
    assert.ok(!inputs[1].includes(hidden), hidden);
});

test('REQ-PRJ-021/022: select result rows and columns, retain exact values and units, omit inputs and history', () => {
  const inputs = scenario({ type: 'table' });
  assert.equal(reviewProjectResourcePublication(...inputs).code, 'MATCH');
  assert.deepEqual(JSON.parse(inputs[1]).projection, tableExpected());
  for (const hidden of ['internal-', 'private-table-id', 'private cell', 'private case',
    'SYNTHETIC', 'sourceCode', 'runHistory', 'providerUrl', 'Private notes'])
    assert.ok(!inputs[1].includes(hidden), hidden);
});

test('REQ-PRJ-021: approval is explicit and bound to the current source, exact output, and audience', () => {
  for (const disposition of ['reject', 'defer', 'pending', null]) {
    rejected({ changeDecision: d => d.disposition = disposition }, 'PUBLICATION_NOT_APPROVED');
  }
  rejected({ changeDecision: d => d.audience = 'institution' }, 'PUBLICATION_NOT_APPROVED');
  rejected({ changeDecision: d => delete d.disposition }, 'INVALID_DECISION');
  rejected({ changeDecision: d => d.projectId = 'different private project' }, 'STALE_OR_DIFFERENT_SOURCE');
  for (const type of ['graph', 'table']) {
    const [source, output, approval] = scenario({ type });
    const updated = JSON.parse(source);
    updated.resources[1].inline.unrecognized.push('new private value');
    assert.equal(reviewProjectResourcePublication(encode(updated), output, approval).code, 'STALE_OR_DIFFERENT_SOURCE');
    assert.equal(reviewProjectResourcePublication(source, Buffer.concat([output, Buffer.from('\n')]), approval).code,
      'OUTPUT_DIGEST_MISMATCH');
  }
});

test('REQ-PRJ-025/021: the resource ID, type, schema version, and media type must all match', () => {
  for (const key of Object.keys(graphScope))
    rejected({ changeDecision: d => d.resource[key] = 'other' }, 'RESOURCE_MISMATCH');
  rejected({ changeDecision: d => d.resource.title = 'Synthetic Ő project' }, 'INVALID_RESOURCE_SELECTION');
  rejected({ changeDecision: d => d.selection.kind = 'result-table' }, 'UNSUPPORTED_RESOURCE');
  rejected({ changeDecision: d => {
    d.resource = { resourceId: original.resources[1].resourceId, resourceType: 'org.example.future',
      schemaVersion: '2', mediaType: 'application/json' };
  } }, 'UNSUPPORTED_RESOURCE');
});

test('REQ-PRJ-022: graph record identity is explicit, never a label or implicit endpoint', () => {
  rejected({ changeDecision: d => d.selection.nodes[0].id = 'Kiss Márton' }, 'SOURCE_RECORD_MISSING');
  rejected({ changeDecision: d => d.selection.edges[0].id = 'tagság' }, 'SOURCE_RECORD_MISSING');
  rejected({ changeDecision: d => d.selection.nodes.pop() }, 'UNAPPROVED_ENDPOINT');
  rejected({ changeDecision: d => d.selection.edges.push({ id: 'unselected-private-4', includeLabel: false }) },
    'UNAPPROVED_ENDPOINT');
  rejected({ changeDecision: d => d.selection.nodes.push(d.selection.nodes[0]) }, 'UNSUPPORTED_SELECTION');
  rejected({ changeDecision: d => d.selection.edges.push(d.selection.edges[0]) }, 'UNSUPPORTED_SELECTION');
  rejected({ changeDecision: d => delete d.selection.nodes[0].includeLabel }, 'UNSUPPORTED_SELECTION');
});

test('REQ-PRJ-022: no unapproved node, edge, label, source ID, or private value in the output', () => {
  for (const changeOutput of [
    o => o.projection.nodes[0].label = 'Kiss Márton',
    o => o.projection.nodes[0].id = 'person-private-B',
    o => o.projection.nodes[0].notes = 'SYNTHETIC PRIVATE NOTE',
    o => o.projection.nodes.push({ id: 'n4', kind: 'person' }),
    o => o.projection.edges.push({ id: 'e3', from: 'n2', to: 'n3', kind: 'patronage' }),
    o => o.projection.edges[1].label = 'szülő',
    o => o.projection.edges[0].source = 'private archival item',
    o => o.projection.imports = ['SYNTHETIC ORIGINAL IMPORT'],
    o => o.projectId = original.projectId,
  ]) rejected({ changeOutput }, 'PROJECTION_MISMATCH');
});

test('REQ-PRJ-022: relationship direction, endpoint, pedigree and uncertainty survive the slice faithfully', () => {
  for (const changeOutput of [
    o => o.projection.edges[1].directed = false,
    o => o.projection.edges[1].pedigree = 'birth',
    o => o.projection.edges[1].certainty = 'documented',
    o => o.projection.edges[1].to = 'n3',
    o => o.projection.edges[1].kind = 'other',
    o => o.projection.nodes[1].kind = 'place',
    o => o.projection.edges.reverse(),
  ]) rejected({ changeOutput }, 'PROJECTION_MISMATCH');
});

test('REQ-PRJ-022: a graph with no selected edges does not disclose implicit relationships', () => {
  assert.equal(evaluate({
    changeDecision: d => d.selection.edges = [],
    changeOutput: o => o.projection.edges = [],
  }).code, 'MATCH');
  rejected({ changeDecision: d => d.selection.edges = [] }, 'PROJECTION_MISMATCH');
});

test('REQ-PRJ-021: ambiguous node/edge identity, invalid endpoint and parent cycle fail closed', () => {
  for (const changeSource of [
    p => graph(p).nodes.push(graph(p).nodes[0]),
    p => graph(p).edges.push(graph(p).edges[0]),
    p => graph(p).edges[0].to = 'missing',
    p => graph(p).edges[0].directed = false,
    p => graph(p).edges[0].certainty = 'certain',
    p => graph(p).nodes[0].kind = 'organization',
    p => graph(p).edges.push(privateEdge('cycle', 'person-private-B', 'person-private-A', 'parent', 'cycle')),
    p => graph(p).projectId = 'other',
  ]) rejected({ changeSource }, 'INVALID_GRAPH_SOURCE');
});

test('REQ-PRJ-022: labels are opt-in and selected recognizable URL forms are refused', () => {
  const changeSource = p => graph(p).nodes[0].label = 'https://storage.invalid/private?token=SYNTHETIC';
  rejected({ changeSource }, 'UNSUPPORTED_PUBLIC_VALUE');
  assert.equal(evaluate({ changeSource,
    changeDecision: d => d.selection.nodes[1].includeLabel = false,
    changeOutput: o => delete o.projection.nodes[1].label,
  }).code, 'MATCH');
  rejected({ changeSource: p => graph(p).edges[1].label = '//storage.invalid/private' }, 'UNSUPPORTED_PUBLIC_VALUE');
});

test('REQ-PRJ-022: table selection cannot use names, indices, missing, or repeated rows and columns', () => {
  for (const changeDecision of [
    d => d.selection.columns = ['Számított érték'],
    d => d.selection.rows = ['0'],
  ]) rejected({ type: 'table', changeDecision }, 'SOURCE_RECORD_MISSING');
  for (const changeDecision of [
    d => d.selection.columns.push(d.selection.columns[0]),
    d => d.selection.rows.push(d.selection.rows[0]),
    d => d.selection.columns = [],
    d => d.selection.rows = [],
    d => d.selection.rows = [0],
  ]) rejected({ type: 'table', changeDecision }, 'UNSUPPORTED_SELECTION');
});

test('REQ-PRJ-022: preserve table units, order, null, numeric types and every explicit selected cell', () => {
  for (const changeOutput of [
    o => o.projection.columns[0].unit = 'N',
    o => o.projection.columns[0].label = 'other',
    o => o.projection.columns.reverse(),
    o => o.projection.rows.reverse(),
    o => o.projection.rows[0][0] = 6,
    o => o.projection.rows[1][0] = '6',
    o => o.projection.rows[2][0] = 0,
    o => o.projection.rows.push([100, 8]),
    o => o.projection.rows[1].push('private cell'),
    o => o.projection.rows[0].pop(),
    o => o.projection.sourceCode = 'SYNTHETIC PRIVATE SOURCE CODE',
    o => o.projection.columns[0].id = 'internal-y',
  ]) rejected({ type: 'table', changeOutput }, 'PROJECTION_MISMATCH');
});

test('REQ-PRJ-022: duplicate table row/column identities and missing selected cells fail', () => {
  rejected({ type: 'table', changeSource: p => table(p).rows.push(table(p).rows[0]) }, 'INVALID_TABLE_SOURCE');
  rejected({ type: 'table', changeSource: p => table(p).columns.push(table(p).columns[0]) }, 'INVALID_TABLE_SOURCE');
  rejected({ type: 'table', changeSource: p => delete table(p).rows[0].values['internal-y'] }, 'SOURCE_CELL_MISSING');
  rejected({ type: 'table', changeSource: p => table(p).rows[0].values = [] }, 'INVALID_TABLE_SOURCE');
});

test('REQ-PRJ-022: reject nested objects, recognizable URLs and overlong public table cells', () => {
  for (const value of [
    { private: 'SYNTHETIC' }, ['private'], 'mailto:private@example.invalid',
    'www.storage.invalid/private', 'https://storage.invalid/?token=SYNTHETIC', 'x'.repeat(501),
  ]) rejected({ type: 'table', changeSource: p => table(p).rows[0].values['internal-y'] = value },
    'UNSUPPORTED_PUBLIC_VALUE');
  rejected({ type: 'table', changeSource: p => table(p).columns[1].unit = 'file:///private' },
    'UNSUPPORTED_PUBLIC_VALUE');
});

test('REQ-PRJ-021: corrupted, unsupported or external-member projects cannot establish a public result', () => {
  rejected({ changeSource: p => p.resources.push(p.resources[0]) }, 'DUPLICATE_RESOURCE_ID');
  rejected({ changeSource: p => delete p.createdAt }, 'ENVELOPE_SCHEMA_INVALID');
  assert.deepEqual(evaluate({ changeSource: p => p.version = '9.0.0' }),
    { outcome: 'indeterminate', code: 'UNSUPPORTED_VERSION' });
  assert.deepEqual(evaluate({ changeSource: p => {
    delete p.resources[1].inline;
    Object.assign(p.resources[1], { path: 'resources/private.txt', sizeBytes: 0, sha256: '0'.repeat(64) });
  } }), { outcome: 'indeterminate', code: 'MEMBER_UNAVAILABLE' });
});

test('REQ-PRJ-021: invalid JSON, duplicate keys, invalid UTF-8, unavailable and oversized bytes do not pass', () => {
  const inputs = scenario();
  for (const index of [0, 1, 2]) {
    for (const bytes of [Buffer.from('{"id":"a","id":"b"}'), Buffer.from([0xff]), Buffer.from('{')]) {
      const bad = inputs.slice();
      bad[index] = bytes;
      assert.equal(reviewProjectResourcePublication(...bad).outcome, 'invalid');
    }
    const missing = inputs.slice();
    missing[index] = null;
    assert.equal(reviewProjectResourcePublication(...missing).code, 'MISSING_INPUT');
    const tooLarge = inputs.slice();
    tooLarge[index] = Buffer.alloc([8 * 1024 * 1024 + 1, 256 * 1024 + 1, 128 * 1024 + 1][index]);
    assert.deepEqual(reviewProjectResourcePublication(...tooLarge), { outcome: 'indeterminate', code: 'RESOURCE_LIMIT' });
  }
});

test('REQ-PRJ-022: numeric token fidelity rejects values lost to binary floating-point rounding', () => {
  const [a, b] = scenario({ type: 'table' });
  const aExact = Buffer.from(a.toString().replace('"internal-y":6,', '"internal-y":6.00000000000000001,'));
  const bExact = Buffer.from(b.toString().replace('[6,0]', '[6.00000000000000001,0]'));
  assert.notDeepEqual(a, aExact);
  assert.notDeepEqual(b, bExact);
  assert.deepEqual(JSON.parse(a), JSON.parse(aExact));
  assert.deepEqual(JSON.parse(b), JSON.parse(bExact));
  for (const [source, output] of [[aExact, b], [a, bExact]]) {
    const approval = encode(decisionFor(source, output, tableScope, tableSelection()));
    assert.equal(reviewProjectResourcePublication(source, output, approval).code, 'NUMERIC_LEXEME_MISMATCH');
  }
  const exactApproval = encode(decisionFor(aExact, bExact, tableScope, tableSelection()));
  assert.equal(reviewProjectResourcePublication(aExact, bExact, exactApproval).code, 'MATCH');

  const source = Buffer.from(a.toString().replace('"internal-y":6,', '"internal-y":6e0,'));
  const approval = encode(decisionFor(source, b, tableScope, tableSelection()));
  assert.equal(reviewProjectResourcePublication(source, b, approval).code, 'NUMERIC_LEXEME_MISMATCH');
});

test('REQ-PRJ-022: numeric bindings use escaped exact column IDs, not ambiguous JSON paths', () => {
  const [a, b] = scenario({ type: 'table' });
  const source = Buffer.from(a.toString().replaceAll('internal-y', 'column/~y'));
  const selection = tableSelection();
  selection.columns[0] = 'column/~y';
  assert.equal(reviewProjectResourcePublication(source, b, encode(decisionFor(source, b, tableScope, selection))).code,
    'MATCH');
  const altered = Buffer.from(b.toString().replace('[6,0]', '[6.00000000000000001,0]'));
  assert.equal(reviewProjectResourcePublication(source, altered,
    encode(decisionFor(source, altered, tableScope, selection))).code, 'NUMERIC_LEXEME_MISMATCH');
});

test('SPEC-360: the Studio wrapper delegates both graph and table projections to independent checks', () => {
  for (const type of ['graph', 'table']) {
    function verify(options) {
      const [source, output, decision] = scenario({ type, ...options });
      const evidence = encode({ format: 'omi-private-publication-review', version: '0.1.0',
        sourceText: source.toString(), decisionText: decision.toString() });
      return reviewStudioPublication(output, evidence);
    }
    assert.deepEqual(verify({}), { outcome: 'valid-within-scope', code: 'MATCH' });
    // The scenario recomputes the digest after injecting data. A hash-only
    // verifier would incorrectly accept this unreviewed content.
    assert.equal(verify({ changeOutput: output => { output.projection.private = 'SYNTHETIC'; } }).code, 'PROJECTION_MISMATCH');
    assert.equal(verify({ changeDecision: d => { d.audience = 'internal'; } }).code, 'PUBLICATION_NOT_APPROVED');
  }
});

function codeChart(type, change = () => {}, compare = undefined) {
  const scope = { ...tableScope, resourceType: 'org.example.result-chart' };
  const selection = { kind: 'result-table', columns: ['label', 'x'], rows: ['r1', 'r2'] };
  if (type === 'scatter') selection.columns.push('y');
  const data = { chartType: type,
    columns: ['label', 'x', 'y'].map(id => ({ id, label: id.toUpperCase(), unit: '' })),
    rows: [
      { id: 'r1', values: { label: 'A', x: '1,25', y: '3' } },
      { id: 'r2', values: { label: 'B', x: '2', y: '4' } },
      { id: 'r3', values: { label: 'private label', x: '7', y: '8' } },
    ],
  };
  const projection = { kind: 'result-chart', chartType: type,
    columns: selection.columns.map(id => ({ label: id.toUpperCase(), unit: '' })),
    rows: type === 'scatter' ? [['A', '1,25', '3'], ['B', '2', '4']] : [['A', '1,25'], ['B', '2']] };
  change(data, projection, selection);
  const source = encode({ ...original, resources: [{ ...scope, inline: data }] });
  const output = encode({ format: 'omi-public-project-resource', version: '0.1.0', projection });
  const decision = encode(decisionFor(source, output, scope, selection));
  const evidence = encode({ format: 'omi-private-publication-review', version: '0.1.0',
    sourceText: source.toString(), decisionText: decision.toString() });
  return compare ? compare(output, evidence) : reviewStudioPublication(output, evidence);
}

test('SPEC-360: reviewed charts preserve selected cell strings, type, labels and axes', () => {
  for (const type of ['bar', 'horizontal-bar', 'stacked-bar', 'stacked-100', 'line', 'area', 'pie', 'donut', 'scatter', 'radar'])
    assert.deepEqual(codeChart(type), { outcome: 'valid-within-scope', code: 'MATCH' });
  // Recomputed digests cannot authorize changed semantics or extra data.
  for (const alter of [
    p => { p.chartType = 'bar'; }, p => { p.rows[0][1] = '1.25'; },
    p => { p.rows[0][0] = 'private label'; }, p => { p.source = 'private program'; },
    p => { p.kind = 'result-table'; }, p => { p.rows.reverse(); },
  ]) assert.equal(codeChart('line', (_, p) => alter(p)).code, 'PROJECTION_MISMATCH');
});

test('SPEC-360: unsupported series, reordering and invalid sectors fail independently of the digest', () => {
  assert.equal(codeChart('unknown').code, 'INVALID_CHART_SELECTION');
  assert.equal(codeChart('line', (_, p, s) => { s.rows.reverse(); p.rows.reverse(); }).code, 'INVALID_CHART_SELECTION');
  assert.equal(codeChart('line', (_, p, s) => { s.columns.shift(); }).code, 'INVALID_CHART_SELECTION');
  assert.equal(codeChart('scatter', (_, p, s) => { s.columns.pop(); }).code, 'INVALID_CHART_DIMENSIONS');
  for (const bad of ['', 'NaN', '1e999', '-1', '0', null, false]) {
    const checked = codeChart('donut', (data, p) => {
      for (let i = 0; i < 2; i++) data.rows[i].values.x = p.rows[i][1] = bad;
    });
    assert.equal(checked.code, 'INVALID_CHART_VALUE');
  }
});

test('REQ-PRJ-021/022: composite-key comparison separates changed public rows from positional changes', () => {
  const source = fixture();
  const resource = table(source);
  resource.columns = [{id:'site',label:'Site',unit:''},{id:'year',label:'Year',unit:''},{id:'count',label:'Count',unit:''},{id:'private',label:'Private',unit:''}];
  resource.rows = [
    {id:'a',values:{site:'A',year:2025,count:2,private:'WITHHELD'}},
    {id:'b',values:{site:'A',year:2026,count:3,private:'WITHHELD'}},
    {id:'c',values:{site:'B',year:2025,count:5,private:'WITHHELD'}},
  ];
  const selection = {kind:'result-table', columns:['site','year','count'], rows:['a','b','c']};
  const sourceBytes = encode(source);
  const approved = {format:'omi-public-project-resource',version:'0.1.0',projection:{
    kind:'result-table',columns:resource.columns.slice(0,3).map(({label,unit})=>({label,unit})),rows:[['A',2025,2],['A',2026,3],['B',2025,5]]}};
  const approvedBytes = encode(approved);
  const decision = encode(decisionFor(sourceBytes, approvedBytes, tableScope, selection));
  assert.equal(reviewProjectResourcePublication(sourceBytes, approvedBytes, decision).code,'MATCH');
  const candidate = structuredClone(approved);
  candidate.projection.rows = [['B',2025,8],['A',2025,2],['C',2026,1]];
  const compare = (data, keys=[0,1], baseline=approvedBytes) =>
    compareReviewedProjectResourcePublication(sourceBytes, baseline, decision, encode(data), keys);
  assert.deepEqual(compare(candidate), {outcome:'compared-within-scope',code:'PUBLIC_ROW_COMPARISON',exactBytes:false,
    approvalGranted:false,added:[2],removed:[1],reordered:[{before:0,after:1},{before:2,after:0}],modified:[{before:2,after:0,columns:[2]}]});
  const parity = JSON.parse(readFileSync(new URL('./project-publication/public-row-comparison.json', import.meta.url), 'utf8'));
  assert.deepEqual(approved.projection, parity.approved);
  for (const sample of parity.cases) {
    const bytes = Buffer.from(approvedBytes.toString().replace(JSON.stringify(parity.approved.rows), sample.rows));
    const compared = compareReviewedProjectResourcePublication(sourceBytes, approvedBytes, decision, bytes, parity.keyColumns);
    assert.deepEqual(compared, {outcome:'compared-within-scope',code:'PUBLIC_ROW_COMPARISON',exactBytes:false,
      approvalGranted:false,added:sample.added,removed:sample.removed,reordered:sample.reordered,modified:sample.modified},sample.name);
  }
  assert.equal(compare(approved).exactBytes,true);
  assert.equal(compare(approved).approvalGranted,false);
  assert.equal(compare(candidate,[0]).code,'AMBIGUOUS_OR_EMPTY_KEY');
  candidate.projection.rows.push(['A',2025,10]);
  assert.equal(compare(candidate).code,'AMBIGUOUS_OR_EMPTY_KEY');
  candidate.projection.rows.pop();
  candidate.projection.rows[0][0]=null;
  assert.equal(compare(candidate).code,'AMBIGUOUS_OR_EMPTY_KEY');
  candidate.projection.rows[0][0]='B';
  candidate.projection.private='WITHHELD';
  const refused = compare(candidate);
  assert.equal(refused.code,'INCOMPATIBLE_PUBLIC_PROJECTION');
  assert.ok(!JSON.stringify(refused).includes('WITHHELD'));
  assert.equal(compare(approved,[0,1],Buffer.concat([approvedBytes,Buffer.from('\n')])).code,'BASELINE_NOT_VERIFIED');
  assert.equal(compare(approved,[0,0]).code,'INVALID_KEY_COLUMNS');
  const alteredNumbers = Buffer.from(approvedBytes.toString().replace('["A",2025,2]', '["A",2025,2.00000000000000001]'));
  const lexical = compareReviewedProjectResourcePublication(sourceBytes,approvedBytes,decision,alteredNumbers,[0,1]);
  assert.deepEqual(lexical.modified,[{before:0,after:0,columns:[2]}]);
  const evidence = encode({format:'omi-private-publication-review',version:'0.1.0',
    sourceText:sourceBytes.toString(),decisionText:decision.toString()});
  const dir = mkdtempSync(join(tmpdir(),'omi-pub-comparison-'));
  try {
    const files = ['approved.json','private.json','candidate.json'].map(name=>join(dir,name));
    [approvedBytes,evidence,alteredNumbers].forEach((bytes,i)=>writeFileSync(files[i],bytes));
    const cli = spawnSync(process.execPath,[fileURLToPath(new URL('../scripts/review-studio-publication.mjs',import.meta.url)),
      '--compare',...files,'0,1'],{encoding:'utf8'});
    assert.equal(cli.status,0,cli.stderr);
    assert.deepEqual(JSON.parse(cli.stdout),lexical);
    assert.ok(!cli.stdout.includes('WITHHELD'));
    assert.deepEqual(files.map(f=>readFileSync(f)),[approvedBytes,evidence,alteredNumbers]);
  } finally { rmSync(dir,{recursive:true,force:true}); }
});

test('SPEC-360: compare chart rows without converting decimal strings or granting approval', () => {
  codeChart('line', () => {}, (approved, evidence) => {
    const file = JSON.parse(approved);
    file.projection.rows = [['B','2'],['A','1.25']];
    const difference = reviewStudioPublication(approved,evidence,encode(file),[0]);
    assert.deepEqual(difference.reordered,[{before:0,after:1},{before:1,after:0}]);
    assert.deepEqual(difference.modified,[{before:0,after:1,columns:[1]}]);
    assert.equal(difference.approvalGranted,false);
    file.projection.chartType = 'bar';
    assert.equal(reviewStudioPublication(approved,evidence,encode(file),[0]).code,'INCOMPATIBLE_PUBLIC_PROJECTION');
  });
});

const studioPairs = JSON.parse(readFileSync(new URL('./project-publication/studio-publication-pairs.json', import.meta.url), 'utf8'));

test('REQ-PRJ-021/022: verify exact Studio export pairs independently and refuse altered or crossed files', () => {
  assert.deepEqual(studioPairs.map(pair => pair.name), ['metadata', 'graph', 'mechanics', 'table', 'line', 'scatter', 'pie', 'donut']);
  assert.equal(hash(encode(studioPairs)), '373c6a5728a17ec28574b4fc3b8204bacab2c5f4f3f32dc76554869bb0027f94');
  for (const [i, pair] of studioPairs.entries()) {
    const output = Buffer.from(pair.output), evidence = Buffer.from(pair.evidence);
    assert.deepEqual(reviewStudioPublication(output, evidence), { outcome: 'valid-within-scope', code: 'MATCH' }, pair.name);
    assert.doesNotMatch(pair.output, /WITHHELD|synthetic-|sourceSha256/);
    assert.equal(reviewStudioPublication(Buffer.from(pair.output + ' '), evidence).code, 'OUTPUT_DIGEST_MISMATCH');
    const other = studioPairs[(i + 1) % studioPairs.length];
    assert.equal(reviewStudioPublication(output, Buffer.from(other.evidence)).code, 'OUTPUT_DIGEST_MISMATCH');
    const stale = JSON.parse(pair.evidence);
    stale.sourceText += ' ';
    assert.equal(reviewStudioPublication(output, encode(stale)).code, 'STALE_OR_DIFFERENT_SOURCE');
  }
});

test('SPEC-360: compare only plottable candidate rows against the actual Studio chart pairs', () => {
  const cases = JSON.parse(readFileSync(new URL('./project-publication/public-chart-comparison.json', import.meta.url), 'utf8'));
  for (const sample of cases) {
    const pair = studioPairs.find(item => item.name === sample.chart);
    const file = JSON.parse(pair.output);
    file.projection.rows = sample.rows;
    const result = reviewStudioPublication(Buffer.from(pair.output), Buffer.from(pair.evidence), encode(file), [0]);
    if (sample.code) {
      assert.deepEqual(result, { outcome: 'invalid', code: sample.code });
    } else {
      assert.equal(result.code, 'PUBLIC_ROW_COMPARISON');
      assert.equal(result.approvalGranted, false);
    }
    assert.doesNotMatch(JSON.stringify(result), /UNTRUSTED|WITHHELD/);
  }
  const pair = studioPairs.find(item => item.name === 'line');
  assert.deepEqual(reviewStudioPublication(Buffer.from(pair.output), Buffer.from(pair.evidence), encode(null), [0]),
    { outcome: 'invalid', code: 'INCOMPATIBLE_PUBLIC_PROJECTION' });
});

test('SPEC-360: shared public graph and metadata cases use original Studio bytes and fixed categories', () => {
  const cases = JSON.parse(readFileSync(new URL('./project-publication/public-record-comparison.json', import.meta.url), 'utf8'));
  for (const kind of ['graph', 'metadata']) {
    const pair = studioPairs.find(item => item.name === kind);
    const approved = Buffer.from(pair.output), evidence = Buffer.from(pair.evidence);
    const compare = candidate => reviewStudioPublication(approved, evidence, candidate);
    const code = kind === 'graph' ? 'PUBLIC_GRAPH_COMPARISON' : 'PUBLIC_METADATA_COMPARISON';
    for (const { value, changes } of cases[kind]) {
      const file = JSON.parse(pair.output);
      file[kind === 'metadata' ? 'metadata' : 'projection'] = value;
      const report = compare(encode(file));
      if (changes) assert.deepEqual(report, {
        outcome: 'compared-within-scope', code, exactBytes: false, approvalGranted: false, ...changes,
      });
      else assert.equal(report.outcome, 'invalid');
      assert.doesNotMatch(JSON.stringify(report), /UNTRUSTED|privateField|private-id|WITHHELD/);
    }
    const identical = compare(approved);
    assert.equal(identical.code, code);
    assert.equal(identical.approvalGranted, false);
    assert.equal(identical.exactBytes, true);
    assert.deepEqual(compare(Buffer.from(pair.output + ' ')), { ...identical, exactBytes: false });
    assert.equal(reviewStudioPublication(Buffer.from(pair.output + ' '), evidence, approved).code, 'BASELINE_NOT_VERIFIED');
    const changed = JSON.parse(pair.evidence);
    changed.sourceText += ' ';
    assert.equal(reviewStudioPublication(approved, encode(changed), approved).code, 'BASELINE_NOT_VERIFIED');
    assert.equal(compare(Buffer.alloc((kind === 'metadata' ? 64 : 256) * 1024 + 1)).code, 'CANDIDATE_RESOURCE_LIMIT');
    const envelope = JSON.parse(pair.output);
    for (const bad of [encode({ ...envelope, version: '0.2.0' }), encode({ ...envelope, notes: 1 })])
      assert.deepEqual(compare(bad), { outcome: 'invalid', code: 'INCOMPATIBLE_PUBLIC_PROJECTION' });
    // Duplicate member names cannot be represented by a JavaScript object.
    const duplicate = '{"vers\\u0069on":"0.1.0",' + JSON.stringify(envelope).slice(1);
    for (const bad of [Buffer.from([255]), Buffer.from(duplicate)])
      assert.deepEqual(compare(bad), { outcome: 'invalid', code: 'INVALID_CANDIDATE' });
    assert.equal(compare(encode(null)).code, 'INCOMPATIBLE_PUBLIC_PROJECTION');
  }
});

test('SPEC-360: graph comparison separates label exposure, changed relationships and count differences', () => {
  const [source, approved, decision] = scenario();
  const evidence = encode({ format: 'omi-private-publication-review', version: '0.1.0',
    sourceText: source.toString(), decisionText: decision.toString() });
  const file = JSON.parse(approved);
  const { nodes, edges } = file.projection;
  const compare = () => reviewStudioPublication(approved, evidence, encode(file));
  nodes[0].label = 'UNTRUSTED';
  delete nodes[1].label;
  nodes[2].label = 'WITHHELD';
  Object.assign(edges[0], { kind: 'other', directed: false });
  delete edges[0].label;
  Object.assign(edges[1], { from: 'n1', to: 'n2', pedigree: 'birth', certainty: 'probable', label: 'UNTRUSTED' });
  assert.deepEqual(compare(), { outcome: 'compared-within-scope', code: 'PUBLIC_GRAPH_COMPARISON',
    exactBytes: false, approvalGranted: false,
    nodes: { before: 3, after: 3, changed: 3, positions: [
      { position: 0, fields: ['labelAdded'] }, { position: 1, fields: ['labelRemoved'] }, { position: 2, fields: ['labelChanged'] }] },
    edges: { before: 2, after: 2, changed: 2, positions: [
      { position: 0, fields: ['kind', 'directed', 'labelRemoved'] },
      { position: 1, fields: ['from', 'to', 'pedigree', 'certainty', 'labelAdded'] }] },
  });
  edges.pop();
  assert.equal(compare().edges.after, 1);
  edges[0].id = 'e2';
  assert.equal(compare().code, 'INCOMPATIBLE_PUBLIC_PROJECTION');
  edges[0].id = 'e1';
  edges[0].to = edges[0].from;
  assert.equal(compare().code, 'INCOMPATIBLE_PUBLIC_PROJECTION');
  file.projection.nodes = Array.from({ length: 1001 }, (_, i) => ({ id: 'n' + (i + 1), kind: 'person' }));
  file.projection.edges = [];
  assert.equal(compare().code, 'INCOMPATIBLE_PUBLIC_PROJECTION');
});

test('SPEC-360: keyless CLI compares graphs and metadata without logging values or rewriting either file', () => {
  const dir = mkdtempSync(join(tmpdir(), 'omi-public-records-'));
  try {
    const files = ['approved.json', 'private.json', 'candidate.json'].map(name => join(dir, name));
    const cli = fileURLToPath(new URL('../scripts/review-studio-publication.mjs', import.meta.url));
    for (const name of ['graph', 'metadata']) {
      const pair = studioPairs.find(item => item.name === name);
      const file = JSON.parse(pair.output);
      if (name === 'graph') file.projection.nodes[0].label = 'UNTRUSTED';
      else file.metadata.title = 'UNTRUSTED';
      const inputs = [Buffer.from(pair.output), Buffer.from(pair.evidence), encode(file)];
      inputs.forEach((value, i) => writeFileSync(files[i], value));
      const result = spawnSync(process.execPath, [cli, '--compare', ...files], { encoding: 'utf8' });
      assert.equal(result.status, 0, result.stderr);
      assert.deepEqual(JSON.parse(result.stdout), reviewStudioPublication(...inputs));
      assert.doesNotMatch(result.stdout, /UNTRUSTED|WITHHELD|synthetic-|sourceSha256/);
      assert.deepEqual(files.map(file => readFileSync(file)), inputs);
    }
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('SPEC-360: count all graph changes while limiting details to ten positions per list', () => {
  const count = 15;
  const [source, approved, decision] = scenario({
    changeSource(project) {
      const graph = project.resources[0].inline;
      graph.nodes = Array.from({ length: count }, (_, i) => privateNode('person-' + i, 'person', 'WITHHELD'));
      graph.edges = graph.nodes.slice(1).map((node, i) => privateEdge('link-' + i, 'person-0', node.id, 'parent', 'WITHHELD'));
    },
    changeOutput(file) {
      file.projection.nodes = Array.from({ length: count }, (_, i) => ({ id: 'n' + (i + 1), kind: 'person' }));
      file.projection.edges = file.projection.nodes.slice(1).map((node, i) => ({
        id: 'e' + (i + 1), from: 'n1', to: node.id, kind: 'parent', directed: true, pedigree: 'unspecified', certainty: 'probable',
      }));
    },
    changeDecision(record) {
      const choices = (prefix, length) => Array.from({ length }, (_, i) => ({ id: prefix + i, includeLabel: false }));
      record.selection = { kind: 'graph', nodes: choices('person-', count), edges: choices('link-', count - 1) };
    },
  });
  const evidence = encode({ format: 'omi-private-publication-review', version: '0.1.0',
    sourceText: source.toString(), decisionText: decision.toString() });
  const file = JSON.parse(approved);
  for (const entry of [...file.projection.nodes, ...file.projection.edges]) entry.label = 'UNTRUSTED';
  const report = reviewStudioPublication(approved, evidence, encode(file));
  assert.equal(report.code, 'PUBLIC_GRAPH_COMPARISON');
  assert.equal(report.nodes.changed, count);
  assert.equal(report.edges.changed, count - 1);
  for (const group of [report.nodes, report.edges]) {
    assert.equal(group.positions.length, 10);
    assert.deepEqual(group.positions[9], { position: 9, fields: ['labelAdded'] });
  }
  assert.doesNotMatch(JSON.stringify(report), /UNTRUSTED|WITHHELD|person-|link-/);
});

test('SPEC-360: a current source check independently verifies all eight pairs and never restores approval', () => {
  for (const { name, output, evidence } of studioPairs) {
    const publicFile = Buffer.from(output), privateFile = Buffer.from(evidence);
    const { sourceText, decisionText } = JSON.parse(evidence);
    const current = Buffer.from(sourceText);
    const match = checkCurrentStudioSource(publicFile, privateFile, new Uint8Array(current));
    assert.deepEqual(match, { outcome: 'valid-within-scope', code: 'CURRENT_SOURCE_MATCH', approvalGranted: false }, name);
    const different = Buffer.from(current);
    different[different.length - 1] = 32;
    for (const candidate of [different, Buffer.alloc(0), Buffer.from(sourceText + '\n'), Buffer.from('\ufeff' + sourceText),
      encode(JSON.parse(sourceText)), Buffer.from([255]), privateFile, publicFile])
      assert.deepEqual(checkCurrentStudioSource(publicFile, privateFile, candidate),
        { outcome: 'invalid', code: 'CURRENT_SOURCE_MISMATCH' }, name);
    const rejected = encode({ ...JSON.parse(evidence), decisionText: JSON.stringify({ ...JSON.parse(decisionText), disposition: 'reject' }) });
    assert.equal(checkCurrentStudioSource(publicFile, rejected, current).code, 'PUBLICATION_NOT_APPROVED');
    assert.equal(checkCurrentStudioSource(Buffer.from(output + ' '), privateFile, current).code, 'OUTPUT_DIGEST_MISMATCH');
    assert.equal(checkCurrentStudioSource(publicFile, privateFile).code, 'MISSING_CURRENT_SOURCE');
    assert.equal(checkCurrentStudioSource(publicFile, privateFile, Buffer.alloc(8 * 1024 * 1024 + 1)).code, 'RESOURCE_LIMIT');
    assert.equal(reviewStudioPublication(publicFile, privateFile).code, 'MATCH');
  }
});

test('REQ-PRJ-021/022: a private note edit invalidates freshness without changing the saved projection', () => {
  for (const name of ['graph', 'metadata']) {
    const pair = studioPairs.find(entry => entry.name === name);
    const project = JSON.parse(JSON.parse(pair.evidence).sourceText);
    project.resources[0].inline.nodes[0].notes = 'UNTRUSTED';
    const current = Buffer.from(JSON.stringify(project, null, 2));
    const output = Buffer.from(pair.output), evidence = Buffer.from(pair.evidence);
    assert.equal(reviewStudioPublication(output, evidence).code, 'MATCH');
    assert.deepEqual(checkCurrentStudioSource(output, evidence, current), { outcome: 'invalid', code: 'CURRENT_SOURCE_MISMATCH' });
  }
});

test('SPEC-360: --check-current requires a third regular file and reports no paths, digests or data', () => {
  const dir = mkdtempSync(join(tmpdir(), 'omi-current-private-'));
  try {
    const pair = studioPairs.find(entry => entry.name === 'graph');
    const files = ['approved.json', 'private.json', 'current.json'].map(name => join(dir, name));
    const contents = [pair.output, pair.evidence, JSON.parse(pair.evidence).sourceText];
    contents.forEach((value, i) => writeFileSync(files[i], value));
    const cli = fileURLToPath(new URL('../scripts/review-studio-publication.mjs', import.meta.url));
    function check(args, status, code) {
      const result = spawnSync(process.execPath, [cli, '--check-current', ...args], { encoding: 'utf8' });
      assert.equal(result.status, status);
      assert.equal(result.stderr, '');
      const report = JSON.parse(result.stdout);
      assert.equal(report.code, code);
      assert.doesNotMatch(result.stdout, /omi-current-private-|WITHHELD|synthetic|Őrmező|[a-f0-9]{64}/iu);
      if (status === 0) assert.equal(report.approvalGranted, false);
    }
    check(files, 0, 'CURRENT_SOURCE_MATCH');
    assert.deepEqual(files.map(file => readFileSync(file, 'utf8')), contents);
    check(files.slice(0, 2), 2, 'EXPECTED_PUBLIC_PRIVATE_AND_CURRENT_FILES');
    check([...files, '0'], 2, 'EXPECTED_PUBLIC_PRIVATE_AND_CURRENT_FILES');
    check([...files.slice(0, 2), join(dir, 'missing')], 2, 'INPUT_UNAVAILABLE');
    check([...files.slice(0, 2), dir], 2, 'INPUT_UNAVAILABLE');
    writeFileSync(files[2], contents[2] + '\n');
    check(files, 1, 'CURRENT_SOURCE_MISMATCH');
    writeFileSync(files[2], Buffer.alloc(8 * 1024 * 1024 + 1));
    check(files, 2, 'RESOURCE_LIMIT');
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

function sourceFingerprint(text) {
  return encode({ format: 'omi-private-source-fingerprint', version: '0.1.0',
    sourceBytes: Buffer.byteLength(text), sourceSha256: hash(text) });
}

test('SPEC-360: private fingerprints match all eight Studio sources without approving any projection', () => {
  const files = [];
  for (const { name, output, evidence } of studioPairs) {
    const { sourceText, decisionText } = JSON.parse(evidence);
    const fingerprint = sourceFingerprint(sourceText);
    const publicFile = Buffer.from(output), privateFile = Buffer.from(evidence);
    files.push(fingerprint.toString());
    assert.deepEqual(checkStudioSourceFingerprint(publicFile, privateFile, new Uint8Array(fingerprint)),
      { outcome: 'valid-within-scope', code: 'SOURCE_FINGERPRINT_MATCH', approvalGranted: false }, name);
    assert.equal(checkCurrentStudioSource(publicFile, privateFile, fingerprint).code, 'CURRENT_SOURCE_MISMATCH');
    assert.equal(checkStudioSourceFingerprint(Buffer.from(output + ' '), privateFile, fingerprint).code, 'OUTPUT_DIGEST_MISMATCH');
    const rejected = encode({ ...JSON.parse(evidence), decisionText: JSON.stringify({ ...JSON.parse(decisionText), disposition: 'reject' }) });
    assert.equal(checkStudioSourceFingerprint(publicFile, rejected, fingerprint).code, 'PUBLICATION_NOT_APPROVED');
    const changed = sourceText.replace('WITHHELD', 'REDACTED');
    assert.notEqual(changed, sourceText);
    assert.equal(Buffer.byteLength(changed), Buffer.byteLength(sourceText));
    assert.deepEqual(checkStudioSourceFingerprint(publicFile, privateFile, sourceFingerprint(changed)),
      { outcome: 'invalid', code: 'SOURCE_FINGERPRINT_MISMATCH', reason: 'SOURCE_DIGEST_DIFFERS' });
  }
  // The graph and metadata exports bind the same private snapshot.
  assert.equal(files[0], files[1]);
  assert.equal(hash(JSON.stringify(files)), '09ccf477cffbeae0fa03178fa4087068efbf9faf684e00decc60bc1fa73f556f');
});

test('SPEC-360: only exact fingerprint bytes pass, with no fallback or disclosure', () => {
  const pair = studioPairs[0], { sourceText } = JSON.parse(pair.evidence);
  const bytes = sourceFingerprint(sourceText), value = JSON.parse(bytes);
  const check = file => checkStudioSourceFingerprint(Buffer.from(pair.output), Buffer.from(pair.evidence), file);
  assert.notEqual(value.sourceBytes, sourceText.length);
  const mismatch = reason => ({ outcome: 'invalid', code: 'SOURCE_FINGERPRINT_MISMATCH', reason });
  assert.deepEqual(check(encode({ ...value, sourceBytes: sourceText.length })), mismatch('SOURCE_LENGTH_DIFFERS'));
  for (const bad of [Buffer.from(bytes + '\n'), Buffer.from('\ufeff' + bytes)])
    assert.deepEqual(check(bad), mismatch('NONCANONICAL_FINGERPRINT'));
  for (const bad of [Buffer.alloc(0), Buffer.from([255]), Buffer.alloc(256),
    encode({ ...value, sourceSha256: value.sourceSha256.toUpperCase() }), encode({ ...value, version: '1' }),
    encode({ ...value, private: 'WITHHELD' }), Buffer.from('{"version":"0.1.0",' + bytes.toString().slice(1))]) {
    assert.deepEqual(check(bad), mismatch('INVALID_FINGERPRINT'));
  }
  assert.equal(check(undefined).code, 'MISSING_SOURCE_FINGERPRINT');
  assert.equal(check(Buffer.alloc(257)).code, 'RESOURCE_LIMIT');
});

test('SPEC-360: --check-fingerprint requires a private third file and emits only a bounded status', () => {
  const dir = mkdtempSync(join(tmpdir(), 'omi-fingerprint-'));
  try {
    const pair = studioPairs[0];
    const files = ['approved.json', 'private.json', 'fingerprint.json'].map(name => join(dir, name));
    const contents = [pair.output, pair.evidence, sourceFingerprint(JSON.parse(pair.evidence).sourceText).toString()];
    contents.forEach((value, i) => writeFileSync(files[i], value));
    const cli = fileURLToPath(new URL('../scripts/review-studio-publication.mjs', import.meta.url));
    function check(args, status, code, reason) {
      const result = spawnSync(process.execPath, [cli, '--check-fingerprint', ...args], { encoding: 'utf8' });
      assert.equal(result.status, status);
      assert.equal(result.stderr, '');
      const report = JSON.parse(result.stdout);
      assert.equal(report.code, code);
      assert.equal(report.reason, reason);
      assert.doesNotMatch(result.stdout, /omi-fingerprint-|WITHHELD|synthetic|Őrmező|sourceBytes|[a-f0-9]{64}/iu);
      if (status === 0) assert.equal(report.approvalGranted, false);
    }
    check(files, 0, 'SOURCE_FINGERPRINT_MATCH');
    assert.deepEqual(files.map(file => readFileSync(file, 'utf8')), contents);
    check(files.slice(0, 2), 2, 'EXPECTED_PUBLIC_PRIVATE_AND_FINGERPRINT_FILES');
    check([...files, '0'], 2, 'EXPECTED_PUBLIC_PRIVATE_AND_FINGERPRINT_FILES');
    check([...files.slice(0, 2), dir], 2, 'INPUT_UNAVAILABLE');
    writeFileSync(files[2], contents[2] + ' ');
    check(files, 1, 'SOURCE_FINGERPRINT_MISMATCH', 'NONCANONICAL_FINGERPRINT');
    writeFileSync(files[2], Buffer.alloc(257));
    check(files, 2, 'RESOURCE_LIMIT');
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('SPEC-360: a source-only fingerprint check never claims to verify a publication', () => {
  for (const { evidence, name } of studioPairs) {
    const { sourceText } = JSON.parse(evidence);
    const bytes = Buffer.from(sourceText), file = sourceFingerprint(sourceText);
    assert.deepEqual(checkSourceFingerprint(new Uint8Array(bytes), new Uint8Array(file)),
      { outcome: 'valid-within-scope', code: 'SOURCE_ONLY_FINGERPRINT_MATCH', publicationChecked: false, approvalGranted: false }, name);
    const mismatch = reason => ({ outcome: 'invalid', code: 'SOURCE_FINGERPRINT_MISMATCH', reason });
    assert.deepEqual(checkSourceFingerprint(Buffer.from(sourceText + '\n'), file), mismatch('SOURCE_LENGTH_DIFFERS'));
    const edited = Buffer.from(sourceText.replace('WITHHELD', 'REDACTED'));
    assert.deepEqual(checkSourceFingerprint(edited, file), mismatch('SOURCE_DIGEST_DIFFERS'));
    for (const other of [Buffer.from(file + '\n'), Buffer.from('\ufeff' + file)])
      assert.deepEqual(checkSourceFingerprint(bytes, other), mismatch('NONCANONICAL_FINGERPRINT'));
    for (const other of [Buffer.alloc(0), Buffer.alloc(256), encode({ ...JSON.parse(file), private: 'WITHHELD' }), Buffer.from([255])])
      assert.deepEqual(checkSourceFingerprint(bytes, other), mismatch('INVALID_FINGERPRINT'));
  }
});

test('SPEC-360: a matching digest cannot validate an invalid, ambiguous or incomplete source', () => {
  const { sourceText } = JSON.parse(studioPairs[1].evidence);
  const bytes = Buffer.from(sourceText), file = sourceFingerprint(sourceText);
  for (const text of ['{}', studioPairs[1].output, studioPairs[1].evidence,
    '{"format":"omi-research-project",' + sourceText.slice(1)]) {
    const report = checkSourceFingerprint(Buffer.from(text), sourceFingerprint(text));
    assert.equal(report.outcome, 'invalid');
    assert.deepEqual(Object.keys(report), ['outcome', 'code']);
  }
  const project = JSON.parse(sourceText);
  project.version = '9.9.9';
  const future = encode(project);
  assert.deepEqual(checkSourceFingerprint(future, sourceFingerprint(future)),
    { outcome: 'indeterminate', code: 'UNSUPPORTED_VERSION' });
  const external = structuredClone(original);
  delete external.resources[1].inline;
  Object.assign(external.resources[1], { path: 'resources/private.txt', sizeBytes: 0, sha256: '0'.repeat(64) });
  const incomplete = encode(external);
  assert.deepEqual(checkSourceFingerprint(incomplete, sourceFingerprint(incomplete)),
    { outcome: 'indeterminate', code: 'MEMBER_UNAVAILABLE' });
  assert.equal(checkSourceFingerprint(undefined, file).code, 'MISSING_CURRENT_SOURCE');
  assert.equal(checkSourceFingerprint(bytes).code, 'MISSING_SOURCE_FINGERPRINT');
  assert.equal(checkSourceFingerprint(bytes, Buffer.alloc(257)).code, 'RESOURCE_LIMIT');
  assert.equal(checkSourceFingerprint(Buffer.alloc(8 * 1024 * 1024 + 1), file).code, 'RESOURCE_LIMIT');
});

test('SPEC-360: --check-source-fingerprint accepts only two bounded local inputs and discloses no private data', () => {
  const dir = mkdtempSync(join(tmpdir(), 'omi-source-only-'));
  try {
    const cli = fileURLToPath(new URL('../scripts/review-studio-publication.mjs', import.meta.url));
    const { sourceText } = JSON.parse(studioPairs[0].evidence);
    const source = join(dir, 'source.json'), file = join(dir, 'fingerprint.json');
    writeFileSync(source, sourceText);
    writeFileSync(file, sourceFingerprint(sourceText));
    function check(args, status, code, reason) {
      const result = spawnSync(process.execPath, [cli, '--check-source-fingerprint', ...args], { encoding: 'utf8' });
      assert.equal(result.status, status);
      assert.equal(result.stderr, '');
      const report = JSON.parse(result.stdout);
      assert.equal(report.code, code);
      assert.equal(report.reason, reason);
      assert.doesNotMatch(result.stdout, /omi-source-only-|WITHHELD|synthetic|Őrmező|sourceBytes|[a-f0-9]{64}/iu);
    }
    check([source, file], 0, 'SOURCE_ONLY_FINGERPRINT_MATCH');
    check([source], 2, 'EXPECTED_SOURCE_AND_FINGERPRINT_FILES');
    check([source, file, file], 2, 'EXPECTED_SOURCE_AND_FINGERPRINT_FILES');
    check([source, dir], 2, 'INPUT_UNAVAILABLE');
    writeFileSync(file, sourceFingerprint(sourceText + ' '));
    check([source, file], 1, 'SOURCE_FINGERPRINT_MISMATCH', 'SOURCE_LENGTH_DIFFERS');
    writeFileSync(file, Buffer.alloc(257));
    check([source, file], 2, 'RESOURCE_LIMIT');
    assert.equal(readFileSync(source, 'utf8'), sourceText);
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('SPEC-360: shared fingerprint failures give the same bounded reason in both modes', () => {
  const cases = JSON.parse(readFileSync(new URL('./project-publication/fingerprint-mismatches.json', import.meta.url), 'utf8'));
  assert.equal(hash(JSON.stringify(cases)), '84f8d49027f48f49324133d1e8e7c04dcf4025ec9718cff0984dd4739ef7a7db');
  const { output, evidence } = studioPairs.find(pair => pair.name === 'graph');
  const source = Buffer.from(JSON.parse(evidence).sourceText);
  for (const { name, file, reason } of cases) {
    const expected = { outcome: 'invalid', code: 'SOURCE_FINGERPRINT_MISMATCH', reason };
    const bytes = new Uint8Array(Buffer.from(file));
    assert.deepEqual(checkSourceFingerprint(source, bytes), expected, name);
    assert.deepEqual(checkStudioSourceFingerprint(Buffer.from(output), Buffer.from(evidence), bytes), expected, name);
  }
  const bad = Buffer.from('WITHHELD');
  assert.deepEqual(checkStudioSourceFingerprint(Buffer.from(output + ' '), Buffer.from(evidence), bad),
    { outcome: 'invalid', code: 'OUTPUT_DIGEST_MISMATCH' });
});

test('SPEC-360: shared project edits affect only the recorded graph or metadata projection', () => {
  const cases = JSON.parse(readFileSync(new URL('./project-publication/source-impact.json', import.meta.url), 'utf8'));
  for (const sample of cases) for (const kind of ['graph', 'metadata']) {
    const pair = studioPairs.find(item => item.name === kind);
    const project = JSON.parse(JSON.parse(pair.evidence).sourceText);
    const resource = project.resources[0], data = resource.inline, node = data.nodes[0];
    switch (sample.edit) {
      case 'private-note': node.notes = 'REVISED PRIVATE'; break;
      case 'timestamp': project.updatedAt = '2026-12-23T12:00:00.000Z'; break;
      case 'unselected-description': project.description = 'WITHHELD'; break;
      case 'selected-label': node.label = 'PRIVATE LABEL'; break;
      case 'selected-title': project.title = data.title = 'PRIVATE TITLE'; break;
      case 'title-and-label': project.title = data.title = node.label = 'PRIVATE'; break;
      case 'new-resource-id': resource.resourceId = 'synthetic-replacement'; break;
      case 'new-record-id': node.id = 'synthetic-replacement'; break;
      case 'unsafe-label': node.label = 'https://private.invalid'; break;
      case 'unsafe-title': project.title = data.title = 'https://private.invalid'; break;
      default: assert.fail('unknown synthetic edit');
    }
    const output = Buffer.from(pair.output), evidence = Buffer.from(pair.evidence);
    const current = Buffer.from(JSON.stringify(project, null, 2));
    const result = compareStudioSourceImpact(output, evidence, current);
    assert.equal(checkCurrentStudioSource(output, evidence, current).code, 'CURRENT_SOURCE_MISMATCH');
    if (sample[kind] === 'unavailable') {
      assert.deepEqual(result, { outcome: 'indeterminate', code: 'SELECTION_UNAVAILABLE' }, sample.edit);
      continue;
    }
    assert.equal(result.code, 'SOURCE_IMPACT', sample.edit);
    assert.equal(result.sourceChanged, true);
    assert.equal(result.approvalGranted, false);
    assert.equal(result.impact.kind, sample[kind], sample.edit);
    if (result.impact.kind === 'metadata') assert.deepEqual(result.impact.modified, ['title']);
    if (result.impact.kind === 'graph')
      assert.deepEqual(result.impact.nodes.positions, [{ position: 0, fields: ['labelChanged'] }]);
    assert.doesNotMatch(JSON.stringify(result), /PRIVATE|WITHHELD|synthetic|Őrmező|[a-f0-9]{64}/u);
  }
});

test('SPEC-360: graph impact follows the selection order, flags relationships and refuses a missing endpoint', () => {
  const [source, output, decision] = scenario();
  const evidence = encode({ format: 'omi-private-publication-review', version: '0.1.0',
    sourceText: source.toString(), decisionText: decision.toString() });
  const project = JSON.parse(source);
  const check = () => compareStudioSourceImpact(output, evidence, encode(project));
  assert.equal(check().sourceChanged, false);
  const { nodes, edges } = graph(project);
  nodes[1].label = 'REVISED PRIVATE';
  nodes.reverse();
  edges[0].label = 'WITHHELD';
  assert.deepEqual(check().impact, { kind: 'unchanged' });
  edges[0].certainty = 'documented';
  assert.deepEqual(check().impact.edges.positions, [{ position: 1, fields: ['certainty'] }]);
  edges[0].from = 'person-private-D';
  assert.equal(check().code, 'SELECTION_UNAVAILABLE');
});

test('SPEC-360: source impact requires a verified pair, same project and supported current source', () => {
  for (const { name, output, evidence } of studioPairs) {
    const record = JSON.parse(evidence), current = Buffer.from(record.sourceText);
    const check = bytes => compareStudioSourceImpact(Buffer.from(output), Buffer.from(evidence), bytes);
    assert.deepEqual(check(current), { outcome: 'compared-within-scope', code: 'SOURCE_IMPACT',
      sourceChanged: false, approvalGranted: false, impact: { kind: 'unchanged' } }, name);
    const project = JSON.parse(current);
    project.projectId = 'different-project';
    assert.equal(check(encode(project)).code, 'DIFFERENT_PROJECT');
    assert.equal(check(Buffer.alloc(8 * 1024 * 1024 + 1)).code, 'RESOURCE_LIMIT');
    assert.equal(check().code, 'MISSING_CURRENT_SOURCE');
    assert.equal(check(Buffer.from('{"version":"0.1.0",' + record.sourceText.slice(1))).code, 'DUPLICATE_KEY');
    assert.equal(compareStudioSourceImpact(Buffer.from(output + ' '), Buffer.from(evidence), current).code, 'OUTPUT_DIGEST_MISMATCH');
    record.decisionText = record.decisionText.replace('approve', 'reject');
    assert.equal(compareStudioSourceImpact(Buffer.from(output), encode(record), current).code, 'PUBLICATION_NOT_APPROVED');
  }
});

test('SPEC-360: --source-impact only reports changes and never writes an updated decision', () => {
  const dir = mkdtempSync(join(tmpdir(), 'omi-impact-'));
  try {
    const cli = fileURLToPath(new URL('../scripts/review-studio-publication.mjs', import.meta.url));
    const { output, evidence } = studioPairs[1];
    const current = JSON.parse(evidence).sourceText.replace('Őrmező', 'PRIVATE EDIT');
    const contents = [output, evidence, current];
    const paths = ['public.json', 'evidence.json', 'current.json'].map(file => join(dir, file));
    paths.forEach((path, i) => writeFileSync(path, contents[i]));
    const run = args => spawnSync(process.execPath, [cli, '--source-impact', ...args], { encoding: 'utf8' });
    const result = run(paths);
    assert.equal(result.status, 0);
    assert.equal(result.stderr, '');
    assert.equal(JSON.parse(result.stdout).approvalGranted, false);
    assert.match(result.stdout, /labelChanged/);
    assert.doesNotMatch(result.stdout, /omi-impact-|PRIVATE|WITHHELD|synthetic|Őrmező|[a-f0-9]{64}/u);
    assert.equal(run(paths.slice(0, 2)).status, 2);
    assert.equal(run([...paths, '0']).status, 2);
    assert.equal(run([paths[0], paths[1], dir]).status, 2);
    assert.deepEqual(paths.map(path => readFileSync(path, 'utf8')), contents);
    assert.equal(run([paths[0], paths[1], paths[0]]).status, 1);
  } finally { rmSync(dir, { recursive: true, force: true }); }
});

test('SPEC-360: shared result edits report only selected positions, headings and type changes', () => {
  const cases = JSON.parse(readFileSync(new URL('./project-publication/result-source-impact.json', import.meta.url), 'utf8'));
  for (const sample of cases) {
    const pair = studioPairs.find(item => item.name === sample.pair);
    const project = JSON.parse(JSON.parse(pair.evidence).sourceText);
    const data = project.resources[0].inline;
    for (const [r, c, value] of sample.edits) {
      if (r === 0) data.columns[c].label = value;
      else data.rows[r - 1].values[data.columns[c].id] = value;
    }
    if (sample.chartType) data.chartType = sample.chartType;
    if (sample.removeLast) data.rows.pop();
    const inputs = [Buffer.from(pair.output), Buffer.from(pair.evidence), Buffer.from(JSON.stringify(project, null, 2))];
    const result = compareStudioSourceImpact(...inputs);
    assert.equal(checkCurrentStudioSource(...inputs).code, 'CURRENT_SOURCE_MISMATCH');
    if (sample.kind === 'unavailable') {
      assert.deepEqual(result, { outcome: 'indeterminate', code: 'SELECTION_UNAVAILABLE' });
      continue;
    }
    const positions = (sample.positions ?? []).map(([row, column]) => ({ row, column }));
    const impact = sample.kind === 'unchanged' ? { kind: 'unchanged' } : { kind: 'matrix',
      chartTypeChanged: !!sample.chartTypeChanged, headings: sample.headings ?? [], changedCells: positions.length, positions };
    assert.deepEqual(result, { outcome: 'compared-within-scope', code: 'SOURCE_IMPACT', sourceChanged: true,
      approvalGranted: false, impact }, sample.pair);
  }
});

test('SPEC-360: mechanics impact binds the case and compares exact numeric tokens and units', () => {
  const { output, evidence } = studioPairs.find(item => item.name === 'mechanics');
  const raw = JSON.parse(evidence).sourceText;
  const check = bytes => compareStudioSourceImpact(Buffer.from(output), Buffer.from(evidence), Buffer.from(bytes));
  for (const token of ['-10.0', '-1e1', '-10.00000000000000001']) {
    assert.deepEqual(check(raw.replace('"column-2": -10', '"column-2": ' + token)).impact.positions, [{ row: 0, column: 1 }]);
  }
  const project = JSON.parse(raw);
  const data = project.resources[1].inline;
  data.columns[0].unit = 'PRIVATE UNIT';
  data.rows[0].values['column-3'] = 1;
  assert.deepEqual(check(encode(project)).impact, { kind: 'matrix', chartTypeChanged: false,
    headings: [0], changedCells: 0, positions: [] });
  project.resources[0].inline.selected = data.sourceCaseId = 'another-case';
  assert.equal(check(encode(project)).code, 'SELECTION_UNAVAILABLE');
  project.resources[0].inline.selected = data.sourceCaseId = 'synthetic-case';
  data.sourceResource.resourceId = 'different-resource';
  assert.equal(check(encode(project)).code, 'SELECTION_UNAVAILABLE');
});

test('SPEC-360: matrix impact limits positions, rejects descriptor changes and never accepts a bad pair', () => {
  const { output, evidence } = studioPairs.find(item => item.name === 'scatter');
  const record = JSON.parse(evidence);
  const project = JSON.parse(record.sourceText);
  const resource = project.resources[0], data = resource.inline;
  const before = JSON.parse(output), decision = JSON.parse(record.decisionText);
  for (let i = 3; i <= 6; i++) {
    const id = 'row-' + i;
    data.rows.push({ ...data.rows[0], id });
    decision.selection.rows.push(id);
    before.projection.rows.push(before.projection.rows[0]);
  }
  const approved = encode(before);
  record.sourceText = JSON.stringify(project);
  record.decisionText = JSON.stringify({ ...decision, sourceSha256: hash(encode(project)), outputSha256: hash(approved) });
  const check = () => compareStudioSourceImpact(approved, encode(record), encode(project));
  data.rows.forEach(row => { row.values = { ...row.values, 'column-2': '16', 'column-3': '7' }; });
  assert.equal(check().impact.changedCells, 12);
  assert.equal(check().impact.positions.length, 10);
  data.rows.reverse();
  assert.equal(check().code, 'SELECTION_UNAVAILABLE');
  data.rows.reverse();
  resource.schemaVersion = '2';
  assert.equal(check().code, 'SELECTION_UNAVAILABLE');
  record.decisionText = record.decisionText.replace('approve', 'reject');
  assert.equal(check().code, 'PUBLICATION_NOT_APPROVED');
});

test('SPEC-350/360: row-order-v1 distinguishes complete row permutations from selected edits', () => {
  const cases = JSON.parse(readFileSync(new URL('./project-publication/row-order-v1.json', import.meta.url), 'utf8'));
  assert.equal(cases.length, 10);
  for (const sample of cases) {
    const { output, evidence } = studioPairs.find(p => p.name === sample.pair);
    const project = JSON.parse(JSON.parse(evidence).sourceText);
    const data = project.resources[0].inline;
    const [a, b] = data.rows;
    [a.values, b.values] = [b.values, a.values];
    for (const [r, c, value] of sample.edits) {
      if (r === 0) data.columns[c].label = value;
      else data.rows[r - 1].values[data.columns[c].id] = value;
    }
    if (sample.chartType) data.chartType = sample.chartType;
    const result = compareStudioSourceImpact(Buffer.from(output), Buffer.from(evidence), encode(project));
    assert.equal(result.code, 'SOURCE_IMPACT');
    assert.equal(result.approvalGranted, false);
    assert.equal(result.sourceChanged, true);
    assert.equal(result.impact.kind, 'matrix');
    assert.equal(result.impact.rowOrderOnly, sample.orderOnly ? true : undefined);
    assert.ok(result.impact.changedCells > 0);
    assert.doesNotMatch(JSON.stringify(result), /PRIVATE|WITHHELD|synthetic|Place|002\.00|1,25/);
  }
});

test('SPEC-360: numeric tokens, types and units are significant even after a row swap', () => {
  const [source, output, decision] = scenario({ type: 'table' });
  const evidence = encode({ format: 'omi-private-publication-review', version: '0.1.0',
    sourceText: source.toString(), decisionText: decision.toString() });
  const current = JSON.parse(source);
  const data = table(current);
  const [a, b] = data.rows;
  [a.values, b.values] = [b.values, a.values];
  const check = (text = JSON.stringify(current)) =>
    compareStudioSourceImpact(output, evidence, Buffer.from(text)).impact;
  assert.equal(check().rowOrderOnly, true);
  for (const token of ['-6.0', '"-6"', '-6.00000000000000001'])
    assert.equal(check(JSON.stringify(current).replace('"internal-y":-6', '"internal-y":' + token)).rowOrderOnly, undefined);
  data.columns[0].unit = 'mm';
  assert.equal(check().rowOrderOnly, undefined);
});
