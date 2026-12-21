import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import test from 'node:test';
import { receiptLimit, linkedFileLimit, reviewLinkedReceipt } from '../../scripts/review-linked-project-receipt.mjs';

const file = Buffer.from('{"title":"Árvíz 🌳"}\n');
const record = {
  profile: 'urn:omi:profile:linked-project-readback:0.1.0', placement: 'selected-file',
  sizeBytes: file.length, sha256: createHash('sha256').update(file).digest('hex'),
};
const encode = value => Buffer.from(JSON.stringify(value));
const receipt = encode(record);

test('byte equality and independent original equality are distinct observations', () => {
  assert.equal(reviewLinkedReceipt(file, receipt).code, 'RECEIPT_MATCH');
  assert.equal(reviewLinkedReceipt(file, receipt, file.slice()).code, 'ORIGINAL_MATCH');
  assert.equal(reviewLinkedReceipt(file, receipt, Buffer.from('earlier')).code, 'ORIGINAL_MISMATCH');
  // Change exactly one byte while preserving both length and JSON content.
  const sameSize = Buffer.from(file);
  assert.equal(sameSize.at(-1), 0x0a);
  sameSize[sameSize.length - 1] = 0x20;
  for (const other of [sameSize, file.subarray(0, -1),
    Buffer.concat([Buffer.from([239, 187, 191]), file]), Buffer.from(file.toString().normalize('NFD'))])
    assert.equal(reviewLinkedReceipt(other, receipt).code, 'FILE_MISMATCH');
});

test('rejects malformed, ambiguous, extended and wrong-scope receipts', () => {
  for (const bytes of [Buffer.from([255]), Buffer.from('null'), Buffer.from('[]'), Buffer.from('{}'),
    Buffer.from('{"\\u0073izeBytes":1,' + receipt.toString().slice(1)), ...[
      { profile: 'urn:omi:profile:local-project-receipt:0.1.0' }, { placement: 'cloud' }, { uri: 'private' },
      { sha256: record.sha256.toUpperCase() }, { sizeBytes: 0 }, { sizeBytes: '1' }, { sizeBytes: 1.5 },
    ].map(fields => encode({ ...record, ...fields }))])
    assert.equal(reviewLinkedReceipt(file, bytes).code, 'RECEIPT_INVALID');
  for (const fields of [{ sizeBytes: file.length + 1 }, { sha256: '0'.repeat(64) }])
    assert.equal(reviewLinkedReceipt(file, encode({ ...record, ...fields })).code, 'FILE_MISMATCH');
});

test('missing or oversized inputs cannot produce a match', () => {
  const large = new Uint8Array(linkedFileLimit + 1);
  for (const args of [[file], [undefined, receipt], [file, new Uint8Array(receiptLimit + 1)], [large, receipt], [file, receipt, large]])
    assert.equal(reviewLinkedReceipt(...args).outcome, 'indeterminate');
});

test('diagnose both copies without upgrading a failed primary or reporting the backup digest as primary', () => {
  const damaged = Buffer.from(file);
  damaged[0] = 0;
  for (const primary of [damaged, Buffer.alloc(0)]) {
    const observation = { outcome: 'invalid', sizeBytes: primary.length,
      sha256: createHash('sha256').update(primary).digest('hex') };
    for (const [original, code] of [[file, 'ORIGINAL_ONLY_MATCH'], [damaged, 'NEITHER_MATCH'],
      [Buffer.alloc(0), 'NEITHER_MATCH'], [undefined, 'FILE_MISMATCH']])
      assert.deepEqual(reviewLinkedReceipt(primary, receipt, original), { ...observation, code });
    assert.equal(reviewLinkedReceipt(primary, Buffer.from('{}'), file).code, 'RECEIPT_INVALID');
  }
});
