import {mkdir, writeFile} from 'node:fs/promises';
import {join, resolve} from 'node:path';
import {collectStatus, readStatusSnapshot} from './build-spec-status.mjs';
import {collectRequirementInventory} from './spec-requirement-inventory.mjs';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import config from '../docusaurus.config.js';

// Release webpack/Docusaurus caches between languages. A single process can
// otherwise retain all 24 locale builds and exceed the runner's memory limit.
const root = fileURLToPath(new URL('../', import.meta.url));
const cli = fileURLToPath(new URL('../node_modules/@docusaurus/core/bin/docusaurus.mjs', import.meta.url));
const available = [config.i18n.defaultLocale, ...config.i18n.locales.filter(locale => locale !== config.i18n.defaultLocale)];
const requested = process.argv.slice(2);
// Interleave the configured list so that adding a locale automatically puts it
// in exactly one runner. The default locale is always first within its shard.
function selectLocales(args) {
  if (args[0] !== '--shard') return args.length ? args : available;
  const match = /^(\d+)\/(\d+)$/.exec(args[1] ?? '');
  if (!match || args.length !== 2) throw new Error('Expected --shard NUMBER/TOTAL');
  const index = Number(match[1]);
  const total = Number(match[2]);
  if (index < 1 || index > total || total > available.length)
    throw new Error('Locale shard is out of range');
  return available.filter((_, position) => position % total === index - 1);
}
const locales = selectLocales(requested);
for (const locale of locales) {
  if (!available.includes(locale)) throw new Error(`Unknown website locale: ${locale}`);
}
// All shards receive the exact same tested snapshot from CI. A local build
// executes it once before building any locales.
const statusFile = resolve(process.env.OMI_SPEC_STATUS_REPORT || join(root, '.generated/spec-status.json'));
const status = process.env.OMI_SPEC_STATUS_REPORT ? await readStatusSnapshot(statusFile) : await collectStatus({execute: true});
if (!process.env.OMI_SPEC_STATUS_REPORT) {
  await mkdir(join(root, '.generated'), {recursive: true});
  await writeFile(statusFile, JSON.stringify(status, null, 2) + '\n');
}
process.env.OMI_SPEC_STATUS_REPORT = statusFile;
for (const locale of locales) {
  console.log(`Building website locale: ${locale}`);
  const result = spawnSync(process.execPath, [cli, 'build', '--locale', locale], {cwd: root, stdio: 'inherit'});
  if (result.error) throw result.error;
  if (result.status !== 0) process.exit(result.status ?? 1);
}

// The root language owns shared downloads when CI builds language groups separately.
if (locales.includes(config.i18n.defaultLocale)) {
  const directory = join(root, 'build/evidence');
  await mkdir(directory, {recursive: true});
  await writeFile(join(directory, 'current-spec-requirements.json'),
    JSON.stringify(await collectRequirementInventory(), null, 2) + '\n');
  await writeFile(join(directory, 'current-spec-status.json'), JSON.stringify(status, null, 2) + '\n');
}
