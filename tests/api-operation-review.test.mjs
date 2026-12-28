import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import Ajv2020 from 'ajv/dist/2020.js';
import {requestFingerprint,ledgerBinding,evaluateApiOperation} from '../static/tools/api-operation-review-0.1.mjs';
const structural=new Ajv2020({strict:true}).compile(JSON.parse(await readFile(new URL('../static/schemas/omi-api-operation-0.1.schema.json',import.meta.url),'utf8')));
const scope={authorityId:'authority',tenantId:'tenant',workspaceId:'workspace',principalId:'principal'};
const snapshot=()=>({profile:'urn:omi:profile:api-operation-review:0.1.0',request:{...scope,epoch:7,apiVersion:'1',resourceId:'doc',action:'update',operationId:'op',precondition:{kind:'revision',revisionId:'r1'},representation:'application/json',payloadDigest:'a'.repeat(64)},ledger:{...scope,entries:[]}});
const evidence=s=>({...scope,epoch:7,apiVersion:'1',resourceId:s.request.resourceId,action:s.request.action,authorized:true,resource:{state:'present',revisionId:'r1'},ledgerComplete:true,ledgerDigest:ledgerBinding(s.ledger)});
const committed=s=>s.ledger.entries.push({operationId:s.request.operationId,fingerprint:requestFingerprint(s.request),state:'committed',committedRevision:'r2'});
function check(change,outcome,code,modify=()=>{}){
 const s=snapshot();change(s);assert.equal(structural(s),true,JSON.stringify(structural.errors));const t=evidence(s);modify(t,s);const before=JSON.stringify([s,t]),r=evaluateApiOperation(s,t);assert.deepEqual(evaluateApiOperation(s,t),r);assert.equal(JSON.stringify([s,t]),before);assert.deepEqual(r,{outcome,code});return r;
}
test('new update passes bounded preflight',()=>check(()=>{},'proceed-within-scope','MUTATION_PREFLIGHT_PASSED'));
test('stale or missing resource revision conflicts',()=>{check(()=>{},'conflict','REVISION_PRECONDITION_FAILED',t=>{t.resource.revisionId='r2';});check(()=>{},'conflict','REVISION_PRECONDITION_FAILED',t=>{t.resource={state:'absent'};});});
test('create requires absence rather than overwrite',()=>{const change=s=>{s.request.action='create';s.request.precondition={kind:'absent'};};check(change,'conflict','REVISION_PRECONDITION_FAILED');check(change,'proceed-within-scope','MUTATION_PREFLIGHT_PASSED',t=>{t.resource={state:'absent'};});});
test('delete requires exact revision',()=>check(s=>{s.request.action='delete';},'proceed-within-scope','MUTATION_PREFLIGHT_PASSED'));
test('read has separate preflight and no ledger requirement',()=>{const change=s=>{const {operationId,precondition,representation,payloadDigest,...rest}=s.request;s.request={...rest,action:'read'};};check(change,'proceed-within-scope','READ_PREFLIGHT_PASSED',t=>{delete t.ledgerDigest;delete t.ledgerComplete;});check(change,'denied','RESOURCE_UNAVAILABLE',t=>{t.resource={state:'absent'};});});
test('trusted context required',()=>assert.equal(evaluateApiOperation(snapshot()).outcome,'indeterminate'));
test('scope mismatch denied',()=>{for(const k of ['authorityId','tenantId','workspaceId','principalId','resourceId'])check(()=>{},'denied','REQUEST_SCOPE_MISMATCH',t=>{t[k]='other';});});
test('operation action cannot borrow authorization',()=>check(()=>{},'denied','REQUEST_SCOPE_MISMATCH',t=>{t.action='read';}));
test('stale policy epoch or API version denied',()=>{check(()=>{},'denied','REQUEST_CONTEXT_STALE',t=>{t.epoch=8;});check(()=>{},'denied','REQUEST_CONTEXT_STALE',t=>{t.apiVersion='2';});});
test('denial precedes replay or resource existence lookup',()=>check(committed,'denied','ACCESS_DENIED',t=>{t.authorized=false;delete t.resource;}));
test('ledger cannot be reused across scopes',()=>check(s=>{s.ledger.principalId='other';},'invalid','LEDGER_SCOPE_MISMATCH'));
test('ledger requires independently supplied completeness and digest',()=>{check(()=>{},'indeterminate','LEDGER_EVIDENCE_UNAVAILABLE',t=>{t.ledgerComplete=false;});check(()=>{},'indeterminate','LEDGER_EVIDENCE_UNAVAILABLE',t=>{t.ledgerDigest='b'.repeat(64);});});
test('omitting a prior record invalidates trusted ledger binding',()=>{const s=snapshot();committed(s);const t=evidence(s);s.ledger.entries=[];assert.equal(evaluateApiOperation(s,t).outcome,'indeterminate');});
test('committed retry does not execute despite changed resource revision',()=>check(committed,'replay','ALREADY_COMMITTED',t=>{t.resource.revisionId='r2';}));
test('reauthorized retry at new epoch keeps same fingerprint',()=>check(s=>{committed(s);s.request.epoch=8;},'replay','ALREADY_COMMITTED',t=>{t.epoch=8;}));
test('changed payload, target or precondition conflicts with existing key',()=>{for(const change of [q=>{q.payloadDigest='b'.repeat(64);},q=>{q.resourceId='other';},q=>{q.precondition.revisionId='r2';},q=>{q.representation='application/other';},q=>{q.action='delete';}])check(s=>{committed(s);change(s.request);},'conflict','OPERATION_FINGERPRINT_MISMATCH');});
test('pending failed and uncertain prior operations require recovery',()=>{for(const state of ['pending','failed','uncertain'])check(s=>{s.ledger.entries.push({operationId:'op',fingerprint:requestFingerprint(s.request),state});},'hold','PRIOR_OPERATION_REQUIRES_RECOVERY');});
test('duplicate operation identity invalid even with matching fingerprint',()=>check(s=>{committed(s);committed(s);},'invalid','DUPLICATE_OPERATION_ID'));
test('ledger order does not affect binding',()=>{const s=snapshot();committed(s);s.ledger.entries.push({...s.ledger.entries[0],operationId:'another'});const binding=ledgerBinding(s.ledger);s.ledger.entries.reverse();assert.equal(ledgerBinding(s.ledger),binding);});
test('new operation requires authoritative resource evidence',()=>check(()=>{},'indeterminate','RESOURCE_EVIDENCE_UNAVAILABLE',t=>{delete t.resource;}));
test('schema rejects absent precondition, bearer token, partial commit claim',()=>{for(const change of [s=>{delete s.request.precondition;},s=>{s.request.token='private';},s=>{s.ledger.entries=[{operationId:'op',fingerprint:'a'.repeat(64),state:'committed'}];},s=>{s.request.action='create';}]){const s=snapshot();change(s);assert.equal(structural(s),false);}});
test('bounded strings and no private result payload',()=>{const s=snapshot();s.request.resourceId='😀'.repeat(129);assert.equal(structural(s),true);assert.equal(evaluateApiOperation(s,evidence(s)).outcome,'indeterminate');const r=check(s=>{committed(s);s.ledger.entries[0].committedRevision='PRIVATE-revision';},'replay','ALREADY_COMMITTED');assert.ok(!JSON.stringify(r).includes('PRIVATE'));});
test('23 permanent requirements and Draft version',async()=>{const t=await readFile(new URL('../docs/specifications/api.md',import.meta.url),'utf8');assert.deepEqual([...t.matchAll(/\*\*REQ-API-(\d{3}):\*\*/g)].map(m=>m[1]),Array.from({length:23},(_,i)=>String(i+1).padStart(3,'0')));assert.ok(t.includes('| Version | '+String.fromCharCode(96)+'0.2.0'+String.fromCharCode(96)+' |'));assert.ok(t.includes('| Status | Draft |'));});

