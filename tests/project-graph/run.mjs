import { registerItemCases } from './items.mjs';
import { registerFieldCases } from './fields.mjs';
import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { reviewGraphConflict } from '../../scripts/review-graph-conflict.mjs';
import { reviewCaseCoverage } from '../../scripts/review-case-coverage.mjs';
import { collectRequirementInventory } from '../../scripts/spec-requirement-inventory.mjs';
import { connect, sha } from '../project-concurrency/store.mjs';
import { loadStudio } from './load-studio.mjs';
import pin from './studio.json' with { type: 'json' };

assert.equal(process.platform, 'linux');
assert.match(process.version, /^v24\./);
if (!process.argv[2]) throw new Error('Expected Studio checkout');
const studio = await loadStudio(process.argv[2]);
const read = file => readFileSync(new URL(file, import.meta.url));
const encode = value => Buffer.from(JSON.stringify(value));
const fixture = '../../static/examples/research-project/mechanics-1.json';
const project = JSON.parse(read(fixture));
const descriptor = project.resources[1];
const { resourceId, resourceType, schemaVersion, mediaType } = descriptor;
const selection = { projectId: project.projectId, resourceId, resourceType, schemaVersion, mediaType };
const node = id => ({ ...studio.newGraphNode(id), label: 'Ő ' + id });
const edge = (id, from, to, kind = 'parent') => studio.newGraphEdge(id, from, to, kind);
const graph = descriptor.inline;
// Bind the graph title and identity as required by Studio's project reader.
Object.assign(graph, {
  title: project.title, projectId: project.projectId,
  nodes: ['a', 'b', 'c', 'd'].map(node),
  edges: [edge('ab', 'a', 'b'), edge('cd', 'c', 'd', 'correspondence')],
  imports: [{ id: 'source', format: 'graphml', fileName: 'sample.graphml', originalText: 'synthetic' }],
});
const base = encode(project);
const early = '2026-12-21T07:00:00Z', late = '2026-12-21T08:00:00Z';
const both = (...actions) => g => actions.forEach(action => action(g));
const addNode = id => g => g.nodes.push(node(id));
const removeNode = id => g => Object.assign(g, studio.removeNode(g, id));
const addEdge = (...args) => g => g.edges.push(edge(...args));
const removeEdge = id => g => { g.edges = g.edges.filter(e => e.id !== id); };
const rename = (id, label) => g => { g.nodes.find(n => n.id === id).label = label; };
const annotate = (id, notes) => g => { g.edges.find(e => e.id === id).notes = notes; };
const first = rename('a', 'Ágnes 📜'), second = rename('b', 'Bálint');
const note = annotate('cd', 'Levél'), otherNote = annotate('ab', 'Forrás');
function edit(action, time) {
  const workspace = studio.researchProjectGraph(project);
  action(workspace);
  return { bytes: encode(studio.createResearchProjectFile(workspace, time, project)), selection };
}
const request = (a, b) => ({
  base, baseSha256: sha(base), revision: '2', local: edit(a, early), remote: edit(b, late),
});
const review = input => reviewGraphConflict(input, studio);
const cases = [];
function add(id, number, run) {
  cases.push({ id, requirement: 'REQ-PRJ-' + number, run });
}
function check(input, proposal, result) {
  assert.equal(proposal.outcome, 'proposed', proposal.code);
  assert.equal(proposal.ifMatch, input.revision);
  assert.equal(proposal.remoteSha256, sha(input.remote.bytes));
  const reopened = studio.parseResearchProjectFile(proposal.bytes.toString());
  assert.deepEqual(reopened, JSON.parse(edit(result, late).bytes));
  assert.deepEqual(studio.researchProjectGraph(reopened), reopened.resources[1].inline);
}
function merge(id, a, b, result = both(a, b)) {
  add(id, '026', () => {
    const input = request(a, b);
    const reverse = { ...input, local: input.remote, remote: input.local };
    const proposal = review(input), reversed = review(reverse);
    check(input, proposal, result);
    check(reverse, reversed, result);
    assert.deepEqual(proposal.bytes, reversed.bytes);
  });
}
function blocked(input, code, outcome = 'conflict') {
  const snapshots = [input.base, input.local.bytes, input.remote.bytes].map(v => Buffer.from(v));
  const verdict = review(input);
  assert.equal(verdict.outcome, outcome, verdict.code);
  assert.equal(verdict.code, code);
  assert.ok(!('bytes' in verdict) && !('ifMatch' in verdict));
  assert.deepEqual([input.base, input.local.bytes, input.remote.bytes], snapshots);
  return verdict;
}
function conflict(id, a, b, code) {
  add(id, '014', () => {
    const input = request(a, b);
    blocked(input, code);
    blocked({ ...input, local: input.remote, remote: input.local }, code);
  });
}
merge('different-nodes', first, second);
merge('different-edges', note, otherNote);
merge('node-and-edge', first, note);
merge('node-additions', addNode('z'), addNode('e'), both(addNode('e'), addNode('z')));
merge('edge-additions', addEdge('bc', 'b', 'c'), addEdge('da', 'd', 'a', 'partner'));
merge('remove-node-and-incident-edge', removeNode('c'), first);
merge('remove-edge-retain-node-edit', removeEdge('cd'), second);
merge('same-label-distinct-ids', both(addNode('e'), rename('e', 'Same')), both(addNode('f'), rename('f', 'Same')));
merge('shared-change-plus-independent', both(first, note), both(first, second));
merge('metadata-on-record', g => { g.nodes[2].gephi = { attributes: { source: 'Árvíz' } }; }, otherNote);
merge('opaque-identifiers', addNode('__proto__'), addNode('x~/y'));
merge('parallel-gephi', g => g.edges.push({ ...edge('e', 'b', 'd'), gephi: {} }),
  g => g.edges.push({ ...edge('f', 'b', 'd'), gephi: {} }));
