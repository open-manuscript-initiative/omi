import { applyEdits, changeDecision, checkpointLimits, resumeCheckpoint } from './graph-review-checkpoint.mjs';

// Both vectors must already be in the trusted review's order. resumeCheckpoint
// performs that mapping before any external choice can reach this operation.
export function compareDecisions(current, incoming) {
  const available = [], disputed = [];
  let agreed = 0, retained = 0;
  if (current.length !== incoming.length || !current.length || current.length > checkpointLimits.slots)
    throw new Error('CONFLICT_MISMATCH');
  for (let i = 0; i < current.length; i++) {
    const a = current[i], b = incoming[i];
    if (![a, b].every(v => v === null || v === 'local' || v === 'remote')) throw new Error('INVALID_CHECKPOINT');
    if (!b) { if (a) retained++; }
    else if (!a) available.push(i);
    else if (a !== b) disputed.push(i);
    else agreed++;
  }
  return { available, disputed, agreed, retained };
}

// A selective import branches the local history. Foreign actions, including
// resets and redo, never enter it. Keep every accepted change undoable.
export function takeDecisions(current, incoming, selected) {
  const { available, disputed } = compareDecisions(current.choices, incoming);
  if (!selected.size || selected.size > checkpointLimits.actions) throw new Error('CHECKPOINT_LIMIT');
  const indices = [...available, ...disputed].filter(i => selected.has(i)).sort((a, b) => a - b);
  if (indices.length !== selected.size) throw new Error('CONFLICT_MISMATCH');
  const choices = current.choices.slice();
  const past = current.past.slice(Math.max(0, current.past.length + indices.length - checkpointLimits.actions));
  for (const index of indices) {
    const action = changeDecision(choices, index, incoming[index]);
    applyEdits(choices, action, false);
    past.push(action);
  }
  return { cursor: indices.at(-1), choices, past, future: [] };
}

export const maxDecisionFiles = 8;

// Each vector is the remapped active state of a validated checkpoint.
// No vote weights or implied answers for missing values.
export function groupDecisions(current, vectors) {
  if (vectors.length < 2 || vectors.length > maxDecisionFiles) throw new Error('FILE_COUNT');
  const manual = [], unanimous = new Map();
  const candidates = new Set();
  for (const vector of vectors) {
    const { available, disputed } = compareDecisions(current, vector);
    for (const index of [...available, ...disputed]) candidates.add(index);
  }
  for (const index of [...candidates].sort((a, b) => a - b)) {
    const first = vectors[0][index];
    if (current[index] === null && first && vectors.every(v => v[index] === first)) unanimous.set(index, first);
    else manual.push(index);
  }
  return { manual, unanimous };
}

export function takeGroup(current, vectors, selected) {
  groupDecisions(current.choices, vectors);
  const answers = Array(current.choices.length).fill(null);
  for (const [i, side] of selected) {
    if (!['local', 'remote'].includes(side) || !vectors.some(v => v[i] === side))
      throw new Error('CONFLICT_MISMATCH');
    answers[i] = side;
  }
  return takeDecisions(current, answers, new Set(selected.keys()));
}

// Call only on live cards computed from the same base and local bytes.
// Never use this to relax the reviewId check on a saved file.
export function previousAnswers(before, after, choices) {
  if (before.length !== choices.length || Math.max(before.length, after.length) > checkpointLimits.slots)
    throw new Error('CHECKPOINT_LIMIT');
  const key = card => JSON.stringify([card.group, card.id, card.fields, card.reason]);
  const answers = new Map();
  for (const [i, card] of before.entries()) {
    const id = key(card);
    if (answers.has(id)) throw new Error('CONFLICT_MISMATCH');
    if (![null, 'local', 'remote'].includes(choices[i])) throw new Error('INVALID_CHECKPOINT');
    answers.set(id, { choice: choices[i], values: card.values });
  }
  const seen = new Set();
  const proposed = after.map(card => {
    const id = key(card);
    if (seen.has(id)) throw new Error('CONFLICT_MISMATCH');
    seen.add(id);
    const old = answers.get(id);
    if (!old?.choice || old.values.length !== 3 || card.values.length !== 3) return null;
    // Serialize separately: undefined in a JSON array would turn into null.
    return card.values.every((v, i) => JSON.stringify(v) === JSON.stringify(old.values[i])) ? old.choice : null;
  });
  const eligible = proposed.filter(Boolean).length;
  return { choices: proposed, eligible, excluded: choices.filter(Boolean).length - eligible };
}

// Rebuild the old review with the current base, local bytes and source mode.
// Never validate the old checkpoints against a substituted current review ID.
export function recoverDecisions(current, remoteBytes, checkpoints) {
  if (!checkpoints.length || checkpoints.length > maxDecisionFiles) throw new Error('FILE_COUNT');
  const earlier = current.refresh(remoteBytes);
  if (!earlier.cards.length) throw new Error('REVIEW_MISMATCH');
  const original = checkpoints.map(bytes => resumeCheckpoint(earlier.context, bytes).choices);
  const vectors = original.map(answers => previousAnswers(earlier.cards, current.cards, answers).choices);
  const count = rows => rows[0].reduce((n, _, i) => n + Number(rows.some(row => row[i])), 0);
  const eligible = count(vectors);
  return { vectors, eligible, excluded: count(original) - eligible };
}
