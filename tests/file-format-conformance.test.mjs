import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

import { parseUniqueJson } from '../scripts/parse-unique-json.mjs';
import { validateDocument, validateRawDocument } from '../scripts/validate-file-format-fixtures.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const fixtureRoot = join(root, 'static/examples/omi-spec-320/0.3.0');

test('rejects operational credential aliases in current state and historical values without echoing secrets', async () => {
  const base = JSON.parse(await readFile(join(fixtureRoot, 'valid-history-extension.omi.json'), 'utf8'));
  for (const key of ['password', 'access_token', 'refresh-token', 'sessionId', 'session_identifier',
    'SESSION-TOKEN', 'client_secret', 'private_key', 'api_key', 'id_token', 'authorization_header', 'session_cookie']) {
    const document = structuredClone(base);
    document.extensions = { 'urn:example:credentials': [{ [key]: 'SYNTHETIC_SECRET_NOT_IN_DIAGNOSTICS' }] };
    const before = JSON.stringify(document);
    const findings = validateDocument(document).filter(item => item.code === 'FMT-FORBIDDEN-SECRET');
    assert.equal(findings.length, 1, key);
    assert.equal(findings[0].requirement, 'REQ-FMT-020');
    assert.ok(!JSON.stringify(findings).includes('SYNTHETIC_SECRET_NOT_IN_DIAGNOSTICS'));
    assert.equal(JSON.stringify(document), before);
  }
  const historical = structuredClone(base);
  historical.revisionHistory.revisions[0].extensions = { 'urn:example:old-account': { access_token: 'SYNTHETIC_OLD_SECRET' } };
  assert.ok(validateDocument(historical).some(item => item.code === 'FMT-FORBIDDEN-SECRET' && item.instancePath.startsWith('/revisionHistory/')));
});

test('credential checks preserve scholarly text and non-credential extension properties', async () => {
  const document = JSON.parse(await readFile(join(fixtureRoot, 'valid-minimal.omi.json'), 'utf8'));
  document.extensions = { 'urn:example:research': {
    text: 'A paper about access_token and passwords.', tokenCount: 10,
    passwordPolicy: 'research topic', privateKeyAlgorithm: 'RSA',
  } };
  assert.deepEqual(validateDocument(document).filter(item => item.code === 'FMT-FORBIDDEN-SECRET'), []);
});

test('accepts valid UTF-8 JSON and preserves Unicode, ordering, and numeric values', () => {
  const source = Buffer.from('{"text":"árvíztűrő 😀","values":[true,null,-12.5]}', 'utf8');
  assert.deepEqual(parseUniqueJson(source), {
    text: 'árvíztűrő 😀',
    values: [true, null, -12.5],
  });
});

test('rejects malformed UTF-8 bytes before replacement decoding can alter the input', () => {
  const bytes = Uint8Array.from([0x7b, 0x22, 0x74, 0x22, 0x3a, 0x22, 0xc3, 0x28, 0x22, 0x7d]);
  assert.throws(
    () => parseUniqueJson(bytes),
    (error) => error.code === 'INVALID_UTF8' && error.pointer === '/',
  );
  assert.deepEqual(validateRawDocument(bytes).map(({ code, instancePath, requirement }) => ({ code, instancePath, requirement })), [{
    code: 'FMT-INVALID-UTF8',
    instancePath: '/',
    requirement: 'REQ-FMT-006',
  }]);
});

test('rejects duplicate decoded member names and reports an RFC 6901 escaped pointer', () => {
  assert.throws(
    () => parseUniqueJson('{"items":[{"a/b~c":1,"a\\u002fb~c":2}]}'),
    (error) => error.code === 'DUPLICATE_KEY'
      && error.pointer === '/items/0/a~1b~0c',
  );
});

test('allows repeated names in separate objects and preserves __proto__ as inert data', () => {
  const value = parseUniqueJson('{"left":{"id":"a"},"right":{"id":"b"},"__proto__":{"polluted":true}}');
  assert.equal(value.left.id, 'a');
  assert.equal(value.right.id, 'b');
  assert.equal(Object.hasOwn(value, '__proto__'), true);
  assert.equal(Object.getPrototypeOf(value), Object.prototype);
  assert.equal({}.polluted, undefined);
});

test('rejects malformed JSON, unpaired surrogates, non-finite values, and unsafe integers', () => {
  for (const source of ['{"a":', '{"a":1} trailing', '{"a":NaN}', '[1,]']) {
    assert.throws(() => parseUniqueJson(source), SyntaxError, source);
  }
  assert.throws(() => parseUniqueJson('{"text":"\\ud800"}'), (error) => error.code === 'INVALID_UNICODE');
  assert.equal(parseUniqueJson('{"text":"\\ud83d\\ude00"}').text, '😀');
  assert.throws(() => parseUniqueJson('{"n":1e400}'), (error) => error.code === 'NON_FINITE_NUMBER');
  assert.throws(() => parseUniqueJson('{"n":9007199254740992}'), (error) => error.code === 'UNSAFE_INTEGER');
  assert.equal(parseUniqueJson('{"n":9007199254740991}').n, Number.MAX_SAFE_INTEGER);
  for (const source of ['{"n":NaN}', '{"n":Infinity}', '{"n":-Infinity}']) {
    assert.throws(() => parseUniqueJson(source), (error) => error.code === 'NON_FINITE_NUMBER');
  }
});

