import { createHash } from 'node:crypto';
import { isDeepStrictEqual } from 'node:util';
import { parseUniqueJson } from './parse-unique-json-spans.mjs';
import { reviewResearchProject } from './review-research-project.mjs';

export const profile = 'urn:omi:profile:project-resource-publication-review:0.1.0';
const sourceLimit = 8 * 1024 * 1024;
const publicLimit = 256 * 1024;
const decisionLimit = 128 * 1024;
const nodeKinds = new Set(['person', 'organization', 'place', 'event']);
const edgeKinds = new Set(['parent', 'partner', 'kinship', 'godparent', 'patronage',
  'correspondence', 'teacher', 'membership', 'employment', 'other']);
const pedigrees = new Set(['unspecified', 'birth', 'adopted', 'foster', 'other']);
const certainties = new Set(['documented', 'probable', 'uncertain']);
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const digest = value => typeof value === 'string' && value.length === 64 && /^[a-f0-9]{64}$/.test(value);
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const exact = (value, names) => object(value) && Object.keys(value).length === names.length
  && names.every(key => Object.hasOwn(value, key));
const ref = value => typeof value === 'string' && value.length > 0 && value.length <= 256;
const text = (value, max) => typeof value === 'string' && Array.from(value).length <= max
  && !/[\u0000-\u001f\u007f]/u.test(value)
  && !/[:][\/]{2}|(?:^|\s)\/\/|\b(?:www\.|mailto:|file:|data:)/iu.test(value);
const result = (outcome, code) => ({ outcome, code });
const invalid = code => result('invalid', code);
const unknown = code => result('indeterminate', code);
const match = () => result('valid-within-scope', 'MATCH');
const own = (value, key) => Object.hasOwn(value, key);
const pointerKey = key => key.replaceAll('~', '~0').replaceAll('/', '~1');
// Capture only numeric cell tokens, without copying private text or other
// values. Exact number spelling prevents silent rounding or exponent changes.
const cellPaths = [
  /^\/resources\/\d+\/inline\/rows\/\d+\/values\/[^/]+$/,
  /^\/projection\/rows\/\d+\/\d+$/,
];

// Keep the same bounded numeric token reader for verification, saved-file
// comparison and comparison against a new source revision.
export function readPublicationInput(bytes, kind) {
  const source = kind === 'source';
  const maxInputBytes = source ? sourceLimit : publicLimit;
  const paths = cellPaths[source ? 0 : 1];
  const numbers = new Map();
  let raw;
  try { raw = new TextDecoder('utf-8', { fatal: true }).decode(bytes); }
  catch { throw Object.assign(new Error('Invalid UTF-8'), { code: 'INVALID_UTF8' }); }
  const value = parseUniqueJson(raw, { maxInputBytes, maxNestingDepth: 64 }, (path, start, end) => {
    if (paths.test(path) && /[-0-9]/.test(raw[start])) numbers.set(path, raw.slice(start, end));
  });
  return { value, numbers };
}

function indexRows(rows, limit) {
  if (!Array.isArray(rows) || rows.length > limit) return null;
  const indexed = new Map();
  for (const row of rows) {
    if (!object(row) || !own(row, 'id') || !ref(row.id) || indexed.has(row.id)) return null;
    indexed.set(row.id, row);
  }
  return indexed;
}
function selectedIds(ids, limit, allowEmpty = false) {
  return Array.isArray(ids) && ids.length <= limit && (allowEmpty || ids.length > 0)
    && ids.every(ref) && new Set(ids).size === ids.length;
}
function selectedGraphRecords(records, limit, allowEmpty = false) {
  return Array.isArray(records) && records.every(record =>
    exact(record, ['id', 'includeLabel']) && ref(record.id) && typeof record.includeLabel === 'boolean')
    && selectedIds(records.map(record => record.id), limit, allowEmpty);
}

