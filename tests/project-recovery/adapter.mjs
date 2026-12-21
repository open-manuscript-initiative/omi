// Invoked in a disposable process with file-backed Web Storage and verified Studio sources.
import { readFileSync } from 'node:fs';
import { registerHooks } from 'node:module';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

const root = pathToFileURL(resolve(process.argv[2]) + '/').href;
const runtime = import.meta.resolve('ajv/dist/runtime/ucs2length.js');
registerHooks({
  resolve(specifier, context, next) {
    if (context.parentURL?.startsWith(root)) {
      // Studio aliases ajv@8.20.0 as ajv2020. Resolve the same runtime from OMI.
      if (specifier === 'ajv2020/dist/runtime/ucs2length.js') return next(runtime, context);
      if (specifier.startsWith('.') && !specifier.endsWith('.js')) return next(specifier + '.ts', context);
    }
    return next(specifier, context);
  },
});
const studio = await import(root + 'src/modules/mechanics/project.ts');
const request = JSON.parse(readFileSync(0, 'utf8'));
const { op, key, project, fault } = request;
const storage = globalThis.localStorage;
const selector = key + ':active-project';
const entry = id => key + ':project:' + encodeURIComponent(id);
const result = data => process.stdout.write(JSON.stringify(data));
const rejected = new Error('injected write failure');

if (op === 'save' || op === 'edit') {
  const writes = [];
  const adapter = {
    getItem: name => storage.getItem(name),
    setItem(name, value) {
      const field = name === selector ? 'selector' : 'entry';
      writes.push(field);
      if (fault === 'reject-' + field) throw rejected;
      storage.setItem(name, value);
      if (fault === 'stop-after-entry' && field === 'entry') process.kill(process.pid, 'SIGKILL');
    },
  };
  let candidate = project;
  if (op === 'edit') {
    const current = studio.readMechanicsProject(adapter, key);
    const workspace = structuredClone(studio.projectWorkspace(current));
    workspace.cases[0].tables[2][0][2] = '-9';
    candidate = studio.updateMechanicsProject(current, workspace, '2026-12-21T00:00:00Z');
  }
  try {
    studio.saveMechanicsProject(adapter, key, candidate);
    result({ saved: true, writes });
  } catch (error) {
    if (error === rejected) result({ saved: false, writes });
    else if (error.message === 'invalid resource') result({ saved: false, writes, reason: error.message });
    else throw error;
  }
} else if (op === 'damage') {
  // Seed a valid legacy workspace to detect unintended fallback during recovery.
  storage.setItem(key, JSON.stringify(project.resources[0].inline));
  if (request.raw === null) storage.removeItem(entry(project.projectId));
  else storage.setItem(entry(project.projectId), request.raw);
  result({ damaged: true });
} else if (op === 'open') {
  const id = storage.getItem(selector);
  const stored = storage.getItem(entry(project.projectId));
  let opened;
  try {
    opened = studio.loadMechanicsProject(storage, key, request.fallback);
  } catch (error) {
    const reason = error instanceof SyntaxError ? 'malformed' : error.message;
    if (!['missing project', 'malformed', 'wrong project', 'invalid project', 'invalid resource'].includes(reason))
      throw error;
    result({ id, stored, reason });
  }
  if (opened) result({ id, stored, opened });
} else throw new Error('Unknown fixture operation');