// REQ-API-003, REQ-API-004, REQ-API-013. Prior execution cannot authorize
// a new request. Vary trusted evidence independently of the submitted snapshot.
function asAction(s, action) {
  s.request.action = action;
  if (action === 'create') s.request.precondition = { kind: 'absent' };
  if (action === 'read') {
    for (const field of ['operationId', 'precondition', 'representation', 'payloadDigest']) delete s.request[field];
  }
}

test('revocation blocks every action before resource and history evidence is consulted', () => {
  for (const action of ['read', 'create', 'update', 'delete']) {
    check(s => asAction(s, action), 'denied', 'ACCESS_DENIED', t => {
      t.authorized = false;
      delete t.resource;
      delete t.ledgerComplete;
      delete t.ledgerDigest;
    });
  }
});

test('a denied retry cannot distinguish a prior result, recovery hold or changed payload', () => {
  for (const state of ['committed', 'pending', 'failed', 'uncertain']) {
    for (const changed of [false, true]) {
      check(s => {
        committed(s);
        const entry = s.ledger.entries[0];
        entry.state = state;
        if (state !== 'committed') delete entry.committedRevision;
        if (changed) s.request.payloadDigest = 'b'.repeat(64);
      }, 'denied', 'ACCESS_DENIED', t => { t.authorized = false; });
    }
  }
});

