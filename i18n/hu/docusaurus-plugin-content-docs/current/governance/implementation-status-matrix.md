---
id: implementation-status-matrix
title: Megvalósítási állapotmátrix
---

import EvidenceLink from '@site/src/components/EvidenceLink';

## Aktuális specifikációverziók – 2026. december 9.

Az alábbi 25 aktív tervezet a kanonikus regiszter aktuális verzióit mutatja, nem a történeti bizonyítékleltárt. Ez nem életciklus-előrelépés vagy független megfelelőségi igazolás. [Canonical registry](https://openmanuscript.org/docs/governance/specification-registry/).

{/* current-draft-versions:start */}

| Azonosító | Modell | Aktuális Draft |
|---|---|---|
| `OMI-SPEC-000` | Alapelvek | 0.3.0 |
| `OMI-SPEC-100` | Dokumentummodell | 0.2.0 |
| `OMI-SPEC-110` | Horgonymodell | 0.2.0 |
| `OMI-SPEC-120` | Tudományos objektummodell | 0.3.0 |
| `OMI-SPEC-130` | Annotációs modell | 0.3.0 |
| `OMI-SPEC-140` | Metaadatmodell | 0.2.0 |
| `OMI-SPEC-150` | Azonosítási és közreműködői modell | 0.2.0 |
| `OMI-SPEC-160` | Verzió- és változásmodell | 0.2.0 |
| `OMI-SPEC-170` | Fordítási modell | 0.3.0 |
| `OMI-SPEC-180` | Validációs modell | 0.2.0 |
| `OMI-SPEC-190` | Együttműködési és jogosultsági modell | 0.2.0 |
| `OMI-SPEC-200` | Lektorálási modell | 0.2.0 |
| `OMI-SPEC-210` | Idézési modell | 0.3.0 |
| `OMI-SPEC-220` | Bibliográfiai rekordmodell | 0.2.0 |
| `OMI-SPEC-221` | Hivatkozási könyvtár és regiszter | 0.2.0 |
| `OMI-SPEC-225` | Forrás- és származási modell | 0.3.0 |
| `OMI-SPEC-230` | Publikálási modell | 0.3.0 |
| `OMI-SPEC-240` | Megjelenítési és publikációs profilmodell | 0.3.0 |
| `OMI-SPEC-300` | Bővítményarchitektúra | 0.2.0 |
| `OMI-SPEC-310` | Platform API | 0.2.0 |
| `OMI-SPEC-320` | Fájlformátum | 0.3.0 |
| `OMI-SPEC-330` | Konténerarchitektúra | 0.2.0 |
| `OMI-SPEC-340` | Import- és exportmodell | 0.8.0 |
| `OMI-SPEC-350` | Képesség- és megfelelőségi modell | 0.2.0 |
| `OMI-SPEC-360` | Kutatási projektmodell | 0.2.0 |

{/* current-draft-versions:end */}

**SPEC-230 Draft 0.3.0.** Az ellenőrző megkülönbözteti az ismeretlen átadási kimenetelt, a fogadó által jelzett újrahasználatot, a két nyugtával igazolt azonos próbafájlt és az ütközést. Az azonos nevű nyomdai és interaktív PDF-ek ismételt átvitelét a tesztek egy OJS-cikken és egy teljes OMP-monográfián ellenőrzik mindkét rendszer 3.5.0-6-os verziójában.

**December 9-i kiegészítés · SPEC-170 Draft 0.3.0.** Három referenciateszt ellenőrzi a több bekezdésre bontott fordítás mentését és újranyitását, a jóváhagyás megőrzését javításkor, valamint az angol és a német változat újraértékelését a közös magyar forrás módosításakor. A következő próba a mentett adatok megnyitása egy második megvalósítással.

## A 25 modell felülvizsgálata – 2026. december 8.

A 25 aktív tervezetben 740 követelményazonosító szerepel. A táblázat modellenként mutatja a megvizsgált példákat és a következő ellenőrizhető lépést. A 240-es, 350-es és 360-as modellhez futtatható PDF-, lefedettségi és projektellenőrzés tartozik. A CI a forrásváltozathoz kötött követelményjegyzéket `core-requirement-inventory.json` néven teszi elérhetővé.

| SPEC | Követelményazonosítók | Vizsgált terület | Következő vizsgálat |
|---|---:|---|---|
| 000 | 14 | Szemantikai pillanatkép és exportálási adatvédelmi példák | Két független exportáló eredményén ellenőrizni a privát adatok kizárását. |
| 100 | 16 | Dokumentumfa és helyi szerkesztési példák | Két szerkesztőben megnyitni és menteni ugyanazt a kéziratot, majd összevetni a hierarchiát és a sorrendet. |
| 110 | 12 | Unicode-tartományok és pontszerű horgonyok feloldása | Követni ugyanazt a horgonyt egy bekezdés szétválasztása, majd egyesítése után. |
| 120 | 18 | Objektumazonosítók és kapcsolati példák | Külön szerkesztett gyűjtemények egyesítésekor ellenőrizni az objektumok azonosságát. |
| 130 | 18 | Megjegyzésszálak és olvasói nézetek | Szerkesztőváltás előtt és után összevetni a privát megjegyzések láthatóságát. |
| 140 | 18 | Metaadat-állítások és nyelvi változatok | OJS-export és visszaimportálás után ellenőrizni az egymásnak ellentmondó nyelvi változatokat. |
| 150 | 62 | Közreműködői hozzárendelés és azonosítók | Lejárt szolgáltatói igazolással és javított személlyel megismételni az azonosítást. |
| 160 | 28 | Elágazások, egyesítések és törlési rekordok | Visszajátszani egy elágazó előzményt, és az eredményt összevetni a mentett kézirattal. |
| 170 | 43 | Forrásfrissesség, metaadatok és teljes szöveg fordítása | Egy forrásszakasz két célszakaszra bontása után megismételni a fordítás ellenőrzését. |
| 180 | 46 | Validálási jelentések és frissesség | Két validátor hibajelzéseinek helyét és teljességét azonos bemeneteken összevetni. |
| 190 | 54 | Jogosultságok, tiltások és szabályzatverziók | Futó munkamenetben visszavonni a jogosultságot, majd ellenőrizni a következő mentést. |
| 200 | 20 | Bírálati fordulók, revíziók és láthatóság | Ugyanazon kettős vak bírálat szerzői és lektori exportját összevetni. |
| 210 | 20 | Hivatkozáscsoportok, pontos helyek és célrekordok | Natív alkalmazásban mentett, szerkesztett jegyzetek csoportos hivatkozásait ellenőrizni. |
| 220 | 22 | Azonosítók, eredet és eltérő bibliográfiai rekordok | Két eltérő szolgáltatói válasz hatását ellenőrizni ugyanazon a helyi rekordon. |
| 221 | 20 | Offline kiválasztás és frissítési javaslatok | Megszakított frissítés újrapróbálásakor ellenőrizni a jóváhagyott helyi válogatást. |
| 225 | 18 | Forrásjóváhagyás a helyi tartalomhoz kötve | Szövegrész szerkesztése és visszaimportálása után összevetni az eredetre és jogokra vonatkozó állításokat. |
| 230 | 22 | Tervezett lapszám, jóváhagyás és kimeneti fájlok | Ismételt átadáskor összevetni a kiadványt az OJS vagy az OMP átvételi igazolásával. |
| 240 | 56 | Nyomdai profil, PDF-oldalhatárok és nyomdai jelek, valamint tükrözött margók mérése keretezett próbanyomaton | Az illesztőjelek vizsgálata az egyes színkivonatokon. |
| 300 | 22 | Bővítmények előfeltételei és függőségi sorrendje | Megszakított aktiválás után újraindítani a rendszert és ellenőrizni a függőségek állapotát. |
| 310 | 23 | Revíziós előfeltételek és műveleti ellenőrzés | Két klienssel megismételni egy írást, és ellenőrizni, hogy csak egyszer módosult az adat. |
| 320 | 72 | Verziózott sémák, érvényes és hibás fájlok, migráció | Két olvasóval ellenőrizni az előzmények és az ismeretlen bővítmények megőrzését migrációkor. |
| 330 | 20 | Archívumbájtok és közös Studio-mintacsomag | Második csomagíróval ellenőrizni a jegyzéket, a médiafájlokat és az előzmények ellenőrzőösszegeit. |
| 340 | 34 | Hat formátum útvonaltesztjei és adatvesztési jelentései | Jegyzetes mintát megnyitni és menteni egy pontosan azonosított natív alkalmazásban, majd újra megvizsgálni. |
| 350 | 38 | Forráshoz kötött tesztlefedettség ebben a módosításban | Másik megvalósítás önálló tesztfutásával is előállítani a jelentést. |
| 360 | 24 | A meglévő mintára épülő projekt- és csatolmányellenőrzés ebben a módosításban | Archívumolvasóval és tartós mentési igazolással is ellenőrizni ugyanazokat a projekt- és erőforrás-azonosítókat. |

**OMI-SPEC-340 Draft 0.8.0:** A 0.8.0-s tervezet a kanonikus adatcsere-architektúra kísérleti szerződéseit és referenciaellenőrzőit konszolidálja (#331–#343; 13.65–13.73. szakasz). A leképezési, verzióegyeztetési, konverziós és veszteségjelentési modellek mellett 135 diagnosztikai kód (angol, magyar és német üzenetekkel), 24 invariáns, három megfelelőségi osztály, 12 kanonikus import/export ág, 36 útvonal és 72 tesztterv készült. A kétlépcsős bizonyítékkezelés, a helyi és külső validátorok, a biztonsági, adatvédelmi és akadálymentességi vizsgálatok, a Studio-adapterszerződések és a 12 kapuból álló megfelelőségi ellenőrző is bekerültek. A konszolidált #338 és #343 valamennyi PR-hez indított CI-munkafolyamata sikeres. Ez nem igazolja az éles konverziót, a teljes natív interoperabilitást vagy a Studio tényleges integrációját. A 34 normatív követelmény, a meglévő séma- és profilazonosítók, a szerződések rögzített verziókötése és a Draft állapot változatlan.

**OMI-SPEC-340 Draft 0.7.0:** A 0.7.0-s tervezet a #297–#329 PR-ekben beépített integrált dokumentum- és vizuális adatcsere-referenciaprofilokat (13.62–13.64.8.10. szakasz) összegzi: szöveg, jegyzetek és csoportos bibliográfia, jegyzeten belüli hivatkozások, összevont és beágyazott táblázatok, formázott cellák és képaláírások, beágyazott raszterképek, vizuális hivatkozások, pontos képkivágás és keretgeometria, elméleti effektív PPI és korlátozott lebegőkép-kezelés JATS/HTML, DOCX/ODT és EPUB/IDML formátumokban. A konszolidált #329 ágon mind a négy CI-munkafolyamat sikeres. Ez korlátozott referenciabizonyíték, nem teljes natív alkalmazás-interoperabilitás, megjelenítési azonosság, kanonikus modellintegráció vagy Studio-megfelelőség. A 34 normatív követelmény, a meglévő séma- és profilazonosítók, valamint a Draft állapot változatlan.

**OMI-SPEC-340 Draft 0.6.0:** a #273–#295 PR-ekben beépített, 13.40–13.61. szakaszokhoz tartozó bibliográfiai és hivatkozási referenciavizsgálatokat összegzi: strukturált közreműködők és csoportos hivatkozások (JATS–HTML, DOCX–ODT, EPUB–IDML), CSL-híd, szövegközi és jegyzetes stílusfeldolgozás, tételenkénti hivatkozási opciók, korlátozott Zotero- és Mendeley-adatkinyerés és normalizálás, BibTeX-, BibLaTeX- és RIS-rekordcsere, tudományos azonosítók és kapcsolatok, többnyelvű változatok és fordítási kapcsolatok. A végső összevont #295 ágon 406 natív adatcsere-teszt és 17 CSL-referencia-renderelési teszt sikeres. Ez korlátozott referenciabizonyíték, nem kanonikus modellintegráció, teljes formátumvalidáció, natív alkalmazások közötti igazolt interoperabilitás vagy Studio-megfelelőség. A 34 normatív követelmény, a meglévő séma- és profilazonosítók, valamint a Draft állapot változatlan.

**OMI-SPEC-340 Draft 0.5.0:** a 13.39. szakaszig beépített referencia-konverziós vizsgálatok (#233–#271), több bekezdéses és formázott jegyzetek, vegyes jegyzettípusok, tízes jegyzetkorpusz és strukturált JATS–HTML bibliográfia. A végső fejlesztési ágon 291 natív teszt sikeres; ez nem teljes szabványvalidáció vagy Studio-megfelelőség.

A 0.16.0-s bizonyítékleltár 2026. november 11-i kiegészítése megtartja a 24 modell 2026. október 31-i forrásleltárát. Minden modell Draft marad. A Stúdió 0.3.0-s fájlformátumot használ. A négy alapmodell vizsgált 66 követelményéből 66 részlegesen alátámasztott, 0 teszteletlen és 0 teljesen bizonyított. Az utolsó 11 követelményhez 22 új Stúdió-próba készült. Ez nem teljes megfelelőség vagy termékkészültségi százalék.

Az eredmények egy referencia-megvalósításhoz tartoznak. A részletes jelentés megadja a rögzített kódverziót, a kiválasztott megfigyelési hatókört és a további korlátokat.

<EvidenceLink file="core-remaining-2026-11-11.json">Aktuális közös leltár</EvidenceLink> · <EvidenceLink file="studio-remaining-2026-11-11.json">Stúdió-jelentés</EvidenceLink>

[English evidence matrix](https://openmanuscript.org/docs/governance/implementation-status-matrix/) · <EvidenceLink file="readiness-2026-10-31.json">Machine-readable inventory</EvidenceLink>
