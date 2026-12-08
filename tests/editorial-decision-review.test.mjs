import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {reviewEditorialDecision} from '../scripts/review-editorial-decision.mjs';

const read = name => readFileSync(new URL('../static/examples/omi-spec-000/editorial-decision/' + name + '.json', import.meta.url));
const inputs = ['current', 'proposed', 'proposal', 'decision'].map(read);
const encode = value => Buffer.from(JSON.stringify(value));
const change = (index, fields) => encode({...JSON.parse(inputs[index]), ...fields});
const hash = bytes => createHash('sha256').update(bytes).digest('hex');

test('published evidence binds both snapshots, proposal and accept decision, without mutation', () => {
  const before = inputs.map(hash);
  const review = reviewEditorialDecision(...inputs);
  assert.equal(review.outcome, 'matched');
  assert.equal(review.disposition, 'accept');
  assert.deepEqual(Object.values(review.digests), before);
  assert.deepEqual(reviewEditorialDecision(...inputs), review);
  assert.deepEqual(inputs.map(hash), before);
});

test('reject and defer remain distinct observed dispositions', () => {
  for (const disposition of ['reject', 'defer']) {
    const report = reviewEditorialDecision(...inputs.slice(0, 3), change(3, {disposition}));
    assert.equal(report.outcome, 'matched');
    assert.equal(report.disposition, disposition);
  }
});

test('a later base or edited proposed text invalidates the original binding', () => {
  for (const [index, bytes, code] of [
    [0, read('edited-current'), 'BASE_CHANGED'],
    [0, change(0, {revisionId: 'other'}), 'BASE_CHANGED'],
    [1, change(1, {text: 'PRIVATE NEW TEXT'}), 'PROPOSED_RESULT_CHANGED'],
    [1, change(1, {objectId: 'another'}), 'TARGET_CHANGED'],
    [1, change(1, {documentId: 'another'}), 'TARGET_CHANGED'],
    [2, change(2, {generatorRef: 'different'}), 'DECISION_FOR_DIFFERENT_PROPOSAL'],
    [2, change(2, {proposalId: 'different'}), 'DECISION_FOR_DIFFERENT_PROPOSAL'],
  ]) {
    const files = [...inputs]; files[index] = bytes;
    const report = reviewEditorialDecision(...files);
    assert.deepEqual([report.outcome, report.code], ['mismatched', code]);
    assert.ok(!JSON.stringify(report).includes('PRIVATE'));
    assert.equal(report.disposition, undefined);
  }
});

test('reusing a revision fails even when both digests and the decision match', () => {
  const proposed = change(1, {revisionId: JSON.parse(inputs[0]).revisionId});
  const proposal = change(2, {proposedSha256: hash(proposed)});
  const decision = change(3, {proposalSha256: hash(proposal)});
  assert.equal(reviewEditorialDecision(inputs[0], proposed, proposal, decision).code, 'REVISION_REUSED');
});

test('missing, malformed, oversized or ambiguous evidence cannot be a decision', () => {
  for (const bytes of [undefined, Buffer.from([255]), Buffer.alloc(256 * 1024 + 1),
    Buffer.from('{"disposition":"accept","disposition":"reject"}'), change(3, {actorRef: ' '}),
    change(3, {disposition: 'automatic'}), change(3, {ignored: 'secret'})]) {
    const report = reviewEditorialDecision(...inputs.slice(0, 3), bytes);
    assert.equal(report.outcome, 'indeterminate');
    assert.equal(report.input, 'decision');
    assert.equal(report.disposition, undefined);
    assert.ok(!JSON.stringify(report).includes('secret'));
  }
});
