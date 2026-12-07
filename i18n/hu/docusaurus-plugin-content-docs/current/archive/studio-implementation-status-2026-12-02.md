---
id: studio-implementation-status-2026-12-02
title: "Open Manuscript Studio — aktuális megvalósítási állapot"
sidebar_label: "A Stúdió aktuális állapota"
archived: true
archived_date: "2026-12-02"
---

# Open Manuscript Studio — aktuális megvalósítási állapot

**2026. december 2. — RC7:** Az RC7 forrásverzió előkészítése (#1150) tartalmazza a beolvadt #1148/#1149 fejlesztéseket. A #1149 mind a nyolc workflow-ja sikeres; az RC7 pontos buildjének ellenőrzése, telepítése és kiadási elfogadása még hátravan. Utoljára igazolt webes RC6, közvetlen Android APK RC2; a nyilvános asztali beta.13 és az áruházi csatornák külön kezelendők.

A normál natív mentés ellenőrzi a korábban megfigyelt fájl SHA-256 kivonatát és a visszaolvasott UTF-8 tartalmat. Saját eszközön a munkafájl felülírása előtt megvárja a meglévő IndexedDB helyreállítási ellenőrzőpontját. A külön biztonságos új példány támogatott Linux-fájlrendszereken, Windows NTFS-en és macOS APFS/HFS+ köteteken felülírás nélkül jön létre. Androidon és iOS-en ellenőrzött dokumentumszolgáltatói példány készül, nem atomi mentés. A meglévő fájl atomi cseréje, a teljes ACL-megőrzés, a felhőszolgáltatók tartós szinkronizálása, a hosszú dokumentumok mérése és az áramszünet elleni védelem még nem igazolt. Nem stabil kiadás és nem változik a specifikációk státusza. OMI-SPEC-320@0.3.0 változatlan. A nyilvános kiadás előtt pontos SHA-hoz kötött bizonyíték, 14 manuális elfogadási bizonylat és tulajdonosi Go/No-Go szükséges.

[RC7](/docs/studio/releases/1.0.0-rc.7) · [#1150](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1150) · [#1148](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1148) · [#1149](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1149) · [CI](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/46802873221)

**Frissítve: 2026. november 29.** A webes Stúdió RC6-os telepítése (#1121) sikeres. A forrásba a #1122 is beolvadt; éles telepítése és a hosszú dokumentumok elfogadása még nem igazolt. Az utoljára igazolt közvetlen Android APK RC2; az asztali és áruházi csatornák külön kezelendők. [Fejlesztési beszámoló](/docs/studio/updates/2026-11-29) · [RC6](/docs/studio/releases/1.0.0-rc.6) · [Studio #1121](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1121) · [Studio #1122](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1122) · [Deployment evidence](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/46286851711)

**Korábbi frissítés: 2026. november 25.** A beolvasztott formázási, Word-kompatibilitási, jegyzetbeszúrási és előnézeti, valamint adaptív memóriakezelési fejlesztéseket a [november 25-i beszámoló](/docs/studio/updates/2026-11-25) ismerteti. Az [RC4 előkészítése](/docs/studio/releases/1.0.0-rc.4) külön kezelendő az igazolt telepítéstől.

**Frissítve: 2026. november 20.** A webes Stúdió és az aláírt Android APK-jelölt verziója **1.0.0-rc.2**. A mai forráshoz tartozó CI/CD, CodeQL, Readiness, PKP-integráció és natív build sikeres; a webes éles telepítés befejeződött. [Pontos forrás, futások és letöltések](/docs/studio/releases/1.0.0-rc.2).

| Terület | Aktuális állapot |
| --- | --- |
| Állandó közvetlen asztali letöltések | 0.3.0-beta.13; az RC2-jelöltek külön Actions-csomagok |
| Windows csomagazonosság | MSI/Store MSIX: 1.0.1.0; az utoljára külön igazolt Store-verzió 1.0.0.0 (november 10.) |
| Linux és macOS | Natív Preview; a Linux örökölt GLib-ügye külön követett |
| iOS/iPadOS | Kísérleti, 1.0.0 / build 27; nyilvános áruházi terjesztés ebből nem következik |
| OJS / OMP bővítmény | OJS 1.13.0.0; OMP 1.8.0.0 (Preview), forrásverziók, éles telepítés külön igazolandó |
| Kéziratformátum | OMI-SPEC-320@0.3.0, változatlan |

## Novemberi fejlesztések

- **Kiadványszerkesztő:** elkülönül a szerzői munkatértől; kötetekhez és folyóiratszámokhoz újrafelhasználható sablonok, együtt megadható ISBN/ISSN/DOI, teljes külső és belső borítóív, szerkeszthető szöveg-/képkeretek, mm/pica/pont és papíradatokból számított gerinc. [Útmutató](/docs/studio/publication-editor).
- **Jegyzetek:** közvetlen formázott szerkesztés a dokumentum alatt, közös és rögzíthető Aa-panel, Word/ODT/OJS-forrásformázás megőrzése, nyomtatott és HTML-előnézet, számozatlan szövegközi/lapszéli vagy számozott kezelés, csillagos finanszírozási jegyzet. [Útmutató](/docs/studio/notes-and-formatting).
- **Kutatási projektek:** közös családfa és kapcsolati háló, GEDCOM/GEXF/GraphML-import, hordozható projektfájl, megnyitott modulban felhőfájl-szinkron és ütközéskezelés, forrásjóváhagyással beszúrt ábrák. [Útmutató](/docs/studio/research-projects).
- **OJS és szerkesztőség:** nyelvenként kiválasztott metaadategyeztetés, kiadói HTML/PDF előkészítése és átadása meglévő OJS Production-beküldéshez. Az OJS irányítja a munkafolyamatot; az átadás nem publikál. A Stúdió saját hitelesített kiadványainál külön szöveggondozási és korrektúra-jóváhagyási szakaszok működnek Preview állapotban.
- **Felület és adatkezelés:** egységes feladatcsempék asztalon és mobilon, Android–mobilweb igazítás, a privát és közös tudományos adatokat megkülönböztető fióktörlési tájékoztatás.

## Közös szerkesztés és korlátok

A Yjs-alapú élő közös szerkesztés elfogadott meghívás után, szerveroldali jogosultságkezeléssel működik. A funkció megléte nem teljes OMI-SPEC-190 megfelelőségi tanúsítás. A kutatási projektfájl szinkronja ettől külön mechanizmus, nem közös szerveradatbázis és nem egyidejű gráfszerkesztés.

A sikeres CI és a build nem helyettesíti a készülékes elfogadást, nyomdai próbát vagy áruházi terjesztés ellenőrzését. A stabil 1.0 jóváhagyása és a specifikációk érettsége külön kérdés; az új funkciók nem emelik automatikusan magasabb szintre a Draft modelleket.

Lásd a [november 20-i összefoglalót](/docs/studio/updates/2026-11-20) és a [megfelelőségi állapotmátrixot](/docs/governance/implementation-status-matrix).

## Aktuális forrásállapot – 2026. november 27.

Az RC5 beolvadt: teljes tervezett OJS-lapszám importja, tanulmányonkénti szerzőkezelés, többnyelvű címnegyed-shortcode-ok és tanulmányfüggő futó fejlécek. A Stúdió #1090 és #1091, illetve az OJS-plugin #52 és #53 beolvadt. Az OJS main ág verziója 1.9.2.0; az ugyanilyen verziószámú korábbi csomagból a #53 hiányozhat. A csomag eredete és az éles munkafolyamat ellenőrzendő.

November 27-i korábbi hivatkozások: web/Android 1.0.0-rc.2, asztali 0.3.0-beta.13, Store 1.0.0.0; korábbi OJS v1.8.7 és OMP v1.5.1. Nem most ellenőrzött éles verziók.

[Studio #1091](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1091) · [OJS #53](https://github.com/open-manuscript-initiative/omi-ojs-plugin/pull/53) · [RC5 #1089](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1089) · [Update](/docs/studio/updates/2026-11-27)

## November 29. — RC6 nyomdai és szerkesztőségi elfogadás

- **Szerkesztőségi szerepek és nyomdai előállítás:** ICC-alapú PDF/X-4 és PDF/X-1a célformátum, festékek, vágó-, passzer- és kifutójelek, CMYK- és szürkeminták, hajtásjelek, AM/FM/hibrid RIP-munkalap. Nyolcoldalas PDF/X-4 és jelei élesben igazoltak; a hosszú dokumentumok és a független PDF/X-validálás még nyitottak.
- **Szerkesztőségi munkafolyamat:** OJS/OMP szerepkörhöz kötött visszaadás, lezárt lektorálás, fordítási nyelvek elkülönítése, lokalizált metaadatok és munkakimutatások, kötegelt szerzőiadat-mentés és védett OMP-kötetazonosság. Forrásverzió: OJS 1.13.0.0, OMP 1.8.0.0 (Preview).
- **Reszponzív munkaterek:** Egységes menü a profillal és nyelvválasztóval, kompakt eszköztár, mobilon könnyített, csak olvasható kiadványnézet, kevesebb ismételt tördelési mérés és előmelegített gyorsítótárak. A hosszú dokumentumok és eszközök teljesítményvizsgálata folytatódik.

Nyitott: független PDF/X-validálás, teljes lapszám és monográfia renderelése, aszinkron feladatsor, nyomdai előellenőrzés, eszközös elfogadás és független specifikációs megfelelőség.
