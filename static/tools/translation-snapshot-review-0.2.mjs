// Inputs must pass the 0.2 JSON Schema and the 2 MiB byte limit first.
import {evaluateTranslationUnits, textDigest} from './translation-snapshot-review-0.1.mjs';

export function targetSequenceDigest(units) {
  const sequence = units.map(({id, text}) => [id, text]);
  return textDigest(JSON.stringify(sequence));
}

const orderedTargets = {
  parts: alignment => alignment.targetUnits.map(({text}, i) => ({text, path: '/targetUnits/' + i + '/text'})),
  reviewMatchesTarget: (alignment, review) =>
    review.alignmentId === alignment.id &&
    review.targetSequenceDigest === targetSequenceDigest(alignment.targetUnits),
};

export function evaluateTranslationSnapshot(snapshot, policy) {
  const diagnostics = [];
  for (const [v, variant] of snapshot.variants.entries()) {
    const activeIds = new Set();
    for (const [a, alignment] of variant.alignments.entries()) {
      // Historical alignments may refer to a paragraph that is still active.
      const ids = alignment.state === 'active' ? activeIds : new Set();
      for (const [t, unit] of alignment.targetUnits.entries()) {
        if (ids.has(unit.id)) {
          diagnostics.push({code: 'DUPLICATE_TARGET_ID', path: `/variants/${v}/alignments/${a}/targetUnits/${t}/id`});
        }
        ids.add(unit.id);
      }
    }
  }
  if (diagnostics.length) return {outcome: 'invalid', complete: true, diagnostics, variants: []};
  return evaluateTranslationUnits(snapshot, policy, orderedTargets);
}
