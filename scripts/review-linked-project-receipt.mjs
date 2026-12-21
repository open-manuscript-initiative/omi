import validate from './linked-receipt-schema.mjs';
import { createHash } from 'node:crypto';
import { parseUniqueJson } from './parse-unique-json.mjs';

export const receiptLimit = 64 * 1024;
export const linkedFileLimit = 64 * 1024 * 1024;

// This is a byte comparison. Opening and validating the research project is
// a separate operation. An optional independent original anchors the pair.
export function reviewLinkedReceipt(file, receipt, original) {
  if (file == null || receipt == null) return { outcome: 'indeterminate', code: 'INPUT_MISSING' };
  const inputs = original === undefined ? [file, receipt] : [file, receipt, original];
  if (!inputs.every(input => input instanceof Uint8Array)) throw new TypeError('Expected file bytes');
  if (file.length > linkedFileLimit || receipt.length > receiptLimit || original?.length > linkedFileLimit)
    return { outcome: 'indeterminate', code: 'RESOURCE_LIMIT' };
  const invalid = { outcome: 'invalid', code: 'RECEIPT_INVALID' };
  let record;
  try {
    record = parseUniqueJson(receipt, { maxInputBytes: receiptLimit, maxNestingDepth: 2, maxObjectMembers: 4 });
  } catch { return invalid; }
  if (!validate(record)) return invalid;
  const sizeBytes = file.length;
  const sha256 = createHash('sha256').update(file).digest('hex');
  if (sizeBytes !== record.sizeBytes || sha256 !== record.sha256) {
    // A surviving backup never makes a failed primary check successful.
    let code = 'FILE_MISMATCH';
    if (original !== undefined) {
      const matches = original.length === record.sizeBytes &&
        createHash('sha256').update(original).digest('hex') === record.sha256;
      code = matches ? 'ORIGINAL_ONLY_MATCH' : 'NEITHER_MATCH';
    }
    return { outcome: 'invalid', code, sizeBytes, sha256 };
  }
  if (original && (sizeBytes !== original.length || !file.every((byte, i) => original[i] === byte)))
    return { outcome: 'invalid', code: 'ORIGINAL_MISMATCH', sizeBytes, sha256 };
  return { outcome: 'valid-within-scope', code: original ? 'ORIGINAL_MATCH' : 'RECEIPT_MATCH', sizeBytes, sha256 };
}
