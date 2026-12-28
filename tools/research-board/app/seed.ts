import { blank, prLink, type Row, type Item, type Kind, type Evidence } from './model';
import verified from './verified.json';
export const guide = 'https://openmanuscript.org/hu/docs/studio/research-modules/';
export const github = 'https://github.com/open-manuscript-initiative/open-manuscript-studio';
const source = github + '/blob/main/',
  doc = source + 'docs/',
  snapshot = '2026-12-28T13:47:39Z';
export const featured = ['mech', 'paleo', 'img', 'vec', 'calc'];
export const seed: Row[] = [];
function add(kind: Kind, id: string, mod: string, data: Partial<Item>, updated = snapshot) {
  const item = { ...blank(kind, mod, id), ...data, updated, log: [], rev: 0 };
  seed.push(item);
  return item;
}
const modules = [
  [
    'Mechanika',
    '0.3.0',
    'Gerendák és rácsos tartók helyi számítása, szilárdságtan és rezgésvizsgálat.',
    'A gerenda végeselemes modellje lineáris, tömör téglalap szelvénnyel. Az Euler-modell nem méretezési szabvány.',
    'org.omi.mechanics · Statika, anyagjellemzők, N/V/M ábrák, Mohr-kör, kihajlás és JSON-projekt.',
    'Kutatási projekt, SVG- és CSV-kivitel, modulengedélyezés',
    'mechanics.hu.md',
    'Ismételd meg a kezdőmodell és a mentett projekt ellenőrzését.',
  ],
  [
    'Paleográfia és kézírás-felismerés',
    '0.12.0',
    'Szkennelt oldalak soronkénti átírása és helyi kézírás-felismerés (HTR).',
    'A felismerés kutatói ellenőrzést igényel. A projektfájl nem tartalmazza a modell súlyait és az eredeti képeket.',
    'org.omi.palaeography · PDF és kép, ellenőrzött olvasatok, v7 projekt, külön modellmentés.',
    'PDF.js, helyi modelltár, ellenőrzött tanító- és tesztlapok',
    'palaeography.hu.md',
    'Ellenőrizd a modell visszaállítását és a félretett lapon mért hibaszámot.',
  ],
  [
    'Képszerkesztés',
    'Képprofil v3',
    'Az eredeti kép megőrzése mellett visszavonható raszteres korrekciók.',
    'A hisztogram az előnézetet méri. Vektorizálás előtt a speciális tónuskorrekciókat vissza kell állítani.',
    'ADR-040 · OMI #385. A v3 profil a tónusgörbét, a fehéregyensúlyt és a szerkesztési lépéseket is megőrzi.',
    'Képkezelő háttérfolyamat, PNG, szerkesztési profil v1–v3',
    'image-editing.hu.md',
    'Egyeztesd a tónusgörbe előnézetét a visszanyitott képpel.',
  ],
  [
    'Vektorgrafika',
    'Studio 1.0.0',
    'Szerkeszthető SVG-objektumok és görbék megtartása a nyomdai kimenetig.',
    'Összetett szűrők raszterizálódhatnak. A PDF/X-4 maszkteszt korábbi eltérése újramérendő.',
    'Szerkeszthető SVG, betűkontúrok és Bézier-csomópontok. Kilencoldalas PDF-referenciasor.',
    'SVG-szerkesztő, PDF.js, nyomdai PDF-feldolgozás, színprofilok',
    'image-editing.hu.md',
    'Ellenőrizd a maszkolt átmenetet 144 és 300 dpi mellett.',
  ],
  [
    'Számítások',
    'Studio 1.0.0',
    'Többfájlos kód és LaTeX-forrás szerkesztése, helyi futtatás, kapcsolt táblázatok és diagramok összevetése kulcsok alapján.',
    'A helyi TeX-fordításhoz párosított eszközök szükségesek. A függvényábra mintavétele keskeny szakadást kihagyhat.',
    'OMI #443 · Kísérleti LaTeX-profil. A forrás és a kódszerkesztő közös piszkozatát ellenőrzés után alkalmazhatod a kéziratra.',
    'WebAssembly, projektszerkesztő, Matematika, LCC-01–13',
    'code-editor.hu.md',
    'Fizikai eszközön ellenőrizd a többfájlos példát és az eredmények frissítését.',
  ],
];
modules.forEach(([title, version, body, gap, spec, deps, path, next], i) =>
  add('module', featured[i], featured[i], {
    title,
    version,
    body,
    gap,
    spec,
    deps,
    link: doc + path,
    next,
    status: 'Elérhető',
    category: i < 2 ? 'Kutatási modul' : 'Szerkesztői eszköz',
  }),
);
for (const [id, title, version, body, path] of verified.mods)
  add('module', id, id, {
    title,
    body,
    version,
    spec: 'org.omi.' + id,
    link: source + 'src/modules/' + path + '/index.ts',
    status: 'Elérhető',
  });
