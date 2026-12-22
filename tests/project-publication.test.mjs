import { spawnSync } from 'node:child_process';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { reviewStudioPublication } from '../scripts/review-studio-publication.mjs';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { profile, reviewProjectPublication } from '../scripts/review-project-publication.mjs';

const encode = value => Buffer.from(JSON.stringify(value));
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const original = JSON.parse(readFileSync(new URL('../static/examples/research-project/0.1.json', import.meta.url)));
const fixture = () => ({
  ...structuredClone(original),
  description: 'Kutatási összefoglaló — árvíztűrő tükörfúrógép',
  language: 'hu-HU',
  keywords: ['történelem', 'Sárospatak'],
  privateNotes: ['synthetic private note'],
  contributors: [{ name: 'Synthetic participant' }],
  providerBinding: { url: 'https://storage.invalid/private?token=SYNTHETIC' },
});
const fields = ['title', 'description', 'language', 'keywords'];
const decide = (source, output, selection = fields) => ({
  profile, projectId: JSON.parse(source).projectId, sourceSha256: hash(source),
  outputSha256: hash(output), audience: 'public', disposition: 'approve', fields: selection,
});
function scenario({ selection = fields, changeSource = () => {}, changeOutput = () => {},
  changeDecision = () => {} } = {}) {
  const project = fixture();
  changeSource(project);
  const output = {
    format: 'omi-public-project-metadata', version: '0.1.0',
    metadata: Object.fromEntries(selection.map(field => [field, structuredClone(project[field])])),
  };
  changeOutput(output);
  const sourceBytes = encode(project);
  const outputBytes = encode(output);
  const decision = decide(sourceBytes, outputBytes, selection);
  changeDecision(decision);
  return [sourceBytes, outputBytes, encode(decision)];
}
const evaluate = options => reviewProjectPublication(...scenario(options));
const rejected = (options, code) => assert.deepEqual(evaluate(options), { outcome: 'invalid', code });

test('REQ-PRJ-021/022: explicitly reviewed multilingual metadata is a distinct, materialized output', () => {
  const inputs = scenario();
  const before = inputs.map(bytes => Buffer.from(bytes));
  assert.deepEqual(reviewProjectPublication(...inputs), { outcome: 'valid-within-scope', code: 'MATCH' });
  assert.deepEqual(inputs, before);
  const output = JSON.parse(inputs[1]);
  assert.deepEqual(Object.keys(output.metadata), fields);
  for (const privateValue of ['synthetic private note', 'Synthetic participant', 'SYNTHETIC',
    original.projectId, original.resources[0].resourceId, 'unrecognized', 'urn:example:project'])
    assert.ok(!inputs[1].includes(privateValue));
});

test('REQ-PRJ-022: single-field selection denies all other metadata by default', () => {
  const inputs = scenario({ selection: ['title'] });
  assert.deepEqual(JSON.parse(inputs[1]).metadata, { title: original.title });
  assert.equal(reviewProjectPublication(...inputs).code, 'MATCH');
});

test('REQ-PRJ-021: no implicit publication, including incorrect audience and missing approval', () => {
  for (const disposition of ['reject', 'defer', 'pending', null]) {
    rejected({ changeDecision: d => d.disposition = disposition }, 'PUBLICATION_NOT_APPROVED');
  }
  rejected({ changeDecision: d => d.audience = 'private' }, 'PUBLICATION_NOT_APPROVED');
  rejected({ changeDecision: d => delete d.disposition }, 'INVALID_DECISION');
  rejected({ changeDecision: d => d.profile = 'other' }, 'INVALID_DECISION');
  rejected({ changeDecision: d => d.outputSha256 = 'f'.repeat(63) }, 'INVALID_DECISION');
  assert.equal(reviewProjectPublication(...scenario().slice(0, 2)).outcome, 'indeterminate');
});

test('REQ-PRJ-021: approval binds current source bytes and project identity', () => {
  const [source, output, decision] = scenario();
  const updated = JSON.parse(source);
  updated.privateNotes.push('new private note');
  assert.equal(reviewProjectPublication(encode(updated), output, decision).code, 'STALE_OR_DIFFERENT_SOURCE');
  updated.projectId = 'urn:uuid:00a00000-0000-0000-0000-000000000001';
  assert.equal(reviewProjectPublication(encode(updated), output, decision).code, 'STALE_OR_DIFFERENT_SOURCE');
  rejected({ changeDecision: d => d.projectId = 'other' }, 'STALE_OR_DIFFERENT_SOURCE');
  assert.equal(reviewProjectPublication(Buffer.concat([source, Buffer.from('\n')]), output, decision).code,
    'STALE_OR_DIFFERENT_SOURCE');
});

