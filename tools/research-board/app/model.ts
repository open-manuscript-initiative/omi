import { z } from 'zod';
export const states = ['Nyitott', 'Sikertelen', 'Javított', 'Lezárt'] as const;
export const kinds = ['module', 'task', 'test', 'pr', 'doc'] as const;
export type Kind = (typeof kinds)[number];
export const categories = {
  module: ['Kutatási modul', 'Szerkesztői eszköz'],
  task: ['Fejlesztés', 'Hiba', 'Regresszió', 'Hiányosság', 'Ellenőrzés', 'Dokumentáció'],
  test: ['Kézi', 'Automatizált'],
  pr: ['Studio', 'OMI', 'OJS', 'OMP'],
  doc: ['Útmutató', 'Specifikáció', 'Kiadási jegyzet', 'Tesztjegyzőkönyv'],
};
export const statuses: Record<Kind, string[]> = {
  module: ['Tervezett', 'Fejlesztés alatt', 'Tesztelés alatt', 'Elérhető', 'Archivált'],
  task: [...states],
  test: ['Tervezett', 'Sikeres', 'Sikertelen', 'Akadályozott'],
  pr: ['Nyitott', 'Tervezet', 'Beolvasztva', 'Lezárt'],
  doc: ['Frissítendő', 'Folyamatban', 'Ellenőrzésre vár', 'Naprakész'],
};
export const priorities = ['Magas', 'Közepes', 'Alacsony'];
export const checklist = [
  'A cél és a specifikáció egyezik',
  'A függőségek és a verziók ellenőrizve',
  'A szükséges CI-futások sikeresek',
  'A kézi és automatizált tesztek igazoltak',
  'A regressziókat átnéztem',
  'A dokumentációt ellenőriztem',
];
export const fields: Record<string, string> = {
  title: 'Megnevezés',
  status: 'Állapot',
  version: 'Verzió',
  category: 'Típus',
  mod: 'Modul',
  body: 'Leírás',
  next: 'Következő lépés',
  spec: 'Specifikáció',
  deps: 'Függőségek',
  priority: 'Prioritás',
  owner: 'Felelős',
  link: 'Hivatkozás',
  pr: 'PR',
  checks: 'Ellenőrzőlista',
  runs: 'Eredmények',
  sha: 'Commit',
  gap: 'Hiányosságok',
  note: 'Megjegyzés',
  task: 'Feladat',
  reg: 'Regresszió',
  num: 'PR száma',
  date: 'Határidő',
};
const str = z.string().max(6000),
  short = z.string().max(240),
  id = z.string().regex(/^[a-z0-9-]{1,60}$/);