// No implicit edge selection. Each endpoint must be explicitly present, and
// generated projection-local IDs are independent of the private graph IDs.
function graphProjection(payload, selection, projectId) {
  if (!exact(selection, ['kind', 'nodes', 'edges'])
    || !selectedGraphRecords(selection.nodes, 1000) || !selectedGraphRecords(selection.edges, 2000, true))
    return invalid('UNSUPPORTED_SELECTION');
  if (payload.schema !== 'omi-research-graph/1'
    || (own(payload, 'projectId') && payload.projectId !== projectId) || !Array.isArray(payload.imports))
    return invalid('INVALID_GRAPH_SOURCE');
  const nodes = indexRows(payload.nodes, 10000);
  const edges = indexRows(payload.edges, 30000);
  if (!nodes || !edges) return invalid('INVALID_GRAPH_SOURCE');
  // Validate source identity and graph closure, not every private field.
  for (const node of nodes.values()) {
    if (!nodeKinds.has(node.kind) || typeof node.label !== 'string') return invalid('INVALID_GRAPH_SOURCE');
  }
  const parents = new Map([...nodes.keys()].map(id => [id, []]));
  const indegree = new Map([...nodes.keys()].map(id => [id, 0]));
  for (const edge of edges.values()) {
    if (!nodes.has(edge.from) || !nodes.has(edge.to) || edge.from === edge.to
      || !edgeKinds.has(edge.kind) || typeof edge.directed !== 'boolean'
      || !pedigrees.has(edge.pedigree) || !certainties.has(edge.certainty) || typeof edge.label !== 'string'
      || (['parent', 'partner'].includes(edge.kind) &&
        (nodes.get(edge.from).kind !== 'person' || nodes.get(edge.to).kind !== 'person'))
      || (edge.kind === 'parent' && !edge.directed)) return invalid('INVALID_GRAPH_SOURCE');
    if (edge.kind === 'parent') {
      parents.get(edge.from).push(edge.to);
      indegree.set(edge.to, indegree.get(edge.to) + 1);
    }
  }
  const queue = [...indegree.keys()].filter(id => indegree.get(id) === 0);
  for (let i = 0; i < queue.length; i++) {
    for (const child of parents.get(queue[i])) {
      indegree.set(child, indegree.get(child) - 1);
      if (indegree.get(child) === 0) queue.push(child);
    }
  }
  if (queue.length !== nodes.size) return invalid('INVALID_GRAPH_SOURCE');

  const localIds = new Map();
  const publicNodes = [];
  for (const chosen of selection.nodes) {
    if (!nodes.has(chosen.id)) return invalid('SOURCE_RECORD_MISSING');
    const node = nodes.get(chosen.id);
    const id = 'n' + (publicNodes.length + 1);
    localIds.set(chosen.id, id);
    if (chosen.includeLabel && !text(node.label, 1000)) return invalid('UNSUPPORTED_PUBLIC_VALUE');
    publicNodes.push({ id, kind: node.kind, ...(chosen.includeLabel ? { label: node.label } : {}) });
  }
  const publicEdges = [];
  for (const chosen of selection.edges) {
    if (!edges.has(chosen.id)) return invalid('SOURCE_RECORD_MISSING');
    const edge = edges.get(chosen.id);
    if (!localIds.has(edge.from) || !localIds.has(edge.to)) return invalid('UNAPPROVED_ENDPOINT');
    if (chosen.includeLabel && !text(edge.label, 1000)) return invalid('UNSUPPORTED_PUBLIC_VALUE');
    publicEdges.push({
      id: 'e' + (publicEdges.length + 1), from: localIds.get(edge.from), to: localIds.get(edge.to),
      kind: edge.kind, directed: edge.directed, pedigree: edge.pedigree, certainty: edge.certainty,
      ...(chosen.includeLabel ? { label: edge.label } : {}),
    });
  }
  return { projection: { kind: 'graph', nodes: publicNodes, edges: publicEdges } };
}

