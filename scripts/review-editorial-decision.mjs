import {createHash} from 'node:crypto';
import {resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {parseUniqueJson} from './parse-unique-json.mjs';
import {limitedFile} from './read-limited-file.mjs';

const profile = 'urn:omi:profile:editorial-decision-review:0.1.0';
const maxBytes = 256 * 1024;
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const digest = value => typeof value === 'string' && /^[a-f0-9]{64}$/.test(value) && value.length === 64;
const ref = value => typeof value === 'string' && value.length <= 256 && value.trim().length > 0;
const record = shape => value => value !== null && typeof value === 'object' && !Array.isArray(value)
  && Object.keys(value).length === Object.keys(shape).length
  && Object.entries(shape).every(([key, valid]) => Object.hasOwn(value, key) && valid(value[key]));

const snapshot = record({documentId: ref, revisionId: ref, objectId: ref, text: value => typeof value === 'string'});
const proposal = record({profile: value => value === profile, proposalId: ref, generatorRef: ref,
  baseSha256: digest, proposedSha256: digest});
const decision = record({proposalSha256: digest, actorRef: ref, disposition: value => ['accept', 'reject', 'defer'].includes(value)});

// The caller supplies the observed canonical state and editorial decision independently.
// This checks byte bindings and scope; authorization and committing a revision belong to the editor.
export function reviewEditorialDecision(baseBytes, proposedBytes, proposalBytes, decisionBytes) {
  const inputs = [
    ['current', baseBytes, snapshot], ['proposed', proposedBytes, snapshot],
    ['proposal', proposalBytes, proposal], ['decision', decisionBytes, decision],
  ];
  const digests = {};
  const values = {};
  const stop = (outcome, code, input) => ({profile, outcome, code, ...(input && {input}), digests});
  for (const [name, bytes, valid] of inputs) {
    if (!(bytes instanceof Uint8Array)) return stop('indeterminate', 'MISSING_INPUT', name);
    if (bytes.length > maxBytes) return stop('indeterminate', 'INPUT_LIMIT', name);
    digests[name] = hash(bytes);
    try {
      values[name] = parseUniqueJson(bytes, {maxInputBytes: maxBytes, maxNestingDepth: 8});
    } catch (error) {
      return stop('indeterminate', error.code ?? 'INVALID_JSON', name);
    }
    if (!valid(values[name])) return stop('indeterminate', 'UNSUPPORTED_RECORD', name);
  }
  const {current, proposed, proposal: change, decision: observed} = values;
  if (observed.proposalSha256 !== digests.proposal) return stop('mismatched', 'DECISION_FOR_DIFFERENT_PROPOSAL');
  if (current.documentId !== proposed.documentId || current.objectId !== proposed.objectId)
    return stop('mismatched', 'TARGET_CHANGED');
  if (change.baseSha256 !== digests.current) return stop('mismatched', 'BASE_CHANGED');
  if (change.proposedSha256 !== digests.proposed) return stop('mismatched', 'PROPOSED_RESULT_CHANGED');
  if (current.revisionId === proposed.revisionId) return stop('mismatched', 'REVISION_REUSED');

  return {profile, outcome: 'matched', disposition: observed.disposition, digests};
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const paths = process.argv.slice(2);
  if (paths.length !== 4) {
    console.error('Usage: node scripts/review-editorial-decision.mjs CURRENT.json PROPOSED.json PROPOSAL.json DECISION.json');
    process.exitCode = 2;
  } else {
    try {
      const inputs = await Promise.all(paths.map(path => limitedFile(path, maxBytes)));
      const report = reviewEditorialDecision(...inputs);
      console.log(JSON.stringify(report, null, 2));
      process.exitCode = {matched: 0, mismatched: 1, indeterminate: 2}[report.outcome];
    } catch (error) {
      console.log(JSON.stringify({profile, outcome: 'indeterminate', code: error.message === 'INPUT_LIMIT' ? 'INPUT_LIMIT' : 'INPUT_UNAVAILABLE'}));
      process.exitCode = 2;
    }
  }
}
