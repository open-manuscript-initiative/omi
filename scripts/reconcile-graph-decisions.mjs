import { applyEdits, changeDecision, checkpointLimits } from './graph-review-checkpoint.mjs';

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
