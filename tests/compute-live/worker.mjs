// Run the Studio worker in a separate process, with a fresh runtime directory.
// Unix mode uses the Studio socket protocol. The optional stdio mode is only
// for hosts without Unix-domain sockets and never substitutes a fake renderer.
import { once } from 'node:events';
import { appendFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const [studio, mode] = process.argv.slice(2);
const workerURL = pathToFileURL(join(studio, 'server/dist/workers/pdfWorkerServer.js'));
const { createPdfWorkerServer, executePdfWorkerJob } = await import(workerURL);
if (Object.keys(process.env).some(k => k.startsWith('OMI_') || k === 'DATABASE_URL')) {
  throw new Error('Unexpected worker configuration');
}

async function render(kind, bytes) {
  if (kind !== 'render') throw new Error('Expected PDF task');
  appendFileSync('events', 'started\n');
  try {
    const pdf = await executePdfWorkerJob(kind, bytes);
    appendFileSync('events', 'rendered\n');
    return pdf;
  } finally {
    appendFileSync('events', 'drained\n');
  }
}

if (mode === 'unix') {
  const worker = createPdfWorkerServer(render);
  worker.listen(join(process.cwd(), 'worker.sock'));
  await once(worker, 'listening');
  process.once('SIGTERM', () => worker.close());
  console.log('worker ready');
} else if (mode === 'stdio') {
  const chunks = [];
  for await (const chunk of process.stdin) chunks.push(chunk);
  process.stdout.write(await render('render', Buffer.concat(chunks)));
} else throw new Error('Unsupported worker mode');