test('enforces byte, nesting, member, array, string, and diagnostic limits', async () => {
  const limitedCases = [
    ['{}', { maxInputBytes: 1 }],
    ['[[[]]]', { maxNestingDepth: 2 }],
    ['{"a":1,"b":2}', { maxObjectMembers: 1 }],
    ['[1,2]', { maxArrayLength: 1 }],
    ['{"s":"two"}', { maxStringLength: 2 }],
  ];
  for (const [source, parserLimits] of limitedCases) {
    assert.throws(
      () => parseUniqueJson(source, parserLimits),
      (error) => error.code === 'RESOURCE_LIMIT',
      source,
    );
  }

  const document = parseUniqueJson(await readFile(join(fixtureRoot, 'valid-minimal.omi.json')));
  document.forbiddenFields = Array.from(
    { length: 5 }, () => ({ accessToken: 'synthetic-secret' }),
  );
  const diagnostics = validateDocument(document, { maxDiagnostics: 2 });
  assert.equal(diagnostics.length, 2);
  assert.equal(diagnostics.at(-1).code, 'FMT-RESOURCE-LIMIT');
  assert.equal(diagnostics.at(-1).requirement, 'REQ-FMT-040');

  assert.deepEqual(validateRawDocument('{"a":"two"}', {
    parserLimits: { maxStringLength: 2 },
  }).map(({ code, requirement }) => ({ code, requirement })), [{
    code: 'FMT-RESOURCE-LIMIT',
    requirement: 'REQ-FMT-040',
  }]);
});

test('returns stable diagnostic codes and pointers without mutating validated documents', async () => {
  const valid = parseUniqueJson(await readFile(join(fixtureRoot, 'valid-minimal.omi.json')));
  const before = structuredClone(valid);
  assert.deepEqual(validateDocument(valid), []);
  assert.deepEqual(valid, before);

  const invalid = parseUniqueJson(await readFile(join(fixtureRoot, 'invalid-unresolved-reference.omi.json')));
  const first = validateDocument(invalid);
  const second = validateDocument(invalid);
  assert.deepEqual(first, second);
  assert.deepEqual(first.map(({ code, instancePath, requirement }) => ({ code, instancePath, requirement })), [{
    code: 'FMT-UNRESOLVED-REFERENCE',
    instancePath: '/annotations/0/targetBlockId',
    requirement: 'REQ-FMT-032',
  }]);
});

test('maps envelope, presence, timestamp, language, and URI failures to their requirements', async () => {
  const source = parseUniqueJson(await readFile(join(fixtureRoot, 'valid-minimal.omi.json')));
  const cases = [
    ['empty required title', (doc) => { doc.title = ''; }, 'REQ-FMT-012'],
    ['null required title', (doc) => { doc.title = null; }, 'REQ-FMT-012'],
    ['timestamp without offset', (doc) => { doc.createdAt = '2026-09-05T08:00:00'; }, 'REQ-FMT-013'],
    ['malformed language tag', (doc) => { doc.locale = 'not a tag'; }, 'REQ-FMT-014'],
    ['moving schema identifier', (doc) => { doc.schema = 'https://example.org/latest'; }, 'REQ-FMT-022'],
    ['wrong format version', (doc) => { doc.omi.version = '9.9.9'; }, 'REQ-FMT-023'],
    ['duplicate profile token', (doc) => { doc.omi.profiles.push('core-snapshot'); }, 'REQ-FMT-024'],
    ['non-semver dependency', (doc) => { doc.omi.specifications['OMI-SPEC-100'] = '^0.1'; }, 'REQ-FMT-025'],
    ['relative asset URI', (doc) => { doc.assets = [{ id: 'asset-1', mediaType: 'image/png', uri: 'images/a.png' }]; }, 'REQ-FMT-015'],
  ];

  for (const [label, mutate, requirement] of cases) {
    const document = structuredClone(source);
    mutate(document);
    const diagnostics = validateDocument(document);
    assert.ok(
      diagnostics.some((diagnostic) => diagnostic.severity === 'error' && diagnostic.requirement === requirement),
      `${label}: ${JSON.stringify(diagnostics)}`,
    );
  }
});


test('validates BCP 47 tags and preserves valid legacy and private-use forms', async () => {
  const source = parseUniqueJson(await readFile(join(fixtureRoot, 'valid-minimal.omi.json')));
  for (const tag of ['en-US', 'zh-Hant-TW', 'en-GB-oed', 'i-klingon', 'x-project']) {
    const document = structuredClone(source);
    document.locale = tag;
    assert.equal(
      validateDocument(document).some(({ requirement }) => requirement === 'REQ-FMT-014'),
      false,
      `expected ${tag} to be a well-formed BCP 47 tag`,
    );
  }

  const document = structuredClone(source);
  document.locale = 'en-US-AB';
  const diagnostics = validateDocument(document);
  assert.ok(diagnostics.some(({ code, instancePath, requirement }) =>
    code === 'FMT-LANGUAGE-TAG'
      && instancePath === '/locale'
      && requirement === 'REQ-FMT-014'));
});

