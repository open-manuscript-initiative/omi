import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { reviewProjectConflict } from '../../scripts/review-project-conflict.mjs';
import { reviewCaseCoverage } from '../../scripts/review-case-coverage.mjs';
import { collectRequirementInventory } from '../../scripts/spec-requirement-inventory.mjs';
import { race } from './race.mjs';
import { sha } from './store.mjs';

assert.equal(process.platform, 'linux');
assert.match(process.version, /^v24\./);
const read = name => readFileSync(new URL(name, import.meta.url));
const encode = value => Buffer.from(JSON.stringify(value));
const fixture = '../../static/examples/research-project/mechanics-1.json';
const base = read(fixture);
const project = JSON.parse(base);
function candidate(index, from, to, time) {
  const { resourceId, resourceType, schemaVersion, mediaType } = project.resources[index];
  const selection = { projectId: project.projectId, resourceId, resourceType, schemaVersion, mediaType };
  const bytes = Buffer.from(base.toString().replace(from, to).replace(project.updatedAt, time));
  return { bytes, selection };
}
const early = '2026-12-21T09:00:00Z';
const late = '2026-12-21T09:15:00Z';
const beam = candidate(0, '"-12"', '"-9"', early);
const graph = candidate(1, 'Synthetic Ő project', 'Sárospatak 📜', late);
const otherBeam = candidate(0, '"-12"', '"-7"', late);
const expected = Buffer.from(graph.bytes.toString().replace('"-12"', '"-9"'));
const input = { base, baseSha256: sha(base), revision: '2', local: beam, remote: graph };
const same = { ...input, remote: otherBeam };
const collision = reviewProjectConflict(same);
const choice = { reviewId: collision.reviewId, choice: 'local' };
const change = (side, from, to) => ({ ...side, bytes: Buffer.from(side.bytes.toString().replace(from, to)) });
const cases = [];
function add(id, requirement, exercise) {
  cases.push({ id, requirement: 'REQ-PRJ-' + requirement, exercise });
}
function verify(id, requirement, data, outcome, code, resultBytes) {
  add(id, requirement, () => {
    const original = [data.base, data.local.bytes, data.remote.bytes].map(bytes => Buffer.from(bytes));
    const result = reviewProjectConflict(data);
    assert.deepEqual([data.base, data.local.bytes, data.remote.bytes], original);
    assert.equal(result.outcome, outcome);
    assert.equal(result.code, code);
    if (outcome === 'proposed') {
      assert.deepEqual(result.bytes, resultBytes);
      assert.equal(result.ifMatch, data.revision);
      assert.equal(result.remoteSha256, sha(data.remote.bytes));
    } else {
      assert.ok(!Object.hasOwn(result, 'bytes'));
      assert.ok(!Object.hasOwn(result, 'ifMatch'));
    }
    if (code === 'DIVERGENT_PAYLOAD') assert.match(result.reviewId, /^[0-9a-f]{64}$/);
  });
}

verify('disjoint', '026', input, 'proposed', 'COMPATIBLE_EDITS', expected);
verify('reversed', '026', { ...input, local: graph, remote: beam }, 'proposed', 'COMPATIBLE_EDITS', expected);
verify('same-change', '014', { ...same, remote: change(beam, early, late) }, 'unchanged', 'ALREADY_APPLIED');
verify('local-no-op', '014', { ...same, local: { ...beam, bytes: base } }, 'unchanged', 'NO_LOCAL_CHANGE');
verify('remote-no-op', '014', { ...same, remote: { ...beam, bytes: base } }, 'proposed', 'COMPATIBLE_EDITS', beam.bytes);
verify('same-beam', '014', same, 'conflict', 'DIVERGENT_PAYLOAD');
verify('same-graph', '014', { ...input, local: change(graph, 'Sárospatak', 'Debrecen') }, 'conflict', 'DIVERGENT_PAYLOAD');
verify('choose-local', '014', { ...same, decision: choice }, 'proposed', 'LOCAL_SELECTED',
  change(beam, early, late).bytes);
verify('choose-remote', '014', { ...same, decision: { ...choice, choice: 'remote' } }, 'unchanged', 'REMOTE_SELECTED');
verify('stale-decision-token', '014', { ...same, revision: '3', decision: choice }, 'invalid', 'DECISION_MISMATCH');
verify('stale-decision-bytes', '014', { ...same, local: change(beam, '"-9"', '"-8"'), decision: choice },
  'invalid', 'DECISION_MISMATCH');
