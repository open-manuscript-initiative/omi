import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
import {isDeepStrictEqual} from 'node:util';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import {validateReferenceLibrary} from '../static/tools/reference-library-review-0.1.mjs';
import {parseUniqueJson} from './parse-unique-json.mjs';
import {limitedFile} from './read-limited-file.mjs';

const limit = 2 * 1024 * 1024;
const profile = 'urn:omi:profile:citation-library-comparison:0.1.0';
const ajv = new Ajv2020({strict: true, ownProperties: true});
addFormats(ajv);
function schema(name) {
  return JSON.parse(readFileSync(new URL('../static/schemas/omi-' + name + '-0.1.schema.json', import.meta.url)));
}
for (const name of ['anchor-snapshot', 'citation-snapshot', 'bibliographic-snapshot']) ajv.addSchema(schema(name));
const validStructure = ajv.compile(schema('reference-library'));

function inspect(bytes) {
  if (!(bytes instanceof Uint8Array)) throw new TypeError('Expected JSON file bytes');
  if (bytes.byteLength > limit) return {code: 'INPUT_LIMIT'};
  const sha256 = createHash('sha256').update(bytes).digest('hex');
  let library;
  try {
    library = parseUniqueJson(bytes, {maxInputBytes: limit, maxNestingDepth: 64});
  } catch (error) {
    return {sha256, code: error.code ?? 'INVALID_JSON'};
  }
  if (!validStructure(library)) return {sha256, code: 'SCHEMA_INVALID'};
  const result = validateReferenceLibrary(library);
  if (!result.complete || result.outcome !== 'valid-within-scope')
    return {sha256, code: result.complete ? 'INVALID_LIBRARY' : 'INCOMPLETE_INSPECTION'};
  return {sha256, readiness: result.readiness, library};
}

// Both snapshots have unique local IDs after validation. Maps compare by identity
// regardless of declaration order. Ordered members and locators remain arrays.
const byId = rows => new Map(rows.map(row => [row.id, row]));
function aspects({bibliography, citations, entries}) {
  return {
    anchors: [byId(citations.anchorSnapshot.objects), byId(citations.anchorSnapshot.anchors)],
    targets: byId(citations.targets),
    occurrences: byId(citations.occurrences),
    groups: byId(citations.groups),
    records: byId(bibliography.records),
    agents: byId(bibliography.agents),
    relations: byId(bibliography.relations),
    libraryEntries: new Map(entries.map(({recordId, protectedTitleIds, ...fields}) =>
      [recordId, {...fields, protectedTitleIds: new Set(protectedTitleIds)}])),
  };
}

export function compareCitationLibraries(sourceBytes, returnedBytes) {
  const {library: source, ...sourceInfo} = inspect(sourceBytes);
  const {library: returned, ...returnedInfo} = inspect(returnedBytes);
  const binding = {profile, source: sourceInfo, returned: returnedInfo};
  if (!source || !returned) return {...binding, outcome: 'indeterminate'};
  if (source.documentId !== returned.documentId || source.revisionId !== returned.revisionId)
    return {...binding, outcome: 'indeterminate', code: 'DIFFERENT_MANUSCRIPT_REVISION'};

  const before = aspects(source);
  const after = aspects(returned);
  const changed = Object.keys(before).filter(key => !isDeepStrictEqual(before[key], after[key]));
  return {...binding, outcome: changed.length ? 'mismatched' : 'matched', changed};
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const args = process.argv.slice(2);
  if (args.length !== 2) {
    console.error('Usage: node scripts/compare-citation-libraries.mjs SOURCE.json RETURNED.json');
    process.exitCode = 2;
  } else {
    try {
      const [source, returned] = await Promise.all(args.map(path => limitedFile(path, limit)));
      const report = compareCitationLibraries(source, returned);
      console.log(JSON.stringify(report, null, 2));
      process.exitCode = {matched: 0, mismatched: 1, indeterminate: 2}[report.outcome];
    } catch (error) {
      console.log(JSON.stringify({profile, outcome: 'indeterminate', code: error.message === 'INPUT_LIMIT' ? 'INPUT_LIMIT' : 'INPUT_UNAVAILABLE'}));
      process.exitCode = 2;
    }
  }
}
