import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import config from '../docusaurus.config.js';

const verify = process.argv.includes('--verify');
const args = process.argv.slice(2).filter(arg => arg !== '--verify');
if (args.length > 1) throw new Error('Expected at most one build directory');
const result = spawnSync('python3', [
  '-B', fileURLToPath(new URL('./build-sitemap-index.py', import.meta.url)),
  ...(verify ? ['--verify'] : []), args[0] ?? 'build',
  config.url, config.i18n.defaultLocale, ...config.i18n.locales,
], {stdio: 'inherit'});
if (result.error) throw result.error;
process.exitCode = result.status ?? 1;
