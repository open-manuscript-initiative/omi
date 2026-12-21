// List entries do not have persistent IDs. Use unchanged, unique strings as
// anchors. Only a single unmatched pair identifies a replacement unambiguously.
function align(base, side, positions, placements) {
  if (new Set(side).size !== side.length || side.some(s => !s.trim())) return;
  const values = Array(base.length);
  const gaps = new Map();
  let start = 0, pending = [];
  for (const value of [...side, undefined]) {
    if (value !== undefined && !positions.has(value)) {
      pending.push(value);
      continue;
    }
    const end = value === undefined ? base.length : positions.get(value);
    if (end < start) return;
    if (pending.length) {
      const insert = start === end;
      if (!insert && (end !== start + 1 || pending.length !== 1)) return;
      const location = (insert ? 'gap:' : 'item:') + start;
      for (const item of pending) {
        if (placements.has(item) && placements.get(item) !== location) return;
        placements.set(item, location);
      }
      if (insert) gaps.set(start, pending);
      else values[start] = pending[0];
    }
    if (end < base.length) values[end] = value;
    start = end + 1;
    pending = [];
  }
  return { values, gaps };
}

// Keep both insertion orders. Break ties between unrelated additions by exact
// UTF-16 value so the result does not depend on which editor wrote first.
function weave(a = [], b = []) {
  const result = [];
  let i = 0, j = 0;
  const left = new Set(a), right = new Set(b);
  while (i < a.length || j < b.length) {
    const x = a[i], y = b[j];
    const canX = x !== undefined && (x === y || !right.has(x));
    const canY = y !== undefined && (x === y || !left.has(y));
    if (!canX && !canY) return;
    const next = canX && (!canY || x < y) ? x : y;
    if (next === x) i++;
    if (next === y) j++;
    result.push(next);
  }
  return result;
}

function sequence(name, arrays, choose) {
  const [base, left, right] = arrays;
  if (arrays.some(a => a.length > 256)) return;
  const positions = new Map(base.map((v, i) => [v, i]));
  if (positions.size !== base.length || base.some(s => !s.trim())) return;
  const placements = new Map();
  const a = align(base, left, positions, placements);
  const b = align(base, right, positions, placements);
  if (!a || !b) return;
  // Establish all insertion positions before requesting any item choices.
  const gaps = Array.from({ length: base.length + 1 }, (_, i) => weave(a.gaps.get(i), b.gaps.get(i)));
  if (gaps.some(g => !g)) return;
  const result = [];
  for (let i = 0; i < base.length; i++) {
    result.push(...gaps[i]);
    const x = a.values[i], y = b.values[i];
    let value;
    if (x === y || x === base[i]) value = y;
    else if (y === base[i]) value = x;
    else {
      const reason = x === undefined || y === undefined ? 'delete-edit' : 'edit-edit';
      value = choose([name, String(i)], reason) === 'local' ? x : y;
    }
    if (value !== undefined) result.push(value);
  }
  return result.concat(gaps[base.length]);
}

export function mergeList(name, tokens, choose) {
  const values = tokens.map(raw => JSON.parse(raw));
  let separator;
  if (name === 'source') {
    // Opt-in only. Do not reinterpret punctuation, mixed line endings or empty lines.
    const breaks = new Set(values.flatMap(value => value.match(/\r\n|\r|\n/g) ?? []));
    if (breaks.size > 1 || breaks.has('\r')) return;
    [separator = '\n'] = breaks;
  }
  const arrays = separator ? values.map(v => v === '' ? [] : v.split(separator)) : values;
  const merged = sequence(name, arrays, choose);
  if (!merged) return;
  const value = JSON.stringify(separator ? merged.join(separator) : merged);
  for (const i of [2, 1]) if (value === JSON.stringify(values[i])) return tokens[i];
  return value;
}

function dictionary(values, original, tokens) {
  for (const i of [2, 1, 0]) {
    const source = original[i];
    if (tokens[i] !== undefined && values.size === source.size &&
        [...values].every(([k, v]) => source.get(k) === v)) return tokens[i];
  }
  return '{' + [...values.keys()].sort().map(k => JSON.stringify(k) + ':' + values.get(k)).join(',') + '}';
}

// A Gephi attribute and its declared type are one choice. Visual properties
// have an independent namespace. Never split an unknown nested JSON value.
export function mergeGephi(tokens, choose, fields) {
  const maps = tokens.map(raw => fields(raw ?? '{}'));
  const allKeys = group => new Set(group.flatMap(m => [...m.keys()]));
  const output = new Map();
  function pick(rows, path) {
    const [base, left, right] = rows.map(row => JSON.stringify(row));
    if (left === right || left === base) return 2;
    if (right === base) return 1;
    const reason = rows.slice(1).some(row => row.every(v => v === undefined)) ? 'delete-edit' : 'edit-edit';
    return choose(['gephi', ...path], reason) === 'local' ? 1 : 2;
  }
  const nested = ['attributes', 'attributeTypes', 'visual'];
  for (const k of allKeys(maps)) {
    if (nested.includes(k)) continue;
    const i = pick(maps.map(m => [m.get(k)]), [k]);
    if (maps[i].has(k)) output.set(k, maps[i].get(k));
  }
  for (const names of [['attributes', 'attributeTypes'], ['visual']]) {
    const groups = names.map(name => maps.map(m => fields(m.get(name) ?? '{}')));
    const results = names.map(() => new Map());
    for (const k of allKeys(groups.flat())) {
      const i = pick(maps.map((_, side) => groups.map(group => group[side].get(k))), [names[0], k]);
      for (const [j, group] of groups.entries()) {
        if (group[i].has(k)) results[j].set(k, group[i].get(k));
      }
    }
    for (const [j, name] of names.entries()) {
      const [base, left, right] = maps.map(m => m.has(name));
      if (results[j].size || (left === base ? right : left))
        output.set(name, dictionary(results[j], groups[j], maps.map(m => m.get(name))));
    }
  }
  return dictionary(output, maps, tokens);
}
