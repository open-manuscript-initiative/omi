import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import Ajv2020 from 'ajv/dist/2020.js';
import {isbnComparisonKey,validIssn,doiComparisonKey,validateBibliographicSnapshot} from '../static/tools/bibliographic-snapshot-review-0.1.mjs';
const structural=new Ajv2020({strict:true}).compile(JSON.parse(await readFile(new URL('../static/schemas/omi-bibliographic-snapshot-0.1.schema.json',import.meta.url),'utf8')));
const source={kind:'user',reference:'local-assertion'};
const title=(id='t')=>({id,value:'Árvíztűrő tükörfúrógép',language:'hu',role:'original',selected:true,source});
const record=(id='b',titleId='t',level='manifestation',type='book')=>({id,level,type,status:'resolved',titles:[title(titleId)],identifiers:[],contributors:[]});
const identifier=(scheme,value,id='i')=>({id,scheme,value,state:'asserted',source});
const snapshot=()=>({profile:'urn:omi:profile:bibliographic-snapshot-review:0.1.0',records:[record()],agents:[{id:'p',kind:'person',name:'Example Author'},{id:'archive',kind:'organization',name:'Example Archive'}],relations:[]});
const edge=(id,fromId,toId,kind)=>({id,fromId,toId,kind,source});
function check(change,code,readiness=code?'not-ready':'ready-within-scope'){
 const s=snapshot();change(s);assert.equal(structural(s),true,JSON.stringify(structural.errors));const before=JSON.stringify(s),r=validateBibliographicSnapshot(s);assert.deepEqual(validateBibliographicSnapshot(s),r);assert.equal(JSON.stringify(s),before);assert.equal(r.outcome,code?'invalid':'valid-within-scope');assert.equal(r.readiness,readiness,JSON.stringify(r));if(code)assert.ok(r.diagnostics.some(d=>d.code===code),JSON.stringify(r));return r;
}
test('resolved bibliographic record',()=>check(()=>{}));
test('ISBN-10 and ISBN-13 checksum and equivalence',()=>{assert.equal(isbnComparisonKey('0306406152'),'9780306406157');assert.equal(isbnComparisonKey('9780306406157'),'9780306406157');assert.equal(isbnComparisonKey('080442957X'),'9780804429573');assert.equal(isbnComparisonKey('9780306406158'),null);assert.equal(isbnComparisonKey('0306406153'),null);assert.equal(isbnComparisonKey('1234567890128'),null);});
test('ISSN checksum including X',()=>{assert.ok(validIssn('0378-5955'));assert.ok(validIssn('2434-561X'));assert.ok(!validIssn('0378-5956'));});
test('DOI ASCII comparison preserves spelling in source',()=>{assert.equal(doiComparisonKey('10.1234/ABC'),'10.1234/abc');assert.equal(doiComparisonKey('10.1234.5/x'),'10.1234.5/x');assert.equal(doiComparisonKey('https://doi.org/10.1234/x'),null);assert.equal(doiComparisonKey('10.1234/é'),null);check(s=>s.records[0].identifiers.push(identifier('doi','10.1234/ABC')));});
test('valid checksum does not verify registry assignment',()=>check(s=>s.records[0].identifiers.push(identifier('isbn','0306406152'))));
test('invalid identifier rejected by local bounded profile',()=>{check(s=>s.records[0].identifiers.push(identifier('isbn','0306406153')),'IDENTIFIER_INVALID_OR_UNSUPPORTED');check(s=>s.records[0].identifiers.push(identifier('doi','not-a-doi')),'IDENTIFIER_INVALID_OR_UNSUPPORTED');});
test('ISBN scope and serial ISSN scope',()=>{check(s=>{s.records[0].level='work';s.records[0].identifiers.push(identifier('isbn','0306406152'));},'ISBN_SCOPE_INVALID');check(s=>{s.records[0].type='journal';s.records[0].identifiers.push(identifier('issn','0378-5955'));});check(s=>{s.records[0].type='journal-article';s.records[0].identifiers.push(identifier('issn','0378-5955'));},'ISSN_SCOPE_INVALID');});
test('ISBN aliases across records trigger conflict without merging',()=>{const r=check(s=>{s.records[0].identifiers.push(identifier('isbn','0306406152'));s.records.push({...record('b2','t2'),identifiers:[identifier('isbn','9780306406157','i2')]});},undefined,'not-ready');assert.equal(r.readinessFindings[0].code,'IDENTIFIER_COLLISION');});
test('DOI case collision across records',()=>check(s=>{s.records[0].identifiers.push(identifier('doi','10.1234/ABC'));s.records.push({...record('b2','t2'),identifiers:[identifier('doi','10.1234/abc','i2')]});},undefined,'not-ready'));
test('rejected identifier does not claim active equivalence',()=>check(s=>{s.records[0].identifiers.push({...identifier('doi','10.1234/ABC'),state:'rejected'});s.records.push({...record('b2','t2'),identifiers:[identifier('doi','10.1234/abc','i2')]});}));
test('same record may retain equivalent claims with different provenance',()=>check(s=>s.records[0].identifiers.push(identifier('isbn','0306406152'),{...identifier('isbn','9780306406157','i2'),source:{kind:'catalogue',reference:'record'}})));
test('verification requires evidence references but does not authenticate evidence',()=>{check(s=>{s.records[0].status='verified';},'RECORD_VERIFICATION_EVIDENCE_REQUIRED');check(s=>s.records[0].identifiers.push({...identifier('doi','10.1234/x'),state:'registry-verified'}),'IDENTIFIER_VERIFICATION_EVIDENCE_REQUIRED');check(s=>{s.records[0].status='verified';s.records[0].verificationEvidenceRef='record';s.records[0].identifiers.push({...identifier('doi','10.1234/x'),state:'registry-verified',evidenceRef:'claim'});});});
test('unresolved record is retained without claiming readiness',()=>check(s=>{s.records[0].status='unresolved';s.records[0].titles=[];},undefined,'not-ready'));
test('original and translated title assertions kept separate',()=>check(s=>s.records[0].titles.push({...title('t2'),language:'en',role:'translated',value:'Translated title'})));
test('competing title assertions retained, multiple selected values rejected',()=>{check(s=>s.records[0].titles.push({...title('t2'),selected:false}));check(s=>s.records[0].titles.push(title('t2')),'SELECTED_TITLE_CONFLICT');});
test('resolved record requires original title',()=>check(s=>{s.records[0].titles[0].role='translated';},'ORIGINAL_TITLE_REQUIRED'));
test('date precision and calendar validity',()=>{for(const issued of [{precision:'year',value:'1540'},{precision:'month',value:'1540-02'},{precision:'day',value:'2024-02-29'}])check(s=>{s.records[0].issued=issued;});for(const issued of [{precision:'year',value:'0000'},{precision:'month',value:'2026-13'},{precision:'day',value:'2026-02-29'},{precision:'year',value:'2026-01'}])check(s=>{s.records[0].issued=issued;},'ISSUED_DATE_INVALID');});
test('archive shelfmarks scoped to repository and collection',()=>{check(s=>{s.records[0].identifiers.push({...identifier('archival-code','12/3'),repositoryId:'archive'});s.agents.push({id:'other-archive',kind:'organization'});s.records.push({...record('b2','t2'),identifiers:[{...identifier('archival-code','12/3','i2'),repositoryId:'other-archive'}]});});check(s=>s.records[0].identifiers.push(identifier('archival-code','12/3')),'ARCHIVAL_REPOSITORY_INVALID');});
test('archive collision within same repository scope',()=>check(s=>{s.records[0].identifiers.push({...identifier('archival-code','12/3'),repositoryId:'archive',collectionCode:'A'});s.records.push({...record('b2','t2'),identifiers:[{...identifier('archival-code','12/3','i2'),repositoryId:'archive',collectionCode:'A'}]});},undefined,'not-ready'));
test('contributors require explicit agent and distinct role positions',()=>{const add=s=>s.records[0].contributors.push({id:'c',agentId:'p',role:'author',position:1,source});check(add);check(s=>{add(s);s.records[0].contributors[0].agentId='missing';},'CONTRIBUTOR_MISSING');check(s=>{add(s);s.records[0].contributors.push({id:'c2',agentId:'p',role:'author',position:1,source});},'CONTRIBUTOR_POSITION_COLLISION');});
const levels=s=>{s.records.push(record('e','te','expression'),record('w','tw','work'),record('it','tit','item'));s.relations.push(edge('r1','b','e','manifestation-of'),edge('r2','e','w','expression-of'),edge('r3','it','b','item-of'));};
test('work expression manifestation item identities stay separate',()=>check(levels));
test('relationship level and reference validation',()=>{check(s=>{levels(s);s.relations[0].toId='w';},'RELATION_LEVEL_MISMATCH');check(s=>{levels(s);s.relations[0].toId='missing';},'RELATION_TARGET_MISSING');});
test('combined containment cycles and self-relations rejected',()=>{check(s=>{levels(s);s.relations.push(edge('r4','w','it','part-of'));},'CONTAINMENT_CYCLE');check(s=>s.relations.push(edge('r1','b','b','translation-of')),'SELF_RELATION');});
test('translation and retraction links are not identity equivalence',()=>check(s=>{s.records.push(record('b2','t2'));s.relations.push(edge('r1','b2','b','translation-of'),edge('r2','b','b2','retracts'));}));
test('duplicate relation and nested identity collision',()=>{check(s=>{levels(s);s.relations.push({...s.relations[0],id:'r4'});},'DUPLICATE_RELATION');check(s=>s.records[0].identifiers.push(identifier('doi','10.1234/x','t')),'IDENTITY_COLLISION');});
test('schema rejects manuscript locator, unsupported scheme and missing provenance',()=>{for(const change of [s=>{s.records[0].locator='p. 12';},s=>s.records[0].identifiers.push(identifier('issn-l','0378-5955')),s=>{delete s.records[0].titles[0].source;}]){const s=snapshot();change(s);assert.equal(structural(s),false);}});
test('Unicode and UTF-16 resource boundaries',()=>{check(s=>{s.records[0].titles[0].value=String.fromCharCode(0xd800);},'INVALID_UNICODE');const s=snapshot();s.records[0].titles[0].value='😀'.repeat(129);assert.equal(structural(s),true);assert.equal(validateBibliographicSnapshot(s).outcome,'indeterminate');});
test('diagnostics omit private title and identifier values',()=>{const r=check(s=>{s.records[0].titles[0].value='PRIVATE-TITLE';s.records[0].identifiers.push(identifier('doi','PRIVATE-ID'));},'IDENTIFIER_INVALID_OR_UNSUPPORTED');assert.ok(!JSON.stringify(r).includes('PRIVATE'));});
test('22 permanent requirements and Draft version',async()=>{const t=await readFile(new URL('../docs/specifications/bibliographic-record-model.md',import.meta.url),'utf8');assert.deepEqual([...t.matchAll(/\*\*REQ-BIB-(\d{3}):\*\*/g)].map(m=>m[1]),Array.from({length:22},(_,i)=>String(i+1).padStart(3,'0')));assert.ok(t.includes('| Version | '+String.fromCharCode(96)+'0.2.0'+String.fromCharCode(96)+' |'));assert.ok(t.includes('| Status | Draft |'));});

