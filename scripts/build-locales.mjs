import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import config from '../docusaurus.config.js';

// Release webpack/Docusaurus caches between languages. A single process can
// otherwise retain all 24 locale builds and exceed the runner's memory limit.
const root = fileURLToPath(new URL('../', import.meta.url));
const cli = fileURLToPath(new URL('../node_modules/@docusaurus/core/bin/docusaurus.mjs', import.meta.url));
const available = [config.i18n.defaultLocale, ...config.i18n.locales.filter(locale => locale !== config.i18n.defaultLocale)];
const requested = process.argv.slice(2);
const locales = requested.length ? requested : available;
for (const locale of locales) {
  if (!available.includes(locale)) throw new Error(`Unknown website locale: ${locale}`);
}
for (const locale of locales) {
  console.log(`Building website locale: ${locale}`);
  const result = spawnSync(process.execPath, [cli, 'build', '--locale', locale], {cwd: root, stdio: 'inherit'});
  if (result.error) throw result.error;
  if (result.status !== 0) process.exit(result.status ?? 1);
}
