import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFile} from 'node:fs/promises';
import Ajv2020 from 'ajv/dist/2020.js';
import {compareExchangeSnapshots as compare} from '../static/tools/exchange-semantic-comparison-0.1.mjs';
const read=async p=>JSON.parse(await readFile(new URL(p,import.meta.url),'utf8'));
const structural=new Ajv2020({strict:true}).compile(await read('../static/schemas/omi-exchange-semantic-snapshot-0.1.schema.json'));
const sample=()=>({profile:'urn:omi:profile:exchange-semantic-snapshot:0.1.0',coverage:{blocks:true,items:true,links:true},blocks:[{id:'h',parentId:null,kind:'heading',text:'Árvíztűrő',language:'hu'},{id:'p',parentId:'h',kind:'paragraph',text:'Beispiel',language:'de'}],items:[{id:'n',kind:'note',value:'Note',language:'en'},{id:'r',kind:'bibliography',value:'Reference',language:'en'}],links:[{from:'p',to:'n',kind:'note'},{from:'p',to:'r',kind:'citation'}]});
function run(change=()=>{},options) {
 const a=sample(),b=sample();change(b);
 assert.equal(structural(a),true);assert.equal(structural(b),true,JSON.stringify(structural.errors));
 const before=JSON.stringify([a,b]);const result=compare(a,b,options);
 assert.deepEqual(compare(a,b,options),result);assert.equal(JSON.stringify([a,b]),before);return result;
}
test('identical independent projections pass',()=>assert.equal(run().outcome,'pass'));
for(const [id,change] of [['text',b=>{b.blocks[1].text='Changed';}],['block-identity-order',b=>b.blocks.reverse()],['hierarchy',b=>{b.blocks[1].parentId=null;}],['language',b=>{b.blocks[1].language='en';}],['items',b=>{b.items[0].value='Changed';}],['links',b=>b.links.pop()]])test('detect '+id,()=>{const r=run(change);assert.equal(r.outcome,'fail');assert.equal(r.invariants.find(i=>i.id===id).outcome,'fail');});
test('order of item and link inventories is irrelevant',()=>assert.equal(run(b=>{b.items.reverse();b.links.reverse();}).outcome,'pass'));
test('Unicode normalization requires explicit scope',()=>{const change=b=>{b.blocks[0].text=b.blocks[0].text.normalize('NFD');};assert.equal(run(change).outcome,'fail');assert.equal(run(change,{normalization:'unicode-nfc'}).outcome,'pass');});
test('incomplete extraction is never a pass',()=>{const r=run(b=>{b.coverage.links=false;b.links=[];});assert.equal(r.outcome,'indeterminate');assert.equal(r.invariants.find(i=>i.id==='links').outcome,'indeterminate');});
test('broken parent, cycle, duplicate and wrong link type are indeterminate',()=>{for(const [code,change] of [['UNRESOLVED_PARENT',b=>{b.blocks[1].parentId='missing';}],['HIERARCHY_CYCLE',b=>{b.blocks[0].parentId='p';}],['DUPLICATE_IDENTITY',b=>b.items.push(b.items[0])],['UNRESOLVED_LINK',b=>{b.links[0].to='r';}]]){const r=run(change);assert.equal(r.outcome,'indeterminate');assert.equal(r.diagnostics[0].code,code);}});
test('unknown normalization is indeterminate',()=>assert.equal(run(()=>{},{normalization:'trim'}).outcome,'indeterminate'));
test('aggregate resource bound',()=>{const r=run(b=>{b.blocks=Array.from({length:40},(_,i)=>({id:'b'+i,parentId:null,kind:'paragraph',text:'x'.repeat(60000),language:'hu'}));b.links=[];});assert.equal(r.diagnostics[0].code,'RESOURCE_LIMIT');});
test('mapping catalog covers six formats without claiming adapter support',async()=>{const c=await read('../static/examples/omi-exchange/0.1.0/mapping-catalog.json');assert.equal(c.status,'unapproved');assert.deepEqual(c.mappings.map(m=>m.format),['docx','odt','jats','html','epub','idml']);assert.ok(c.mappings.every(m=>m.status==='unverified'&&m.fallback==='report-unknown-or-unsupported'));});
