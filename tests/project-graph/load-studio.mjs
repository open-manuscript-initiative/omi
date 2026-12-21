import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { registerHooks } from 'node:module';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { pathToFileURL } from 'node:url';
import pin from './studio.json' with { type: 'json' };

export async function loadStudio(checkout) {
  const dir = mkdtempSync(join(tmpdir(), 'spec-360-graph-'));
  const root = pathToFileURL(dir + '/').href;
  const runtime = import.meta.resolve('ajv/dist/runtime/ucs2length.js');
  const hooks = registerHooks({
    resolve(name, context, next) {
      if (context.parentURL?.startsWith(root)) {
        if (name === 'ajv2020/dist/runtime/ucs2length.js') return next(runtime, context);
        if (name.startsWith('.') && !name.endsWith('.js')) return next(name + '.ts', context);
      }
      return next(name, context);
    },
  });
  try {
    for (const [file, hash] of Object.entries(pin.sha256)) {
      assert.match(file, /^src\/(?:[a-zA-Z]+\/)+[a-zA-Z]+\.(ts|js)$/);
      const data = readFileSync(join(checkout, file));
      assert.equal(createHash('sha256').update(data).digest('hex'), hash, 'Unexpected source ' + file);
      mkdirSync(dirname(join(dir, file)), { recursive: true });
      writeFileSync(join(dir, file), data);
    }
    writeFileSync(join(dir, 'package.json'), '{"type":"module"}');
    return {
      ...await import(root + 'src/modules/genealogy/model.ts'),
      ...await import(root + 'src/modules/genealogy/projectFile.ts'),
    };
  } finally {
    hooks.deregister();
    rmSync(dir, { recursive: true, force: true });
  }
}