// Experimental result-snapshot resource, not a Studio writer contract.
// Units and labels belong to selected columns; rows are explicit stable IDs.
function tableProjection(payload, selection) {
  if (!exact(selection, ['kind', 'columns', 'rows'])
    || !selectedIds(selection.columns, 24) || !selectedIds(selection.rows, 500))
    return invalid('UNSUPPORTED_SELECTION');
  const columns = indexRows(payload.columns, 64);
  const rows = indexRows(payload.rows, 1000);
  if (!columns || !rows || ![...rows.values()].every(row => object(row.values)))
    return invalid('INVALID_TABLE_SOURCE');
  const publicColumns = [];
  for (const id of selection.columns) {
    if (!columns.has(id)) return invalid('SOURCE_RECORD_MISSING');
    const column = columns.get(id);
    if (!text(column.label, 200) || !column.label.trim() || !text(column.unit, 64))
      return invalid('UNSUPPORTED_PUBLIC_VALUE');
    publicColumns.push({ label: column.label, unit: column.unit });
  }
  const publicRows = [];
  const numericBindings = [];
  const rowIndices = new Map(payload.rows.map((row, index) => [row.id, index]));
  for (const id of selection.rows) {
    if (!rows.has(id)) return invalid('SOURCE_RECORD_MISSING');
    const row = rows.get(id);
    const values = [];
    for (const columnId of selection.columns) {
      if (!own(row.values, columnId)) return invalid('SOURCE_CELL_MISSING');
      const value = row.values[columnId];
      if (!(value === null || typeof value === 'boolean' || (typeof value === 'number' && Number.isFinite(value))
        || text(value, 500))) return invalid('UNSUPPORTED_PUBLIC_VALUE');
      if (typeof value === 'number') numericBindings.push([
        '/inline/rows/' + rowIndices.get(id) + '/values/' + pointerKey(columnId),
        '/projection/rows/' + publicRows.length + '/' + values.length,
      ]);
      values.push(value);
    }
    publicRows.push(values);
  }
  return { projection: { kind: 'result-table', columns: publicColumns, rows: publicRows }, numericBindings };
}

// The chart uses the same explicit row/column selection as a result table.
// The first column holds labels. Keep the original axis and series order.
function chartProjection(payload, selection) {
  const checked = tableProjection(payload, selection);
  if (!checked.projection) return checked;
  const { columns, rows } = checked.projection;
  const type = payload.chartType;
  const ordered = (records, ids) => {
    const chosen = new Set(ids);
    return isDeepStrictEqual(records.filter(item => chosen.has(item.id)).map(item => item.id), ids);
  };
  if (!['bar', 'horizontal-bar', 'stacked-bar', 'stacked-100', 'line', 'area', 'pie', 'donut', 'scatter', 'radar'].includes(type)
      || columns.length < 2 || selection.columns[0] !== payload.columns[0].id
      || !ordered(payload.columns, selection.columns) || !ordered(payload.rows, selection.rows))
    return invalid('INVALID_CHART_SELECTION');
  const pie = type === 'pie' || type === 'donut';
  if ((pie && columns.length !== 2) || (type === 'scatter' && columns.length !== 3))
    return invalid('INVALID_CHART_DIMENSIONS');
  const issue = chartRowIssue(type, rows);
  if (issue) return issue;
  return { projection: { kind: 'result-chart', chartType: type, columns, rows } };
}

// Reuse the projection rules before pairing saved chart rows. The caller
// checks column identity and dimensions against the reviewed baseline.
function chartRowIssue(type, rows) {
  if (!rows.length) return invalid('EMPTY_CHART');
  const pie = type === 'pie' || type === 'donut';
  let positive = false;
  for (const [label, ...series] of rows) {
    if (typeof label !== 'string') return invalid('INVALID_CHART_LABEL');
    for (const cell of series) {
      // Exact Studio cell strings, including decimal punctuation, survive
      // projection. Numeric interpretation is solely for plottability.
      if (typeof cell !== 'string' || !/^[+-]?(?:\d+(?:\.\d*)?|\.\d+|\d+,\d{1,2})(?:[eE][+-]?\d+)?$/.test(cell.trim())
          || (cell.includes(',') && /[Ee]/.test(cell))) return invalid('INVALID_CHART_VALUE');
      const value = Number(cell.trim().replaceAll(',', '.'));
      if (!Number.isFinite(value) || (pie && value < 0)) return invalid('INVALID_CHART_VALUE');
      if (value > 0) positive = true;
    }
  }
  if (pie && !positive) return invalid('INVALID_CHART_VALUE');
  return null;
}

/**
 * Compare independently supplied artifact bytes with an explicit, independently
 * supplied editorial decision and the current private project bytes. No IO,
 * execution, publication, credential retrieval or authentication occurs.
 */
