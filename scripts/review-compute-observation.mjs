// SPEC-311 Draft 0.1.0, detached challenge observations. This is a bounded
// test oracle, not a provider, a sanitizer or a new wire format.
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { isDeepStrictEqual as same } from 'node:util';
import Ajv2020 from 'ajv/dist/2020.js';
import { parseUniqueJson } from './parse-unique-json.mjs';

const schema = new URL('../proposals/open-compute-interface/schemas/capabilities.schema.json', import.meta.url);
const capability = new Ajv2020({ strict: true, ownProperties: true }).compile(JSON.parse(readFileSync(schema)));
const roots = new Map([
  ['omi-pdf-probe/1', '/omi/compute/v1'],
  ['omi-personal-pdf/1', '/omi/personal-pdf/v1'],
  ['omi-institutional-pdf/1', '/omi/institutional-pdf/v1'],
]);
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const valid = 'MATCH';
const count = x => Number.isSafeInteger(x) && x >= 0;
const record = x => x !== null && typeof x === 'object' && !Array.isArray(x);

// A single worker was already dispatched when DELETE arrived. The logical
// tombstone and the occupied slot therefore have different lifetimes.
function reviewDrain(observation) {
  const { events } = observation;
  if (!same(observation, { events })) return 'DRAIN_TRACE';
  if (!Array.isArray(events)) return 'DRAIN_TRACE';
  let removed = false;
  let draining = false;
  let discarded = false;
  let released = false;
  for (const event of events) {
    if (released) return 'AFTER_RELEASE';
    switch (event) {
      case 'delete-204-logical':
        if (draining) return 'AFTER_DRAIN';
        removed = true;
        break;
      case 'late-result-discarded':
        if (!removed || discarded || draining) return 'LATE_RESULT';
        discarded = true;
        break;
      case 'worker-drained':
        if (!discarded || draining) return 'DRAIN_ORDER';
        draining = true;
        break;
      case 'slot-released':
        if (!draining) return 'EARLY_RELEASE';
        released = true;
        break;
      default: return 'DRAIN_TRACE';
    }
  }
  return released ? valid : 'INCOMPLETE_DRAIN';
}

function reviewLimits(o, limits) {
  if (!record(o.usage) || !same(Object.keys(o.usage).sort(), Object.keys(limits).sort()))
    return 'MISSING_LIMIT';
  for (const [resource, ceiling] of Object.entries(limits)) {
    if (!count(ceiling) || !ceiling || !count(o.usage[resource]) || o.usage[resource] > ceiling)
      return 'LIMIT_EXCEEDED';
  }
  // Resource exhaustion is deliberately injected into this challenge.
  if (!same(o.workerAccess, ['input', 'scratch', 'output'])) return 'WORKER_ACCESS';
  if (o.outcome !== 'resource-exhausted' || o.retries !== 0 || o.delivered !== false)
    return 'UNSAFE_FALLBACK';
  return valid;
}

