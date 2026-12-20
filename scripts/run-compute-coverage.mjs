import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { reviewCaseCoverage } from './review-case-coverage.mjs';
import { reviewComputeObservation } from './review-compute-observation.mjs';
import { collectRequirementInventory } from './spec-requirement-inventory.mjs';
import { computeChallenges } from '../tests/fixtures/compute-observations.mjs';

const encode = value => Buffer.from(JSON.stringify(value));
const digest = value => createHash('sha256').update(value).digest('hex');
const read = file => readFile(new URL('../' + file, import.meta.url));
const profile = 'urn:omi:profile:case-coverage-review:0.2.0';

export async function runComputeCoverage(build) {
  const inventory = await collectRequirementInventory();
  const model = inventory.find(m => m.identifier === 'OMI-SPEC-311');
  const roleMap = JSON.parse(await read('static/examples/open-compute/role-map-1.json'));
  const historical = JSON.parse(await read('proposals/open-compute-interface/conformance/requirement-coverage.json'));
  const challenges = computeChallenges();
  const inputs = [
    'scripts/review-compute-observation.mjs', 'tests/fixtures/compute-observations.mjs',
    'scripts/run-compute-coverage.mjs', 'scripts/parse-unique-json.mjs',
    'scripts/review-case-coverage.mjs', 'static/examples/open-compute/role-map-1.json',
    'proposals/open-compute-interface/SHA256SUMS',
  ];
  const sources = {};
  for (const path of inputs) sources[path] = digest(await read(path));
  const roles = new Set(challenges.map(c => c.role));
  const assessments = [];
  const totals = { pass: 0, fail: 0, error: 0 };

  for (const role of roles) {
    const cases = challenges.filter(c => c.role === role);
    const scope = { module: 'org.omi.open-compute', schemaVersion: model.version,
      operation: 'review-detached-observation', role, environment: 'node-' + process.versions.node,
      placement: 'local', evidence: 'synthetic' };
    const plan = { profile, specification: model.identifier, version: model.version,
      sourceSha256: model.sourceSha256, role, scope, cases: cases.map(c => ({
        id: c.id, requirement: c.requirement, expected: c.expected,
        observationSha256: digest(c.bytes), referenceSha256: digest(encode(c.trusted)),
      })) };
    const planBytes = encode(plan);
    const results = cases.map(c => {
      try {
        const observed = reviewComputeObservation(c.requirement, c.bytes, c.trusted);
        return { caseId: c.id, status: observed === c.expected ? 'pass' : 'fail', observed };
      } catch {
        return { caseId: c.id, status: 'error' };
      }
    });
    for (const result of results) totals[result.status]++;
    const run = { profile, scope, build, planSha256: digest(planBytes), results };
    const report = reviewCaseCoverage(inventory, planBytes, encode(run), build, scope);
    assessments.push({ planText: planBytes.toString('utf8'), run, report });
  }

  // This is a coverage index, not an aggregation of passes across roles.
  const index = model.requirements.map(requirement => {
    const { clause } = roleMap.clauses.find(c => c.requirement === requirement);
    const original = historical.requirements.find(r => r.requirement === clause);
    const current = challenges.filter(c => c.requirement === requirement);
    return { requirement, clause, historicalStatus: original.offlineStatus,
      historicalTestNames: original.tests, detachedCases: current.map(c => c.id),
      externalReviewRequired: true, remainingEvidence: original.remainingEvidence };
  });
  return { suite: 'omi-311-detached/0.1.0', independent: false, completeConformance: false,
    historicalSuiteRerun: false, sources, totals, index, assessments };
}

// Publish mappings and limits only. Run results belong to a specific build.
export function coverageIndex(result) {
  const { report } = result.assessments[0];
  return { specification: report.specification, version: report.version, sourceSha256: report.sourceSha256,
    suite: result.suite, sources: result.sources, independent: false, completeConformance: false,
    scope: 'Offline test index only. Historical test names and synthetic case IDs are not execution results.',
    requirements: result.index };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const build = process.argv[2];
  if (!build?.trim()) throw new Error('Usage: node scripts/run-compute-coverage.mjs BUILD');
  const result = await runComputeCoverage(build);
  const output = process.argv[3] === '--index' ? coverageIndex(result) : result;
  console.log(JSON.stringify(output, null, 2));
  if (result.totals.fail || result.totals.error) process.exitCode = 1;
}
