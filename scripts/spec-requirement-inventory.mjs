import { createHash } from 'node:crypto';
import { readFile } from 'node:fs/promises';
import { posix, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = new URL('../', import.meta.url);

export async function collectRequirementInventory() {
  const registry = await readFile(new URL('docs/governance/specification-registry.md', root), 'utf8');
  const section = registry.split(/^## 6\. Canonical specification registry$/m)[1]?.split(/^## 7\./m)[0];
  if (!section) throw new Error('Missing canonical registry tables');
  const models = [];
  const modelIds = new Set();
  const owners = new Map();
  for (const line of section.split('\n').filter(line => line.startsWith('| `OMI-SPEC-'))) {
    const [identifier, titleCell, allocation, status, version, path] =
      line.slice(1, -1).split('|').map(cell => cell.trim().replace(/^`(.*)`$/, '$1'));
    if (modelIds.has(identifier)) throw new Error('Duplicate registry entry: ' + identifier);
    modelIds.add(identifier);
    if (allocation !== 'Active') continue;
    const link = /^\[([^\]]+)\]\(([^)]+)\)$/.exec(titleCell);
    const title = link?.[1] ?? titleCell;
    const source = await readFile(new URL(path, root));
    const text = source.toString('utf8');
    const frontMatter = text.split('---', 3)[1] ?? '';
    const docId = /^id: ([\w-]+)$/m.exec(frontMatter)?.[1] ?? posix.basename(path, '.md');
    const url = '/' + posix.join(posix.dirname(path), docId) + '/';
    if (link && link[2] !== url) throw new Error('Registry link disagrees with document route: ' + identifier);
    const lines = text.split('\n');
    for (const [field, expected] of [['Identifier', identifier], ['Version', version], ['Status', status]]) {
      const row = lines.find(line => line.startsWith('| ' + field + ' |'));
      if (row?.split('|')[2]?.trim().replace(/^`(.*)`$/, '$1') !== expected)
        throw new Error(identifier + ' source and registry disagree on ' + field);
    }
    const requirements = [];
    // Count declarations in prose, excluding examples and references to other requirements.
    let fence;
    for (const line of lines) {
      const marker = /^ {0,3}(`{3,}|~{3,})(.*)$/.exec(line);
      if (marker && !fence) { fence = marker[1]; continue; }
      if (fence) {
        if (marker && marker[1].startsWith(fence) && !marker[2].trim()) fence = undefined;
        continue;
      }
      const match = /^\*\*(REQ-[A-Z0-9]+-[0-9]{3}):\*\*/.exec(line);
      if (!match) continue;
      const id = match[1];
      if (owners.has(id)) throw new Error('Duplicate requirement ' + id + ' in ' + owners.get(id) + ' and ' + path);
      owners.set(id, path);
      requirements.push(id);
    }
    if (!requirements.length) throw new Error('No requirement declarations for ' + identifier);
    models.push({ identifier, title, status, version, path, url, sourceSha256: createHash('sha256').update(source).digest('hex'), requirements });
  }
  if (!models.length) throw new Error('Empty active registry');
  return models;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  console.log(JSON.stringify(await collectRequirementInventory(), null, 2));
}