export function reviewProjectResourcePublication(sourceBytes, outputBytes, decisionBytes) {
  const inputs = [
    [sourceBytes, sourceLimit], [outputBytes, publicLimit], [decisionBytes, decisionLimit],
  ];
  if (inputs.some(([bytes]) => !(bytes instanceof Uint8Array))) return unknown('MISSING_INPUT');
  if (inputs.some(([bytes, limit]) => bytes.byteLength > limit)) return unknown('RESOURCE_LIMIT');
  let source, output, decision;
  let sourceNumbers, outputNumbers;
  try {
    ({ value: source, numbers: sourceNumbers } = readPublicationInput(sourceBytes, 'source'));
    ({ value: output, numbers: outputNumbers } = readPublicationInput(outputBytes, 'output'));
    decision = parseUniqueJson(decisionBytes, { maxInputBytes: decisionLimit, maxNestingDepth: 64 });
  } catch (error) {
    const code = error.code ?? 'INVALID_JSON';
    return ['RESOURCE_LIMIT', 'UNSAFE_INTEGER'].includes(code) ? unknown(code) : invalid(code);
  }
  const review = reviewResearchProject(sourceBytes);
  if (review.outcome !== 'valid-within-scope') return result(review.outcome, review.diagnostics[0].code);
  if (!exact(decision, ['profile', 'projectId', 'sourceSha256', 'outputSha256',
    'audience', 'disposition', 'resource', 'selection'])
    || decision.profile !== profile || !ref(decision.projectId)
    || !digest(decision.sourceSha256) || !digest(decision.outputSha256))
    return invalid('INVALID_DECISION');
  if (decision.audience !== 'public' || decision.disposition !== 'approve')
    return invalid('PUBLICATION_NOT_APPROVED');
  if (decision.projectId !== source.projectId || decision.sourceSha256 !== hash(sourceBytes))
    return invalid('STALE_OR_DIFFERENT_SOURCE');
  if (decision.outputSha256 !== hash(outputBytes)) return invalid('OUTPUT_DIGEST_MISMATCH');
  const scope = decision.resource;
  if (!exact(scope, ['resourceId', 'resourceType', 'schemaVersion', 'mediaType'])
    || !Object.values(scope).every(ref) || !object(decision.selection))
    return invalid('INVALID_RESOURCE_SELECTION');
  const resourceIndex = source.resources.findIndex(resource => resource.resourceId === scope.resourceId);
  const selected = source.resources[resourceIndex];
  if (!selected || !['resourceType', 'schemaVersion', 'mediaType'].every(key => selected[key] === scope[key]))
    return invalid('RESOURCE_MISMATCH');
  if (!own(selected, 'inline') || !object(selected.inline) || selected.mediaType !== 'application/json')
    return invalid('UNSUPPORTED_RESOURCE');

  let derived;
  if (decision.selection.kind === 'graph' && selected.resourceType === 'org.omi.genealogy'
    && selected.schemaVersion === 'omi-research-graph/1')
    derived = graphProjection(selected.inline, decision.selection, source.projectId);
  else if (decision.selection.kind === 'result-table' && selected.resourceType === 'org.example.result-table'
    && selected.schemaVersion === '1')
    derived = tableProjection(selected.inline, decision.selection);
  else if (decision.selection.kind === 'result-table' && selected.resourceType === 'org.example.result-chart'
    && selected.schemaVersion === '1')
    derived = chartProjection(selected.inline, decision.selection);
  else return invalid('UNSUPPORTED_RESOURCE');
  if (!derived.projection) return derived;

  const expected = { format: 'omi-public-project-resource', version: '0.1.0', projection: derived.projection };
  // Exact parsed-value match includes object membership and every array order.
  // Unknown extensions, private IDs, omitted records, and extra fields cannot pass.
  if (!isDeepStrictEqual(output, expected)) return invalid('PROJECTION_MISMATCH');
  for (const [sourcePath, outputPath] of derived.numericBindings ?? []) {
    const original = sourceNumbers.get('/resources/' + resourceIndex + sourcePath);
    if (original === undefined || original !== outputNumbers.get(outputPath))
      return invalid('NUMERIC_LEXEME_MISMATCH');
  }
  return match();
}