test('matching a submitted ledger to a different principal or scope cannot move a committed operation', () => {
  for (const field of Object.keys(scope)) {
    check(s => {
      s.request[field] = s.ledger[field] = 'other-' + field;
      committed(s);
    }, 'denied', 'REQUEST_SCOPE_MISMATCH');
  }
});

test('a committed retry must satisfy both current policy epoch and current authorization', () => {
  check(committed, 'denied', 'REQUEST_CONTEXT_STALE', t => { t.epoch++; });
  const retry = s => { committed(s); s.request.epoch++; };
  check(retry, 'denied', 'ACCESS_DENIED', t => { t.epoch++; t.authorized = false; });
  check(retry, 'replay', 'ALREADY_COMMITTED', t => { t.epoch++; });
});

test('missing or ambiguous trusted authorization cannot release a committed result', () => {
  for (const authorized of [undefined, null, 'false', 'true', 1, 0]) {
    check(committed, 'indeterminate', 'TRUSTED_CONTEXT_UNAVAILABLE', t => { t.authorized = authorized; });
  }
  for (const epoch of [-1, 1.5, Number.MAX_SAFE_INTEGER + 1]) {
    check(committed, 'indeterminate', 'TRUSTED_CONTEXT_UNAVAILABLE', t => { t.epoch = epoch; });
  }
});

test('renegotiating the API version changes the fingerprint even for an authorized retry', () => {
  const change = s => { committed(s); s.request.apiVersion = '2'; };
  check(change, 'denied', 'REQUEST_CONTEXT_STALE');
  check(change, 'conflict', 'OPERATION_FINGERPRINT_MISMATCH', t => { t.apiVersion = '2'; });
});

test('a trusted history digest binds the result state and committed revision before replay', () => {
  for (const modify of [
    entry => { entry.committedRevision = 'r3'; },
    entry => { entry.state = 'uncertain'; delete entry.committedRevision; },
    entry => { entry.fingerprint = 'b'.repeat(64); },
  ]) {
    check(committed, 'indeterminate', 'LEDGER_EVIDENCE_UNAVAILABLE', (_t, s) => {
      modify(s.ledger.entries[0]);
      assert.equal(structural(s), true);
    });
  }
});

test('identical content with a fresh operation ID must pass the current revision precondition', () => {
  const change = s => { committed(s); s.request.operationId = 'fresh'; };
  check(change, 'conflict', 'REVISION_PRECONDITION_FAILED', t => { t.resource.revisionId = 'r2'; });
  check(change, 'proceed-within-scope', 'MUTATION_PREFLIGHT_PASSED');
});

test('contradictory or incomplete resource evidence is not proof of absence or presence', () => {
  for (const action of ['read', 'create', 'update', 'delete']) {
    for (const resource of [{ state: 'absent', revisionId: 'r1' }, { state: 'present' },
      { state: 'present', revisionId: '  ' }, { state: 'unknown' }]) {
      check(s => asAction(s, action), 'indeterminate', 'RESOURCE_EVIDENCE_UNAVAILABLE',
        t => { t.resource = resource; });
    }
  }
});

test('a retry at the ledger limit is found and an over-limit history cannot authorize replay', () => {
  const full = s => {
    committed(s);
    for (let i = 0; i < 255; i++) {
      s.ledger.entries.unshift({ ...s.ledger.entries.at(-1), operationId: 'other-' + i });
    }
  };
  check(full, 'replay', 'ALREADY_COMMITTED');
  const overflow = snapshot();
  full(overflow);
  overflow.ledger.entries.push({ ...overflow.ledger.entries[0], operationId: 'extra' });
  assert.equal(structural(overflow), false);
  assert.deepEqual(evaluateApiOperation(overflow, evidence(overflow)),
    { outcome: 'indeterminate', code: 'RESOURCE_LIMIT' });
});