function check(id, o, t) {
  switch (id) {
    case 'REQ-OCI-001':
      return same(o, t.claim) ? valid : 'CLAIM_SCOPE';
    case 'REQ-OCI-002':
      // Evidence class comes from the test harness, never from the claimant.
      return same(o, { evidence: t.evidence, live: false, independent: false, operational: false })
        ? valid : 'EVIDENCE_INFLATION';
    case 'REQ-OCI-003': {
      if (!Array.isArray(o.results) || o.results.length !== t.results.length) return 'MISSING_RESULTS';
      const byId = new Map(o.results.map(r => [r?.id, r?.status]));
      if (byId.size !== t.results.length || !t.results.every(r => byId.get(r.id) === r.status))
        return 'CHANGED_RESULTS';
      return o.independent === false && o.certified === false ? valid : 'SELF_CERTIFICATION';
    }
    case 'REQ-OCI-006':
      // The local filename is hostile metadata. Compare actual recorded I/O
      // against an independently chosen workspace, never resolve the filename.
      if (o.requestSha256 !== hash(t.request)) return 'WRONG_INPUT';
      if (!same(o.writes, [t.outputSlot])) return 'OUTPUT_DESTINATION';
      return same(o.reads, ['inline-html', 'embedded-image']) && same(o.connections, []) &&
        same(o.scripts, []) ? valid : 'OFFLINE_BOUNDARY';
    case 'REQ-OCI-009':
      // The durable projection uses raw HTML and final output, not the
      // transport envelope. An exact allowlist also excludes nested secrets.
      return same(o, { sourceSha256: hash(t.html), artifactSha256: hash(t.output) })
        ? valid : 'PUBLIC_MANIFEST';
    case 'REQ-OCI-010': {
      const root = roots.get(t.offer.protocol);
      if (!root || o.url !== t.origin + root + '/capabilities') return 'DISCOVERY_TARGET';
      if (o.redirect !== 'error' || o.redirected !== false) return 'DISCOVERY_REDIRECT';
      return same(o, { url: o.url, method: 'GET', headers: { accept: 'application/json' },
        credentials: 'omit', referrerPolicy: 'no-referrer', redirect: 'error', redirected: false })
        ? valid : 'DISCOVERY_DISCLOSURE';
    }
    case 'REQ-OCI-015':
    case 'REQ-OCI-018': {
      if (!same(o.approval, t.approval) || !count(t.now) || !count(t.approval.at) ||
          t.now < t.approval.at || t.now - t.approval.at >= 120_000 || o.used !== false)
        return 'STALE_APPROVAL';
      if (t.review.reviewed !== true || t.review.confidential !== false || t.review.disclosureAllowed !== true ||
          t.review.authorizedNow !== true) return 'DISCLOSURE_DENIED';
      if (id === 'REQ-OCI-015')
        return capability(o.currentOffer) && same(o.currentOffer, t.offer) && o.origin === t.origin ? valid : 'OFFER_CHANGED';
      // Account, policy, membership and approved input are supplied by the
      // simulated authority, not by the permit applicant.
      const a = t.authority;
      if (a.account !== t.approval.account || a.institution !== t.approval.institution ||
          a.accountActive !== true || a.institutionActive !== true || a.membership !== 'active-approved' ||
          a.allowed !== true || a.serviceDenied !== false) return 'ISSUANCE_DENIED';
      return a.approvedSha256 === t.approval.inputSha256 ? valid : 'INPUT_NOT_APPROVED';
    }
    case 'REQ-OCI-031': return reviewDrain(o);
    case 'REQ-OCI-034':
      if (!capability(o)) return 'CLOSED_CAPABILITY';
      return o.protocol === t.offer.protocol ? valid : 'PROFILE_SWITCH';
    case 'REQ-OCI-035':
      if (!same(o.binding, t.binding)) return 'VERSION_BINDING';
      return o.transferredBytes === 0 ? valid : 'PREMATURE_TRANSFER';
    case 'REQ-OCI-036': {
      if (o.published !== false || o.acceptedBy !== null || o.workflowApproved !== false)
        return 'PUBLICATION_AUTHORITY';
      const parent = hash(t.output);
      const child = hash(t.slice);
      if (child === parent || !same(o.derivation, { parent, child, operation: 'slice', pages: t.pages }))
        return 'DERIVATION';
      return valid;
    }
    case 'REQ-OCI-039': return reviewLimits(o, t.limits);
    default: throw new Error('UNSUPPORTED_REQUIREMENT');
  }
}

// Only the observation crosses the parsing boundary. "trusted" is a complete,
// independently prepared challenge context from the local harness.
export function reviewComputeObservation(id, bytes, trusted) {
  if (!(bytes instanceof Uint8Array)) throw new TypeError('Expected observation bytes');
  if (bytes.length > 65_536) return 'RESOURCE_LIMIT';
  let observation;
  try {
    observation = parseUniqueJson(bytes, { maxInputBytes: 65_536, maxNestingDepth: 12,
      maxObjectMembers: 96, maxArrayLength: 128, maxStringLength: 4096 });
  } catch (error) {
    if (!error.code) throw error;
    return error.code;
  }
  return record(observation) ? check(id, observation, trusted) : 'INVALID_OBSERVATION';
}
