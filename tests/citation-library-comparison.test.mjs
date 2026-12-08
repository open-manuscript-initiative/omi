import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {compareCitationLibraries} from '../scripts/compare-citation-libraries.mjs';

const fixture = name => readFileSync(new URL('../static/examples/omi-spec-221/' + name + '.json', import.meta.url));
const original = fixture('manuscript');
const encode = value => Buffer.from(JSON.stringify(value));
function change(edit) {
  const snapshot = JSON.parse(original);
  edit(snapshot);
  return compareCitationLibraries(original, encode(snapshot));
}

test('published files identify the lost folio and bind both byte streams', () => {
  const returned = fixture('changed-folio');
  const report = compareCitationLibraries(original, returned);
  assert.equal(report.outcome, 'mismatched');
  assert.deepEqual(report.changed, ['occurrences']);
  for (const [side, bytes] of [['source', original], ['returned', returned]])
    assert.equal(report[side].sha256, createHash('sha256').update(bytes).digest('hex'));
});

test('record declarations and JSON keys may be reordered', () => {
  const report = change(s => {
    s.bibliography.records.reverse();
    s.citations.occurrences.reverse();
    s.citations.groups[0] = {members: ['c1', 'c2'], anchorId: 'a', id: 'g'};
  });
  assert.equal(report.outcome, 'matched');
  assert.notEqual(report.source.sha256, report.returned.sha256);
});

test('valid snapshots can disagree on ordered citations, attribution, selection or anchors', () => {
  for (const [aspect, edit] of [
    ['groups', s => s.citations.groups[0].members.reverse()],
    ['records', s => { s.bibliography.records[0].titles[0].source.reference = 'different'; }],
    ['libraryEntries', s => { s.entries[2].selection = 'automatic'; }],
    ['occurrences', s => { s.citations.occurrences[0].targetId = 'b2'; }],
    ['anchors', s => { s.citations.anchorSnapshot.objects[0].text += '!'; }],
  ]) {
    const report = change(edit);
    assert.deepEqual(report.changed, [aspect]);
    assert.equal(report.outcome, 'mismatched');
  }
});

test('lexical locator sequence is retained independently of its values', () => {
  const snapshot = JSON.parse(original);
  const locators = snapshot.citations.occurrences[0].locators;
  locators.push({type: 'archival-unit', interpretation: 'lexical', value: 'II. 8'});
  const before = encode(snapshot);
  locators.reverse();
  assert.deepEqual(compareCitationLibraries(before, encode(snapshot)).changed, ['occurrences']);
});

test('preservation and editorial readiness are independent', () => {
  const snapshot = JSON.parse(original);
  snapshot.bibliography.records[0].status = snapshot.citations.targets[0].status = 'unresolved';
  const bytes = encode(snapshot);
  const report = compareCitationLibraries(bytes, bytes);
  assert.equal(report.outcome, 'matched');
  assert.equal(report.source.readiness, 'not-ready');
});

test('different manuscript revisions and broken references are inconclusive', () => {
  const other = change(s => {
    s.revisionId = s.citations.revisionId = s.citations.anchorSnapshot.revisionId = 'r2';
    s.citations.anchorSnapshot.anchors[0].targets[0].revisionId = 'r2';
  });
  assert.equal(other.outcome, 'indeterminate');
  assert.equal(other.code, 'DIFFERENT_MANUSCRIPT_REVISION');
  const invalid = change(s => { s.citations.occurrences[0].targetId = 'private-key'; });
  assert.equal(invalid.outcome, 'indeterminate');
  assert.equal(invalid.returned.code, 'INVALID_LIBRARY');
  assert.ok(!JSON.stringify(invalid).includes('private-key'));
});

test('duplicate keys, unknown fields, excessive size and invalid UTF-8 cannot match', () => {
  for (const bytes of [Buffer.from('{"id":1,"id":2}'), Buffer.from('{}'), Buffer.alloc(2 * 1024 * 1024 + 1), Buffer.from([255])]) {
    const report = compareCitationLibraries(bytes, original);
    assert.equal(report.outcome, 'indeterminate');
    assert.ok(report.source.code);
    assert.equal(report.returned.readiness, 'ready-within-scope');
  }
});