const get = (id: string) => seed.find((x) => x.id === id)!;
for (const p of verified.prs) {
  const id = 'pr' + p.number;
  const runs: Evidence[] = [
    {
      date: p.date.slice(0, 10),
      title: 'Studio CI/CD',
      version: p.sha.slice(0, 7),
      env: 'GitHub Actions',
      result: p.ok ? 'Sikeres' : 'Sikertelen',
      link: github + '/actions/runs/' + p.ci,
      body: 'A PR utolsó forrásverziójához tartozó fő munkafolyamat. A dátum a beolvasztás napja.',
    },
  ];
  if (p.number === 1525)
    runs.push({
      date: p.date.slice(0, 10),
      title: 'Tauri-csomagolás és kiadás',
      version: p.sha.slice(0, 7),
      env: 'GitHub Actions',
      result: 'Sikertelen',
      link: github + '/actions/runs/49581508565',
      body: 'A külön Tauri-folyamat sikertelen volt. A macOS megszakított mentési feladatát törölték. A kiváltó ok nincs igazolva.',
    });
  const item = add(
    'pr',
    id,
    p.mod,
    { title: p.title, num: String(p.number), sha: p.sha, runs, status: 'Beolvasztva' },
    p.date,
  );
  item.link = prLink(item);
}
function t(
  n: number,
  p: number,
  title: string,
  category: string,
  status: string,
  priority: Item['priority'],
  next: string,
  body = '',
  reg = false,
  mod = get('pr' + p).mod,
) {
  const pr = get('pr' + p);
  add(
    'task',
    't' + n,
    mod,
    {
      pr: pr.id,
      title,
      category,
      status,
      priority,
      next,
      body,
      reg,
      link: pr.link,
      version: status === 'Nyitott' ? get(mod).version : pr.sha.slice(0, 7),
    },
    status === 'Nyitott' ? snapshot : pr.updated,
  );
}
t(
  1,
  1588,
  'A végeselemes számítások ellenőrzése',
  'Ellenőrzés',
  'Nyitott',
  'Magas',
  'A kezdőgerendán hasonlítsd össze a támaszerőket és a nyomatékot a kézi eredménnyel. Mentsd a teheresetet és a mérést.',
  'A modell, a mértékegységek és az előjelek egyezzenek a magyar útmutatóval.',
  true,
);
t(
  2,
  1556,
  'A HTR-modell pontosságának visszamérése',
  'Ellenőrzés',
  'Nyitott',
  'Magas',
  'Tarts fenn egy ellenőrzött oldalt. Rögzítsd a hibás karakterek számát ugyanazon sorokon tanítás előtt és után.',
  'Romláskor ellenőrizd a figyelmeztetést és az előző súlyok visszaállítását.',
  true,
);
t(
  3,
  1516,
  'Maszkolt színátmenet eltérése PDF/X-4-ben',
  'Hiba',
  'Sikertelen',
  'Magas',
  'Ismételd meg a 144 dpi próbát azonos küszöbbel, majd csatold külön a 300 dpi összehasonlítást.',
  'A #1516 mérése 2,0595% eltérést jelzett 2% határérték mellett. A 300 dpi mérés 1,822% volt. Ez korábbi eredmény, a jelenlegi verzió újramérendő.',
  true,
);
t(
  4,
  1542,
  'Tónusgörbe megőrzése újranyitás után',
  'Ellenőrzés',
  'Nyitott',
  'Közepes',
  'Ments el három belső ponttal egy görbét. Nyisd vissza, vond vissza a módosítást és vesd össze az eredetivel.',
  'A v3 profil mellett ellenőrizd egy régebbi képprofil megnyitását is.',
  true,
);
t(
  5,
  1585,
  'Többfájlos projekt futtatása Androidon',
  'Hiányosság',
  'Nyitott',
  'Magas',
  'Valódi telefonon módosíts egy segédfájlt, futtasd újra a belépési fájlt, és ellenőrizd a táblázat formázását.',
  'A PR csak böngészős ellenőrzést dokumentált.',
);
t(
  6,
  1587,
  'A mechanikai projekt visszaállítása',
  'Ellenőrzés',
  'Nyitott',
  'Közepes',
  'Külön projektben nyiss meg két azonos nevű teheresetet. Ellenőrizd a projektek elkülönítését és az újranyitást.',
  'A tehereset és a teljes projekt exportja külön kezelendő.',
  true,
  'mech',
);
t(
  7,
  1525,
  'A Tauri-csomagolás hibájának kivizsgálása',
  'Hiba',
  'Sikertelen',
  'Közepes',
  'Hasonlítsd össze a #1525 külön Tauri-folyamatát a következő sikeres csomagolással. Rögzítsd a kiváltó okot.',
  'A fő CI sikeres volt. A külön kiadási folyamat hibája nem bizonyít vektorszerkesztési hibát.',
);
t(
  8,
  1500,
  'A PDF-időtúllépés besorolása',
  'Hiba',
  'Javított',
  'Közepes',
  'Ellenőrizd az időtúllépés és az elutasított kapcsolat két ágát.',
  'A #1500 javítása után húsz egymást követő ismétlés sikeres volt. Külön elfogadás szükséges a lezáráshoz.',
  true,
);
t(
  9,
  1547,
  'Teljes kéziratoldal sorainak összevetése',
  'Ellenőrzés',
  'Nyitott',
  'Közepes',
  'Forgass el egy kétoszlopos PDF-lapot. Vesd össze az átírás sorrendjét az eredeti lappal.',
);
t(
  10,
  1528,
  'Perspektívakorrekció szélsőértékeinek próbája',
  'Ellenőrzés',
  'Nyitott',
  'Alacsony',
  'Próbálj keresztezett sarokpontokat, majd javítsd a kijelölést. A hibás beállítást ne lehessen elfogadni.',
);
t(
  11,
  1585,
  'Függvényábrák ellenőrzése szakadási pontnál',
  'Ellenőrzés',
  'Nyitott',
  'Közepes',
  'Ábrázold az 1/x függvényt a [−2, 2] tartományban. A két ágat ne kösse össze vonal sem SVG-ben, sem PDF-ben.',
);
t(
  12,
  1516,
  'Semleges SVG-maszkok vektoros megőrzése',
  'Hiba',
  'Javított',
  'Magas',
  'Az objektumszintű javítás után ellenőrizd a képi eltérést is.',
  'A PDF/X-4 dokumentumban 9/9 vektoros objektum maradt meg. A geometriai eltérés külön hibajegy.',
  true,
);
t(
  13,
  1588,
  'Mohr-kör és Euler-féle kihajlás beépítése',
  'Fejlesztés',
  'Lezárt',
  'Magas',
  'A megvalósítás a #1588 részeként bekerült a főágba.',
);
t(
  14,
  1586,
  'Statikai és dinamikai munkatér létrehozása',
  'Fejlesztés',
  'Lezárt',
  'Magas',
  'Beolvasztva a #1586 módosítással.',
);
t(
  15,
  1552,
  'Helyi írásmodellek összehasonlítása',
  'Fejlesztés',
  'Lezárt',
  'Közepes',
  'A mintákon végzett összehasonlítás bekerült a főágba.',
);
t(
  16,
  1543,
  'Ívelt kéziratsorok kiegyenesítése',
  'Fejlesztés',
  'Lezárt',
  'Közepes',
  'A sorok kézzel is finomíthatók.',
);
t(
  17,
  1541,
  'Összehasonlító hisztogram beépítése',
  'Fejlesztés',
  'Lezárt',
  'Közepes',
  'A hisztogram a korrigált és az eredeti előnézetet mutatja.',
);
t(
  18,
  1542,
  'Hordozható tónuskorrekció mentése',
  'Fejlesztés',
  'Lezárt',
  'Magas',
  'A v3 profil bekerült a főágba.',
);
t(
  19,
  1526,
  'Önálló ábraexport megvalósítása',
  'Fejlesztés',
  'Lezárt',
  'Közepes',
  'SVG és PNG kimenet elérhető a támogatott ábrákhoz.',
);
t(
  20,
  1576,
  'Fájlközi függőségek vizsgálata',
  'Fejlesztés',
  'Lezárt',
  'Magas',
  'A helyi ellenőrzés bekerült a főágba.',
);
t(
  21,
  1585,
  'Szerkeszthető függvényábrák beépítése',
  'Fejlesztés',
  'Lezárt',
  'Közepes',
  'A képletek és a mintavételek együtt menthetők.',
);
t(
  22,
  1588,
  'A mechanikai példa ellenőrzése az útmutatóban',
  'Dokumentáció',
  'Nyitott',
  'Közepes',
  'Próbáld ki a két terhelést a 6 méteres gerendán. Ellenőrizd a nyomatékokat és az útmutatóban megadott modellkorlátokat.',
  'Jegyezd fel, melyik verzióban végezted el a próbát.',
);
t(
  23,
  1556,
  'HTR-modell visszaállítása újraindítás után',
  'Ellenőrzés',
  'Nyitott',
  'Közepes',
  'Csak tesztprofilban engedélyezd a helyi tárolást. Újraindítás után hasonlítsd össze az írásmintát és a mérési eredményeket.',
  '',
  true,
);
t(
  24,
  1526,
  'Direkt színek ellenőrzése nyomdai PDF-ben',
  'Ellenőrzés',
  'Nyitott',
  'Közepes',
  'Ellenőrizd a direkt szín nevét és a felülnyomást független PDF-ellenőrzőben. Őrizd meg a jegyzőkönyvet.',
);
for (const n of [1, 2, 4, 5, 6, 9, 10, 11, 23, 24]) {
  const task = get('t' + n);
  add('test', 'manual' + n, task.mod, {
    title: task.title,
    task: task.id,
    pr: task.pr,
    version: task.version,
    body: task.next,
    spec: task.body,
    reg: task.reg,
    link: get(task.mod).link,
  });
}
function test(n: number, title: string, body: string, passed = true) {
  const task = get('t' + n),
    p = get(task.pr);
  const runs: Evidence[] = [
    {
      title,
      date: p.updated.slice(0, 10),
      version: p.sha.slice(0, 7),
      env: 'PR-ban közölt helyi mérés',
      result: passed ? 'Sikeres' : 'Sikertelen',
      body,
      link: p.link,
    },
  ];
  add(
    'test',
    'auto' + n,
    task.mod,
    {
      title,
      task: task.id,
      pr: p.id,
      category: 'Automatizált',
      status: runs[0].result,
      runs,
      link: p.link,
      version: p.sha.slice(0, 7),
      body: task.next,
      reg: task.reg,
    },
    p.updated,
  );
}
test(3, 'PDF/X-4 · geometria 144 dpi mellett', get('t3').body, false);
test(
  13,
  'Szilárdságtani regressziók',
  '87 célzott Node-teszt sikeres, köztük 9 új mechanikai ellenőrzés. A Chromium-próba szimulált Studio API-t használt.',
);
test(
  14,
  'Tartók és rezgések',
  '85 célzott Node-teszt sikeres. A böngészős próba a mentést és a JSON visszaolvasását is lefedte.',
);
test(
  15,
  'Helyi HTR · tanítás és visszavonás',
  '93 Node-teszt és 10 Chromium-, illetve Firefox-próba sikeres.',
);
test(
  18,
  'Képprofil, hisztogram és tónusgörbe',
  '62 célzott teszt és 3 asztali Chromium-próba sikeres. A háttérfolyamat képpontjai egyeztek a tartalék megoldás eredményével.',
);
test(
  19,
  'SVG-szerkesztés és kivitel',
  '244 szerkesztési teszt sikeres. A helyi nyomdai próba részleges, független tanúsítás nélkül.',
);
test(
  20,
  'Többfájlos végrehajtás',
  '152 tesztből 12 a WebAssembly-futtatót ellenőrizte. Mind a 46 Chromium-eset sikeres.',
);
test(
  21,
  'Projekt és matematika',
  '158 böngészős forgatókönyv sikeres. Fizikai eszközön nem végezték el ezt a próbát.',
);
test(
  8,
  'A PDF-időtúllépés ismételt próbája',
  'A korábban ingadozó időkorlátpróba 20 egymást követő alkalommal sikeres volt.',
);
for (const [n, title, status, path] of [
  [22, 'Kutatási modulok a magyar OMI-oldalon', 'Ellenőrzésre vár', guide],
  [13, 'Mechanika és szilárdságtan', 'Naprakész', doc + 'mechanics.hu.md'],
  [23, 'A HTR-modell mentése és visszatöltése', 'Ellenőrzésre vár', doc + 'palaeography.hu.md'],
  [18, 'A v3 képszerkesztési profil', 'Naprakész', doc + 'architecture/adr-040-image-authoring.md'],
  [3, 'A PDF-referenciák mért eltérései', 'Frissítendő', get('t3').link],
  [5, 'A kódszerkesztő használata mobileszközön', 'Ellenőrzésre vár', doc + 'code-editor.hu.md'],
  [11, 'Függvényábrák a Matematika modulban', 'Ellenőrzésre vár', guide],
] as const) {
  const task = get('t' + n);
  add('doc', 'doc' + n, task.mod, {
    title,
    pr: task.pr,
    status,
    task: task.id,
    link: path,
    version: task.version,
    category: n === 18 ? 'Specifikáció' : n === 3 ? 'Tesztjegyzőkönyv' : 'Útmutató',
    body: status === 'Naprakész' ? 'A kapcsolódó PR tartalmazza a frissítést.' : task.next,
  });
}
export function merge(saved: Row[]) {
  const overrides = new Set(saved.map((x) => x.id));
  return [
    ...[...saved].sort((a, b) => b.updated.localeCompare(a.updated)),
    ...seed.filter((x) => !overrides.has(x.id)),
  ];
}
