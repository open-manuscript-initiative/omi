import { build } from 'esbuild';
import { readFile, writeFile, mkdir, copyFile } from 'node:fs/promises';
import path from 'node:path';
const out = path.resolve('../../static/kutatasi-modulok');
await mkdir(out, { recursive: true });
await build({
  stdin: {
    contents:
      "import {createRoot} from 'react-dom/client';import Board from './app/board';createRoot(document.getElementById('omi')).render(<Board/>)",
    loader: 'tsx',
    resolveDir: process.cwd(),
  },
  jsx: 'automatic',
  bundle: true,
  platform: 'browser',
  format: 'iife',
  target: 'es2022',
  define: { 'process.env.NODE_ENV': '"production"' },
  legalComments: 'eof',
  minify: true,
  outfile: path.join(out, 'modulok.js'),
});
await copyFile('app/globals.css', path.join(out, 'modulok.css'));
await copyFile('public/favicon.svg', path.join(out, 'omi.svg'));
const html = `<!doctype html>\n<html lang="hu" data-omi="helyi"><head>\n<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">\n<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; base-uri 'none'; form-action 'none'">\n<meta name="robots" content="noindex"><meta name="referrer" content="no-referrer">\n<title>Kutatási modulok · OMI Studio</title>\n<link rel="icon" href="./omi.svg"><link rel="stylesheet" href="./modulok.css">\n<script src="./modulok.js" defer></script></head>\n<body><div id="omi"></div><noscript>A munkalistához engedélyezd a JavaScript használatát a böngészőben.</noscript></body></html>\n`;
await writeFile(path.join(out, 'index.html'), html);
const js = await readFile(path.join(out, 'modulok.js'), 'utf8');
if (js.includes('/api/nyilvantartas') || /\bfetch\(/.test(js))
  throw new Error('A hordozható változat nem használhat hálózati adattárolást.');
let licenses = '';
for (const dep of ['react', 'react-dom', 'scheduler', 'zod', 'lucide-react'])
  licenses += dep + '\n' + (await readFile('node_modules/' + dep + '/LICENSE', 'utf8')) + '\n\n';
await writeFile(path.join(out, 'LICENCEK.txt'), licenses.trimEnd() + '\n');
console.log('A böngészős változat elkészült.', out);
