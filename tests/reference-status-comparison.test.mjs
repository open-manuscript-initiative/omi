import assert from 'node:assert/strict';
import test from 'node:test';
import {compareReferenceStatus} from '../scripts/compare-reference-status.mjs';
const sha='a'.repeat(40);
const counts=(pass,fail)=>({tests:pass+fail,pass,fail,cancelled:0,skipped:0,todo:0});
const make=(status,c,hash='b'.repeat(64),path='tests/core-review.test.mjs')=>({
  format:'omi-spec-status/1',commit:sha,generatedAt:'2026-12-21T19:00:00Z',
  models:[{identifier:'OMI-SPEC-100',sourceSha256:hash,suites:[{path,status,counts:c}]}],
});
test('reference regression, recovery and count change retain preceding results',()=>{
  let t=compareReferenceStatus(make('failed',counts(2,1)),make('passed',counts(3,0)));
  assert.equal(t.models[0].changes[0].kind,'regression');
  assert.equal(t.models[0].changes[0].previousCounts.pass,3);
  assert.equal(compareReferenceStatus(make('passed',counts(3,0)),make('failed',counts(2,1))).models[0].changes[0].kind,'recovered');
  assert.equal(compareReferenceStatus(make('passed',counts(4,0)),make('passed',counts(3,0))).models[0].changes[0].kind,'changed');
});
test('source mismatch, missing prior, unexecuted or malformed data are not comparable',()=>{
  assert.equal(compareReferenceStatus(make('passed',counts(3,0)),null),null);
  assert.deepEqual(compareReferenceStatus(make('passed',counts(3,0),'c'.repeat(64)),make('failed',counts(2,1))).models,[]);
  assert.deepEqual(compareReferenceStatus(make('not-run',null),make('failed',counts(2,1))).models[0].changes,[]);
  assert.deepEqual(compareReferenceStatus(make('passed',counts(3,0)),make('failed',{pass:3})).models[0].changes,[]);
});