/**
 * Compare a saved table/chart with an independently reviewed snapshot.
 * Only positions and counts are returned, never data values or private IDs.
 * Matching keys do not confer approval; even an exact file match requires
 * fresh approval before reusing a selection in another workflow.
 */
export function compareReviewedProjectResourcePublication(sourceBytes, approvedBytes, decisionBytes, candidateBytes, keyColumns) {
  const review = reviewProjectResourcePublication(sourceBytes, approvedBytes, decisionBytes);
  if (review.code !== 'MATCH') return { outcome: 'indeterminate', code: 'BASELINE_NOT_VERIFIED' };
  if (!(candidateBytes instanceof Uint8Array) || candidateBytes.byteLength > publicLimit)
    return unknown('CANDIDATE_RESOURCE_LIMIT');
  let before, after;
  try {
    before = readPublicationInput(approvedBytes, 'output');
    after = readPublicationInput(candidateBytes, 'output');
  }
  catch { return invalid('INVALID_CANDIDATE'); }
  const a = before.value.projection;
  const b = after.value?.projection;
  if (!['result-table', 'result-chart'].includes(a.kind)) return unknown('UNSUPPORTED_COMPARISON');
  const names = a.kind === 'result-chart' ? ['kind', 'chartType', 'columns', 'rows'] : ['kind', 'columns', 'rows'];
  if (!exact(after.value, ['format', 'version', 'projection'])
    || after.value.format !== before.value.format || after.value.version !== before.value.version
    || !exact(b, names) || b.kind !== a.kind || b.chartType !== a.chartType
    || !isDeepStrictEqual(a.columns, b.columns))
    return invalid('INCOMPATIBLE_PUBLIC_PROJECTION');
  if (!Array.isArray(b.rows) || b.rows.length > 500 || !b.rows.every(row =>
    Array.isArray(row) && row.length === a.columns.length && row.every(value =>
      value === null || typeof value === 'boolean' || (typeof value === 'number' && Number.isFinite(value)) || text(value, 500))))
    return invalid('INVALID_CANDIDATE_ROWS');
  if (a.kind === 'result-chart') {
    const issue = chartRowIssue(a.chartType, b.rows);
    if (issue) return issue;
  }
  if (!Array.isArray(keyColumns) || !keyColumns.length || new Set(keyColumns).size !== keyColumns.length
    || keyColumns.some(i => !Number.isInteger(i) || i < 0 || i >= a.columns.length))
    return invalid('INVALID_KEY_COLUMNS');
  // Number lexemes are kept distinct even when JS numbers round to the same value.
  const comparable = (parsed, row, col) => {
    const value = parsed.value.projection.rows[row][col];
    return typeof value === 'number' ? ['number', parsed.numbers.get('/projection/rows/' + row + '/' + col)] : [typeof value, value];
  };
  const makeIndex = parsed => {
    const index = new Map();
    for (let r = 0; r < parsed.value.projection.rows.length; r++) {
      const row = parsed.value.projection.rows[r];
      if (keyColumns.some(c => row[c] === null || (typeof row[c] === 'string' && !row[c].trim()))) return null;
      const key = JSON.stringify(keyColumns.map(c => comparable(parsed, r, c)));
      if (index.has(key)) return null;
      index.set(key, r);
    }
    return index;
  };
  const left = makeIndex(before), right = makeIndex(after);
  if (!left || !right) return unknown('AMBIGUOUS_OR_EMPTY_KEY');
  // Compare the ranks of shared keys, not their absolute row positions.
  // Inserting or removing a row alone does not reorder the remaining rows.
  const leftCommon = [...left.keys()].filter(key => right.has(key));
  const rightCommon = [...right.keys()].filter(key => left.has(key));
  const rightRanks = new Map(rightCommon.map((key, rank) => [key, rank]));
  const leftRanks = new Map(leftCommon.map((key, rank) => [key, rank]));
  const added = [], removed = [], reordered = [], modified = [];
  for (const [key, r] of right) if (!left.has(key)) added.push(r);
  for (const [key, r] of left) {
    if (!right.has(key)) { removed.push(r); continue; }
    const s = right.get(key);
    if (leftRanks.get(key) !== rightRanks.get(key)) reordered.push({ before: r, after: s });
    const columns = a.columns.map((_, c) => c).filter(c =>
      !isDeepStrictEqual(comparable(before, r, c), comparable(after, s, c)));
    if (columns.length) modified.push({ before: r, after: s, columns });
  }
  return {
    outcome: 'compared-within-scope', code: 'PUBLIC_ROW_COMPARISON',
    exactBytes: Buffer.from(approvedBytes).equals(candidateBytes),
    approvalGranted: false, added, removed, reordered, modified,
  };
}

