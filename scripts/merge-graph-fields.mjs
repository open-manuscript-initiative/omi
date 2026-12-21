import { mergeGephi, mergeList } from './merge-graph-items.mjs';
import { parseUniqueJson } from './parse-unique-json-spans.mjs';

// These properties together describe which relationship an edge represents.
// Taking its endpoints from different edits could invent a third relationship.
const relation = ['from', 'to', 'kind', 'directed', 'pedigree', 'familyId'];

// Compare exact top-level value tokens. Item review opens only the
// explicitly supported collections. Field review keeps all of them atomic.
function fields(raw) {
  const values = new Map();
  parseUniqueJson(raw, { maxInputBytes: 8 * 1024 * 1024, maxNestingDepth: 64 }, (path, start, end) => {
    if (path.startsWith('/') && !path.includes('/', 1)) {
      const name = path.slice(1).replaceAll('~1', '/').replaceAll('~0', '~');
      values.set(name, raw.slice(start, end));
    }
  });
  return values;
}

// Only called for existing records with two different, non-deletion edits.
// A missing property is distinct from an explicit null, false or empty string.
export function mergeGraphFields(group, original, local, remote, choose, items) {
  const [base, left, right] = [original, local, remote].map(fields);
  const added = new Set([...left.keys(), ...right.keys()].filter(name => !base.has(name)));
  const names = [...base.keys(), ...[...added].sort()];
  const selected = new Map();
  function combine(keys) {
    const equal = (a, b) => keys.every(k => a.get(k) === b.get(k));
    let source;
    if (equal(left, right) || equal(left, base)) source = right;
    else if (equal(right, base)) source = left;
    else {
      if (items && keys.length === 1) {
        const [name] = keys;
        const tokens = [base, left, right].map(m => m.get(name));
        let result;
        if ((group === 'nodes' && name === 'alternateNames') || (name === 'source' && items.sourceLines)) {
          result = mergeList(name, tokens, choose);
        } else if (name === 'gephi' && left.has(name) && right.has(name)) {
          result = mergeGephi(tokens, choose, fields);
        }
        if (result !== undefined) {
          selected.set(name, result);
          return;
        }
      }
      const choice = choose(keys);
      if (!choice) return; // The caller returns a conflict list without a proposal.
      source = choice === 'local' ? left : right;
    }
    for (const k of keys) if (source.has(k)) selected.set(k, source.get(k));
  }
  if (group === 'edges') combine(relation);
  for (const name of names) {
    if (name === 'id') selected.set(name, base.get(name));
    else if (group !== 'edges' || !relation.includes(name)) combine([name]);
  }
  // Prefer the existing bytes when the choices leave the current record intact.
  if (names.every(k => selected.get(k) === right.get(k))) return remote;
  if (names.every(k => selected.get(k) === left.get(k))) return local;
  return '{' + names.filter(k => selected.has(k))
    .map(k => JSON.stringify(k) + ':' + selected.get(k)).join(',') + '}';
}
