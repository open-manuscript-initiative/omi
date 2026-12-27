import assert from 'node:assert/strict';
import test from 'node:test';
import { readFile } from 'node:fs/promises';
import Ajv2020 from 'ajv/dist/2020.js';
const json = async path => JSON.parse(await readFile(new URL(path, import.meta.url), 'utf8'));
test('experimental LaTeX profile admits both existing map versions and bounded known fields', async () => {
  const validate = new Ajv2020({ strict: true }).compile(await json('../static/schemas/studio-latex-authoring-1.schema.json'));
  const subject = await json('../static/examples/studio-latex-authoring/1.json');
  const digest = 'a'.repeat(64);
  assert.ok(validate(subject));
  assert.ok(validate({kind:'map',value:{version:1,digest,links:[]}}));
  assert.ok(validate({kind:'attachments',value:{original:[{name:'figure.png',data:'',digest}],replacements:[]}}));
  assert.ok(validate({kind:'inlineMath',value:{index:0}}));
  for (const value of [
    {...subject,value:{...subject.value,files:[]}},
    {...subject,value:{...subject.value,digest:'wrong'}},
    {...subject,value:{...subject.value,links:[{from:-1,to:2,id:'x',rendered:digest}]}},
    {...subject,value:{...subject.value,observations:Array(65).fill({name:'main.tex',from:0,call:'x',value:'x'})}},
    {kind:'attachments',value:{original:[{name:'figure.png',data:42,digest}]}},
    {kind:'inlineMath',value:{index:256}},
  ]) assert.equal(validate(value),false);
  assert.ok(validate({...subject,value:{...subject.value,futureField:{opaque:true}}}));
});

test('profile 2 retains profile 1 and adds bounded, repairable LaTeX fields', async () => {
  const ajv = new Ajv2020({strict:true});
  ajv.addSchema(await json('../static/schemas/studio-latex-authoring-1.schema.json'));
  const validate = ajv.compile(await json('../static/schemas/studio-latex-authoring-2.schema.json'));
  for (const value of [
    await json('../static/examples/studio-latex-authoring/1.json'),
    await json('../static/examples/studio-latex-authoring/2.json'),
    {kind:'explicitNumber',value:0},
    {kind:'nestedFootnote',value:{number:null}},
    {kind:'displayMath',value:{index:1}},
    {kind:'noteCitation',value:{index:0,omiLatexTargets:[null,{key:'missing',id:'stale-record'}]}},
    {kind:'citationCommand',value:'textcite'},
    {kind:'crossReferenceCommand',value:'Cref'},
    {kind:'crossReferenceMembers',value:[{crossReferenceId:'stale',anchorId:'missing'}]},
  ]) assert.ok(validate(value), JSON.stringify(validate.errors));
  for (const value of [
    {kind:'records',value:['bad']},
    {kind:'explicitNumber',value:2147483648},
    {kind:'nestedFootnote',value:{number:-1}},
    {kind:'noteCitation',value:{index:0,omiLatexTargets:[{key:'missing'}]}},
    {kind:'crossReferenceCommand',value:'unknown'},
    {kind:'crossReferenceMembers',value:[{crossReferenceId:'x'}]},
  ]) assert.equal(validate(value),false);
});