// Re-project a proposed public graph using only its public records. This
// reuses closure, relationship and parent cycle checks. Exact equality with
// the result also enforces local positional IDs and excludes extra members.
function isPublicGraph(graph) {
  if (!exact(graph, ['kind', 'nodes', 'edges']) || graph.kind !== 'graph' ||
      !Array.isArray(graph.nodes) || !graph.nodes.length || graph.nodes.length > 1000 ||
      !Array.isArray(graph.edges) || graph.edges.length > 2000 ||
      !graph.nodes.every(object) || !graph.edges.every(object)) return false;
  const records = items => items.map(item => ({ label: '', ...item }));
  const choices = items => items.map(item => ({ id: item.id, includeLabel: own(item, 'label') }));
  const checked = graphProjection({
    schema: 'omi-research-graph/1', imports: [], nodes: records(graph.nodes), edges: records(graph.edges),
  }, { kind: 'graph', nodes: choices(graph.nodes), edges: choices(graph.edges) });
  return isDeepStrictEqual(checked.projection, graph);
}

function graphPositions(before, after, keys) {
  let changed = 0;
  const positions = [];
  for (let position = 0; position < Math.min(before.length, after.length); position++) {
    const a = before[position], b = after[position];
    const fields = keys.filter(key => a[key] !== b[key]);
    if (a.label !== b.label)
      fields.push(!own(a, 'label') ? 'labelAdded' : !own(b, 'label') ? 'labelRemoved' : 'labelChanged');
    if (!fields.length) continue;
    changed++;
    if (positions.length < 10) positions.push({ position, fields });
  }
  return { before: before.length, after: after.length, changed, positions };
}

// n1/e1 are local to a single projection. Do not infer identity or match
// labels between exports. Report only public positions and fixed categories.
export function compareReviewedGraph(source, approved, decision, candidate) {
  if (reviewProjectResourcePublication(source, approved, decision).code !== 'MATCH') return unknown('BASELINE_NOT_VERIFIED');
  if (!(candidate instanceof Uint8Array) || candidate.byteLength > publicLimit) return unknown('CANDIDATE_RESOURCE_LIMIT');
  const options = { maxInputBytes: publicLimit, maxNestingDepth: 64 };
  const baseline = parseUniqueJson(approved, options);
  const a = baseline.projection;
  if (a.kind !== 'graph') return unknown('UNSUPPORTED_COMPARISON');
  let file;
  try { file = parseUniqueJson(candidate, options); }
  catch { return invalid('INVALID_CANDIDATE'); }
  if (!exact(file, ['format', 'version', 'projection']) || file.format !== baseline.format ||
      file.version !== baseline.version || !isPublicGraph(file.projection)) return invalid('INCOMPATIBLE_PUBLIC_PROJECTION');
  const b = file.projection;
  return { outcome: 'compared-within-scope', code: 'PUBLIC_GRAPH_COMPARISON',
    exactBytes: Buffer.from(approved).equals(candidate), approvalGranted: false, ...graphChanges(a, b) };
}

function graphChanges(a, b) {
  return { nodes: graphPositions(a.nodes, b.nodes, ['kind']),
    edges: graphPositions(a.edges, b.edges, ['kind', 'from', 'to', 'directed', 'pedigree', 'certainty']) };
}

// Reuse only the verified selection and descriptor to measure impact.
// Never resolve a missing record by label or silently add an endpoint.
export function graphSourceImpact(project, decision, approved) {
  const scope = decision.resource;
  const resource = project.resources.find(item => item.resourceId === scope.resourceId);
  if (!resource || !object(resource.inline) ||
      !['resourceType', 'schemaVersion', 'mediaType'].every(key => resource[key] === scope[key])) return;
  const { projection } = graphProjection(resource.inline, decision.selection, project.projectId);
  if (!projection) return;
  const candidate = { format: 'omi-public-project-resource', version: '0.1.0', projection };
  if (Buffer.byteLength(JSON.stringify(candidate, null, 2)) > publicLimit) return;
  const { nodes, edges } = graphChanges(approved.projection, projection);
  return nodes.changed || edges.changed ? { kind: 'graph', nodes, edges } : { kind: 'unchanged' };
}

