import { readFileSync } from 'node:fs';
import { isDeepStrictEqual } from 'node:util';
import Ajv2020 from 'ajv/dist/2020.js';
import { createHash } from 'node:crypto';
import { open } from 'node:fs/promises';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseUniqueJson } from './parse-unique-json.mjs';
import { collectRequirementInventory } from './spec-requirement-inventory.mjs';

const maxBytes = 1024 * 1024;
const profile = 'urn:omi:profile:case-coverage-review:0.1.0';
const scoped = 'urn:omi:profile:case-coverage-review:0.2.0';
const validateScope = new Ajv2020({ strict: true, ownProperties: true }).compile(
  JSON.parse(readFileSync(new URL('../static/schemas/module-assessment-scope-1.schema.json', import.meta.url))),
);
const statuses = new Set(['pass', 'fail', 'skip', 'error', 'not-run']);
const token = value => typeof value === 'string' && value.trim().length > 0 && value.length <= 256;

function record(bytes) {
  if (!(bytes instanceof Uint8Array) || bytes.byteLength > maxBytes) throw new Error('INPUT_LIMIT');
  const value = parseUniqueJson(bytes, { maxArrayLength: 4096, maxNestingDepth: 8, maxStringLength: 256 });
  if (value?.profile !== profile && value?.profile !== scoped) throw new Error('UNSUPPORTED_PROFILE');
  return value;
}

// inventory and expectedBuild are supplied independently of the reported run.
export function reviewCaseCoverage(inventory, planBytes, runBytes, expectedBuild, expectedScope) {
  const plan = record(planBytes);
  const run = record(runBytes);
  if (plan.profile !== run.profile) throw new Error('PROFILE_MISMATCH');
  if (plan.profile === scoped) {
    if (!validateScope(expectedScope) || plan.role !== expectedScope.role ||
        !isDeepStrictEqual(plan.scope, expectedScope) || !isDeepStrictEqual(run.scope, expectedScope))
      throw new Error('SCOPE_MISMATCH');
  } else if (expectedScope !== undefined || Object.hasOwn(plan, 'scope') || Object.hasOwn(run, 'scope')) {
    throw new Error('SCOPED_PROFILE_REQUIRED');
  }
  const model = inventory.find(item => item.identifier === plan.specification);
  if (!model || model.version !== plan.version || model.sourceSha256 !== plan.sourceSha256)
    throw new Error('SPECIFICATION_MISMATCH');
  if (run.planSha256 !== createHash('sha256').update(planBytes).digest('hex'))
    throw new Error('PLAN_DIGEST_MISMATCH');
  if (!token(expectedBuild) || run.build !== expectedBuild) throw new Error('BUILD_MISMATCH');
  if (!token(plan.role) || !Array.isArray(plan.cases) || !plan.cases.length || !Array.isArray(run.results))
    throw new Error('INVALID_RECORD');

  const byRequirement = new Map(model.requirements.map(id => [id, []]));
  const cases = new Map();
  for (const entry of plan.cases) {
    if (!token(entry?.id) || cases.has(entry.id) || !byRequirement.has(entry.requirement))
      throw new Error('INVALID_CASE_MAPPING');
    cases.set(entry.id, entry.requirement);
    byRequirement.get(entry.requirement).push(entry.id);
  }
  const results = new Map();
  for (const row of run.results) {
    if (!cases.has(row?.caseId) || results.has(row.caseId) || !statuses.has(row.status))
      throw new Error('INVALID_CASE_RESULT');
    results.set(row.caseId, row.status);
  }
  const requirements = Array.from(byRequirement, ([id, ids]) => {
    const cases = ids.map(caseId => ({ caseId, status: results.get(caseId) ?? 'not-run' }));
    let outcome = 'unmapped';
    if (cases.some(c => c.status === 'fail')) outcome = 'reported-failure';
    else if (cases.length) outcome = cases.every(c => c.status === 'pass') ? 'reported-pass' : 'incomplete';
    return { id, outcome, cases };
  });
  let coverage = 'incomplete';
  if (requirements.some(r => r.outcome === 'reported-failure')) coverage = 'reported-failure';
  else if (requirements.every(r => r.outcome === 'reported-pass')) coverage = 'all-mapped-cases-passed';
  return { ...(plan.profile === scoped ? { profile: scoped, scope: plan.scope } : {}),
    specification: model.identifier, version: model.version, sourceSha256: model.sourceSha256,
    role: plan.role, build: expectedBuild, planSha256: run.planSha256, coverage, requirements };
}

async function readRecord(path) {
  const file = await open(path, 'r');
  try {
    if (!(await file.stat()).isFile()) throw new Error('EXPECTED_REGULAR_FILE');
    const buffer = Buffer.alloc(maxBytes + 1);
    let offset = 0;
    while (offset < buffer.length) {
      const { bytesRead } = await file.read(buffer, offset, buffer.length - offset);
      if (!bytesRead) break;
      offset += bytesRead;
    }
    if (offset > maxBytes) throw new Error('INPUT_LIMIT');
    return buffer.subarray(0, offset);
  } finally { await file.close(); }
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [plan, run, build, scope] = process.argv.slice(2);
  if (!plan || !run || !build) throw new Error('Usage: node scripts/review-case-coverage.mjs PLAN.json RUN.json EXPECTED_BUILD [EXPECTED_SCOPE.json]');
  const result = reviewCaseCoverage(await collectRequirementInventory(), await readRecord(plan), await readRecord(run), build,
    scope ? parseUniqueJson(await readRecord(scope), { maxNestingDepth: 4, maxStringLength: 256 }) : undefined);
  console.log(JSON.stringify(result, null, 2));
}