test('REQ-PRJ-021: approval binds exact reviewed artifact bytes, not just parsed metadata', () => {
  const [source, output, decision] = scenario();
  const altered = JSON.parse(output);
  altered.metadata.title += '!';
  assert.equal(reviewProjectPublication(source, encode(altered), decision).code, 'OUTPUT_DIGEST_MISMATCH');
  assert.equal(reviewProjectPublication(source, Buffer.concat([output, Buffer.from('\n')]), decision).code,
    'OUTPUT_DIGEST_MISMATCH');
});

test('REQ-PRJ-022: a private envelope, resource, source reference or extension is never a public projection', () => {
  const [source] = scenario();
  const review = encode(decide(source, source));
  assert.equal(reviewProjectPublication(source, source, review).code, 'UNREVIEWED_OUTPUT_FIELDS');
  for (const key of ['projectId', 'resources', 'extensions', 'providerBinding', 'sourceSha256', 'decision', 'contributors']) {
    rejected({ changeOutput: output => output[key] = 'synthetic private value' }, 'UNREVIEWED_OUTPUT_FIELDS');
    rejected({ changeOutput: output => output.metadata[key] = 'synthetic private value' }, 'UNREVIEWED_OUTPUT_FIELDS');
  }
});

test('REQ-PRJ-022: even an explicitly selected private or unknown field is outside this profile', () => {
  for (const key of ['privateNotes', 'contributors', 'resources', 'providerBinding', 'extensions', 'projectId', 'unknown']) {
    rejected({ changeDecision: d => d.fields = [key] }, 'UNSUPPORTED_SELECTION');
  }
  rejected({ changeDecision: d => d.fields = [] }, 'UNSUPPORTED_SELECTION');
  rejected({ changeDecision: d => d.fields = ['title', 'title'] }, 'UNSUPPORTED_SELECTION');
  rejected({ changeDecision: d => d.fields = [null] }, 'UNSUPPORTED_SELECTION');
});

test('REQ-PRJ-021/022: no missing, injected or transformed values even under a matching output digest', () => {
  rejected({ changeSource: p => delete p.description, changeOutput: o => o.metadata.description = 'invented' },
    'SOURCE_FIELD_MISSING');
  rejected({ changeOutput: o => delete o.metadata.description }, 'UNREVIEWED_OUTPUT_FIELDS');
  rejected({ changeOutput: o => o.metadata.title = 'Different title' }, 'PROJECTION_VALUE_MISMATCH');
  rejected({ changeOutput: o => o.metadata.keywords.reverse() }, 'PROJECTION_VALUE_MISMATCH');
  rejected({ changeOutput: o => o.metadata.description = { text: 'synthetic', secret: 'private' } },
    'UNSUPPORTED_PUBLIC_VALUE');
});

test('REQ-PRJ-022: the narrow link-free profile refuses provider URLs and nested values', () => {
  for (const description of ['https://provider.invalid/?token=SYNTHETIC',
    'ftp://user:pass@provider.invalid', '//provider.invalid/private',
    'Read www.provider.invalid/private', 'file:///local/private', 'mailto:private@example.invalid',
    'data:text/plain,synthetic', 'private\u0000text', 'x'.repeat(4001)]) {
    rejected({ changeSource: p => p.description = description }, 'UNSUPPORTED_PUBLIC_VALUE');
  }
  rejected({ changeSource: p => p.keywords = [{ term: 'public', hidden: 'private' }] }, 'UNSUPPORTED_PUBLIC_VALUE');
  rejected({ changeSource: p => p.keywords = ['one', 'https://provider.invalid/?token=SYNTHETIC'] },
    'UNSUPPORTED_PUBLIC_VALUE');
  rejected({ changeSource: p => p.language = 'hu https://provider.invalid' }, 'UNSUPPORTED_PUBLIC_VALUE');
});

test('REQ-PRJ-021: source must be a supported, validated inline project', () => {
  rejected({ changeSource: p => p.resources.push(p.resources[0]) }, 'DUPLICATE_RESOURCE_ID');
  rejected({ changeSource: p => delete p.createdAt }, 'ENVELOPE_SCHEMA_INVALID');
  assert.deepEqual(evaluate({ changeSource: p => p.version = '9.0.0' }),
    { outcome: 'indeterminate', code: 'UNSUPPORTED_VERSION' });
  assert.deepEqual(evaluate({ changeSource: p => {
    const resource = p.resources[0];
    delete resource.inline;
    Object.assign(resource, { path: 'resources/source.json', sizeBytes: 0, sha256: '0'.repeat(64) });
  } }), { outcome: 'indeterminate', code: 'MEMBER_UNAVAILABLE' });
});

