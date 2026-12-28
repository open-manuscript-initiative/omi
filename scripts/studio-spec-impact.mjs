import { execFileSync } from 'node:child_process';
import { appendFile, readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { evidencePath, supplementPath, releasePath } from './validate-studio-spec-reconciliation.mjs';
import { collectRequirementInventory } from './spec-requirement-inventory.mjs';

const graphPin = JSON.parse(await readFile(new URL('../tests/project-graph/studio.json', import.meta.url), 'utf8'));
const recoveryPin = JSON.parse(await readFile(new URL('../tests/project-recovery/studio.json', import.meta.url), 'utf8'));
const providerPin = JSON.parse(await readFile(new URL('../tests/project-recovery/providers/studio.json', import.meta.url), 'utf8'));
export const snapshot = 'static/evidence/studio-spec-sync.json';
const site = 'https://github.com/open-manuscript-initiative/open-manuscript-studio';
const registry = new URL('../docs/governance/specification-registry.md', import.meta.url);

// Hints for editorial review only. A path can legitimately concern several models.
export const routes = {
  '000': /principles|accessibility|privacy|governance/,
  '100': /document|manuscript|editorstate|prosemirror|src\/model\//,
  '110': /anchor|textposition|textselection|rangeaddress/,
  '120': /scholarly|semantic|objectmodel|crossreference|footnote|endnote/,
  '130': /annotat|comment|hypothes|latexnotepairs/,
  '140': /metadata|keywords|abstract|funding|imprint/,
  '150': /identity|contributor|affiliation|orcid|authenticat|\/auth[/.]/,
  '160': /revision|history|versioning|trackchanges|snapshot|undo/,
  '170': /translat|languagepair|multilingual/,
  '180': /validat|preflight|diagnostic|lint|schemas?\//,
  '190': /collab|permission|invitation|accesscontrol|yjs|presence/,
  '200': /(?<!p)review|proofread|referee|editorial/,
  '210': /citation|citeproc|csl[/.]|citekey/,
  '220': /bibliogra|bibtex|crossref|doi\b|zotero|readcube/,
  '221': /referencelibrar|references?|zotero|readcube|mendeley/,
  '225': /derivation|attribution|provenance|sourcequote|sources?\//,
  '230': /publishing|publication|ojs|omp\b|pkp|journal|presspdf|issueeditor/,
  '240': /render|layout|print|press|pdf|svg|dtp|typeset|pagination/,
  '300': /plugin|extension|\/modules\/|modulemanager/,
  '310': /\/api[/.]|server\/src\/routes|endpoint|integrations?\/|webhook/,
  '311': /comput|provider|localfirst|localrender|localpdf|worker|coderun|\/code\/runtime|execution|lcc[0-9/]/,
  '320': /fileformat|omiformat|omischema|portableformat|serializ|schemas?\/|\.omi\b/,
  '330': /container|archive|zip|packageformat|bundlemanifest/,
  '340': /import|export|docx|jats|idml|odt|epub|roundtrip|exchange(?:adapters|session)|word(?:captionfields|cellmedia|tableregions)|\/(?:editor|tests)\/latex/,
  '350': /capabilit|conformance|compatibilit|implementationprofile|featureflag|\/modules\/|omispecimpact/,
  '360': /server\/src\/cloud\/|cloudstorage|project|research|codeauthor|codeeditor|\/code\/|\/modules\/|mechanics|genealogy|paleograph/,
};

function sha(value) {
  if (!/^[a-f0-9]{40}$/.test(value ?? '')) throw new Error('Expected full commit ID');
  return value;
}

function git(dir, ...args) {
  return execFileSync('git', ['-C', dir, ...args], {
    encoding: 'utf8', maxBuffer: 128 * 1024 * 1024, stdio: ['ignore', 'pipe', 'pipe'],
  });
}

export function scan(dir, base, head, history = false) {
  sha(base);
  sha(head);
  const commits = history
    ? git(dir, 'rev-list', '--first-parent', '--reverse', base + '..' + head).trim().split('\n').filter(Boolean)
    : [head];
  const changes = [];
  let previous = base;
  for (const commit of commits) {
    if (history && git(dir, 'rev-parse', commit + '^1').trim() !== previous)
      throw new Error('Studio first-parent history changed. Review the cursor before continuing.');
    const diff = ['diff', '--no-ext-diff', '--no-textconv', '--no-renames', previous, commit];
    const files = git(dir, ...diff, '--name-only', '-z', '--').split('\0').filter(Boolean);
    const markers = new Set();
    for (const line of git(dir, ...diff, '-U0', '--').split('\n')) {
      if (!/^[+-]/.test(line) || /^(---|\+\+\+) /.test(line)) continue;
      for (const id of line.match(/\b(?:OMI-SPEC-\d{3}|REQ-[A-Z0-9]+-\d{3})\b/g) ?? []) markers.add(id);
    }
    changes.push({ commit, files, markers: [...markers].sort() });
    previous = commit;
  }
  if (previous !== head) throw new Error('Studio head precedes the accepted cursor');
  return changes;
}

export async function assess(from, changes) {
  if (!changes.length) throw new Error('Empty Studio interval');
  const inventory = await collectRequirementInventory();
  const owners = new Map(inventory.flatMap(m => m.requirements.map(id => [id, m.identifier])));
  const models = inventory.map(({ identifier, version, url, sourceSha256 }) => {
    if (!routes[identifier.slice(-3)]) throw new Error('Missing Studio route for ' + identifier);
    return { identifier, version, url, sourceSha256, hits: [] };
  });
  const byId = new Map(models.map(m => [m.identifier, m]));
  const section = (await readFile(registry, 'utf8')).split('## 7. Dependency registry')[1]?.split('## 8.')[0];
  const dependencies = new Map();
  for (const line of section?.split('\n') ?? []) {
    const [id, ...deps] = line.match(/OMI-SPEC-\d{3}/g) ?? [];
    if (id) dependencies.set(id, deps);
  }
  for (const m of models) {
    if (!dependencies.has(m.identifier)) throw new Error('Missing dependencies for ' + m.identifier);
  }

  // Preserve the link to files reviewed by maintainers. Never inherit a historical verdict.
  const readEvidence = async path => JSON.parse(await readFile(new URL('../' + path, import.meta.url), 'utf8'));
  const historical = await readEvidence(evidencePath);
  const modules = await readEvidence(supplementPath);
  const reviewed = new Map(historical.models.filter(m => m.studioSource).map(m => [m.identifier, [m.studioSource]]));
  for (const {identifier, suite} of (await readEvidence(releasePath)).models) {
    reviewed.set(identifier, [...(reviewed.get(identifier) || []), ...suite.files]);
  }
  const revisions = changes.map(({ commit, files, markers }) => {
    sha(commit);
    const unmatched = new Set(files);
    const unknown = markers.filter(id => !owners.has(id) && !byId.has(id));
    const direct = [];
    const moduleNames = new Set(files.map(p => /^src\/modules\/([^/]+)\//.exec(p)?.[1]).filter(Boolean));
    const moduleTest = path => moduleNames.has(/^(?:tests|e2e)\/([^/.]+)\.(?:spec|test)\./.exec(path)?.[1]);
    for (const model of models) {
      const { identifier } = model;
      const pattern = routes[identifier.slice(-3)];
      const prior = modules.models.find(m => m.identifier === identifier);
      const priorPaths = prior ? files.filter(p => modules.reviewedPaths.includes(p)) : [];
      const paths = files.filter(path => reviewed.get(identifier)?.includes(path) || priorPaths.includes(path)
        || (['OMI-SPEC-300', 'OMI-SPEC-350', 'OMI-SPEC-360'].includes(identifier) && moduleTest(path))
        || pattern.test('/' + path.toLowerCase().replace(/[-_]/g, ''))
        || path.toLowerCase().includes(identifier.toLowerCase()));
      const references = markers.filter(id => id === identifier || owners.get(id) === identifier);
      if (!paths.length && !references.length) continue;
      direct.push(identifier);
      for (const path of paths) unmatched.delete(path);
      const tests = paths.filter(p => /(^|\/)(tests?|e2e|__tests__)\/|\.(spec|test)\./i.test(p));
      const candidates = priorPaths.length ? prior.addedRequirements.filter(id => owners.get(id) === identifier) : [];
      model.hits.push({ commit, paths, references, tests, candidates });
    }
    for (const m of models) {
      if (direct.includes(m.identifier)) continue;
      const via = dependencies.get(m.identifier).filter(id => direct.includes(id));
      if (via.length) m.hits.push({ commit, via });
    }
    return { commit, files: files.length, unmatched: [...unmatched], unknown };
  });
  return { format: 1, from: sha(from), through: revisions.at(-1).commit, revisions, models };
}

export function summary(report) {
  const { from, through, revisions, models } = report;
  const lines = ['## OMI-SPEC · Studio', '',
    '[' + from.slice(0, 8) + '…' + through.slice(0, 8) + '](' + site + '/compare/' + from + '...' + through + ')',
    '', 'Vizsgált modellek száma ' + models.length + '. Változáscsoportok száma ' + revisions.length + '.',
    '', '| Modell | Közvetlen találatok (fájl / teszt) | Hivatkozások | Korábbi vizsgálat alapján | Függőség révén |',
    '|---|---|---|---|---|'];
  const unique = values => [...new Set(values)];
  for (const { identifier, version, url, hits } of models.filter(m => m.hits.length)) {
    const count = key => unique(hits.flatMap(hit => hit[key] ?? [])).length;
    const refs = unique(hits.flatMap(hit => hit.references ?? []));
    const prior = unique(hits.flatMap(hit => hit.candidates ?? []));
    const deps = unique(hits.flatMap(hit => hit.via ?? []));
    lines.push('| [' + identifier + '](https://openmanuscript.org' + url + ') v' + version + ' | ' + count('paths') + ' / ' + count('tests') +
      ' | ' + refs.join(', ') + ' | ' + prior.join(', ') + ' | ' + deps.join(', ') + ' |');
  }
  lines.push('', 'Besorolatlan fájlváltozások száma ' + revisions.reduce((n, r) => n + r.unmatched.length, 0) +
    '. Ismeretlen hivatkozások száma ' + revisions.reduce((n, r) => n + r.unknown.length, 0) + '.',
    '', 'A JSON-jelentésben ellenőrizd a besorolást, a követelményeket, a sémákat és a teszteseteket. ' +
    'A találatok szerkesztői vizsgálatot jeleznek. A tesztfájl változása önmagában nem igazol megfelelést.');
  // Only inspect filenames here. Studio code runs separately at an explicitly pinned revision.
  const paths = new Set([...revisions.flatMap(r => r.unmatched),
    ...models.flatMap(m => m.hits.flatMap(hit => hit.paths ?? []))]);
  if (Object.keys(graphPin.sha256).some(path => paths.has(path))) {
    lines.push('', '**SPEC-360 · A gráfmódosítások összevezetését újra kell vizsgálni.**',
      'A vizsgált Stúdió-források egyike módosult. A mérés a ' + graphPin.commit.slice(0, 12) +
      ' verzióra vonatkozik. [A vizsgálat lépései](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph)');
  }
  if (Object.keys(recoveryPin.sha256).some(path => paths.has(path))) {
    lines.push('', '**SPEC-360 · Ismételt helyreállítási vizsgálat szükséges.**',
      'A vizsgált Stúdió-források egyike módosult. A korábbi mérés csak a ' +
      recoveryPin.commit.slice(0, 12) + ' verzióra vonatkozik. ' +
      '[A vizsgálat lépései](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-recovery)');
  }
  if (Object.keys(providerPin.sha256).some(path => paths.has(path))) {
    lines.push('', '**SPEC-360 · A felhőadapter helyreállítási próbáját meg kell ismételni.**',
      'A korábbi mérés csak a ' + providerPin.commit.slice(0, 12) + ' verzióra vonatkozik. ' +
      '[Szolgáltatói próbák](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-recovery/providers)');
  }
  const gaps = models.filter(m => m.hits.some(h => h.paths?.some(p => /\.(?:tsx?|jsx?|mjs|py|rs|schema\.json)$/.test(p) && !h.tests.includes(p))) &&
    !m.hits.some(h => h.tests?.length));
  if (gaps.length) lines.push('', 'Ezekhez a modellekhez találtam kódváltozást kapcsolódó tesztmódosítás nélkül. Ellenőrizd a meglévő tesztek lefedettségét.',
    ...gaps.map(m => '- ' + m.identifier));
  return lines.join('\n') + '\n';
}

async function main() {
  const { values: args } = parseArgs({ options: {
    studio: { type: 'string' }, base: { type: 'string' }, head: { type: 'string' },
    output: { type: 'string' }, mode: { type: 'string', default: 'push' },
  } });
  const { studio, mode } = args;
  if (!['pr', 'push', 'sync', 'verify'].includes(mode)) throw new Error('Unknown mode');
  const saved = JSON.parse(await readFile(snapshot, 'utf8'));
  const head = sha(mode === 'verify' ? saved.through : args.head);
  let base = sha(mode === 'verify' ? saved.from : mode === 'sync' ? saved.through : args.base);
  const history = mode === 'sync' || mode === 'verify';
  if (!history && /^0+$/.test(base)) {
    base = git(studio, 'merge-base', 'origin/main', head).trim();
    if (base === head) base = git(studio, 'rev-parse', head + '^1').trim();
  } else if (mode === 'pr') base = git(studio, 'merge-base', base, head).trim();
  if (mode === 'sync' && head === base) return;
  const report = await assess(base, scan(studio, base, head, history));
  const result = JSON.stringify(report, null, 2) + '\n';
  if (mode === 'verify') {
    if (result !== await readFile(snapshot, 'utf8')) throw new Error('Studio evidence differs from replay');
  } else await writeFile(mode === 'sync' ? snapshot : args.output, result);
  if (process.env.GITHUB_STEP_SUMMARY) await appendFile(process.env.GITHUB_STEP_SUMMARY, summary(report));
  else console.log(summary(report));
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) await main();
