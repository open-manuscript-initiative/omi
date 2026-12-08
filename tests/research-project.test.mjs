import { createHash } from 'node:crypto';
import { reviewResearchProject } from '../scripts/review-research-project.mjs';
import assert from 'node:assert/strict';
import test from 'node:test';
import { readFile } from 'node:fs/promises';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
const json = async path => JSON.parse(await readFile(new URL(path,import.meta.url),'utf8'));
test('independent Draft 360 consumer validates the shared canonical inline project and preserves unknown resources',async()=>{
 const schema=await json('../static/schemas/research-project-0.1.schema.json');
 const source=await json('../static/examples/research-project/0.1.json');
 const ajv=new Ajv2020({strict:true});addFormats(ajv);const validate=ajv.compile(schema);
 const original=JSON.stringify(source);assert.ok(validate(source),JSON.stringify(validate.errors));
 assert.equal(JSON.stringify(source),original);
 assert.deepEqual(JSON.parse(original).resources[1],source.resources[1]);
 assert.equal(validate({...source,format:'org.omi.research-project',version:1}),false);
 assert.equal(validate({...source,updatedAt:'yesterday'}),false);
 for(const path of ['../escape','a/../escape','/absolute','C:/absolute','a\\escape']){
  const r={...source.resources[0],inline:undefined,path,sizeBytes:1,sha256:'0'.repeat(64)};
  assert.equal(validate({...source,resources:[r]}),false,path);
 }
 const r={...source.resources[0],inline:undefined,path:'resources/graph.json',sizeBytes:1,sha256:'0'.repeat(64)};
 assert.ok(validate({...source,resources:[r]}));
 assert.equal(validate({...source,resources:[{...r,inline:{}}]}),false);
});

const golden = await json('../static/examples/research-project/0.1.json');
const payload = Buffer.from('Őrség');
function externalProject() {
  const project = structuredClone(golden);
  const external = { ...project.resources[0], path: 'resources/source.txt', sizeBytes: payload.length,
    sha256: createHash('sha256').update(payload).digest('hex') };
  delete external.inline;
  project.resources[0] = external;
  return project;
}
const encode = project => Buffer.from(JSON.stringify(project));
const members = () => new Map([['resources/source.txt', payload]]);
test('integrity review accepts the golden inline envelope and exact external bytes without modifying input', () => {
  const bytes = encode(golden);
  const original = Buffer.from(bytes);
  assert.equal(reviewResearchProject(bytes).outcome, 'valid-within-scope');
  assert.deepEqual(bytes, original);
  assert.equal(reviewResearchProject(encode(externalProject()), members()).outcome, 'valid-within-scope');
});
test('schema-valid duplicate resource identity fails even if referenced bytes are unavailable', () => {
  const project = externalProject();
  project.resources[1].resourceId = project.resources[0].resourceId;
  const r = reviewResearchProject(encode(project));
  assert.equal(r.outcome, 'invalid');
  assert.deepEqual(r.diagnostics.map(d => d.code), ['MEMBER_UNAVAILABLE', 'DUPLICATE_RESOURCE_ID']);
});
test('missing evidence, size mismatch and same-size corruption have distinct results', () => {
  const bytes = encode(externalProject());
  for (const [supplied, outcome, code] of [
    [new Map(), 'indeterminate', 'MEMBER_UNAVAILABLE'],
    [new Map([['resources/source.txt', Buffer.alloc(0)]]), 'invalid', 'MEMBER_SIZE_MISMATCH'],
    [new Map([['resources/source.txt', Buffer.alloc(payload.length)]]), 'invalid', 'MEMBER_DIGEST_MISMATCH'],
  ]) {
    const r = reviewResearchProject(bytes, supplied);
    assert.equal(r.outcome, outcome);
    assert.equal(r.diagnostics[0].code, code);
  }
});
test('sharing a single verified member does not merge separate resource identities', () => {
  const project = externalProject();
  project.resources.push({ ...project.resources[0], resourceId: 'third' });
  assert.equal(reviewResearchProject(encode(project), members()).outcome, 'valid-within-scope');
});
test('future versions, malformed envelopes and ambiguous paths yield distinct diagnostics', () => {
  for (const [change, outcome, code] of [
    [p => p.version = '9.0.0', 'indeterminate', 'UNSUPPORTED_VERSION'],
    [p => delete p.title, 'invalid', 'ENVELOPE_SCHEMA_INVALID'],
    [p => p.resources[0].path = 'resources//source.txt', 'invalid', 'AMBIGUOUS_MEMBER_PATH'],
  ]) {
    const project = externalProject();
    change(project);
    const r = reviewResearchProject(encode(project));
    assert.equal(r.outcome, outcome);
    assert.equal(r.diagnostics[0].code, code);
  }
});
