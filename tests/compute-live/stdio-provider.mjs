// Explicit test launcher only. Unix mode instead launches Studio's stock CLIs.
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { readFileSync } from 'node:fs';
import { createServer } from 'node:https';
import { join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const [studio, kind, work] = process.argv.slice(2);
if (!['personal', 'institutional'].includes(kind)) throw new Error('Unknown provider');
const prefix = 'OMI_' + kind.toUpperCase() + '_PDF_';
const setting = name => process.env[prefix + name];
const host = setting('HOST');
const moduleURL = pathToFileURL(join(studio, 'scripts', kind + '-pdf-provider.mjs'));
const { createPersonalPdfHandler, createInstitutionalPdfHandler } = await import(moduleURL);

async function render(html) {
  const child = spawn(process.execPath, [fileURLToPath(new URL('./worker.mjs', import.meta.url)), studio, 'stdio'], {
    cwd: work, stdio: ['pipe', 'pipe', 'inherit'], timeout: 100_000,
    env: { PATH: process.env.PATH, HOME: work, TMPDIR: work, LANG: 'C.UTF-8',
      VIVLIOSTYLE_CLI_JS: process.env.VIVLIOSTYLE_CLI_JS,
      VIVLIOSTYLE_EXECUTABLE_BROWSER: process.env.VIVLIOSTYLE_EXECUTABLE_BROWSER },
  });
  const done = once(child, 'close');
  child.stdin.on('error', () => child.kill());
  child.stdin.end(html);
  const chunks = [];
  let size = 0;
  for await (const chunk of child.stdout) {
    size += chunk.length;
    if (size > 32 * 1024 * 1024) { child.kill(); throw new Error('Output limit'); }
    chunks.push(chunk);
  }
  if ((await done)[0] !== 0) throw new Error('Worker failed');
  return Buffer.concat(chunks);
}

const config = { host, origin: setting('ORIGIN'), render };
const handle = kind === 'personal' ? createPersonalPdfHandler({
  ...config, secret: setting('SECRET'), terms: { region: 'HU', costMicros: 0,
    maxInputBytes: 16777216, maxOutputBytes: 33554432, retentionSeconds: 300, maxRenderSeconds: 120 },
}) : createInstitutionalPdfHandler({ ...config, region: 'HU', verifyKey: setting('VERIFY_KEY') });
const server = createServer({ cert: readFileSync(setting('CERT')), key: readFileSync(setting('KEY')),
  minVersion: 'TLSv1.2', maxHeaderSize: 8192, headersTimeout: 10_000, requestTimeout: 30_000 }, handle);
server.maxConnections = 32;
server.listen(Number(new URL('https://' + host).port), '127.0.0.1');
await once(server, 'listening');
console.log(kind + ' PDF provider listening.');
process.once('SIGTERM', () => { handle.close(); server.close(); });
