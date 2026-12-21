import { execFile } from 'node:child_process';
import { resolve } from 'node:path';
import { promisify } from 'node:util';

const exec = promisify(execFile);

export default function specStatusPlugin(context) {
  return {
    name: 'omi-spec-status',
    async loadContent() {
      // Docusaurus loads plugins synchronously through jiti. Keep the native
      // ESM CLI (and its top-level await dependencies) outside that loader.
      const script = resolve(context.siteDir, 'scripts/build-spec-status.mjs');
      const file = process.env.OMI_SPEC_STATUS_REPORT;
      const args = [script, '--plugin-json'];
      if (file) args.push(resolve(context.siteDir, file));
      const { stdout } = await exec(process.execPath, args, {
        cwd: context.siteDir, encoding: 'utf8',
        timeout: 30_000, maxBuffer: 16 * 1024 * 1024,
      });
      return JSON.parse(stdout);
    },
    async contentLoaded({ content, actions }) {
      actions.setGlobalData(content);
    },
  };
}
