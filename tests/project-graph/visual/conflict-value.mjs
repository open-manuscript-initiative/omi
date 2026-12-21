const own = (obj, k) => obj && Object.hasOwn(obj, k) ? obj[k] : undefined;

// An item path refers to a base position. Insertions on either side can shift
// the visible index. The reviewer only offers item choices for unique anchors
// with at most one replacement between them.
function item(field, position, base, row) {
  const list = record => field === 'source' ? (record.source ? record.source.split(/\r?\n/) : []) : record[field];
  const before = list(base), after = list(row);
  const anchors = new Map(before.map((v, i) => [v, i]));
  let start = 0;
  for (const value of after) {
    if (!anchors.has(value)) {
      if (start === position) return value;
    } else {
      start = anchors.get(value) + 1;
      if (start > position) return;
    }
  }
}

export function conflictValue(fields, base, row) {
  if (!fields.length || !row) return row;
  const [field, group, name] = fields;
  if (fields.length === 1) return own(row, field);
  if (field !== 'gephi') {
    if (field === 'source' || field === 'alternateNames')
      return base === row ? (field === 'source' ? row.source.split(/\r?\n/) : row[field])[group]
        : item(field, Number(group), base, row);
    return Object.fromEntries(fields.filter(k => Object.hasOwn(row, k)).map(k => [k, row[k]]));
  }
  const part = own(row.gephi, group);
  if (name === undefined) return part;
  const v = own(part, name);
  if (group !== 'attributes') return v;
  const type = own(row.gephi?.attributeTypes, name);
  if (v !== undefined || type !== undefined) return { érték: v, típus: type };
}
