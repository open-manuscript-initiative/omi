import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import Ajv2020 from 'ajv/dist/2020.js';
import { limitedFile } from './read-limited-file.mjs';
import { parseUniqueJson } from './parse-unique-json.mjs';

const schema = JSON.parse(readFileSync(new URL('../static/schemas/omi-pkp-pdf-delivery-review-0.1.schema.json', import.meta.url)));
const validate = new Ajv2020({ strict: true }).compile(schema);
const evidenceLimit = 256 * 1024;
const artifactLimit = 32 * 1024 * 1024;
const conflict = reason => ({ outcome: 'conflict', reason });
const unknown = reason => ({ outcome: 'indeterminate', reason });

export function reviewPkpPdfDelivery(evidence, artifact) {
  if (!validate(evidence)) return unknown('INVALID_EVIDENCE');
  if (!(artifact instanceof Uint8Array) || !artifact.length || artifact.length > artifactLimit) return unknown('ARTIFACT_UNAVAILABLE');
  const { expected, attempts } = evidence;
  if (expected.platform === 'omp' && expected.issueId !== null) return unknown('UNSUPPORTED_SCOPE');
  const digest = createHash('sha256').update(artifact).digest('hex');
  if (digest !== expected.sha256) return conflict('ARTIFACT_BYTES_CHANGED');

  let firstProof;
  let reused = false;
  let matched = 0;
  for (const { binding, receipt } of attempts) {
    // Includes local release/operation and trusted request route, which OJS does not echo.
    if (Object.keys(expected).some(key => binding[key] !== expected[key])) return conflict('REQUEST_BINDING_CHANGED');
    if (!receipt) continue;
    const ojs = expected.platform === 'ojs';
    if (ojs !== Object.hasOwn(receipt, 'galleyId') ||
        receipt.submissionId !== expected.submissionId || receipt.publicationId !== expected.publicationId ||
        (ojs ? receipt.issueId !== expected.issueId :
          receipt.installationId !== expected.installationId || receipt.contextId !== expected.contextId))
      return conflict('RECEIPT_DESTINATION_CHANGED');
    if (receipt.sha256 !== digest || receipt.buildId !== expected.buildId ||
        receipt.format !== expected.format || receipt.artifactFileName !== expected.fileName)
      return conflict('RECEIPT_ARTIFACT_CHANGED');
    const proof = [ojs ? receipt.galleyId : receipt.publicationFormatId, receipt.submissionFileId];
    if (firstProof && (firstProof[0] !== proof[0] || firstProof[1] !== proof[1])) return conflict('DIFFERENT_NATIVE_PROOF');
    if (firstProof && !receipt.unchanged) return conflict('REPLAY_REPORTED_WRITE');
    firstProof = proof;
    reused = receipt.unchanged;
    matched++;
  }
  if (!attempts.at(-1)?.receipt) return unknown('FINAL_RECEIPT_UNAVAILABLE');
  return { outcome: 'received', continuity: matched > 1 ? 'same-proof-observed' :
    reused ? 'reuse-reported' : 'prior-identity-unverified' };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  let result;
  try {
    if (process.argv.length !== 4) throw new Error('INPUT');
    const evidence = parseUniqueJson(await limitedFile(process.argv[2], evidenceLimit));
    result = reviewPkpPdfDelivery(evidence, await limitedFile(process.argv[3], artifactLimit));
  } catch {
    result = unknown('UNREADABLE_INPUT');
  }
  console.log(JSON.stringify(result));
  process.exitCode = {received: 0, conflict: 1, indeterminate: 2}[result.outcome];
}
