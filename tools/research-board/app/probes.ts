export type Probe = {
  description: string;
  labels: string[];
  expected: string;
  method: 'beam' | 'htr' | 'mask' | 'yes';
};
const yes = (description: string, labels: string[]): Probe => ({
  description,
  labels,
  expected: 'Minden ellenőrzési pontra igen a válasz.',
  method: 'yes',
});
export const probes: Record<string, Probe> = {
  manual1: {
    description:
      'Nyisd meg a 6 m-es kezdőgerendát két végtámasszal és középen 12 kN lefelé ható pontteherrel. Írd be a Stúdióban mért értékeket.',
    labels: ['Bal támaszerő (kN)', 'Jobb támaszerő (kN)', 'Középső nyomaték (kN·m)'],
    expected: '6 kN, 6 kN és 18 kN·m. A próba tűrése ±0,01 az adott egységben.',
    method: 'beam',
  },
  manual2: {
    description:
      'A tanításból kizárt lapon ugyanazokat az ellenőrzött sorokat hasonlítsd össze mindkét alkalommal.',
    labels: ['Karakterhibák tanítás előtt', 'Karakterhibák tanítás után'],
    expected: 'A hibaszám nem nőhet. A próba a két mérés viszonyát vizsgálja.',
    method: 'htr',
  },
  auto3: {
    description:
      'Add meg a maszkolt átmenet 144 dpi felbontású referenciamérésének százalékos eltérését.',
    labels: ['Eltérés (%)'],
    expected: 'Legfeljebb 2%. A 300 dpi mérés külön eredmény.',
    method: 'mask',
  },
  manual4: yes('Hasonlítsd össze a visszatöltött képet a mentés előtti állapottal.', [
    'A három belső pont értéke egyezik',
    'Az előnézet megegyezik',
    'Az eredeti kép visszaállítható',
  ]),
  manual5: yes('Valódi androidos készüléken, helyi példaprojekttel végezd el a próbát.', [
    'A segédfájl módosítása után az eredmény elavultként jelenik meg',
    'Újrafuttatáskor az adat frissül',
    'A táblázat formázása megmarad',
  ]),
  manual6: yes('Két külön projektben használj azonos esetnevet, eltérő terheléssel.', [
    'Az értékek nem keverednek',
    'Újranyitás után mindkét érték helyes',
  ]),
  manual9: yes('Ellenőrizd a sorokat a PDF eredeti oldalához képest.', [
    'A sorok oszlopon belüli sorrendje helyes',
    'Az átírás javításai újranyitás után is látszanak',
  ]),
  manual10: yes('Ellenőrizd a sarokpontok kezelését.', [
    'Keresztezett kijelölés nem fogadható el',
    'Javítás után a művelet elfogadható és visszavonható',
  ]),
  manual11: yes('Az 1/x ábráját a [−2, 2] tartományban ellenőrizd.', [
    'A két ág külön marad az SVG-ben',
    'A nyomdai PDF-ben sincs összekötő szakasz',
  ]),
  manual23: yes('Kizárólag erre szánt tesztprofilban ellenőrizd a helyi tárolást.', [
    'A megfelelő kézírásmodell töltődik be',
    'A mérés adatai azonosak',
    'Az előző kör visszaállítható',
  ]),
  manual24: yes('A közvetlen színcsatornát független PDF-ellenőrzőben vizsgáld meg.', [
    'A direkt szín neve megmaradt',
    'A felülnyomás beállítása helyes',
  ]),
};
export function evaluate(p: Probe, values: string[]) {
  if (p.labels.length !== values.length || values.some((v) => !v.trim())) return null;
  const nums = values.map((v) => Number(v.trim().replace(',', '.')));
  if (
    p.method !== 'yes' &&
    values.some((v, i) => !/^[-+]?\d+(?:[,.]\d+)?$/.test(v.trim()) || !Number.isFinite(nums[i]))
  )
    return null;
  if (
    (p.method === 'htr' && nums.some((n) => !Number.isSafeInteger(n) || n < 0)) ||
    (p.method === 'mask' && (nums[0] < 0 || nums[0] > 100))
  )
    return null;
  if (p.method === 'yes' && values.some((v) => !['Igen', 'Nem'].includes(v))) return null;
  const ok =
    p.method === 'beam'
      ? nums.every((n, i) => Math.abs(n - [6, 6, 18][i]) <= 0.010000000001)
      : p.method === 'htr'
        ? nums[1] <= nums[0]
        : p.method === 'mask'
          ? nums[0] <= 2
          : values.every((v) => v === 'Igen');
  const result: 'Sikeres' | 'Sikertelen' = ok ? 'Sikeres' : 'Sikertelen';
  const text =
    p.labels.map((label, i) => label + ' – ' + values[i]).join('\n') + '\nElvárás – ' + p.expected;
  return { result, text };
}