// REQ-BIB-004, REQ-BIB-007. Different assertions and different owners are
// independent dimensions, even when the comparison keys are identical.
function withClaim(index, scheme, value, extra = {}) {
  const item = record('record-' + index, 'title-' + index);
  item.identifiers.push({ ...identifier(scheme, value, 'claim-' + index), ...extra });
  return item;
}

test('three DOI owners are reported separately in either order without disclosing metadata', () => {
  const records = ['Private', 'pRIVATE', 'PRIVATE'].map((suffix, index) =>
    withClaim(index, 'doi', '10.1234/' + suffix));
  for (const order of [records, [...records].reverse()]) {
    const result = check(s => { s.records = order; }, undefined, 'not-ready');
    assert.deepEqual(result.readinessFindings, [1, 2].map(i =>
      ({ code: 'IDENTIFIER_COLLISION', path: '/records/' + i + '/identifiers/0' })));
    assert.deepEqual(result.diagnostics, []);
    assert.doesNotMatch(JSON.stringify(result), /private|10\.1234|record-|claim-|árvíztűrő/i);
  }
});

test('rejecting one alias preserves the other active ISBN claim on the same record', () => {
  for (const state of ['asserted', 'rejected']) {
    const result = check(s => {
      const first = withClaim(1, 'isbn', '0306406152', { state: 'rejected' });
      first.identifiers.push({ ...identifier('isbn', '9780306406157', 'alias'), state });
      s.records = [first, withClaim(2, 'isbn', '0306406152')];
    }, undefined, state === 'asserted' ? 'not-ready' : 'ready-within-scope');
    assert.deepEqual(result.readinessFindings, state === 'asserted'
      ? [{ code: 'IDENTIFIER_COLLISION', path: '/records/1/identifiers/0' }] : []);
  }
});

