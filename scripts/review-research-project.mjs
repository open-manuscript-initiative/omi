import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import { parseUniqueJson } from './parse-unique-json.mjs';

const ajv = new Ajv2020({ strict: true, ownProperties: true });
addFormats(ajv);
const validate = ajv.compile(JSON.parse(readFileSync(new URL('../static/schemas/research-project-0.1.schema.json', import.meta.url))));
const envelopeLimit = 8 * 1024 * 1024;
const memberLimit = 64 * 1024 * 1024;

// The caller supplies already isolated package members. Paths are literal map keys.
export function reviewResearchProject(envelopeBytes, members = new Map()) {
  const diagnostics = [];
  const issue = (code, path = '') => diagnostics.push({ code, path });
  const result = outcome => ({ outcome, diagnostics });
  if (!(envelopeBytes instanceof Uint8Array) || !(members instanceof Map))
    throw new TypeError('Expected envelope bytes and a Map of supplied package members');
  if (envelopeBytes.byteLength > envelopeLimit || members.size > 1000) {
    issue('RESOURCE_LIMIT');
    return result('indeterminate');
  }
  let project;
  try {
    project = parseUniqueJson(envelopeBytes, { maxInputBytes: envelopeLimit, maxNestingDepth: 64 });
  } catch (error) {
    issue(error.code ?? 'INVALID_JSON', error.pointer);
    return result(['RESOURCE_LIMIT', 'UNSAFE_INTEGER'].includes(error.code) ? 'indeterminate' : 'invalid');
  }
  if (project?.format === 'omi-research-project' && typeof project.version === 'string' && project.version !== '0.1.0') {
    issue('UNSUPPORTED_VERSION', '/version');
    return result('indeterminate');
  }
  if (!validate(project)) {
    issue('ENVELOPE_SCHEMA_INVALID', validate.errors[0].instancePath);
    return result('invalid');
  }

  const ids = new Set();
  const digests = new Map();
  let bytesHashed = 0;
  let invalid = false;
  for (const [index, resource] of project.resources.entries()) {
    const path = '/resources/' + index;
    if (ids.has(resource.resourceId)) {
      issue('DUPLICATE_RESOURCE_ID', path + '/resourceId');
      invalid = true;
    }
    ids.add(resource.resourceId);
    if (!Object.hasOwn(resource, 'path')) continue;
    if (resource.path.split('/').some(part => !part || part === '.') || /[\u0000-\u001f\u007f]/u.test(resource.path)) {
      issue('AMBIGUOUS_MEMBER_PATH', path + '/path');
      invalid = true;
      continue;
    }
    if (!members.has(resource.path)) {
      issue('MEMBER_UNAVAILABLE', path + '/path');
      continue;
    }
    const bytes = members.get(resource.path);
    if (!(bytes instanceof Uint8Array)) throw new TypeError('Expected bytes for supplied package member');
    if (bytes.byteLength !== resource.sizeBytes) {
      issue('MEMBER_SIZE_MISMATCH', path + '/sizeBytes');
      invalid = true;
      continue;
    }
    if (!digests.has(resource.path)) {
      if (bytes.byteLength > memberLimit - bytesHashed) {
        issue('RESOURCE_LIMIT', path);
        continue;
      }
      bytesHashed += bytes.byteLength;
      digests.set(resource.path, createHash('sha256').update(bytes).digest('hex'));
    }
    if (digests.get(resource.path) !== resource.sha256) {
      issue('MEMBER_DIGEST_MISMATCH', path + '/sha256');
      invalid = true;
    }
  }
  if (invalid) return result('invalid');
  return result(diagnostics.length ? 'indeterminate' : 'valid-within-scope');
}
