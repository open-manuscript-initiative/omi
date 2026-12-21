import { createHash } from 'node:crypto';
import { parseUniqueJson } from './parse-unique-json-spans.mjs';
import { mergeGraphFields } from './merge-graph-fields.mjs';
import { reviewInlineEdit } from './review-inline-edit.mjs';
import { reviewProjectConflict } from './review-project-conflict.mjs';

const sha = value => createHash('sha256').update(value).digest('hex');
const stop = (code, outcome = 'conflict') => ({ outcome, code });
const recordGroups = ['nodes', 'edges'];
const key = (group, id, fields) => JSON.stringify([group, id, fields]);
const limit = 8 * 1024 * 1024;

// Only replace whole record arrays and the timestamp. Never round opaque numbers
// or copy an entire local project over a newer revision.
function inspect(bytes, id, studio, groups) {
  const text = new TextDecoder('utf-8', { fatal: true }).decode(bytes);
  const bom = bytes[0] === 0xef && bytes[1] === 0xbb && bytes[2] === 0xbf ? '\uFEFF' : '';
  const project = JSON.parse(text);
  studio.validateResearchProject(project);
  const index = project.resources.findIndex(r => r.resourceId === id);
  const graph = project.resources[index].inline;
  const prefix = '/resources/' + index + '/inline/';
  const spans = new Map();
  parseUniqueJson(text, { maxInputBytes: limit, maxNestingDepth: 64 }, (path, start, end) => {
    if (path === '/updatedAt') spans.set('time', [start, end]);
    if (path.startsWith(prefix)) {
      const field = path.slice(prefix.length);
      if (/^(nodes|edges|imports)(\/\d+)?$/.test(field)) spans.set(field, [start, end]);
    }
  });
  const token = field => text.slice(...spans.get(field));
  function replace(values) {
    const edits = Object.entries(values).map(([field, value]) => [...spans.get(field), value]);
    let result = text;
    for (const [start, end, value] of edits.sort((a, b) => b[0] - a[0]))
      result = result.slice(0, start) + value + result.slice(end);
    return bom + result;
  }
  const records = {};
  for (const group of groups)
    records[group] = new Map(graph[group].map((record, i) => [record.id, token(group + '/' + i)]));
  return { records, graph, replace, timestamp: Date.parse(project.updatedAt), time: token('time'),
    metadata: replace({ ...Object.fromEntries(groups.map(group => [group, '[]'])), time: 'null' }) };
}

// Mirror Studio putEdge's duplicate rule, including undirected reverse pairs
// and parallel Gephi edges. Index by a tuple so user identifiers never collide.
function graphProblem(graph, studio) {
  const nodes = new Map(graph.nodes.map(n => [n.id, n]));
  const seen = new Map();
  for (const edge of graph.edges) {
    if (!nodes.has(edge.from) || !nodes.has(edge.to)) return 'DANGLING_EDGE';
    if (['parent', 'partner'].includes(edge.kind) &&
        [edge.from, edge.to].some(id => nodes.get(id).kind !== 'person')) return 'INCOMPATIBLE_ENDPOINT';
    const signature = (a, b, mode) => JSON.stringify(
      [edge.kind, edge.pedigree, edge.label, edge.familyId, a, b, mode]);
    const forward = signature(edge.from, edge.to, 'all');
    const reverse = signature(edge.to, edge.from, 'undirected');
    const keys = edge.directed ? [forward] : [forward, reverse];
    if (keys.some(k => seen.has(k) && !(seen.get(k) && edge.gephi))) return 'DUPLICATE_RELATION';
    seen.set(forward, Boolean(edge.gephi));
    if (!edge.directed) seen.set(signature(edge.from, edge.to, 'undirected'), Boolean(edge.gephi));
  }
  if (studio.hasParentCycle(graph.nodes, graph.edges)) return 'PARENT_CYCLE';
  if (!studio.isGraphWorkspace(graph)) return 'INVALID_COMBINATION';
}

function ordered(records, original) {
  let index = 0;
  const retained = [...original.keys()].filter(id => records.has(id));
  for (const id of records.keys()) if (original.has(id) && retained[index++] !== id) return false;
  return true;
}

function resolutions(decision, reviewId, byField, groups) {
  const choices = new Map();
  if (decision === undefined) return choices;
  if (decision?.reviewId !== reviewId || !Array.isArray(decision.choices)) return;
  for (const row of decision.choices) {
    if (!['local', 'remote'].includes(row?.choice) || !groups.includes(row.group) ||
        typeof row.id !== 'string') return;
    if (byField) {
      if (!Array.isArray(row.fields) || !row.fields.every(k => typeof k === 'string')) return;
    } else if (row.fields !== undefined) return;
    const k = key(row.group, row.id, row.fields);
    if (choices.has(k)) return;
    choices.set(k, row.choice);
  }
  return choices;
}

// The original record API and field API have separate decision namespaces.
export function reviewGraphConflict(request, studio) {
  return review(request, studio, false);
}

export function reviewGraphFields(request, studio) {
  return review(request, studio, true);
}

// Source strings are free text unless the caller declares one citation per line.
export function reviewGraphItems(request, studio, { sourceLines = false } = {}) {
  if (typeof sourceLines !== 'boolean') return stop('INVALID_SOURCE_MODE', 'invalid');
  return review(request, studio, true, { sourceLines });
}

