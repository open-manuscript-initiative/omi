import * as model from 'studio-model';
import * as files from 'studio-file';
import { Buffer, createHash } from './runtime.mjs';
import { reviewGraphItems } from '../../../scripts/review-graph-conflict.mjs';
import { parseUniqueJson } from '../../../scripts/parse-unique-json-spans.mjs';

const studio = { ...model, ...files };
const sha = value => createHash('sha256').update(value).digest('hex');
const groups = ['nodes', 'edges', 'imports'];
const key = (group, id) => JSON.stringify([group, id]);
const own = (obj, k) => obj && Object.hasOwn(obj, k) ? obj[k] : undefined;
export const limit = 8 * 1024 * 1024;
export const decode = bytes => new TextDecoder('utf-8', { fatal: true }).decode(bytes);

export function sample() {
  const base = files.createResearchProjectFile({
    schema: 'omi-research-graph/1', projectId: 'urn:example:letters', title: 'Sárospataki levelezés',
    nodes: [
      { ...model.newGraphNode('a'), label: 'Fekete Anna', birthDate: '1670. április 12.',
        birthPlace: 'Patak', alternateNames: ['Fekete Anna', 'Anna Fekete'] },
      { ...model.newGraphNode('b'), label: 'Kovács Márton' },
    ],
    edges: [{ ...model.newGraphEdge('ab', 'a', 'b', 'correspondence'), label: 'Levelezés' }], imports: [],
  }, '2026-12-20T08:00:00Z');
  // The built-in example must have the same identity after a page reload.
  base.resources[0].resourceId = 'urn:example:letters:graph';
  const a = structuredClone(base), b = structuredClone(base);
  a.updatedAt = '2026-12-21T07:00:00Z';
  b.updatedAt = '2026-12-21T08:00:00Z';
  const left = a.resources[0].inline, right = b.resources[0].inline;
  Object.assign(left.nodes[0], { birthDate: '1670. április 14.', birthPlace: 'Sárospatak' });
  right.nodes[0].birthDate = '1670. április 18.';
  left.nodes[0].alternateNames[1] = 'Anna Fekethe';
  right.nodes[0].alternateNames[1] = 'Anna Fekete de Patak';
  right.nodes[1].source = 'Levéltári jegyzék, 32. lap';
  left.edges[0].certainty = 'probable';
  right.edges[0].certainty = 'uncertain';
  return [base, a, b].map(project => Buffer.from(JSON.stringify(project)));
}

function index(bytes) {
  const parsed = parseUniqueJson(bytes, { maxInputBytes: limit, maxNestingDepth: 64 });
  // Keep opaque decimal tokens visible even when two values round to the same
  // JS number. The downloadable bytes always come directly from the reviewer.
  const project = JSON.rawJSON ? JSON.parse(decode(bytes), (_, v, context) =>
    typeof v === 'number' && context?.source ? JSON.rawJSON(context.source) : v) : parsed;
  const targets = project?.resources?.filter(r => r?.resourceType === 'org.omi.genealogy' &&
    r.schemaVersion === 'omi-research-graph/1' && r.inline);
  if (targets?.length !== 1) throw new Error('GRAPH_TARGET_REQUIRED');
  const { resourceId, resourceType, schemaVersion, mediaType, inline } = targets[0];
  const records = new Map();
  for (const group of groups)
    for (const row of inline[group]) records.set(key(group, row.id), row);
  return { title: project.title, records, selection: { projectId: project.projectId,
    resourceId, resourceType, schemaVersion, mediaType } };
}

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

function value(fields, base, row) {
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

export function prepare([base, left, right], sourceLines) {
  const snapshots = [base, left, right].map(index);
  const request = { base, baseSha256: sha(base), revision: sha(right),
    local: { bytes: left, selection: snapshots[1].selection },
    remote: { bytes: right, selection: snapshots[2].selection } };
  const initial = reviewGraphItems(request, studio, { sourceLines });
  if (!['proposed', 'unchanged'].includes(initial.outcome) && initial.code !== 'ITEM_CHOICE_REQUIRED')
    throw new Error(initial.code);
  const conflicts = initial.conflicts ?? [];
  const byRecord = new Map();
  const ids = new Set(snapshots.flatMap(s => [...s.records.keys()]));
  const rows = id => snapshots.map(s => s.records.get(id));
  const cards = conflicts.map(({ group, id, fields, reason }, i) => {
    const k = key(group, id);
    if (!byRecord.has(k)) byRecord.set(k, []);
    byRecord.get(k).push(i);
    const records = rows(k);
    return { fields, group, id, reason, record: records[0],
      values: records.map(r => value(fields, records[0], r)) };
  });

  function* changes(bytes) {
    const output = index(bytes).records;
    for (const k of ids) {
      const records = rows(k);
      const [group, id] = JSON.parse(k);
      const record = records.find(Boolean);
      const fields = records.every(Boolean) ? new Set(records.flatMap(Object.keys)) : [null];
      for (const field of fields) {
        const get = row => field === null ? row : own(row, field);
        const old = get(records[0]), result = get(output.get(k));
        const affected = (byRecord.get(k) ?? []).filter(i => {
          const path = conflicts[i].fields;
          return !path.length || (path[0] === 'gephi' ? field === 'gephi' : path.includes(field));
        });
        if (!affected.length && records.slice(1).every(r => JSON.stringify(get(r)) === JSON.stringify(old))) continue;
        yield { record, group, id, field, old, result, affected };
      }
    }
  }

  function preview(choices) {
    // A provisional set of choices is used only to compute a validated view.
    // It never populates the user's decisions or the undo stack.
    const result = !cards.length ? initial : reviewGraphItems({ ...request, decision: {
      reviewId: initial.reviewId, choices: conflicts.map((c, i) => ({ ...c, choice: choices[i] ?? 'remote' })),
    } }, studio, { sourceLines });
    const bytes = result.outcome === 'unchanged' ? right : result.bytes;
    return bytes ? { bytes, changes: changes(bytes) } : { code: result.code };
  }
  return { title: snapshots[0].title, cards, preview,
    context: { reviewId: initial.reviewId, conflicts, sourceLines } };
}