function mechanicsBinding(project, table) {
  const binding = table?.sourceResource;
  if (!object(binding) || binding.projectId !== project.projectId ||
      binding.resourceType !== 'org.omi.mechanics' || !ref(table.sourceCaseId)) return;
  const resource = project.resources.find(item => item.resourceId === binding.resourceId);
  if (!resource || !['resourceType', 'schemaVersion', 'mediaType'].every(key => resource[key] === binding[key])
      || resource.inline?.selected !== table.sourceCaseId) return;
  return { binding, caseId: table.sourceCaseId };
}

// Compare complete selected rows, preserving duplicate counts and number
// spellings. These temporary tuples never leave the comparison.
function equalRowContents(baseline, before, projection, after) {
  const tuples = (rows, numbers) => rows.map((row, r) =>
    JSON.stringify(row.map((value, c) => typeof value === 'number'
      ? ['number', numbers.get('/projection/rows/' + r + '/' + c)] : value))).sort();
  return baseline.rows.length === projection.rows.length &&
    isDeepStrictEqual(tuples(baseline.rows, before), tuples(projection.rows, after));
}

// Only compare the recorded slots. Studio row IDs can be positional, so
// never infer record identity or return labels, keys or cell values.
export function resultSourceImpact(source, decision, approved, current) {
  const scope = decision.resource;
  const project = current.value;
  const index = project.resources.findIndex(item => item.resourceId === scope.resourceId);
  const resource = project.resources[index];
  if (!resource || !object(resource.inline) ||
      !['resourceType', 'schemaVersion', 'mediaType'].every(key => resource[key] === scope[key])) return;
  if (scope.resourceId === 'urn:omi:temporary:reviewed-result-table') {
    const original = parseUniqueJson(source, { maxInputBytes: sourceLimit, maxNestingDepth: 64 });
    const earlier = original.resources.find(item => item.resourceId === scope.resourceId);
    const binding = mechanicsBinding(original, earlier.inline);
    if (!binding || !isDeepStrictEqual(binding, mechanicsBinding(project, resource.inline))) return;
  }
  const baseline = approved.value.projection;
  const derive = baseline.kind === 'result-chart' ? chartProjection : tableProjection;
  const { projection, numericBindings } = derive(resource.inline, decision.selection);
  if (!projection) return;
  const candidate = { format: 'omi-public-project-resource', version: '0.1.0', projection };
  let size = Buffer.byteLength(JSON.stringify(candidate, null, 2));
  const numbers = new Map();
  for (const [path, target] of numericBindings ?? []) {
    const token = current.numbers.get('/resources/' + index + path);
    if (token === undefined) return;
    size += token.length - JSON.stringify(Number(token)).length;
    numbers.set(target, token);
  }
  if (size > publicLimit) return;
  const chartTypeChanged = baseline.chartType !== projection.chartType;
  const headings = [];
  projection.columns.forEach((column, i) => {
    if (!isDeepStrictEqual(column, baseline.columns[i])) headings.push(i);
  });
  const positions = [];
  let changedCells = 0;
  projection.rows.forEach((row, r) => row.forEach((value, c) => {
    const path = '/projection/rows/' + r + '/' + c;
    if (Object.is(value, baseline.rows[r][c]) && numbers.get(path) === approved.numbers.get(path)) return;
    changedCells++;
    if (positions.length < 10) positions.push({ row: r, column: c });
  }));
  if (!chartTypeChanged && !headings.length && !changedCells) return { kind: 'unchanged' };
  const orderOnly = !chartTypeChanged && !headings.length &&
    equalRowContents(baseline, approved.numbers, projection, numbers);
  return { kind: 'matrix', chartTypeChanged, headings, changedCells, positions,
    ...(orderOnly ? { rowOrderOnly: true } : {}) };
}