function review({ decision, ...request }, studio, byField, items) {
  const groups = items ? [...recordGroups, 'imports'] : recordGroups;
  const { base, local, remote, revision } = request;
  const target = local?.selection;
  if (target?.resourceType !== 'org.omi.genealogy' || target.schemaVersion !== 'omi-research-graph/1' ||
      target.resourceId !== remote?.selection?.resourceId) return stop('GRAPH_TARGET_REQUIRED', 'invalid');
  const coarse = reviewProjectConflict(request);
  if (!['proposed', 'unchanged'].includes(coarse.outcome) && coarse.code !== 'DIVERGENT_PAYLOAD')
    return coarse;
  let original, left, right;
  try {
    [original, left, right] = [base, local.bytes, remote.bytes].map(bytes => inspect(bytes, target.resourceId, studio, groups));
  } catch (error) {
    if (error instanceof studio.GraphError) return stop('INVALID_GRAPH_INPUT', 'invalid');
    throw error;
  }
  for (const side of [original, left, right]) {
    const problem = graphProblem(side.graph, studio);
    if (problem) return stop(problem, 'invalid');
    if (side.metadata !== original.metadata) return stop('GRAPH_METADATA_CHANGE');
    if (groups.some(group => !ordered(side.records[group], original.records[group])))
      return stop('REORDERED_RECORDS');
  }
  if (coarse.code !== 'DIVERGENT_PAYLOAD')
    return decision === undefined ? coarse : stop('DECISION_NOT_APPLICABLE', 'invalid');

  const namespace = items ? 'graph-items/1/' + (items.sourceLines ? 'lines:' : 'text:')
    : byField ? 'graph-fields/1:' : 'graph-records/1:';
  const reviewId = sha(namespace + coarse.reviewId);
  const choices = resolutions(decision, reviewId, byField, groups);
  if (!choices) return stop('DECISION_MISMATCH', 'invalid');
  const conflicts = [];
  function choose(group, id, reason, fields) {
    conflicts.push(byField ? { group, id, reason, fields } : { group, id, reason });
    return choices.get(key(group, id, fields));
  }
  const merged = Object.fromEntries(groups.map(group => [group, new Map()]));
  for (const group of groups) {
    const before = original.records[group], a = left.records[group], b = right.records[group];
    const additions = new Set([...a.keys(), ...b.keys()].filter(id => !before.has(id)));
    for (const id of [...before.keys(), ...[...additions].sort()]) {
      const old = before.get(id), x = a.get(id), y = b.get(id);
      if (x === y || x === old || y === old) {
        merged[group].set(id, x === old ? y : x);
      } else {
        if (old === undefined) return stop('NEW_ID_COLLISION');
        const deletion = x === undefined || y === undefined;
        if (byField && !deletion && group !== 'imports') {
          merged[group].set(id, mergeGraphFields(group, old, x, y,
            (fields, reason = 'edit-edit') => choose(group, id, reason, fields), items));
        } else {
          const choice = choose(group, id, deletion ? 'delete-edit' : 'edit-edit', byField ? [] : undefined);
          if (choice) merged[group].set(id, choice === 'local' ? x : y);
        }
      }
    }
  }
  // Unresolved records above are provisional. Never emit bytes before every
  // conflict has exactly one choice for this review and no extras remain.
  if (conflicts.length && decision === undefined)
    return { ...stop(items ? 'ITEM_CHOICE_REQUIRED' : byField ? 'FIELD_CHOICE_REQUIRED' : 'RECORD_CHOICE_REQUIRED'), reviewId, conflicts };
  if (decision !== undefined) {
    if (!conflicts.length) return stop('DECISION_NOT_APPLICABLE', 'invalid');
    if (choices.size !== conflicts.length || conflicts.some(c => !choices.has(key(c.group, c.id, c.fields))))
      return stop('DECISION_MISMATCH', 'invalid');
  }

  // A decision retaining the current records needs no write, even if the
  // rejected local version has a later timestamp or different array spacing.
  if (groups.every(group => {
    const current = right.records[group];
    const chosen = [...merged[group]].filter(([, value]) => value !== undefined);
    return chosen.length === current.size && chosen.every(([id, value]) => current.get(id) === value);
  })) return { outcome: 'unchanged', code: 'ALREADY_APPLIED' };

  const values = { time: left.timestamp > right.timestamp ? left.time : right.time };
  const graph = { ...right.graph };
  for (const group of groups) {
    const raw = [...merged[group].values()].filter(v => v !== undefined);
    values[group] = '[' + raw.join(',') + ']';
    graph[group] = raw.map(value => JSON.parse(value));
  }
  const problem = graphProblem(graph, studio);
  if (problem) return stop(problem);
  const bytes = Buffer.from(right.replace(values));
  if (bytes.length > limit) return stop('RESOURCE_LIMIT', 'indeterminate');
  const check = reviewInlineEdit(remote.bytes, bytes, target);
  if (check.outcome !== 'valid-within-scope') return check;
  try {
    studio.validateResearchProject(JSON.parse(new TextDecoder().decode(bytes)));
  } catch (error) {
    if (error instanceof studio.GraphError) return stop('INVALID_COMBINATION');
    throw error;
  }
  return { outcome: 'proposed', code: 'GRAPH_RECONCILED', bytes, ifMatch: revision, remoteSha256: sha(remote.bytes) };
}
