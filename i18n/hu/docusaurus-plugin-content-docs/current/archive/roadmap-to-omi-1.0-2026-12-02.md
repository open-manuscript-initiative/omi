---
id: roadmap-to-omi-1.0-2026-12-02
title: "Útiterv az OMI 1.0-hoz"
sidebar_position: 2
description: "Az OMI 1.0 programja, a referencia-megvalósítás készültsége és a hátralévő szabványosítási feladatok."
archived: true
archived_date: "2026-12-02"
---

# Útiterv az OMI 1.0-hoz

**2026. december 2. — RC7:** Az RC7 forrásverzió előkészítése (#1150) tartalmazza a beolvadt #1148/#1149 fejlesztéseket. A #1149 mind a nyolc workflow-ja sikeres; az RC7 pontos buildjének ellenőrzése, telepítése és kiadási elfogadása még hátravan. Utoljára igazolt webes RC6, közvetlen Android APK RC2; a nyilvános asztali beta.13 és az áruházi csatornák külön kezelendők.

A normál natív mentés ellenőrzi a korábban megfigyelt fájl SHA-256 kivonatát és a visszaolvasott UTF-8 tartalmat. Saját eszközön a munkafájl felülírása előtt megvárja a meglévő IndexedDB helyreállítási ellenőrzőpontját. A külön biztonságos új példány támogatott Linux-fájlrendszereken, Windows NTFS-en és macOS APFS/HFS+ köteteken felülírás nélkül jön létre. Androidon és iOS-en ellenőrzött dokumentumszolgáltatói példány készül, nem atomi mentés. A meglévő fájl atomi cseréje, a teljes ACL-megőrzés, a felhőszolgáltatók tartós szinkronizálása, a hosszú dokumentumok mérése és az áramszünet elleni védelem még nem igazolt. Nem stabil kiadás és nem változik a specifikációk státusza. OMI-SPEC-320@0.3.0 változatlan. A nyilvános kiadás előtt pontos SHA-hoz kötött bizonyíték, 14 manuális elfogadási bizonylat és tulajdonosi Go/No-Go szükséges.

[RC7](/docs/studio/releases/1.0.0-rc.7) · [#1150](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1150) · [#1148](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1148) · [#1149](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1149) · [CI](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/46802873221)

**Frissítve: 2026. november 29. · Tájékoztató magyar összefoglaló.** A [teljes, irányadó angol útiterv](https://openmanuscript.org/docs/governance/roadmap-to-omi-1.0/) tartalmazza az összes normatív hivatkozást, modellt és kilépési kritériumot. A tervezési dokumentum státusza Draft (0.5.1); nem stabil szabvány.

## 1. Cél és stratégiai irány

Az OMI implementációfüggetlen, nyílt szemantikus szabványt épít a tudományos kéziratok létrehozásához, lektorálásához, publikálásához, adatcseréjéhez és megőrzéséhez. A Studio referencia-megvalósítás: a funkciók megléte nem egyenlő a specifikációk formális megfelelőségével. Az azonosítók és életciklusok irányadó forrása a [specifikációs nyilvántartás](https://openmanuscript.org/docs/governance/specification-registry/).

## 2. Aktuális megvalósítási állapot

A webes Stúdió RC6-os telepítése (#1121) sikeres. A forrásba a #1122 is beolvadt; éles telepítése és a hosszú dokumentumok elfogadása még nem igazolt. Az utoljára igazolt közvetlen Android APK RC2; az asztali és áruházi csatornák külön kezelendők.

| Terület | Állapot |
| --- | --- |
| Irányítás, azonosítók és dokumentáció | Alapok nagyrészt elkészültek; folyamatos karbantartás |
| Szemantikus dokumentum- és objektummodell | Draft; további követelményhez kötött bizonyítékok és sémák |
| Lektorálás, fordítás, együttműködés | Működő referenciafunkciók; formális megfelelőség és független tesztek nyitottak |
| OJS | 1.13.0.0 forrásverzió, támogatott körben további éles elfogadás |
| OMP | 1.8.0.0 forrásverzió, Preview |
| Kiadványszerkesztés és nyomda | PDF/X célkimenet, ICC, festékkezelés, nyomdai jelek, előnézet; rövid dokumentum élesben igazolt |
| OMI-SPEC-320 | 0.3.0, Draft; 14 fixture, teljes lefedettség és független bizonyíték nyitott |
| Független implementáció | Még nem igazolt |

### Szerkesztőségi szerepek és nyomdai előállítás

ICC-alapú PDF/X-4 és PDF/X-1a célformátum, festékek, vágó-, passzer- és kifutójelek, CMYK- és szürkeminták, hajtásjelek, AM/FM/hibrid RIP-munkalap. Nyolcoldalas PDF/X-4 és jelei élesben igazoltak; a hosszú dokumentumok és a független PDF/X-validálás még nyitottak.

### Szerkesztőségi munkafolyamat

OJS/OMP szerepkörhöz kötött visszaadás, lezárt lektorálás, fordítási nyelvek elkülönítése, lokalizált metaadatok és munkakimutatások, kötegelt szerzőiadat-mentés és védett OMP-kötetazonosság. Forrásverzió: OJS 1.13.0.0, OMP 1.8.0.0 (Preview).

### Reszponzív munkaterek

Egységes menü a profillal és nyelvválasztóval, kompakt eszköztár, mobilon könnyített, csak olvasható kiadványnézet, kevesebb ismételt tördelési mérés és előmelegített gyorsítótárak. A hosszú dokumentumok és eszközök teljesítményvizsgálata folytatódik.

## 3. Programfázisok

| Fázis | Státusz és következő feladat |
| --- | --- |
| 1. Dokumentációs audit | Elkészült |
| 2. Irányítási alapok | Nagyrészt elkészült; jóváhagyási szabályok |
| 3. Szerkezeti refaktorálás | Nagyrészt elkészült; azonosítók, hivatkozások és státuszok ellenőrzése |
| 4. Alapmodellek | Verziók, állapot, horgonyok, validálás és követelményleképezés |
| 5. Munkafolyamat, jogosultság, többnyelvűség | OMI-SPEC-170/190, anonim lektorálás, visszavonás és audit sémák |
| 6. Bibliográfia | Hordozható rekordok és személyes könyvtár, proveniencia és deduplikálás |
| 7. Validálás, renderelés, profilok | OMI-SPEC-180 Draft, közös jelentésséma, független ellenőrzés |
| 8. Sémák és példák | OMI-SPEC-320 kezdeti korpusz, további modellek és migráció |
| 9. Import/export | OMI-SPEC-340 Draft, veszteségjelentés, round-trip és formátumtérképek |
| 10. Integrációk | OJS/OMP kompatibilitás, verzióegyeztetés, helyreállítás, szolgáltatói határok |
| 11. Megfelelőség | OMI-SPEC-350 Draft, verziózott és követelményszintű tesztek |
| 12. Független megvalósítás és nyilvános review | Tervezett; külső implementáló és interoperabilitási bizonyíték |
| 13. OMI 1.0 | Tervezett; formális Stable-jóváhagyás és reprodukálható csomag |
| 14. Hivatalos fordítások | A normatív angol szöveg stabilizálása után |

## 4. Közvetlen prioritások az 1.0 előtt

- Teljes folyóiratszám és monográfia nyomdai elfogadása, Ghostscript-hibák és nagy dokumentumok erőforrásmérése, korlátozott aszinkron feldolgozás, előrehaladás és megszakítás.
- Független PDF/X-ellenőrzés, festékterhelés (TAC), képfelbontás, túltöltés és kifutók nyomdai ellenőrzése; a RIP-raszterezés nem a PDF része.
- OJS/OMP szerepkörök, fordítási nyelvek, munkakimutatások, metaadatok és publikációs visszaadás éles, verzióhoz kötött elfogadása. Az OMP Preview marad.
- Hosszú dokumentumok és tényleges mobil/asztali készülékek stabilitása, aláírt csomagok és áruházi kiadások külön ellenőrzése.
- OMI-SPEC-170/180/190/200/320/340/350 követelmények, sémák, fixture-ök, független tesztelés, nyilvános review és formális jóváhagyás. A további normatív prioritásokat a teljes angol útiterv rögzíti.

## 5. Kiadási feltételek

Az OMI 1.0 Stable nem jelenthető ki pusztán a Studio funkciói vagy a zöld CI alapján. Szükséges a meghatározott specifikációs kör, állandó azonosítók, gépi sémák, verziózási és kompatibilitási szabályok, validálási és jogosultsági szemantika, normatív adatcsere, futtatható megfelelőségi tesztek, független interoperabilitás, nyilvános felülvizsgálat, reprodukálható kiadás és fenntartási irányítás. A Studio éles elfogadása külön, párhuzamos feladat.

[Studio állapot](/docs/governance/studio-implementation-status) · [RC6 fejlesztések](/docs/studio/updates/2026-11-29) · [Alapmodellek készültsége](/docs/governance/core-model-readiness) · [Megfelelőségi mátrix](/docs/governance/implementation-status-matrix)