test('a verification reference does not resolve a conflict or promote a provisional record', () => {
  const result = check(s => {
    const a = withClaim(1, 'doi', '10.1234/Item', { state: 'registry-verified', evidenceRef: 'proof' });
    const b = withClaim(2, 'doi', '10.1234/item');
    b.status = 'provisional';
    s.records = [a, b];
  }, undefined, 'not-ready');
  assert.deepEqual(result.readinessFindings, [
    { code: 'RECORD_NOT_RESOLVED', path: '/records/1/status' },
    { code: 'IDENTIFIER_COLLISION', path: '/records/1/identifiers/0' },
  ]);
});

test('a rejected malformed DOI is still invalid and never becomes an active comparison key', () => {
  const result = check(s => {
    s.records = [1, 2].map(i => withClaim(i, 'doi', 'invalid', { state: 'rejected' }));
  }, 'IDENTIFIER_INVALID_OR_UNSUPPORTED');
  assert.deepEqual(result.readinessFindings, []);
  assert.deepEqual(result.diagnostics, [0, 1].map(i =>
    ({ code: 'IDENTIFIER_INVALID_OR_UNSUPPORTED', path: '/records/' + i + '/identifiers/0/value' })));
});

test('a duplicate local ID is a structural identity error even when the DOI matches', () => {
  const result = check(s => {
    s.records = [1, 2].map(i => withClaim(i, 'doi', '10.1234/same'));
    s.records[1].id = s.records[0].id;
  }, 'IDENTITY_COLLISION');
  assert.deepEqual(result.diagnostics, [{ code: 'IDENTITY_COLLISION', path: '/records/1/id' }]);
  assert.deepEqual(result.readinessFindings, []);
});

