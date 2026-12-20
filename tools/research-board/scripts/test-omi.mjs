import { build } from 'esbuild';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdir } from 'node:fs/promises';
await mkdir('outputs', { recursive: true });
await build({
  stdin: {
    contents:
      "export * from './app/seed';export * from './app/model';export * from './app/probes';export * from './app/persistence'",
    resolveDir: process.cwd(),
  },
  bundle: true,
  format: 'esm',
  platform: 'node',
  outfile: 'outputs/qa.mjs',
});
const { schema, withoutMeta, update, merge, seed, regression, ci, probes, evaluate, blank, csv } =
  await import('../outputs/qa.mjs');
const find = (id) => seed.find((x) => x.id === id);
test('Minden kiinduló adatlap menthető, a hivatkozások léteznek', () => {
  assert.equal(seed.length, new Set(seed.map((i) => i.id)).size);
  for (const x of seed) {
    assert.ok(schema.safeParse(x).success, x.id);
    const r = update(seed, { ...x, note: 'próba' }, 0);
    assert.equal(r.rev, 1);
    assert.equal(r.log[0].detail, 'Megjegyzés');
    assert.equal(merge([r]).length, seed.length);
  }
});
test('Ellenőrzési pont menthető mérések megváltoztatása nélkül', () => {
  const p = find('pr1525');
  assert.equal(ci(p), 'Sikertelen');
  const val = update(seed, { ...p, checks: p.checks.map((_, i) => i === 1) }, 0);
  assert.equal(val.checks[1], true);
  assert.equal(val.runs.length, 2);
  assert.equal(ci({ ...val, sha: 'másik' }), 'Nincs adat');
  assert.throws(() => update(seed, { ...p, runs: [p.runs[1]] }, 0), /korábbi mérés/);
});
test('Új mérés mentése, romlás felismerése és az előzmény megőrzése', () => {
  const x = find('auto14');
  let r = update(
    seed,
    { ...x, status: 'Sikertelen', runs: [...x.runs, { ...x.runs[0], result: 'Sikertelen' }] },
    0,
  );
  assert.equal(r.log[0].before, 'Sikeres');
  assert.equal(regression(r), true);
  assert.throws(() => update(merge([r]), { ...r, note: 'régebbi' }, 0), /Másik/);
  assert.throws(() => update(merge([r]), { ...r, runs: [r.runs[1]] }, 1), /korábbi mérés/);
});
test('Üres cím, ismeretlen modul, ismételt PR és nem biztonságos hivatkozás elutasítása', () => {
  const x = find('t1');
  for (const patch of [{ mod: '-nincs' }, { title: ' ' }, { link: 'javascript:void(0)' }])
    assert.throws(() => update(seed, { ...x, ...patch }, 0));
  assert.throws(() => update(seed, { ...find('pr1525'), id: 'masik' }, 0), /már szerepel/);
});
test('Új modul, PR, feladat, teszt és dokumentum létrehozása', () => {
  const mod = blank('module', 'm', 'm');
  const all = [...seed, update(seed, { ...mod, title: 'Egyéb' }, 0)];
  for (const k of ['pr', 'task', 'test', 'doc']) {
    const i = blank(k, 'm');
    let row = update(all, { ...i, title: 'Próba', num: k === 'pr' ? '7000' : '' }, 0);
    assert.equal(row.log[0].action, 'Létrehozás');
    all.push(row);
  }
});
test('Vezetett próbák, magyar tizedesvessző, hibahatár és hiányzó adatok', () => {
  for (const [id, p] of Object.entries(probes)) {
    assert.equal(find(id).kind, 'test');
    if (p.method === 'yes') {
      assert.equal(
        evaluate(
          p,
          p.labels.map(() => 'Igen'),
        ).result,
        'Sikeres',
      );
      assert.equal(
        evaluate(
          p,
          p.labels.map(() => 'Nem'),
        ).result,
        'Sikertelen',
      );
    }
    assert.equal(evaluate(p, []), null);
  }
  assert.equal(evaluate(probes.manual1, ['6,01', '6', '18']).result, 'Sikeres');
  assert.equal(evaluate(probes.manual1, ['6,02', '6', '18']).result, 'Sikertelen');
  assert.equal(evaluate(probes.manual2, ['2', '3']).result, 'Sikertelen');
  assert.equal(evaluate(probes.manual2, ['0', '-1']), null);
  assert.equal(evaluate(probes.auto3, ['2,0595']).result, 'Sikertelen');
  assert.equal(evaluate(probes.auto3, ['2']).result, 'Sikeres');
});
test('A CSV képlet helyett szövegként viszi át a címeket', () =>
  assert.match(csv([['=12']]), /'=12/));

test('A nyilvános kezdőadatok a húsz modult külön kezelik a három szerkesztői eszköztől', () => {
  const modules = seed.filter((x) => x.kind === 'module');
  assert.equal(modules.filter((x) => x.category === 'Kutatási modul').length, 20);
  assert.equal(modules.filter((x) => x.category === 'Szerkesztői eszköz').length, 3);
  assert.equal(find('mech').version, '0.3.0');
  assert.ok(seed.every((x) => !x.owner && !x.note && !x.log.length));
});