verify('mismatched-choice', '014', { ...input, decision: choice }, 'invalid', 'DECISION_NOT_APPLICABLE');
verify('missing-revision', '014', { ...input, revision: '' }, 'indeterminate', 'REVISION_REQUIRED');
verify('untrusted-base', '014', { ...input, baseSha256: sha(graph.bytes) }, 'invalid', 'BASE_MISMATCH');
verify('foreign-project', '025', { ...input, remote: change(graph, project.projectId, 'foreign') },
  'invalid', 'PROJECT_MISMATCH');
verify('wrong-selection', '025', { ...input, local: { ...beam, selection: { ...beam.selection, resourceId: 'absent' } } },
  'invalid', 'TARGET_MISMATCH');
verify('unsupported-target', '025', { ...input, local: candidate(2, 'α', 'β', early) },
  'indeterminate', 'UNSUPPORTED_TARGET');
verify('metadata-edit', '026', { ...input, remote: change(graph, 'Mixed project', 'Retitled') },
  'invalid', 'UNRELATED_CHANGE');
verify('opaque-change', '026', { ...input, local: change(beam, 'α', 'β') }, 'invalid', 'UNRELATED_CHANGE');
verify('backwards-clock', '026', { ...input, local: change(beam, early, project.createdAt) },
  'invalid', 'TIME_REGRESSION');
verify('duplicate-key', '015', { ...input, remote: change(graph, '{', '{"title":"x",') }, 'invalid', 'DUPLICATE_KEY');
verify('truncation', '015', { ...input, local: { ...beam, bytes: base.subarray(0, 40) } }, 'invalid', 'INVALID_JSON');
const precise = value => Buffer.from(value.toString().replace('"α"', '0.10000000000000001'));
const precision = { ...input, base: precise(base), baseSha256: sha(precise(base)),
  local: { ...beam, bytes: precise(beam.bytes) }, remote: { ...graph, bytes: precise(graph.bytes) } };
verify('decimal-preserved', '026', precision, 'proposed', 'COMPATIBLE_EDITS', precise(expected));
verify('decimal-rounded', '026', { ...precision, remote: change(precision.remote, '0.10000000000000001', '0.1') },
  'conflict', 'UNREVIEWED_BYTES');
const split = cases.length;
add('two-writers-disjoint', '014', () => race(base, [beam, graph], 'disjoint', expected));
add('two-writers-divergent', '014', () => race(base, [beam, otherBeam], 'divergent'));
add('third-write-before-approval', '014', () => race(base, [beam, graph], 'third-write', expected));

add('explicit-choice-after-conflict', '014', () => race(base, [beam, otherBeam], 'choose-local'));
add('same-bytes-new-revision', '014', () => race(base, [beam, graph], 'restored-bytes', expected));

const inventory = await collectRequirementInventory();
const model = inventory.find(m => m.identifier === 'OMI-SPEC-360');
const profile = 'urn:omi:profile:case-coverage-review:0.2.0';
const sources = Object.fromEntries([
  'run.mjs', 'race.mjs', 'store.mjs', fixture, '../../scripts/review-project-conflict.mjs',
  '../../scripts/review-inline-edit.mjs', '../../scripts/review-research-project.mjs',
  '../../scripts/parse-unique-json.mjs', '../../scripts/parse-unique-json-spans.mjs',
  '../../static/schemas/research-project-0.1.schema.json',
].map(path => [path, sha(read(path))]));
const build = 'project-conflict-' + sha(encode(sources));

async function assess(operation, role, group) {
  const scope = { module: 'org.omi.research-project', schemaVersion: '0.1.0', operation, role,
    environment: 'node24-linux-sqlite', placement: 'local', evidence: 'synthetic' };
  const plan = { profile, specification: model.identifier, version: model.version, sourceSha256: model.sourceSha256,
    scope, role, sources, cases: group.map(({ id, requirement }) => ({ id, requirement })) };
  const results = [];
  for (const { id, exercise } of group) {
    try {
      await exercise();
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

const assessments = [
  await assess('review-concurrent-inline-edits', 'project-consumer', cases.slice(0, split)),
  await assess('conditional-write-and-retention', 'storage-adapter', cases.slice(split)),
];
console.log(JSON.stringify({ format: 'omi-project-concurrency', version: '0.1.0',
  completeConformance: false, assessments }, null, 2));
