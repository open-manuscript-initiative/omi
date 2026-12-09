import assert from 'node:assert/strict';
import {mkdtemp, readFile, rm, writeFile} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {test} from 'node:test';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import {textDigest} from '../static/tools/translation-snapshot-review-0.1.mjs';
import {evaluateTranslationSnapshot, targetSequenceDigest} from '../static/tools/translation-snapshot-review-0.2.mjs';

const ajv = new Ajv2020({strict: true});
addFormats(ajv);
const schema = new URL('../static/schemas/omi-translation-snapshot-0.2.schema.json', import.meta.url);
const validate = ajv.compile(JSON.parse(await readFile(schema, 'utf8')));
const policy = {scope: 'full-text', inventoryComplete: true};
const englishParts = [
  {id: 'en-1', text: 'The letter arrived.'},
  {id: 'en-2', text: 'The editor replied.'},
];

function snapshot() {
  const sources = [
    {id: 's1', kind: 'title', text: 'Levelezés'},
    {id: 's2', kind: 'abstract', text: 'Két szerkesztő levélváltása.'},
    {id: 's3', kind: 'keywords', text: 'szerkesztőség'},
    {id: 's4', kind: 'body', text: 'Megérkezett a levél. A szerkesztő válaszolt.'},
  ];
  const translations = {
    en: ['Correspondence', 'Letters between two editors.', 'editors', englishParts],
    de: ['Briefwechsel', 'Briefe zwischen zwei Redakteuren.', 'Redaktion', 'Der Brief kam an. Der Redakteur antwortete.'],
  };
  const variants = Object.entries(translations).map(([language, texts]) => {
    const alignments = sources.map((source, i) => {
      const id = language + '-alignment-' + i;
      const targetUnits = Array.isArray(texts[i]) ? structuredClone(texts[i]) : [{id: language + '-' + source.id, text: texts[i]}];
      const baselineDigest = textDigest(source.text);
      return {
        id, sourceUnitId: source.id, baselineRevisionId: 'r1', baselineDigest,
        state: 'active', origin: 'human', equivalence: 'equivalent', targetUnits,
        review: {
          sourceManuscriptId: 'letters', sourceLanguage: 'hu', sourceUnitId: source.id,
          variantId: language, targetLanguage: language, sourceRevisionId: 'r1',
          sourceDigest: baselineDigest, alignmentId: id, targetSequenceDigest: targetSequenceDigest(targetUnits),
          equivalence: 'equivalent', reviewerAgentId: 'reviewer-' + language, reviewedAt: '2026-12-09T08:00:00Z',
        },
      };
    });
    return {id: language, targetLanguage: language, alignments};
  });
  return {
    profile: 'urn:omi:profile:translation-snapshot-review:0.2.0',
    sourceManuscriptId: 'letters', sourceLanguage: 'hu', sourceRevisionId: 'r1', sourceUnits: sources, variants,
  };
}

function evaluate(data) {
  assert.ok(validate(data), JSON.stringify(validate.errors));
  const result = evaluateTranslationSnapshot(data, policy);
  assert.equal(result.outcome, 'valid-within-scope', JSON.stringify(result.diagnostics));
  return result.variants;
}

test('split target paragraphs retain their IDs, order and shared source after save and reopen', async t => {
  const data = snapshot();
  const dir = await mkdtemp(join(tmpdir(), 'omi-translation-'));
  t.after(() => rm(dir, {recursive: true, force: true}));
  const path = join(dir, 'translation.json');
  await writeFile(path, JSON.stringify(data), 'utf8');
  const reopened = JSON.parse(await readFile(path, 'utf8'));
  const alignment = reopened.variants[0].alignments[3];
  assert.deepEqual(alignment.targetUnits, englishParts);
  assert.equal(alignment.sourceUnitId, reopened.sourceUnits[3].id);
  assert.equal(alignment.review.targetSequenceDigest, 'eab59bad3d51012fce5743d1cc926c7d87f0490e4f81c362751c8fada8bb358d');
  assert.deepEqual(evaluate(reopened).map(v => v.readiness), ['ready-within-scope', 'ready-within-scope']);

  alignment.targetUnits.reverse();
  assert.equal(evaluate(reopened)[0].alignments[3].reviewState, 'stale');
  alignment.targetUnits[0].id = alignment.targetUnits[1].id;
  assert.equal(evaluateTranslationSnapshot(reopened, policy).diagnostics[0].code, 'DUPLICATE_TARGET_ID');
  alignment.targetUnits = [];
  assert.equal(validate(reopened), false);
});

test('editing the second approved target retains the recorded review and requires review again', () => {
  const data = snapshot();
  const alignment = data.variants[0].alignments[3];
  const recordedReview = structuredClone(alignment.review);
  assert.equal(evaluate(data)[0].alignments[3].reviewState, 'current');
  alignment.targetUnits[1].text = 'The editor sent a reply.';
  const [english] = evaluate(data);
  assert.equal(english.alignments[3].freshness, 'current');
  assert.equal(english.alignments[3].reviewState, 'stale');
  assert.equal(english.readiness, 'not-ready');
  assert.ok(english.issues.some(issue => issue.code === 'REVIEW_NOT_CURRENT'));
  assert.deepEqual(alignment.review, recordedReview);
  assert.deepEqual(alignment.targetUnits[0], englishParts[0]);
});

test('English edits preserve German approval, while editing their shared source invalidates both', () => {
  const data = snapshot();
  const [initialEnglish, initialGerman] = evaluate(data);
  assert.equal(initialGerman.alignments[3].reviewState, 'current');
  data.variants[0].alignments[3].targetUnits[1].text += ' Again.';
  const [editedEnglish, editedGerman] = evaluate(data);
  assert.deepEqual(editedGerman, initialGerman);
  assert.equal(editedEnglish.readiness, 'not-ready');
  assert.deepEqual(editedEnglish.alignments.slice(0, 3), initialEnglish.alignments.slice(0, 3));

  data.sourceRevisionId = 'r2';
  data.sourceUnits[3].text += ' Másnap új levél érkezett.';
  for (const variant of evaluate(data)) {
    assert.equal(variant.readiness, 'not-ready');
    assert.equal(variant.alignments[3].freshness, 'stale');
    assert.equal(variant.alignments[3].reviewState, 'stale');
    assert.ok(variant.alignments.slice(0, 3).every(a => a.reviewState === 'current'));
  }
});
