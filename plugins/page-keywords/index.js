import {spawnSync} from 'node:child_process';
import path from 'node:path';

export default function pageKeywordsPlugin(context) {
  return {
    name: 'omi-page-keywords',
    async postBuild({outDir, routesPaths, baseUrl, siteConfig}) {
      // Run on the actual rendered routes of this locale, not on source
      // markdown or shared navigation. No remote keyword service is involved.
      const result = spawnSync('python3', [
        '-B', path.join(context.siteDir, 'scripts/generate-page-keywords.py'),
      ], {
        input: JSON.stringify({
          outDir, routes: routesPaths, baseUrl, origin: siteConfig.url,
        }),
        encoding: 'utf8',
        maxBuffer: 1024 * 1024,
      });
      if (result.error) throw result.error;
      if (result.status !== 0) {
        throw new Error('Page metadata generation failed: ' + (result.stderr || result.stdout));
      }
      console.log(result.stdout.trim());
    },
  };
}
