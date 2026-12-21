import { createHash } from 'node:crypto';
import { parseUniqueJson } from './parse-unique-json.mjs';
import validate from './graph-checkpoint-schema.mjs';

export const checkpointLimits = Object.freeze({ bytes: 524288, slots: 4096, actions: 1024 });
const format = 'omi-graph-review-checkpoint', version = '0.1.0';
const hash = tuple => createHash('sha256').update(JSON.stringify(tuple)).digest('hex');
const checksum = d => hash([d.format, d.version, d.reviewId, d.sourceLines, d.slots, d.actions, d.position, d.cursor]);

function requireValid(condition, code = 'INVALID_CHECKPOINT') {
  if (!condition) throw new Error(code);
}

// The context must come from a fresh reviewGraphItems call, never the file.
// An ordinal in an action refers to a slot in the file, not to the current UI.
function keys({ reviewId, conflicts, sourceLines }) {
  requireValid(typeof sourceLines === 'boolean' && typeof reviewId === 'string' &&
    /^[0-9a-f]{64}$/.test(reviewId) && Array.isArray(conflicts) && conflicts.length, 'NO_REVIEW');
  requireValid(conflicts.length <= checkpointLimits.slots, 'CHECKPOINT_LIMIT');
  const ids = conflicts.map(c => hash([reviewId, c.group, c.id, c.fields, c.reason]));
  requireValid(new Set(ids).size === ids.length, 'DUPLICATE_CONFLICT');
  return ids;
}

export function changeDecision(choices, cursor, choice) {
  requireValid(Number.isInteger(cursor) && cursor >= 0 && cursor < choices.length);
  requireValid([null, 'local', 'remote', 'reset'].includes(choice));
  const edits = [];
  if (choice === 'reset') {
    choices.forEach((before, i) => {
      if (before !== null) edits.push({ i, before, after: null });
    });
  } else if (choice !== choices[cursor]) {
    edits.push({ i: cursor, before: choices[cursor], after: choice });
  }
  return { cursor, choice, edits };
}

export function applyEdits(choices, action, undo) {
  for (const edit of action.edits) choices[edit.i] = undo ? edit.before : edit.after;
}

export function saveCheckpoint(context, { choices, cursor, past, future }) {
  const ids = keys(context);
  requireValid(choices.length === ids.length && cursor >= 0 && cursor < ids.length);
  requireValid(past.length + future.length <= checkpointLimits.actions, 'CHECKPOINT_LIMIT');
  // Fold decisions older than the undo window into the starting state.
  const initial = choices.slice();
  for (const action of past.slice().reverse()) applyEdits(initial, action, true);
  const data = {
    format, version, reviewId: context.reviewId, sourceLines: context.sourceLines,
    slots: ids.map((id, i) => [id, initial[i]]),
    actions: [...past, ...future.slice().reverse()].map(a => [a.cursor, a.choice]),
    position: past.length, cursor,
  };
  const bytes = new TextEncoder().encode(JSON.stringify({ ...data, checksum: checksum(data) }));
  // Never emit a file that cannot reproduce the current decisions.
  const check = resumeCheckpoint(context, bytes);
  requireValid(JSON.stringify(check.choices) === JSON.stringify(choices));
  return bytes;
}

export function resumeCheckpoint(context, bytes) {
  requireValid(bytes instanceof Uint8Array && bytes.length <= checkpointLimits.bytes, 'CHECKPOINT_LIMIT');
  const data = parseUniqueJson(bytes, { maxInputBytes: checkpointLimits.bytes, maxNestingDepth: 4,
    maxArrayLength: checkpointLimits.slots, maxObjectMembers: 9, maxStringLength: 64 });
  requireValid(validate(data));
  requireValid(checksum(data) === data.checksum, 'CHECKPOINT_DAMAGED');
  requireValid(context.sourceLines === data.sourceLines, 'SOURCE_MODE_MISMATCH');
  requireValid(context.reviewId === data.reviewId, 'REVIEW_MISMATCH');
  const ids = keys(context);
  const positions = new Map(ids.map((id, index) => [id, index]));
  const order = data.slots.map(([key]) => positions.get(key));
  requireValid(order.length === ids.length && !order.includes(undefined) &&
    new Set(order).size === ids.length, 'CONFLICT_MISMATCH');
  requireValid(data.position <= data.actions.length && data.cursor < ids.length);
  const choices = new Array(ids.length);
  data.slots.forEach(([, value], i) => { choices[order[i]] = value; });
  // Validate both sides of the undo boundary before exposing any state.
  const history = [];
  for (const [slot, choice] of data.actions) {
    const action = changeDecision(choices, order[slot], choice);
    requireValid(action.edits.length > 0);
    applyEdits(choices, action, false);
    history.push(action);
  }
  const future = history.splice(data.position).reverse();
  for (const action of future) applyEdits(choices, action, true);
  return { cursor: order[data.cursor], choices, past: history, future };
}
