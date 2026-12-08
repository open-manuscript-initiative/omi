import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { collectRequirementInventory } from './spec-requirement-inventory.mjs';
import { reviewCaseCoverage } from './review-case-coverage.mjs';
import { reviewResearchProject } from './review-research-project.mjs';

const build = process.argv[2];
if (!build?.trim()) throw new Error('Usage: node scripts/run-research-project-coverage.mjs BUILD');
const inventory = await collectRequirementInventory();
const model = inventory.find(m => m.identifier === 'OMI-SPEC-360');
const golden = await readFile(new URL('../static/examples/research-project/0.1.json', import.meta.url));
const encode = value => Buffer.from(JSON.stringify(value));
const digest = value => createHash('sha256').update(value).digest('hex');
const original = JSON.parse(golden);

const duplicate = structuredClone(original);
duplicate.resources[1].resourceId = duplicate.resources[0].resourceId;
const member = Buffer.from('Synthetic source — Árvíz');
const external = structuredClone(original);
const descriptor = external.resources[0];
delete descriptor.inline;
Object.assign(descriptor, { path: 'resources/source.txt', sizeBytes: member.length, sha256: digest(member) });
const externalBytes = encode(external);

const checks = [
  { id: 'golden-envelope', requirement: 'REQ-PRJ-004', envelope: golden, expected: 'valid-within-scope' },
  { id: 'duplicate-resource', requirement: 'REQ-PRJ-006', envelope: encode(duplicate), expected: 'invalid', code: 'DUPLICATE_RESOURCE_ID' },
  { id: 'exact-member', requirement: 'REQ-PRJ-007', envelope: externalBytes, member, expected: 'valid-within-scope' },
  { id: 'changed-member', requirement: 'REQ-PRJ-007', envelope: externalBytes, member: Buffer.alloc(member.length), expected: 'invalid', code: 'MEMBER_DIGEST_MISMATCH' },
  { id: 'missing-member', requirement: 'REQ-PRJ-007', envelope: externalBytes, expected: 'indeterminate', code: 'MEMBER_UNAVAILABLE' },
];
const profile = 'urn:omi:profile:case-coverage-review:0.1.0';
const plan = {
  profile, specification: model.identifier, version: model.version, sourceSha256: model.sourceSha256,
  role: 'project-consumer',
  cases: checks.map(c => ({
    id: c.id, requirement: c.requirement, envelopeSha256: digest(c.envelope),
    memberSha256: c.member ? digest(c.member) : null, expected: c.expected, diagnostic: c.code ?? null,
  })),
};
const planBytes = encode(plan);
const results = checks.map(c => {
  const members = c.member ? new Map([[descriptor.path, c.member]]) : new Map();
  try {
    const observed = reviewResearchProject(c.envelope, members);
    const matches = observed.outcome === c.expected && (c.code
      ? observed.diagnostics.some(d => d.code === c.code)
      : observed.diagnostics.length === 0);
    return { caseId: c.id, status: matches ? 'pass' : 'fail', observed };
  } catch {
    return { caseId: c.id, status: 'error' };
  }
});
const run = { profile, build, planSha256: digest(planBytes), results };
const report = reviewCaseCoverage(inventory, planBytes, encode(run), build);
// Preserve exact plan bytes for digest reproduction, including across JSON serializers.
console.log(JSON.stringify({ planText: planBytes.toString('utf8'), run, report }, null, 2));
if (results.some(r => r.status !== 'pass')) process.exitCode = 1;
