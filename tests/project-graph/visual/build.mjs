import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { build } from 'esbuild';
import Ajv2020 from 'ajv/dist/2020.js';
import addFormats from 'ajv-formats';
import standalone from 'ajv/dist/standalone/index.js';
import pin from '../studio.json' with { type: 'json' };

const [checkout, output, exchange = checkout] = process.argv.slice(2);
if (!checkout || !output) throw new Error('Expected STUDIO_CHECKOUT OUTPUT.html');
const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '../../..');
const temp = mkdtempSync(join(tmpdir(), 'omi-compare-'));
const read = file => readFileSync(resolve(here, file), 'utf8');
try {
  for (const [file, hash] of Object.entries(pin.sha256)) {
    assert.match(file, /^src\/(?:[a-zA-Z]+\/)+[a-zA-Z]+\.(ts|js)$/);
    const bytes = readFileSync(join(checkout, file));
    assert.equal(createHash('sha256').update(bytes).digest('hex'), hash, file);
    mkdirSync(dirname(join(temp, file)), { recursive: true });
    writeFileSync(join(temp, file), bytes);
  }
  // Compile the canonical validator once. No eval or remote dependencies at runtime.
  const ajv = new Ajv2020({ strict: true, ownProperties: true, code: { source: true } });
  addFormats(ajv);
  const schema = JSON.parse(read('../../../static/schemas/research-project-0.1.schema.json'));
  const validator = join(temp, 'envelope.cjs');
  writeFileSync(validator, standalone(ajv, ajv.compile(schema)));
  const checkpoint = join(temp, 'checkpoint.cjs');
  const checkpointSchema = JSON.parse(read('../../../static/schemas/graph-review-checkpoint-0.1.schema.json'));
  writeFileSync(checkpoint, standalone(ajv, ajv.compile(checkpointSchema)));
  const receipt = join(temp, 'receipt.cjs');
  const receiptSchema = JSON.parse(read('../../../static/schemas/linked-project-readback-0.1.schema.json'));
  writeFileSync(receipt, standalone(ajv, ajv.compile(receiptSchema)));
  const runtime = join(here, 'runtime.mjs');
  const studio = join(temp, 'src/modules/genealogy');
  const autosave = join(studio, 'decisionAutosave.ts');
  const source = readFileSync(join(exchange, 'src/modules/genealogy/decisionAutosave.ts'));
  assert.equal(createHash('sha256').update(source).digest('hex'),
    '8251a81fd28827af4af6690704fdf9feb4cfa56408c7ae9bffcb583f25e3fd5b', 'decisionAutosave.ts');
  writeFileSync(autosave, source);
  const result = await build({
    entryPoints: [join(here, 'app.mjs')], bundle: true, write: false, platform: 'browser',
    format: 'iife', minify: true, inject: [runtime], nodePaths: [join(root, 'node_modules')],
    alias: { 'studio-autosave': autosave, 'node:crypto': runtime, 'node:util': runtime, 'studio-model': join(studio, 'model.ts'),
      'studio-file': join(studio, 'projectFile.ts'), 'compiled-envelope': validator,
      'ajv2020/dist/runtime/ucs2length.js': fileURLToPath(import.meta.resolve('ajv/dist/runtime/ucs2length.js')) },
    plugins: [{ name: 'precompiled-validators', setup(b) {
      b.onResolve({ filter: /\/graph-checkpoint-schema\.mjs$/ }, () => ({ path: checkpoint }));
      b.onResolve({ filter: /\/linked-receipt-schema\.mjs$/ }, () => ({ path: receipt }));
      b.onLoad({ filter: /review-research-project\.mjs$/ }, ({ path }) => {
        const original = readFileSync(path, 'utf8');
        const start = original.indexOf('const ajv = new Ajv2020');
        const end = original.indexOf('const envelopeLimit =');
        assert.ok(start > 0 && end > start);
        const imports = original.slice(0, start).split('\n').filter(line => !/node:fs|from 'ajv/.test(line));
        return { contents: [...imports, "import validate from 'compiled-envelope';", original.slice(end)].join('\n') };
      });
    } }],
  });
  const licenses = ['../../../LICENSE', resolve(checkout, 'LICENSE'), 'node_modules/@noble/hashes/LICENSE',
    '../../../node_modules/ajv/LICENSE', '../../../node_modules/ajv-formats/LICENSE'].map(read).join('\n');
  const html = read('index.html').replace('/* STYLE */', () => read('style.css'))
    .replace('/* APP */', () => result.outputFiles[0].text.replaceAll(/<\/script/gi, '<\\/script'))
    .replace('<!-- LICENSES -->', () => '<!--\n' + licenses.replaceAll('--', '—') + '\n-->');
  writeFileSync(output, html);
} finally { rmSync(temp, { recursive: true, force: true }); }