conflict('delete-node-new-link', removeNode('d'), addEdge('bd', 'b', 'd'), 'DANGLING_EDGE');
conflict('combined-ancestry-cycle', addEdge('bc', 'b', 'c'), addEdge('ca', 'c', 'a'), 'PARENT_CYCLE');
conflict('combined-endpoint-kind', g => { g.nodes[3].kind = 'place'; }, addEdge('bd', 'b', 'd'), 'INCOMPATIBLE_ENDPOINT');
conflict('duplicate-directed', addEdge('one', 'a', 'd'), addEdge('two', 'a', 'd'), 'DUPLICATE_RELATION');
conflict('duplicate-undirected', addEdge('one', 'b', 'c', 'partner'), addEdge('two', 'c', 'b', 'partner'), 'DUPLICATE_RELATION');
conflict('new-id-collision', addNode('e'), both(addNode('e'), rename('e', 'Different')), 'NEW_ID_COLLISION');
conflict('graph-import-change', g => { g.imports[0].originalText = 'modified'; }, first, 'GRAPH_METADATA_CHANGE');
conflict('node-order-change', g => g.nodes.reverse(), second, 'REORDERED_RECORDS');
conflict('same-node', first, rename('a', 'Other'), 'RECORD_CHOICE_REQUIRED');
conflict('same-edge', note, annotate('cd', 'Other'), 'RECORD_CHOICE_REQUIRED');
conflict('node-delete-edit', removeNode('c'), rename('c', 'Other'), 'RECORD_CHOICE_REQUIRED');
conflict('edge-delete-edit', removeEdge('ab'), otherNote, 'RECORD_CHOICE_REQUIRED');

