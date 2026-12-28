---
title: OMI specifikációs regiszter
sidebar_label: Specifikációs regiszter
sidebar_position: 60
description: Az Open Manuscript Initiative specifikációinak azonosítóit, címeit, kanonikus helyeit, életciklusállapotait és korábbi álazonosítóit nyilvántartó regiszter magyar fordítása.
---

# Az Open Manuscript Initiative specifikációs regisztere

**A fordítás alapja:** [az angol nyelvű kanonikus regiszter 0.19.1-s változata](https://openmanuscript.org/docs/governance/specification-registry/), 2026. december 28. Fordítási revízió: hu-5. A fordítás e forrásverzióhoz igazodik; eltérés esetén az angol normatív szöveg az irányadó.

## A dokumentum metaadatai

| Mező | Érték |
|---|---|
| Dokumentumtípus | Irányítási regiszter |
| Állapot | Draft (tervezet) |
| Verzió | 0.19.1 |
| Normatív nyelv | Angol |
| A regiszter névtere | `OMI-SPEC` |
| Hatókör | Normatív OMI-specifikációk és fenntartott specifikációazonosítók |
| Utolsó frissítés | 2026. december 28. (a Stúdió 1.0.0 vizsgálata) |

## 1. Cél

Ez a dokumentum az Open Manuscript Initiative specifikációazonosítóinak mérvadó nyilvántartása.

Meghatározza:

- az egyes OMI-specifikációkhoz rendelt állandó azonosítót;
- a specifikáció hivatalos címét;
- a kanonikus forrásútvonalat;
- az életciklusállapotot és az aktuális verziót;
- az architekturális kategóriát;
- a normatív függőségeket;
- a migrálandó korábbi és ideiglenes azonosítókat;
- az azonosítók kiosztásának, fenntartásának, elavulttá nyilvánításának, felváltásának és megőrzésének szabályait.

A regiszter azért jött létre, mert a korábbi OMI-dokumentumok többféle ideiglenes számozási rendszerben készültek. Egyes azonosítókat több dokumentumhoz is hozzárendeltek. Egy stabil szabványegyüttesben nem maradhatnak többértelmű azonosítók.

Az e dokumentumban már nyilvántartásba vett azonosítót **TILOS (MUST NOT)** másik specifikációhoz rendelni.

## 2. Hatály és elsőbbség

A **Kanonikus specifikációs regiszter** szakaszban felsorolt azonosítók az OMI hivatalos specifikációazonosítói.

Ha egy másik OMI-dokumentum az azonosító, cím, kanonikus útvonal vagy életciklusállapot tekintetében ellentmond ennek a regiszternek, a regiszter az irányadó mindaddig, amíg az ellentmondó dokumentumot a rendes felülvizsgálati eljárás keretében nem javítják.

A regiszter nem teszi stabillá valamennyi felsorolt specifikációt. A specifikáció identitását az érettségtől függetlenül határozza meg. A specifikáció állapota lehet fenntartott (Reserved), feltáró (Exploratory), tervezet (Draft), felülvizsgálatra jelölt (Review Candidate), megvalósításra jelölt (Implementation Candidate), stabil (Stable), elavult (Deprecated) vagy felváltott (Superseded).

## 3. Az azonosítók szintaxisa

A nyilvántartásba vett OMI-specifikációazonosító alakja:

```text
OMI-SPEC-NNN
```

ahol az `NNN` háromjegyű tízes számrendszerbeli szám.

Példák:

```text
OMI-SPEC-000
OMI-SPEC-120
OMI-SPEC-221
OMI-SPEC-350
```

A számrész azonosító, nem verziószám és nem prioritási rangsor.

A specifikáció verzióját külön kell feltüntetni:

```text
OMI-SPEC-210, version 0.2.0
```

## 4. Számozási architektúra

Az OMI kategóriák szerinti számtartományokat alkalmaz.

| Tartomány | Kategória |
|---|---|
| `000–099` | Alapelvek és a teljes szabványegyüttest átfogó alapvető specifikációk |
| `100–199` | Alapvető szemantikai, azonosítási, dokumentum-, annotációs, validációs és együttműködési modellek |
| `200–299` | Tudományos munkafolyamatok, bibliográfia, idézés, lektorálás, megjelenítés és publikálás modelljei |
| `300–399` | Platform-, bővíthetőségi, API-, csomagolási, adatcsere-, import/export- és megfelelőségi specifikációk |
| `400–899` | Jövőbeli OMI-specifikációcsaládok számára fenntartva |
| `900–999` | Jövőbeli kísérleti kiosztási szabályok számára fenntartva; egyoldalúan nem használható |

Szándékosan nem követelmény a számok folytonossága. Az egymáshoz kapcsolódó specifikációk szomszédos számokat vagy helyi alsorozatot használhatnak.

Példa:

- az `OMI-SPEC-220` a bibliográfiai rekordokat határozza meg;
- az `OMI-SPEC-221` a kéziratok hivatkozási könyvtárait és a regiszterekkel való együttműködést határozza meg.

## 5. A regiszter állapotai

A regiszterbejegyzés kiosztási állapota az alábbiak egyike.

### Fenntartott (Reserved)

Az azonosítót és a címet már kiosztották, de a kanonikus specifikációs dokumentum még nem készült el, vagy még nem fogadták el tervezetként.

A fenntartott azonosítót más tárgyhoz rendelni **TILOS (MUST NOT)**.

### Aktív (Active)

Létezik kanonikus specifikációs dokumentum, amely az OMI életciklusának része.

Az életciklusállapotot külön kell nyilvántartani.

### Elavult (Deprecated)

A specifikáció a meglévő megvalósítások esetében továbbra is érvényes, de új fejlesztésekhez nem ajánlott.

### Felváltott (Superseded)

Egy megnevezett utódspecifikáció hivatalosan felváltja a specifikációt.

### Visszavont (Withdrawn)

A fejlesztés a stabil állapot elérése előtt befejeződött. Az azonosító véglegesen nem használható fel újra.

## 6. Kanonikus specifikációs regiszter

Az [aktuális követelményjegyzék JSON-formátumban](https://openmanuscript.org/evidence/current-spec-requirements.json) minden aktív modellhez felsorolja a normatív követelmények azonosítóit, a verziót, a forrásfájl útvonalát és SHA-256-ellenőrzőösszegét. A jegyzék az angol forrásokból készül a webhely minden kiadásakor.

A [hivatkozások és a bibliográfia közös adatcserepróbája](../specifications/reference-library-registry.md#citation-library-comparison) az OMI-SPEC-210, 220 és 221 modellt együtt vizsgálja. A két mintakézirat egyetlen idézett fólióban tér el.

[A Stúdió 1.0.0 értékelése](./implementation-status-matrix.md#studio-1-0-0) mind a 26 aktív tervezethez közli a vizsgálat eredményét és határait, beleértve a nyílt számítási interfészt (SPEC-311). A Stúdió stabil kiadása nem változtatja meg a specifikációk érettségi szintjét.

### 6.1 Alapok és alapvető szemantikai modellek

| Azonosító | Hivatalos cím magyarul | Kiosztás | Életciklus | Verzió | Kanonikus útvonal |
|---|---|---|---|---|---|
| `OMI-SPEC-000` | [Alapelvek](/docs/foundations/core-principles/) | Aktív | Draft | 0.3.0 | `docs/foundations/core-principles.md` |
| `OMI-SPEC-100` | [Dokumentummodell](/docs/specifications/document-model/) | Aktív | Draft | 0.2.0 | `docs/specifications/document-model.md` |
| `OMI-SPEC-110` | [Horgonymodell](/docs/specifications/anchor-model/) | Aktív | Draft | 0.2.0 | `docs/specifications/anchor-model.md` |
| `OMI-SPEC-120` | [Tudományos objektummodell](/docs/specifications/core/scholarly-object-model/) | Aktív | Draft | 0.3.0 | `docs/specifications/core/scholarly-object-model.md` |
| `OMI-SPEC-130` | [Annotációs modell](/docs/specifications/annotation-model/) | Aktív | Draft | 0.3.0 | `docs/specifications/annotation-model.md` |
| `OMI-SPEC-140` | [Metaadatmodell](/docs/specifications/metadata-model/) | Aktív | Draft | 0.2.0 | `docs/specifications/metadata-model.md` |
| `OMI-SPEC-150` | [Azonosítási és közreműködői modell](/docs/specifications/identity-contributor-model/) | Aktív | Draft | 0.2.0 | `docs/specifications/identity-contributor-model.md` |
| `OMI-SPEC-160` | [Verzió- és változásmodell](/docs/specifications/versioning-change-model/) | Aktív | Draft | 0.2.0 | `docs/specifications/versioning-change-model.md` |
| `OMI-SPEC-170` | [Fordítási modell](/docs/specifications/translation-model/) | Aktív | Draft | 0.3.0 | `docs/specifications/translation-model.md` |
| `OMI-SPEC-180` | [Validációs modell](/docs/specifications/validation-model/) | Aktív | Draft | 0.2.0 | `docs/specifications/validation-model.md` |
| `OMI-SPEC-190` | [Együttműködési és jogosultsági modell](/docs/specifications/collaboration-permission-model/) | Aktív | Draft | 0.2.0 | `docs/specifications/collaboration-permission-model.md` |

### 6.2 Tudományos munkafolyamatok, hivatkozások és publikálás

| Azonosító | Hivatalos cím magyarul | Kiosztás | Életciklus | Verzió | Kanonikus útvonal |
|---|---|---|---|---|---|
| `OMI-SPEC-200` | [Lektorálási modell](/docs/specifications/review-model/) | Aktív | Draft | 0.2.0 | `docs/specifications/review-model.md` |
| `OMI-SPEC-210` | [Idézési modell](/docs/specifications/citation-model/) | Aktív | Draft | 0.3.0 | `docs/specifications/citation-model.md` |
| `OMI-SPEC-220` | [Bibliográfiai rekordmodell](/docs/specifications/bibliographic-record-model/) | Aktív | Draft | 0.2.0 | `docs/specifications/bibliographic-record-model.md` |
| `OMI-SPEC-221` | [Hivatkozási könyvtár és regiszter architektúrája](/docs/specifications/reference-library-registry/) | Aktív | Draft | 0.2.0 | `docs/specifications/reference-library-registry.md` |
| `OMI-SPEC-225` | [Forrás- és származási modell](/docs/specifications/source-attribution-model/) | Aktív | Draft | 0.3.0 | `docs/specifications/source-attribution-model.md` |
| `OMI-SPEC-230` | [Publikálási modell](/docs/specifications/publishing-model/) | Aktív | Draft | 0.4.0 | `docs/specifications/publishing-model.md` |
| `OMI-SPEC-240` | [Megjelenítési és publikációs profilmodell](/docs/specifications/rendering-publication-profile-model/) | Aktív | Draft | 0.4.0 | `docs/specifications/rendering-publication-profile-model.md` |

### 6.3 Platform, adatcsere és megfelelőség

| Azonosító | Hivatalos cím magyarul | Kiosztás | Életciklus | Verzió | Kanonikus útvonal |
|---|---|---|---|---|---|
| `OMI-SPEC-300` | [Bővítményarchitektúra](/docs/specifications/plugin-architecture/) | Aktív | Draft | 0.2.0 | `docs/specifications/plugin-architecture.md` |
| `OMI-SPEC-310` | [Platform API](/docs/specifications/platform-api/) | Aktív | Draft | 0.2.0 | `docs/specifications/api.md` |
| `OMI-SPEC-311` | [Open Compute Interface](/docs/specifications/open-compute-interface/) | Aktív | Draft | 0.1.0 | `docs/specifications/open-compute-interface.md` |
| `OMI-SPEC-320` | [Fájlformátum](/docs/specifications/file-format/) | Aktív | Draft | 0.3.0 | `docs/specifications/file-format.md` |
| `OMI-SPEC-330` | [Konténerarchitektúra](/docs/specifications/container-architecture/) | Aktív | Draft | 0.2.0 | `docs/specifications/container-architecture.md` |
| `OMI-SPEC-340` | [Import- és exportmodell](/docs/specifications/import-export-model/) | Aktív | Draft | 0.8.0 | `docs/specifications/import-export-model.md` |
| `OMI-SPEC-350` | [Képesség- és megfelelőségi modell](/docs/specifications/capability-conformance-model/) | Aktív | Draft | 0.3.0 | `docs/specifications/capability-conformance-model.md` |
| `OMI-SPEC-360` | [Kutatási projektmodell](/docs/specifications/research-project-model/) | Aktív | Draft | 0.3.0 | `docs/specifications/research-project-model.md` |

Az Open Compute Interface a 0.1.0-s verzióval aktív tervezetté vált. A négy kompatibilitási profil és a hét séma közös specifikációazonosítót használ. A támogatásról szóló nyilatkozatban meg kell adni a pontos verziót vagy forráskód-revíziót.

A [december 20-i felülvizsgálat](/docs/specifications/open-compute-interface/#activation-review) a tervezet 39 pontját hat szerepkörhöz rendeli. Külön vizsgálja, hogyan kérdezheti le a kliens egy bizonytalan kimenetelű beküldés állapotát a dokumentum ismételt feltöltése nélkül. A [géppel olvasható táblázat](https://openmanuscript.org/examples/open-compute/role-map-1.json) az aktív tervezetek kapcsolódó követelményeit is feltünteti.

## 7. Függőségi regiszter

A függőségi lista a kanonikus specifikációs architektúrában elvárt közvetlen normatív függőségeket rögzíti. A tervezet ezeket a függőségeket a felülvizsgálatra jelölt állapot elérése előtt pontosíthatja.

| Azonosító | Közvetlen függőségek |
|---|---|
| `OMI-SPEC-000` | Nincs |
| `OMI-SPEC-100` | `OMI-SPEC-000`, `OMI-SPEC-120` |
| `OMI-SPEC-110` | `OMI-SPEC-000`, `OMI-SPEC-100`, `OMI-SPEC-120` |
| `OMI-SPEC-120` | `OMI-SPEC-000` |
| `OMI-SPEC-130` | `OMI-SPEC-100`, `OMI-SPEC-110`, `OMI-SPEC-120` |
| `OMI-SPEC-140` | `OMI-SPEC-000`, `OMI-SPEC-120` |
| `OMI-SPEC-150` | `OMI-SPEC-120`, `OMI-SPEC-140` |
| `OMI-SPEC-160` | `OMI-SPEC-100`, `OMI-SPEC-120`, `OMI-SPEC-140`, `OMI-SPEC-150` |
| `OMI-SPEC-170` | `OMI-SPEC-100`, `OMI-SPEC-110`, `OMI-SPEC-120`, `OMI-SPEC-140`, `OMI-SPEC-150`, `OMI-SPEC-160` |
| `OMI-SPEC-180` | `OMI-SPEC-000`, `OMI-SPEC-100`, `OMI-SPEC-110`, `OMI-SPEC-120`, `OMI-SPEC-130`, `OMI-SPEC-140` |
| `OMI-SPEC-190` | `OMI-SPEC-100`, `OMI-SPEC-120`, `OMI-SPEC-150`, `OMI-SPEC-160` |
| `OMI-SPEC-200` | `OMI-SPEC-110`, `OMI-SPEC-130`, `OMI-SPEC-150`, `OMI-SPEC-160`, `OMI-SPEC-190` |
| `OMI-SPEC-210` | `OMI-SPEC-110`, `OMI-SPEC-120`, `OMI-SPEC-220`, `OMI-SPEC-221` |
| `OMI-SPEC-220` | `OMI-SPEC-120`, `OMI-SPEC-140`, `OMI-SPEC-150` |
| `OMI-SPEC-221` | `OMI-SPEC-140`, `OMI-SPEC-210`, `OMI-SPEC-220` |
| `OMI-SPEC-225` | `OMI-SPEC-120`, `OMI-SPEC-220` |
| `OMI-SPEC-230` | `OMI-SPEC-100`, `OMI-SPEC-140`, `OMI-SPEC-180`, `OMI-SPEC-210`, `OMI-SPEC-240`, `OMI-SPEC-320` |
| `OMI-SPEC-240` | `OMI-SPEC-100`, `OMI-SPEC-140`, `OMI-SPEC-210` |
| `OMI-SPEC-300` | `OMI-SPEC-000`, `OMI-SPEC-350` |
| `OMI-SPEC-310` | `OMI-SPEC-100`, `OMI-SPEC-150`, `OMI-SPEC-190`, `OMI-SPEC-350` |
| `OMI-SPEC-311` | `OMI-SPEC-310`, `OMI-SPEC-350`, `OMI-SPEC-240`, `OMI-SPEC-230` |
| `OMI-SPEC-320` | `OMI-SPEC-100`, `OMI-SPEC-120`, `OMI-SPEC-140`, `OMI-SPEC-160`, `OMI-SPEC-180` |
| `OMI-SPEC-330` | `OMI-SPEC-320` |
| `OMI-SPEC-340` | `OMI-SPEC-100`, `OMI-SPEC-140`, `OMI-SPEC-180`, `OMI-SPEC-220`, `OMI-SPEC-320` |
| `OMI-SPEC-350` | `OMI-SPEC-000`, `OMI-SPEC-320`, `OMI-SPEC-340` |
| `OMI-SPEC-360` | `OMI-SPEC-120`, `OMI-SPEC-140`, `OMI-SPEC-160`, `OMI-SPEC-180`, `OMI-SPEC-320`, `OMI-SPEC-330` |

Egy adott kiadott verzió megvalósításakor a függőségeket **TILOS (MUST NOT)** kizárólag ebből a táblázatból levezetni. A kiadott változat megfelelőségét a pontos verziójú specifikáció és a szabványegyüttes manifestje határozza meg.

## 8. A korábbi azonosítók migrációja

### 8.1 A migráció oka

E regiszter előtt az OMI dokumentációja két, egymással összeegyeztethetetlen számozási megközelítést alkalmazott:

1. rövid, folyamatos számsorozatot, például `OMI-SPEC-001`–`OMI-SPEC-012`;
2. kategóriák szerinti sorozatot, például `OMI-SPEC-100`, `OMI-SPEC-110` és `OMI-SPEC-120`.

A rövid számsorozatban ütközések vannak:

- az `OMI-SPEC-003` azonosítót a horgonymodell és az annotációs modell egyaránt használta;
- az `OMI-SPEC-006` azonosítót a lektorálási modell és a bibliográfiai rekordmodell egyaránt használta;
- az `OMI-SPEC-007` azonosítót a publikálási modell, valamint a hivatkozási könyvtár és regiszter architektúrája egyaránt használta.

Az ütköző azonosító nem lehet állandó, mert nem jelöl egyetlen, egyértelmű specifikációt.

Ezért a kategóriák szerinti sorozat válik a kanonikus regiszterrendszerré. Ez már szerepel az OMI architektúratérképén és a kanonikus tudományos objektummodellben.

### 8.2 A korábbi álazonosítók táblázata

Az alábbi azonosítók történeti vagy ideiglenes álazonosítók. Új normatív hivatkozásokhoz használni őket **TILOS (MUST NOT)**.

| Korábbi vagy ideiglenes azonosító | Korábbi használat | Kanonikus azonosító | Migrációs művelet |
|---|---|---|---|
| `OMI-SPEC-001` | Dokumentummodell | `OMI-SPEC-100` | Az azonosító cseréje; ahol lehetséges, a korábbi URL megőrzése |
| `OMI-SPEC-002` | Korábban nem hivatalosan horgonymodellként hivatkozva | `OMI-SPEC-110` | A függőségi hivatkozások cseréje |
| `OMI-SPEC-003` | Horgonymodell | `OMI-SPEC-110` | Az azonosító cseréje |
| `OMI-SPEC-003` | Annotációs modell | `OMI-SPEC-130` | Az azonosító cseréje |
| `OMI-SPEC-004` | Metaadatmodell | `OMI-SPEC-140` | Az azonosító cseréje |
| `OMI-SPEC-005` | Idézési modell | `OMI-SPEC-210` | Az azonosító cseréje |
| `OMI-SPEC-006` | Lektorálási modell | `OMI-SPEC-200` | Az azonosító cseréje |
| `OMI-SPEC-006` | Bibliográfiai rekordmodell | `OMI-SPEC-220` | Az azonosító cseréje |
| `OMI-SPEC-007` | Publikálási modell | `OMI-SPEC-230` | Az azonosító cseréje |
| `OMI-SPEC-007` | Hivatkozási könyvtár és regiszter architektúrája | `OMI-SPEC-221` | Az azonosító cseréje |
| `OMI-SPEC-008` | Bővítményarchitektúra | `OMI-SPEC-300` | Az azonosító cseréje |
| `OMI-SPEC-009` | Korábbi tudományos objektummodell | `OMI-SPEC-120` | A tartalom egyesítése a kanonikus dokumentumban |
| `OMI-SPEC-010` | Platform API | `OMI-SPEC-310` | Az azonosító cseréje |
| `OMI-SPEC-011` | Fájlformátum | `OMI-SPEC-320` | Az azonosító cseréje |
| `OMI-SPEC-012` | Konténerarchitektúra | `OMI-SPEC-330` | Az azonosító cseréje |

A korábbi számokat soha nem védte elfogadott regiszter. Ezért nem nyilvántartott állandó azonosítók, és a rövid számsorozaton belül újból kiosztani őket **TILOS (MUST NOT)**.

### 8.3 Migrációs követelmények

A dokumentáció átszervezési szakaszában **KÖTELEZŐ (MUST)**:

- minden aktív specifikáció látható azonosítójának aktualizálása;
- a függőségi deklarációk és kereszthivatkozások aktualizálása;
- a párhuzamos tudományos objektummodell-dokumentumok egyesítése az `OMI-SPEC-120` alatt;
- ahol megvalósítható, átirányítás vagy migrációs tájékoztatás megőrzése a lecserélt nyilvános útvonalakhoz;
- annak elkerülése, hogy korábbi azonosító alternatív állandó azonosítóként jelenjen meg;
- a migráció rögzítése minden érintett dokumentum változástörténetében;
- a sémák, példák, manifestek és megfelelőségi állítások aktualizálása, amikor a nyilvántartott azonosítókat használni kezdik.

## 9. A kanonikus tudományos objektummodell

Az `OMI-SPEC-120` az alábbi helyen található tudományos objektummodellhez tartozik:

```text
docs/specifications/core/scholarly-object-model.md
```

A különálló dokumentum az alábbi helyen:

```text
docs/specifications/scholarly-object-model.md
```

a korábbi `OMI-SPEC-009` ideiglenes azonosítóhoz kapcsolódó másodpéldány.

Hasznos tartalmát felül kell vizsgálni, és egyesíteni kell a kanonikus `OMI-SPEC-120` dokumentummal. Az egyesítés után a korábbi útvonalnak második normatív specifikáció helyett átirányítássá vagy az áthelyezést, illetve felváltást egyértelműen jelző tájékoztatássá kell válnia.

## 10. A kanonikus útvonal szabályai

A kanonikus útvonal a repozitóriumban karbantartott forrásdokumentumot azonosítja.

A kanonikus útvonal változása nem módosítja a regisztrált azonosítót. Útvonalváltoztatáskor, ahol műszakilag megvalósítható, **KÖTELEZŐ (MUST)** biztosítani:

- HTTP-átirányítást a korábbi közzétett útvonalról;
- migrációs tájékoztatást a repozitóriumban;
- aktualizált belső hivatkozásokat;
- aktualizált regiszter-metaadatokat;
- a verziótörténet megőrzését.

A fájlútvonalat a specifikáció állandó identitásának tekinteni **TILOS (MUST NOT)**.

## 11. A címek szabályai

A regisztrált cím a specifikáció hivatalos, ember által olvasható megnevezése.

A címet szerkesztési céllal, kompatibilis módon **LEHET (MAY)** módosítani az azonosító változtatása nélkül, ha a hatókör és a normatív tárgy változatlan marad.

Ha egy javaslat olyan mértékben módosítja a tárgyat, hogy a meglévő hivatkozások félrevezetővé válnának, új azonosító szükséges.

A korábbi címeket **AJÁNLOTT (SHOULD)** álnevekként rögzíteni, ha nyilvános kiadásokban vagy külső hivatkozásokban szerepeltek.

## 12. Verzió- és életciklusmezők

Minden aktív specifikációnak **KÖTELEZŐ (MUST)** mindkettőt megadnia:

- a szemantikus verziószámot;
- az életciklusállapotot.

Példa:

```text
OMI-SPEC-210
Version: 0.2.0
Status: Draft
```

A verzió és az életciklusállapot egymástól független. A regiszternek az egyiket a másikból levezetnie **TILOS (MUST NOT)**.

Az állapotértékeket a specifikációk életciklusáról szóló dokumentum, a verzióemeléseket a verziókezelési szabályzat határozza meg.

## 13. Fenntartott specifikációk

A fenntartott bejegyzés architekturális szándékot jelez, de nem hoz létre normatív követelményeket.

Egy fenntartott specifikáció csak akkor válik aktívvá, ha:

1. létrejön a kanonikus dokumentum;
2. hatóköre megfelel a regisztrált címnek, vagy a regiszter jóváhagyott módosítása megváltoztatja a címet;
3. rendelkezésre állnak a kötelező metaadatok;
4. a dokumentum eléri legalább a Draft állapotot;
5. a regiszterbejegyzést felülvizsgálat keretében aktualizálják.

A megvalósításoknak fenntartott specifikációnak való megfelelést állítani **TILOS (MUST NOT)**.

## 14. Kiosztási eljárás

Új azonosítóra vonatkozó javaslat esetén **KÖTELEZŐ (MUST)** megadni:

- a javasolt címet;
- a probléma meghatározását és a hatókört;
- a javasolt számtartományt és azonosítót;
- a meglévő specifikációkhoz való viszonyt;
- a várható normatív függőségeket;
- annak indoklását, hogy a tárgy miért igényel önálló specifikációt;
- a javasolt szerkesztőt vagy karbantartót;
- a kezdeti életciklusállapotot;
- a várható sémákat, profilokat, regisztereket vagy tesztartefaktumokat.

Az azonosító kiosztása csak akkor **AJÁNLOTT (SHOULD)**, ha a hatókör kellően elkülönül ahhoz, hogy tartósan stabil maradjon.

Az azonosítót a teljes tervezet elkészülte előtt is **LEHET (MAY)** fenntartani, ha a korai kiosztás megelőzi az ütközéseket vagy összehangolja a párhuzamos munkát.

## 15. Az egyoldalú kiosztás tilalma

A szerzőknek új normatív `OMI-SPEC-NNN` azonosítót pusztán annak dokumentumcímbe vagy fájlnévbe írásával létrehozni **TILOS (MUST NOT)**.

Az új azonosító csak akkor válik hivatalossá, ha az elfogadott hozzájárulási és felülvizsgálati eljárás révén bekerül ebbe a regiszterbe.

Az ágakban, hibajegyekben, példákban vagy kísérleti dokumentumokban megjelenő nem regisztrált számoknak nincs állandó státuszuk.

## 16. Az azonosítók állandósága

A nyilvántartásba vétel után az azonosítónak **KÖTELEZŐ (MUST)** ugyanahhoz a fogalmi specifikációs fejlődési vonalhoz tartoznia.

Az azonosítót megváltoztatni **TILOS (MUST NOT)** a következők miatt:

- címjavítás;
- fájl áthelyezése;
- az oldalsáv átszervezése;
- fordítás;
- minor vagy patch verzió;
- új szerkesztő;
- elavulttá nyilvánítás;
- felváltás;
- visszavonás.

A visszavont vagy felváltott azonosító véglegesen fenntartott marad.

## 17. Specifikációk szétválasztása és egyesítése

### 17.1 Szétválasztás

Ha egy specifikáció önállóan verziózott specifikációkra válik szét:

- az eredeti azonosító a fő, tovább élő fejlődési vonalnál marad, vagy felváltott állapotba kerül;
- minden új, önálló specifikáció új azonosítót kap;
- a regiszter rögzíti a kapcsolatot;
- a migrációs útmutató megjelöli, mely követelmények kerültek át.

### 17.2 Egyesítés

Több specifikáció egyesítésekor:

- az egyik azonosító továbbra is használható **(MAY)**, ha fogalmi fejlődési vonala egyértelműen meghatározó;
- a többi azonosító felváltott állapotba kerül;
- új azonosító kiosztása **AJÁNLOTT (SHOULD)**, ha egyik meglévő azonosító sem fedi pontosan az egyesített hatókört;
- a felváltott azonosítókat újra felhasználni **TILOS (MUST NOT)**.

## 18. Az elavulás és felváltás nyilvántartása

Egy elavult vagy felváltott regiszterbejegyzésben **KÖTELEZŐ (MUST)** rögzíteni:

- az érintett verziókat;
- a hatálybalépés dátumát vagy kiadását;
- az utódspecifikáció azonosítóját, ha létezik;
- a migrációs útmutatást;
- a támogatási és archiválási állapotot.

A kanonikus oldalnak **KÖTELEZŐ (MUST)** elérhetőnek maradnia, vagy egy archiválási tájékoztató oldalra kell vezetnie.

## 19. A sémák, profilok és regiszterek kapcsolata

Az OMI-specifikációazonosító egy szöveges specifikációt azonosít. Nem azonosít automatikusan:

- JSON-sémát;
- publikációs profilt;
- ellenőrzött szókészlet regiszterét;
- példakorpuszt;
- megfelelőségi tesztcsomagot;
- szoftveres megvalósítást.

Ezek az artefaktumok az alkalmazandó OMI-irányítási szabályok alapján saját azonosítókat vagy verziózott neveket igényelnek.

A regiszterbejegyzésben **AJÁNLOTT (SHOULD)** az ilyen artefaktumokra hivatkozni, ha léteznek.

A Stúdió 1.0.0 az alábbi kísérleti profilokat használja. A profilok megtartják saját verzióikat, az alapformátum változatlan marad.

- ADR-040: [`visual.imageEditing` v1](/schemas/studio-image-authoring-1.schema.json)
- ADR-040: [`visual.imageEditing` v2](/schemas/studio-image-authoring-2.schema.json) (2026-12-16)
- ADR-040: [`visual.imageEditing` v3](/schemas/studio-image-authoring-3.schema.json) (2026-12-17)
- SPEC-350: [`case-coverage-review/0.2.0`](https://openmanuscript.org/schemas/module-assessment-scope-1.schema.json) · [JSON](https://openmanuscript.org/examples/module-assessment/scope-1.json)
- SPEC-360: [`org.omi.mechanics/1`](https://openmanuscript.org/examples/research-project/mechanics-1.json)
- [`studio-latex-authoring/1`](https://openmanuscript.org/schemas/studio-latex-authoring-1.schema.json) · [JSON](https://openmanuscript.org/examples/studio-latex-authoring/1.json)
- [`studio-latex-authoring/2`](https://openmanuscript.org/schemas/studio-latex-authoring-2.schema.json) · [JSON](https://openmanuscript.org/examples/studio-latex-authoring/2.json)
- ADR-043: [`studio-code-authoring/1`](https://openmanuscript.org/schemas/studio-code-authoring-1.schema.json) · [JSON](https://openmanuscript.org/examples/studio-code-authoring/1.json)
- ADR-041: [`omi-jats-images/1`](https://openmanuscript.org/schemas/omi-jats-images-1.schema.json) · [JSON](https://openmanuscript.org/examples/omi-jats-images-1.json)
- ADR-041: [`omi-svg-static/1`](https://openmanuscript.org/profiles/omi-svg-static-v1.json) · [SVG tests](https://openmanuscript.org/examples/omi-svg-static-v1.json)

## 20. Megvalósítási állapot

A [Stúdió változásai](https://openmanuscript.org/hu/docs/governance/implementation-status-matrix/#studio-changes) specifikációnként és commitonként is áttekinthetők.

A regiszter a specifikáció identitását és érettségét rögzíti, nem a megvalósítás megfelelőségét.

A bizonyítékokon alapuló [OMI megvalósítási állapotmátrix](https://openmanuscript.org/hu/docs/governance/implementation-status-matrix/) minden regisztrált azonosítóhoz nyilvántartja a megvalósítással, sémákkal, tesztállományokkal, validátorokkal, teszteléssel és független megvalósításokkal kapcsolatos bizonyítékokat.

Az Open Manuscript Studio hasonló nevű kódjának puszta létezése nem elegendő bizonyíték a specifikációnak való megfelelésre.

## 21. Hivatalos fordítások

A hivatalos fordítások az angol forrással azonos regisztrált azonosítót használják.

Példa:

```text
OMI-SPEC-210 — Citation Model
English source version: 0.2.0
Hungarian translation revision: hu-1
```

A fordításnak eltérő `OMI-SPEC` számot adni **TILOS (MUST NOT)**.

A fordítás metaadatainak azonosítaniuk kell a pontos normatív forrásverziót és a szinkronizációs állapotot.

## 22. Hivatkozás a regisztrált specifikációkra

Normatív hivatkozásban első előforduláskor az azonosító és a cím együttes használata **AJÁNLOTT (SHOULD)**:

```text
OMI-SPEC-210, Citation Model
```

A későbbi hivatkozásokban az azonosító önmagában is használható **(MAY)**, ha egyértelmű.

Egy meghatározott megfelelőségi célra történő hivatkozásnak **KÖTELEZŐ (MUST)** tartalmaznia a verziót:

```text
OMI-SPEC-210 version 0.2.0
```

Az érintett dokumentum migrációját követően a korábbi álazonosító használata **TILOS (MUST NOT)**.

## 23. Géppel olvasható regiszter

Egy jövőbeli géppel olvasható regisztert **AJÁNLOTT (SHOULD)** e dokumentumból előállítani, vagy e dokumentum alapján validálni.

Egy rekord várhatóan az alábbiakkal egyenértékű mezőket tartalmazza:

```yaml
identifier: OMI-SPEC-210
title: Citation Model
allocation: active
status: draft
version: 0.2.0
canonicalPath: docs/specifications/citation-model.md
category: scholarly-references
dependsOn:
  - OMI-SPEC-110
  - OMI-SPEC-120
  - OMI-SPEC-220
  - OMI-SPEC-221
legacyAliases:
  - OMI-SPEC-005
implementationStatus: see-implementation-matrix
```

A géppel olvasható változatnak észrevétlenül eltérnie a felülvizsgált regisztertől **TILOS (MUST NOT)**. Az automatizált validációnak idővel ellenőriznie kell:

- az azonosítók egyediségét;
- a kanonikus útvonalak egyediségét;
- a függőségek létezését;
- a függőségi ciklusok hiányát ott, ahol a ciklusok tiltottak;
- az életciklusértékek érvényességét;
- a szemantikus verziók érvényességét;
- a korábbi álazonosítók ütközéseit;
- a specifikációk fejléc-metaadataival való összhangot.

## 24. Az OMI-SPEC névterén kívüli irányítási dokumentumok

Az alábbi dokumentumok a szabványegyüttest szabályozzák, de maguk nem kapnak `OMI-SPEC` azonosítót:

| Dokumentum | Kanonikus útvonal |
|---|---|
| Az Open Manuscript Initiative alapokmánya | `docs/governance/charter.md` |
| Ütemterv az OMI 1.0-hoz | `docs/governance/roadmap-to-omi-1.0.md` |
| OMI architekturális audit | `docs/governance/architecture-audit.md` |
| A specifikációk életciklusa | `docs/governance/specification-lifecycle.md` |
| Verziókezelési szabályzat | `docs/governance/versioning-policy.md` |
| Specifikációs stílusútmutató | `docs/governance/style-guide.md` |
| Terminológia és meghatározások | `docs/governance/terminology.md` |
| Specifikációs regiszter | `docs/governance/specification-registry.md` |
| Specifikációs sablon | `docs/governance/specification-template.md` |
| Megvalósítási állapotmátrix | `docs/governance/implementation-status-matrix.md` |

Ezek az irányítási dokumentumok tartalmazhatnak normatív projektkövetelményeket anélkül, hogy a megvalósítóknak szóló adatmodell-specifikációkká válnának.

## 25. A kezdeti migráció sorrendje

E regiszter elfogadását követően a migráció ajánlott sorrendje:

1. valamennyi aktív specifikáció címének és metaadatainak aktualizálása a regisztrált azonosítók szerint;
2. a két tudományos objektummodell-dokumentum egyesítése az `OMI-SPEC-120` alatt;
3. a függőségi deklarációk és belső hivatkozások aktualizálása;
4. a Docusaurus oldalsáv átszervezése a regisztrált architektúra szerint;
5. a még fenntartott alapvető specifikációk létrehozása függőségi sorrendben;
6. a géppel olvasható regiszter validációjának bevezetése;
7. a megvalósítási állapotmátrix karbantartása;
8. a sémák, példák és megfelelőségi tesztek pontos specifikációverziókhoz kötése.

## 26. Változáskezelés

A regiszter módosításainak besorolása a következő.

### Javító változás (Patch)

- elírás javítása egy útvonalban;
- nem normatív megfogalmazás javítása;
- már jóváhagyott állapot vagy verzió szinkronizálása;
- hibás hivatkozás javítása.

### Kisebb változás (Minor)

- új azonosító fenntartása;
- fenntartott bejegyzés aktiválása;
- dokumentált álnév hozzáadása;
- választható regiszter-metaadat hozzáadása;
- kompatibilis címpontosítás rögzítése.

### Jelentős változás (Major)

- a kiosztási architektúra módosítása;
- regisztrált azonosító újbóli hozzárendelése;
- az azonosítók állandósági szabályainak megváltoztatása;
- a regiszterrekordok jelentésének inkompatibilis módosítása.

Már regisztrált azonosító újbóli hozzárendelése még a regiszter major verzióváltásával is tilos. A fogalmi felváltáshoz új azonosító és a felváltás nyilvántartása szükséges.

## 27. Az elfogadás hatásai

E regiszter elfogadásának közvetlen következményei:

- a kategóriák szerinti háromjegyű azonosítók kanonikussá válnak;
- a rövid, folyamatos azonosítók korábbi ideiglenes álazonosítókká válnak;
- az azonosítóütközések a többértelmű számok újbóli használata nélkül oldódnak fel;
- a `docs/specifications/core/scholarly-object-model.md` az `OMI-SPEC-120` kanonikus forrásává válik;
- a tervezett specifikációk védett, fenntartott azonosítókat kapnak;
- a jövőbeli specifikációk létrehozásakor figyelembe kell venni és aktualizálni kell ezt a regisztert.

Az elfogadás önmagában egyetlen specifikáció életciklusállapotát sem módosítja stabilra, és nem jelent megvalósítási megfelelőségi állítást.

## 28. Változástörténet

| Verzió | Dátum | Összefoglaló |
|---|---|---|
| 0.19.1 | 2026-12-28 | A Stúdió 1.0.0 vizsgálata és a két kísérleti LaTeX-profil hivatkozásai. A tervezetek verziója és életciklusállapota változatlan. |
| 0.19.0 | 2026-12-20 | Az OMI-SPEC-311 aktív tervezetté vált 0.1.0-s verzióval és 39 követelményazonosítóval. |
| 0.18.0 | 2026-12-20 | A SPEC-350 és a SPEC-360 0.3.0-s tervezetének bejegyzése. A SPEC-311 azonosító továbbra is fenntartott, állapota feltáró. |
| 0.17.0 | 2026-12-14 | Az OMI-SPEC-311, Open Compute Interface azonosító fenntartása Exploratory állapottal és informatív foglalási oldallal; normatív Draft aktiválása és a meglévő specifikációverziók módosítása nélkül. |
| 0.16.0 | 2026-12-14 | A SPEC-230 és SPEC-240 0.4.0-s tervezetének nyilvántartásba vétele. |
| 0.15.0 | 2026-12-09 | A publikációs modell 0.3.0-s tervezete rögzíti az ismételt PDF-átadás nyugtáinak ellenőrzését. |
| 0.14.0 | 2026-12-09 | A fordítási modell 0.3.0-s tervezete rögzíti a több célbekezdés sorrendjét és közös jóváhagyását. |
| 0.13.0 | 2026-12-08 | Az Alapelvek 0.3.0 tervezete két követelménnyel pontosítja a szerkesztői döntések alkalmazását. |
| 0.12.0 | 2026-12-08 | A SPEC-240 0.3.0-s tervezete rögzíti a kész PDF oldalhatárainak vizsgálatát. |
| 0.11.0 | 2026-12-08 | A SPEC-350 és SPEC-360 0.2.0 tervezete rögzíti a tesztlefedettség és a kutatási projektfájlok sértetlenségének ellenőrzését. |
| 0.10.0 | 2026-12-01 | Az OMI-SPEC-340 Draft 0.8.0 rögzítése a kanonikus adatcsere-architektúra kísérleti szerződéseinek beépítése után (#331–#343). A meglévő szerződésrevíziók és a Draft állapot változatlanok. |
| 0.9.0 | 2026-12-01 | Az OMI-SPEC-340 Draft 0.7.0 rögzítése az integrált dokumentum- és vizuális adatcsere-referenciaprofilok beépítése után (#297–#329). Nincs életciklus-előrelépés vagy séma- és profilazonosító-változás. |
| 0.8.0 | 2026-12-01 | Az OMI-SPEC-340 Draft 0.6.0 rögzítése a beépített bibliográfiai és hivatkozási referenciabizonyítékok alapján (#273–#295). Nincs életciklus-előrelépés vagy séma- és profilazonosító-változás. |
| 0.7.0 | 2026-11-30 | Az OMI-SPEC-340 Draft 0.5.0 rögzítése a beépített referencia-konverziós bizonyítékok alapján (#233–#271). Nincs életciklus-előrelépés vagy séma- és profilazonosító-változás. |
| 0.6.0 | 2026-11-30 | Az aktuális tervezetverziók és a lokalizált regisztertáblázatok egyeztetése; az OMI-SPEC-340 a beépített natív ellenőrzőeszközök után 0.4.0-ra lép. Nincs életciklus-előrelépés. |
| 0.5.0 | 2026-10-31 | A sablon szerinti, teljes alapmodell-tervezetverziók és korlátozott felülvizsgálati bizonyítékok közzététele; a forrásmodell verziójának és függőségi bejegyzésének javítása. Nincs életciklus-előrelépés. |
| 0.4.3 | 2026-10-31 | Az `OMI-SPEC-340` import- és exportmodell, valamint az `OMI-SPEC-350` képesség- és megfelelőségi modell aktiválása Draft 0.1.0 állapotban; a kanonikus leképezési és jelentéssémák, tesztcsomagok és független bizonyítékok továbbra is nyitott feladatok. |
| 0.4.2 | 2026-10-31 | Az `OMI-SPEC-190` együttműködési és jogosultsági modell aktiválása Draft 0.1.0 állapotban; a normatív jogosultságadási, munkamenet-, meghívási, titkossági, auditálási és föderációs követelményekhez még szükségesek a kanonikus sémák és tesztállományok. |
| 0.4.0 | 2026-09-09 | Az `OMI-SPEC-240` megjelenítési és publikációs profilmodell aktiválása Draft 0.1.0 verzióban. |
| 0.3.1 | 2026-09-05 | Az `OMI-SPEC-320` fájlformátum Draft 0.2.0-ra emelése a sablon szerinti teljes átdolgozás, valamint az első kanonikus kéziratséma és tesztállományok közzététele után. |
| 0.3.0 | 2026-08-06 | Az `OMI-SPEC-160` verzió- és változásmodell aktiválása Draft 0.1.0 verzióban. |
| 0.2.0 | 2026-08-06 | Az `OMI-SPEC-150` azonosítási és közreműködői modell aktiválása Draft 0.1.0 verzióban; hivatkozás a megvalósítási mátrixra és az irányítási dokumentumok nyilvántartásának frissítése. |
| 0.1.0 | 2026-08-06 | A kanonikus OMI-specifikációazonosító-architektúra és a kezdeti regiszter létrehozása. |

## 29. Összefoglalás

Az OMI specifikációs regisztere egységes, tartós azonosítási rendszert biztosít a teljes szabványegyüttes számára.

Megőrzi az OMI architektúratérképén már alkalmazott kategóriaalapú architektúrát, feloldja az ütköző ideiglenes azonosítókat, azonosítókat tart fenn a hiányzó modellek számára, megvédi az azonosítókat az újbóli felhasználástól, és megteremti a megbízható kereszthivatkozások, sémák, kiadások, fordítások és megfelelőségi állítások alapját.