const url = z.union([
  z.literal(''),
  z
    .string()
    .max(1500)
    .url()
    .regex(/^https?:\/\//i),
]);
export function validDate(d: string) {
  return (
    /^\d{4}-\d{2}-\d{2}$/.test(d) &&
    Number.isFinite(Date.parse(d)) &&
    new Date(d).toISOString().slice(0, 10) === d
  );
}
const evidence = z.object({
  date: short.refine(validDate),
  title: short.min(1),
  result: z.enum(['Sikeres', 'Sikertelen', 'Akadályozott', 'Fut', 'Megszakítva']),
  version: short.min(1),
  env: short.min(1),
  body: str.min(1),
  link: url,
});
export type Evidence = z.infer<typeof evidence>;
const simple = z.object({
  id,
  kind: z.enum(kinds),
  mod: short,
  title: short.trim().min(1),
  body: str,
  next: str,
  gap: str,
  spec: str,
  deps: str,
  version: short,
  category: short,
  status: short,
  priority: z.enum(['Magas', 'Közepes', 'Alacsony']),
  pr: short,
  owner: short,
  link: url,
  num: short,
  sha: short,
  checks: z.array(z.boolean()).length(6),
  runs: z.array(evidence).max(500),
  task: short,
  reg: z.boolean(),
  date: short.refine((d) => !d || validDate(d)),
  note: str,
});
export const schema = simple.refine(
  (i) =>
    categories[i.kind].includes(i.category) &&
    statuses[i.kind].includes(i.status) &&
    (i.kind !== 'pr' || /^[1-9]\d{0,8}$/.test(i.num)) &&
    (i.kind !== 'test' || (i.runs.at(-1)?.result || 'Tervezett') === i.status),
);
export type Item = z.infer<typeof simple>;
export type Change = { at: string; action: string; before: string; after: string; detail: string };
export type Row = Item & { rev: number; updated: string; log: Change[] };
export function blank(kind: Kind, mod = '', key = ''): Item {
  return {
    id: key || crypto.randomUUID(),
    kind,
    mod,
    title: '',
    version: '',
    body: '',
    next: '',
    spec: '',
    deps: '',
    gap: '',
    owner: '',
    category: categories[kind][0],
    status: statuses[kind][0],
    pr: '',
    priority: 'Közepes',
    num: '',
    sha: '',
    link: '',
    checks: checklist.map(() => false),
    runs: [],
    task: '',
    reg: false,
    note: '',
    date: '',
  };
}
export function withoutMeta(x: Item) {
  return simple.parse(x);
}
export const conflict =
  'Másik ablakban változott ez a bejegyzés. Frissítsd az oldalt a legújabb adatokért.';
export function update(
  items: Row[],
  value: unknown,
  rev: number,
  at = new Date().toISOString(),
): Row {
  const parsed = schema.safeParse(value);
  if (!parsed.success)
    throw Error('Ellenőrizd a nevet, a típust, az állapotot, a hivatkozást és a kötelező mezőket.');
  const x = parsed.data,
    prev = items.find((r) => r.id === x.id);
  if ((prev?.rev || 0) !== rev || (prev && prev.kind !== x.kind)) throw Error(conflict);
  if (
    x.kind === 'module' ? x.mod !== x.id : !items.some((y) => y.id === x.mod && y.kind === 'module')
  )
    throw Error('Válassz érvényes modult.');
  if (
    (x.pr && !items.some((y) => y.kind === 'pr' && y.id === x.pr)) ||
    (x.task && !items.some((y) => y.kind === 'task' && y.id === x.task && y.mod === x.mod))
  )
    throw Error('Ellenőrizd a kapcsolódó feladatot és a PR-t.');
  if (
    prev?.kind === 'pr' &&
    prev.runs.length &&
    (prev.category !== x.category || prev.num !== x.num)
  )
    throw Error('A futásokkal rendelkező PR száma és tára rögzített. Új PR-t vegyél fel.');
  if (
    x.kind === 'pr' &&
    items.some(
      (y) => y.kind === 'pr' && y.id !== x.id && y.category === x.category && y.num === x.num,
    )
  )
    throw Error('Ez a PR már szerepel a nyilvántartásban.');
  if (prev && prev.mod !== x.mod && items.some((y) => y.task === x.id))
    throw Error('Előbb rendeld át a kapcsolódó bejegyzéseket.');
  if (
    prev &&
    JSON.stringify(x.runs.slice(0, prev.runs.length)) !==
      JSON.stringify(prev.runs.map((r) => evidence.parse(r)))
  )
    throw Error('A korábbi mérés nem írható felül. Rögzíts új eredményt.');
  const canonical = prev ? withoutMeta(prev) : null;
  const changes = Object.keys(fields).filter(
    (key) =>
      JSON.stringify(canonical?.[key as keyof Item]) !== JSON.stringify(x[key as keyof Item]),
  );
  if (prev && !changes.length) throw Error('Nincs mentendő változás.');
  const added = (!prev || x.runs.length > prev.runs.length) && x.runs.at(-1);
  const detail = added
    ? added.title + ' · ' + added.result + ' · ' + added.version
    : prev
      ? changes
          .map((k) =>
            k === 'checks'
              ? checklist
                  .filter((_, i) => prev.checks[i] !== x.checks[i])
                  .map((c) => c + (x.checks[checklist.indexOf(c)] ? ' ✓' : ' (visszavonva)'))
                  .join(', ')
              : k === 'version'
                ? fields[k] + ' (' + (prev.version || '–') + ' → ' + (x.version || '–') + ')'
                : fields[k],
          )
          .join(', ')
      : x.title;
  let action = !prev
    ? 'Létrehozás'
    : added
      ? 'Új eredmény'
      : prev.status !== x.status
        ? 'Állapotváltás'
        : changes.includes('checks')
          ? 'PR-ellenőrzés'
          : 'Módosítás';
  return {
    ...x,
    updated: at,
    rev: rev + 1,
    log: [
      { at, action, detail, before: prev?.status || '', after: x.status },
      ...(prev?.log || []),
    ],
  };
}
export const repos: Record<string, string> = {
  Studio: 'open-manuscript-studio',
  OMI: 'omi',
  OJS: 'omi-ojs-plugin',
  OMP: 'omi-omp-plugin',
};
export function prLink(x: Item) {
  return 'https://github.com/open-manuscript-initiative/' + repos[x.category] + '/pull/' + x.num;
}
export function ciRuns(x: Item) {
  const a = new Map<string, Evidence>();
  for (const r of x.runs) {
    if (
      x.sha &&
      !(
        x.sha === r.version ||
        (Math.min(x.sha.length, r.version.length) >= 7 &&
          (x.sha.startsWith(r.version) || r.version.startsWith(x.sha)))
      )
    )
      continue;
    a.set(r.title.trim().toLowerCase(), r);
  }
  return [...a.values()];
}
export function ci(x: Item) {
  const runs = ciRuns(x);
  return (
    ['Sikertelen', 'Akadályozott', 'Megszakítva', 'Fut', 'Sikeres'].find((s) =>
      runs.some((r) => r.result === s),
    ) || 'Nincs adat'
  );
}
export const regression = (x: Item) =>
  x.reg ||
  x.category === 'Regresszió' ||
  (x.kind === 'test' &&
    x.status === 'Sikertelen' &&
    x.runs.slice(0, -1).some((r) => r.result === 'Sikeres'));
export function relates(i: Item, m: string, all: Item[]) {
  return !m || i.mod === m || (i.kind === 'pr' && all.some((y) => y.mod === m && y.pr === i.id));
}