test('redacts unresolved reference values and classifies revision-history rules', async () => {
  const minimal = parseUniqueJson(await readFile(join(fixtureRoot, 'valid-minimal.omi.json')));
  const secretReference = 'restricted-manuscript-id-7f3a';
  const unresolved = structuredClone(minimal);
  unresolved.annotations = [{
    id: 'annotation-private',
    targetBlockId: secretReference,
  }];
  const unresolvedDiagnostics = validateDocument(unresolved);
  assert.ok(unresolvedDiagnostics.some(({ requirement }) => requirement === 'REQ-FMT-032'));
  assert.equal(JSON.stringify(unresolvedDiagnostics).includes(secretReference), false);

  const history = parseUniqueJson(await readFile(join(fixtureRoot, 'valid-history-extension.omi.json')));
  const mismatchedHead = structuredClone(history);
  mismatchedHead.headRevisionId = 'revision-1';
  assert.ok(validateDocument(mismatchedHead).some(({ requirement, code }) =>
    requirement === 'REQ-FMT-036' && code === 'FMT-HISTORY-HEAD-MISMATCH'));

  const missingHead = structuredClone(history);
  missingHead.revisionHistory.headRevisionId = secretReference;
  const missingHeadDiagnostics = validateDocument(missingHead);
  assert.ok(missingHeadDiagnostics.some(({ requirement }) => requirement === 'REQ-FMT-036'));
  assert.equal(JSON.stringify(missingHeadDiagnostics).includes(secretReference), false);

  const complete = structuredClone(history);
  complete.revisionHistory.revisions[1].parentRevisionIds = [secretReference];
  const completeDiagnostics = validateDocument(complete);
  assert.ok(completeDiagnostics.some(({ requirement }) => requirement === 'REQ-FMT-037'));
  assert.equal(JSON.stringify(completeDiagnostics).includes(secretReference), false);

  for (const completeness of ['partial', 'shallow']) {
    const bounded = structuredClone(complete);
    bounded.revisionHistory.completeness = completeness;
    bounded.revisionHistory.omissionNotice = 'Earlier history is outside this package.';
    assert.equal(
      validateDocument(bounded).some(({ requirement }) => requirement === 'REQ-FMT-037'),
      false,
      `${completeness} history should allow an explicitly declared boundary`,
    );
  }
});

test('orders multiple diagnostics by JSON Pointer, then code and requirement', async () => {
  const document = parseUniqueJson(await readFile(join(fixtureRoot, 'valid-minimal.omi.json')));
  const firstSection = document.sections[0];
  document.updatedAt = '2026-01-01T00:00:00Z';
  document.accessToken = 'synthetic-secret';
  firstSection.blocks[0].id = firstSection.id;

  const diagnostics = validateDocument(document);
  assert.deepEqual(diagnostics.map(({ code, instancePath }) => ({ code, instancePath })), [
    { code: 'FMT-FORBIDDEN-SECRET', instancePath: '/accessToken' },
    { code: 'FMT-DUPLICATE-ID', instancePath: '/sections/0/blocks/0/id' },
    { code: 'FMT-TIMESTAMP-ORDER', instancePath: '/updatedAt' },
  ]);
  assert.deepEqual(diagnostics, validateDocument(document));
});

test('keeps schema references local so validation needs no network lookup', async () => {
  const schema = JSON.parse(await readFile(join(root, 'static/schemas/omi-manuscript-0.3.schema.json'), 'utf8'));
  const refs = [];
  const pending = [schema];
  while (pending.length) {
    const current = pending.pop();
    if (!current || typeof current !== 'object') continue;
    for (const [key, value] of Object.entries(current)) {
      if (key === '$ref') refs.push(value);
      else if (value && typeof value === 'object') pending.push(value);
    }
  }
  assert.ok(refs.length > 0);
  assert.ok(refs.every((ref) => ref.startsWith('#/')));
});

test('Draft annotation numbering admits literal values without changing its identity', async () => {
  const base = JSON.parse(await readFile(join(fixtureRoot, 'valid-history-extension.omi.json'), 'utf8'));
  const check = (number, custom) => {
    const doc = structuredClone(base);
    if (number !== undefined) doc.annotations[0].noteExplicitNumber = number;
    if (custom !== undefined) doc.annotations[0].noteCustomMark = custom;
    return validateDocument(doc);
  };
  assert.deepEqual(check(0), []);
  assert.deepEqual(check(2147483647), []);
  assert.deepEqual(check(undefined, '*'), []);
  for (const [number, custom] of [[-1, undefined], [1.5, undefined], [2147483648, undefined], [1, '*'], [undefined, 'x']]) {
    assert.ok(check(number, custom).some(item => item.instancePath.startsWith('/annotations/0')));
  }
});