test('a shared ISSN identifies conflicting serial records and does not identify their articles', () => {
  const result = check(s => {
    s.records = [1, 2].map(i => ({ ...withClaim(i, 'issn', '2434-561X'), type: 'journal' }));
    for (const i of [1, 2]) {
      s.records.push(record('article-' + i, 'article-title-' + i, 'manifestation', 'journal-article'));
      s.relations.push(edge('part-' + i, 'article-' + i, 'record-' + i, 'part-of'));
    }
  }, undefined, 'not-ready');
  assert.deepEqual(result.readinessFindings, [{ code: 'IDENTIFIER_COLLISION', path: '/records/1/identifiers/0' }]);
});

test('archival comparison distinguishes missing collection, literal text and component boundaries', () => {
  const result = check(s => {
    const claims = [[undefined, '12'], ['null', '12'], ['A:B', '12'], ['A', 'B:12'], ['A:B', '12']];
    s.records = claims.map(([collectionCode, value], i) => withClaim(i, 'archival-code', value,
      { repositoryId: 'archive', ...(collectionCode === undefined ? {} : { collectionCode }) }));
  }, undefined, 'not-ready');
  assert.deepEqual(result.readinessFindings, [{ code: 'IDENTIFIER_COLLISION', path: '/records/4/identifiers/0' }]);
});

test('a collision at the record limit is inspected and overflow never gives a partial verdict', () => {
  const records = Array.from({ length: 256 }, (_, i) =>
    withClaim(i, 'doi', '10.1234/' + (i === 255 ? 0 : i)));
  const result = check(s => { s.records = records; }, undefined, 'not-ready');
  assert.equal(result.complete, true);
  assert.deepEqual(result.readinessFindings, [{ code: 'IDENTIFIER_COLLISION', path: '/records/255/identifiers/0' }]);
  const overflow = { ...snapshot(), records: [...records, record()] };
  assert.equal(structural(overflow), false);
  assert.deepEqual(validateBibliographicSnapshot(overflow), {
    outcome: 'indeterminate', complete: false, diagnostics: [{ code: 'RESOURCE_LIMIT', path: '' }],
    readiness: 'indeterminate', readinessFindings: [],
  });
});