const competing = () => request(both(first, note, second), both(rename('a', 'Other'), annotate('cd', 'Other'), otherNote));
function decide(input) {
  const verdict = blocked(input, 'RECORD_CHOICE_REQUIRED');
  assert.deepEqual(verdict.conflicts, [
    { group: 'nodes', id: 'a', reason: 'edit-edit' }, { group: 'edges', id: 'cd', reason: 'edit-edit' },
  ]);
  return { reviewId: verdict.reviewId, choices: [
    { group: 'nodes', id: 'a', choice: 'local' }, { group: 'edges', id: 'cd', choice: 'remote' },
  ] };
}
add('resolve-two-records-retain-independent-edits', '014', () => {
  const input = competing();
  check(input, review({ ...input, decision: decide(input) }), both(first, second, otherNote, annotate('cd', 'Other')));
});
for (const [id, mutate] of [
  ['stale-revision', input => { input.revision = '3'; }],
  ['changed-input', input => { input.local = edit(both(first, note), early); }],
  ['incomplete-choice', input => input.decision.choices.pop()],
  ['duplicate-choice', input => { input.decision.choices[1] = input.decision.choices[0]; }],
  ['wrong-kind', input => { input.decision.choices[0].group = 'edges'; }],
]) add(id, '014', () => {
  const input = competing();
  input.decision = decide(input);
  mutate(input);
  blocked(input, 'DECISION_MISMATCH', 'invalid');
});
add('resolution-would-orphan-link', '014', () => {
  const input = request(removeNode('d'), both(rename('d', 'Other'), addEdge('bd', 'b', 'd')));
  const { reviewId } = blocked(input, 'RECORD_CHOICE_REQUIRED');
  const decision = { reviewId, choices: [{ group: 'nodes', id: 'd', choice: 'local' }] };
  blocked({ ...input, decision }, 'DANGLING_EDGE');
});
add('retain-current-no-timestamp-write', '014', () => {
  const input = request(first, rename('a', 'Other'));
  input.local = edit(first, '2026-12-21T09:00:00Z');
  const { reviewId } = blocked(input, 'RECORD_CHOICE_REQUIRED');
  const decision = { reviewId, choices: [{ group: 'nodes', id: 'a', choice: 'remote' }] };
  blocked({ ...input, decision }, 'ALREADY_APPLIED', 'unchanged');
});
add('confirm-edge-deletion', '014', () => {
  const input = request(removeEdge('ab'), both(otherNote, second));
  const { reviewId } = blocked(input, 'RECORD_CHOICE_REQUIRED');
  const decision = { reviewId, choices: [{ group: 'edges', id: 'ab', choice: 'local' }] };
  check(input, review({ ...input, decision }), both(removeEdge('ab'), second));
});
add('confirm-node-deletion', '014', () => {
  const input = request(removeNode('d'), both(rename('d', 'Edited'), second));
  const { reviewId } = blocked(input, 'RECORD_CHOICE_REQUIRED');
  const decision = { reviewId, choices: [{ group: 'nodes', id: 'd', choice: 'local' }] };
  check(input, review({ ...input, decision }), both(removeNode('d'), second));
});
add('resolution-would-close-cycle', '014', () => {
  const input = request(otherNote, both(removeEdge('ab'), addEdge('ba', 'b', 'a')));
  const { reviewId } = blocked(input, 'RECORD_CHOICE_REQUIRED');
  const decision = { reviewId, choices: [{ group: 'edges', id: 'ab', choice: 'local' }] };
  blocked({ ...input, decision }, 'PARENT_CYCLE');
});
add('identical-edit', '014', () => blocked(request(first, first), 'ALREADY_APPLIED', 'unchanged'));
add('wrong-graph-target', '025', () => {
  const input = request(first, note);
  input.local.selection = { ...selection, resourceId: 'absent' };
  blocked(input, 'GRAPH_TARGET_REQUIRED', 'invalid');
});
add('duplicate-node-in-input', '015', () => {
  const input = request(first, note);
  const x = JSON.parse(input.local.bytes);
  x.resources[1].inline.nodes.push(node('a'));
  input.local.bytes = encode(x);
  blocked(input, 'INVALID_GRAPH_INPUT', 'invalid');
});
add('precision-and-opaque-resource', '026', () => {
  const input = request(first, note);
  const exact = bytes => Buffer.from(bytes.toString().replace('"α"', '0.10000000000000001')
    .replace('"id":"c"', '"id":"c","unknown":0.20000000000000001'));
  input.base = exact(base);
  input.baseSha256 = sha(input.base);
  for (const side of [input.local, input.remote]) side.bytes = exact(side.bytes);
  const proposal = review(input);
  assert.deepEqual(proposal.bytes, exact(edit(both(first, note), late).bytes));
  studio.parseResearchProjectFile(proposal.bytes.toString());
});
add('conditional-save-reopen-reject-replay', '014', () => {
  const input = request(first, note);
  const dir = mkdtempSync(join(tmpdir(), 'spec-graph-save-'));
  const file = join(dir, 'graph.sqlite');
  let db;
  try {
    db = connect(file, base);
    for (const side of ['remote', 'local']) {
      const status = db.write(side, { bytes: input[side].bytes, ifMatch: '1', remoteSha256: sha(base) });
      assert.equal(status, side === 'remote' ? 'written' : 'conflict');
    }
    const proposal = review(input);
    check(input, proposal, both(first, note));
    assert.equal(db.write('accepted', proposal), 'written');
    assert.equal(db.write('replay', proposal), 'conflict');
    db.close();
    db = connect(file);
    for (const side of ['remote', 'local']) assert.deepEqual(db.retained(side), input[side].bytes);
    assert.equal(db.read().revision, '3');
    assert.deepEqual(studio.parseResearchProjectFile(db.read().bytes.toString()), JSON.parse(edit(both(first, note), late).bytes));
  } finally {
    db?.close();
    rmSync(dir, { recursive: true, force: true });
  }
});
const split = cases.length;
registerFieldCases({ add, studio, request, check, both, removeNode, removeEdge, addEdge });
const itemStart = cases.length;
registerItemCases({ add, studio, request, check, both });
const inventory = await collectRequirementInventory();
const model = inventory.find(m => m.identifier === 'OMI-SPEC-360');
const profile = 'urn:omi:profile:case-coverage-review:0.2.0';
const sources = Object.fromEntries([
  'items.mjs', '../../scripts/merge-graph-items.mjs',
  'fields.mjs', '../../scripts/merge-graph-fields.mjs',
  'studio.json', 'load-studio.mjs', 'run.mjs', fixture, '../project-concurrency/store.mjs',
  '../../scripts/review-graph-conflict.mjs', '../../scripts/review-project-conflict.mjs',
  '../../scripts/review-inline-edit.mjs', '../../scripts/review-research-project.mjs',
  '../../scripts/parse-unique-json.mjs', '../../scripts/parse-unique-json-spans.mjs',
  '../../static/schemas/research-project-0.1.schema.json',
].map(path => [path, sha(read(path))]));
const build = 'graph-review-' + sha(encode(sources));
function assess(operation, group) {
  const scope = { module: resourceType, schemaVersion, operation,
    role: 'project-consumer', environment: 'node24-linux-studio-graph', placement: 'local', evidence: 'synthetic' };
  const plan = { profile, specification: model.identifier, version: model.version, sourceSha256: model.sourceSha256,
    scope, role: scope.role, sources, studio: pin.commit, baseSha256: sha(base),
    cases: group.map(({ id, requirement }) => ({ id, requirement })) };
  const results = [];
  for (const { id, run } of group) {
    try {
      run();
      results.push({ caseId: id, status: 'pass' });
    } catch (error) {
      console.error(id, error);
      process.exitCode = 1;
      results.push({ caseId: id, status: error instanceof assert.AssertionError ? 'fail' : 'error' });
    }
  }
  const run = { profile, build, scope, planSha256: sha(encode(plan)), results };
  const report = reviewCaseCoverage(inventory, encode(plan), encode(run), build, scope);
  return { planText: JSON.stringify(plan), run, report };
}

const records = assess('reconcile-graph-records', cases.slice(0, split));
const fields = assess('reconcile-graph-fields', cases.slice(split, itemStart));
const items = assess('reconcile-graph-items', cases.slice(itemStart));
const prior = JSON.parse(read('../../static/evidence/project-graph-2026-12-21.json'));
assert.deepEqual(records.run.results, prior.run.results);
const priorFields = JSON.parse(read('../../static/evidence/project-graph-fields-2026-12-21.json'));
assert.deepEqual(fields.run.results, priorFields.fields.run.results);
console.log(JSON.stringify({ format: 'omi-graph-review', version: '0.3.0', completeConformance: false,
  records, fields, items }, null, 2));
