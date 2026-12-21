import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { reviewProjectArchive, reviewLocalRestore } from '../../scripts/review-project-archive.mjs';
import { reviewCaseCoverage } from '../../scripts/review-case-coverage.mjs';
import { collectRequirementInventory } from '../../scripts/spec-requirement-inventory.mjs';

const read = name => readFileSync(new URL(name, import.meta.url));
const encode = value => Buffer.from(JSON.stringify(value));
const digest = value => createHash('sha256').update(value).digest('hex');
const valid = 'valid-within-scope';
const cases = [
  ['mixed', '007', 'PROJECT_ARCHIVE_VERIFIED', valid],
  ['inline', '005', 'PROJECT_ARCHIVE_VERIFIED', valid],
  ['shared', '007', 'PROJECT_ARCHIVE_VERIFIED', valid],
  ['missing-envelope', '004', 'PROJECT_ENVELOPE_MISSING'],
  ['missing-member', '007', 'MEMBER_MISSING'],
  ['undeclared', '016', 'UNDECLARED_MEMBER'],
  ['wrong-size', '007', 'MEMBER_SIZE_MISMATCH'],
  ['wrong-digest', '007', 'MEMBER_DIGEST_MISMATCH'],
  ['traversal', '016', 'PATH_UNSAFE'],
  ['alias', '016', 'PATH_COLLISION'],
  ['link', '016', 'ZIP_MEMBER_TYPE_UNSAFE'],
  ['file-as-directory', '016', 'PATH_FILE_DIRECTORY_CONFLICT'],
  ['compressed', '016', 'ZIP_ENTRY_UNSUPPORTED'],
  ['header', '016', 'ZIP_LOCAL_CENTRAL_MISMATCH'],
  ['crc', '015', 'ZIP_CRC_MISMATCH'],
  ['truncated', '015', 'ZIP_TRUNCATED'],
  ['duplicate-key', '015', 'DUPLICATE_KEY'],
  ['unsupported', '018', 'UNSUPPORTED_VERSION', 'indeterminate'],
  ['duplicate-id', '006', 'DUPLICATE_RESOURCE_ID'],
  ['recursive', '016', 'ENVELOPE_AS_RESOURCE'],
  ['too-many', '016', 'RESOURCE_LIMIT', 'indeterminate'],
];
const restoreCases = [
  ['local-reopen', 'LOCAL_READBACK_VERIFIED', valid],
  ['foreign', 'IDENTITY_MISMATCH'],
  ['other-id', 'IDENTITY_MISMATCH'],
  ['stale', 'REVISION_MISMATCH'],
  ['truncated-restore', 'ZIP_TRUNCATED'],
  ['missing-receipt', 'RECEIPT_UNAVAILABLE', 'indeterminate'],
  ['duplicate-receipt-key', 'RECEIPT_INVALID'],
  ['wrong-placement', 'RECEIPT_MISMATCH'],
  ['receipt-size', 'RECEIPT_MISMATCH'],
  ['receipt-digest', 'RECEIPT_MISMATCH'],
  ['substituted-pair', 'RECEIPT_MISMATCH'],
];

function exercise(directory) {
  function python(name, input) {
    const script = fileURLToPath(new URL(name + '.py', import.meta.url));
    return execFileSync('python3', ['-I', '-B', script, directory], { input, timeout: 15000 });
  }
  python('fixtures');
  const sample = id => readFileSync(join(directory, id + '.zip'));
  const observations = new Map(cases.map(([id]) => [id, reviewProjectArchive(sample(id))]));
  const original = observations.get('mixed');
  const source = JSON.parse(read('../../static/examples/research-project/mechanics-1.json'));
  assert.deepEqual(original.identity, {
    projectId: source.projectId, resourceIds: source.resources.map(r => r.resourceId),
  });
  assert.deepEqual(observations.get('inline').identity, original.identity);
  const bytes = sample('mixed');
  const receipt = python('store', bytes);
  const stored = sample('stored');
  assert.deepEqual(stored, bytes);
  const change = fields => encode({ ...JSON.parse(receipt), ...fields });
  const restore = (id, returned = stored, proof = receipt) =>
    observations.set(id, reviewLocalRestore(original, proof, returned));
  restore('local-reopen');
  for (const id of ['foreign', 'other-id', 'stale']) restore(id, sample(id));
  restore('truncated-restore', sample('truncated'));
  restore('missing-receipt', stored, null);
  restore('duplicate-receipt-key', stored, Buffer.from('{"placement":"local",' + receipt.toString().slice(1)));
  restore('wrong-placement', stored, change({ placement: 'remote' }));
  restore('receipt-size', stored, change({ sizeBytes: bytes.length + 1 }));
  restore('receipt-digest', stored, change({ sha256: '0'.repeat(64) }));
  const stale = sample('stale');
  restore('substituted-pair', stale, change({ sha256: digest(stale), sizeBytes: stale.length }));
  return observations;
}

const inventory = await collectRequirementInventory();
const model = inventory.find(m => m.identifier === 'OMI-SPEC-360');
const profile = 'urn:omi:profile:case-coverage-review:0.2.0';
const inputs = [
  'run.mjs', 'fixtures.py', 'store.py', '../../static/examples/research-project/mechanics-1.json',
  '../../scripts/read-project-members.py', '../../scripts/container-archive-review.py',
  '../../scripts/review-project-archive.mjs', '../../scripts/review-research-project.mjs',
  '../../scripts/parse-unique-json.mjs', '../../static/schemas/research-project-0.1.schema.json',
];
const sources = Object.fromEntries(inputs.map(name => [name, digest(read(name))]));
const build = 'archive-review-' + digest(encode(sources));

function assessment(operation, rows, observations) {
  const scope = {
    module: 'org.omi.research-project', schemaVersion: '0.1.0', operation,
    role: 'project-consumer', environment: 'node24-python312-linux', placement: 'local', evidence: 'synthetic',
  };
  const plan = {
    profile, specification: model.identifier, version: model.version, sourceSha256: model.sourceSha256,
    scope, role: scope.role, sources,
    cases: rows.map(([id, number, code, outcome = 'invalid']) =>
      ({ id, requirement: 'REQ-PRJ-' + number, code, outcome })),
  };
  const results = plan.cases.map(({ id, code, outcome }) => {
    const observed = observations.get(id);
    const status = observed.outcome === outcome && observed.code === code ? 'pass' : 'fail';
    return { caseId: id, status, code: observed.code, outcome: observed.outcome };
  });
  const run = { profile, build, scope, planSha256: digest(encode(plan)), results };
  const report = reviewCaseCoverage(inventory, encode(plan), encode(run), build, scope);
  return { planText: JSON.stringify(plan), run, report };
}

assert.equal(process.platform, 'linux');
assert.match(process.version, /^v24\./);
assert.match(execFileSync('python3', ['--version'], { encoding: 'utf8' }), /^Python 3\.12\./);
const directory = mkdtempSync(join(tmpdir(), 'spec-360-archive-'));
try {
  const observations = exercise(directory);
  const assessments = [
    assessment('archive-read', cases, observations),
    assessment('local-archive-readback', restoreCases.map(([id, ...rest]) => [id, '010', ...rest]), observations),
  ];
  console.log(JSON.stringify({
    format: 'omi-project-archive-review', version: '0.1.0', completeConformance: false,
    original: observations.get('mixed'), assessments,
  }, null, 2));
  for (const { run, report } of assessments) {
    assert.deepEqual(run.results.filter(r => r.status !== 'pass'), []);
    assert.equal(report.coverage, 'incomplete');
  }
} finally {
  rmSync(directory, { recursive: true, force: true });
}