test('REQ-PRJ-021: malformed, ambiguous, oversized or unavailable inputs cannot establish approval', () => {
  const inputs = scenario();
  for (const index of [0, 1, 2]) {
    for (const bytes of [Buffer.from('{"a":1,"a":2}'), Buffer.from([0xff]), Buffer.from('{')]) {
      const bad = inputs.slice();
      bad[index] = bytes;
      assert.equal(reviewProjectPublication(...bad).outcome, 'invalid');
    }
    const missing = inputs.slice();
    missing[index] = null;
    assert.equal(reviewProjectPublication(...missing).code, 'MISSING_INPUT');
    const tooLarge = inputs.slice();
    tooLarge[index] = Buffer.alloc([8 * 1024 * 1024 + 1, 64 * 1024 + 1, 8 * 1024 + 1][index]);
    assert.deepEqual(reviewProjectPublication(...tooLarge), { outcome: 'indeterminate', code: 'RESOURCE_LIMIT' });
  }
});

function studioPair(options) {
  const [source, output, decision] = scenario(options);
  const record = { format: 'omi-private-publication-review', version: '0.1.0',
    sourceText: source.toString(), decisionText: decision.toString() };
  return [output, encode(record)];
}

test('SPEC-360: Studio evidence preserves exact metadata bindings and rejects ambiguous files', () => {
  const [output, evidence] = studioPair();
  assert.deepEqual(reviewStudioPublication(output, evidence), { outcome: 'valid-within-scope', code: 'MATCH' });
  assert.equal(reviewStudioPublication(Buffer.concat([output, Buffer.from('\n')]), evidence).code, 'OUTPUT_DIGEST_MISMATCH');
  const record = JSON.parse(evidence);
  assert.equal(reviewStudioPublication(output, encode({ ...record, sourceText: record.sourceText + ' ' })).code,
    'STALE_OR_DIFFERENT_SOURCE');
  assert.equal(reviewStudioPublication(...studioPair({ changeDecision: d => { d.disposition = 'reject'; } })).code,
    'PUBLICATION_NOT_APPROVED');
  assert.equal(reviewStudioPublication(...studioPair({ changeDecision: d => { d.profile = 'unknown'; } })).code,
    'UNSUPPORTED_PROFILE');
  for (const other of [Buffer.from([255]), output, encode({ ...record, version: '2' }), encode({ ...record, extra: true }),
    Buffer.from(evidence.toString().replace('{', '{"format":"duplicate",')),
    encode({ ...record, decisionText: record.decisionText.replace('{', '{"profile":"duplicate",') }),
    encode({ ...record, sourceText: record.sourceText.replace('{', '{"title":"duplicate",') })]) {
    assert.notEqual(reviewStudioPublication(output, other).outcome, 'valid-within-scope');
  }
  assert.equal(reviewStudioPublication(output, Buffer.alloc(17 * 1024 * 1024)).code, 'RESOURCE_LIMIT');
  assert.equal(reviewStudioPublication(undefined, evidence).outcome, 'indeterminate');
});

test('SPEC-360: the offline Studio verifier emits only a result and distinct exit codes', t => {
  const directory = mkdtempSync(join(tmpdir(), 'omi-private-review-'));
  t.after(() => rmSync(directory, { recursive: true, force: true }));
  const cli = fileURLToPath(new URL('../scripts/review-studio-publication.mjs', import.meta.url));
  const [output, evidence] = studioPair();
  const pub = join(directory, 'public.json'), privateFile = join(directory, 'private.json');
  writeFileSync(pub, output);
  writeFileSync(privateFile, evidence);
  function check(args, status, result) {
    const run = spawnSync(process.execPath, [cli, ...args], { encoding: 'utf8' });
    assert.equal(run.status, status);
    assert.equal(run.stderr, '');
    assert.equal(run.stdout, JSON.stringify(result) + '\n');
  }
  check([pub, privateFile], 0, { outcome: 'valid-within-scope', code: 'MATCH' });
  writeFileSync(pub, Buffer.concat([output, Buffer.from(' ')]));
  check([pub, privateFile], 1, { outcome: 'invalid', code: 'OUTPUT_DIGEST_MISMATCH' });
  check([pub, join(directory, 'missing-private.json')], 2, { outcome: 'indeterminate', code: 'INPUT_UNAVAILABLE' });
  check([pub], 2, { outcome: 'indeterminate', code: 'EXPECTED_PUBLIC_AND_PRIVATE_FILES' });
});
