---
id: implementation-status-matrix
title: Megvalósítási állapotmátrix
---

import EvidenceLink from '@site/src/components/EvidenceLink';

## Aktuális specifikációverziók – 2026. november 30.

Az alábbi 25 aktív tervezet a kanonikus regiszter aktuális verzióit mutatja, nem a történeti bizonyítékleltárt. Ez nem életciklus-előrelépés vagy független megfelelőségi igazolás. [Canonical registry](https://openmanuscript.org/docs/governance/specification-registry/).

{/* current-draft-versions:start */}

| Azonosító | Modell | Aktuális Draft |
|---|---|---|
| `OMI-SPEC-000` | Alapelvek | 0.2.0 |
| `OMI-SPEC-100` | Dokumentummodell | 0.2.0 |
| `OMI-SPEC-110` | Horgonymodell | 0.2.0 |
| `OMI-SPEC-120` | Tudományos objektummodell | 0.3.0 |
| `OMI-SPEC-130` | Annotációs modell | 0.3.0 |
| `OMI-SPEC-140` | Metaadatmodell | 0.2.0 |
| `OMI-SPEC-150` | Azonosítási és közreműködői modell | 0.2.0 |
| `OMI-SPEC-160` | Verzió- és változásmodell | 0.2.0 |
| `OMI-SPEC-170` | Fordítási modell | 0.2.0 |
| `OMI-SPEC-180` | Validációs modell | 0.2.0 |
| `OMI-SPEC-190` | Együttműködési és jogosultsági modell | 0.2.0 |
| `OMI-SPEC-200` | Lektorálási modell | 0.2.0 |
| `OMI-SPEC-210` | Idézési modell | 0.3.0 |
| `OMI-SPEC-220` | Bibliográfiai rekordmodell | 0.2.0 |
| `OMI-SPEC-221` | Hivatkozási könyvtár és regiszter | 0.2.0 |
| `OMI-SPEC-225` | Forrás- és származási modell | 0.3.0 |
| `OMI-SPEC-230` | Publikálási modell | 0.2.0 |
| `OMI-SPEC-240` | Megjelenítési és publikációs profilmodell | 0.2.0 |
| `OMI-SPEC-300` | Bővítményarchitektúra | 0.2.0 |
| `OMI-SPEC-310` | Platform API | 0.2.0 |
| `OMI-SPEC-320` | Fájlformátum | 0.3.0 |
| `OMI-SPEC-330` | Konténerarchitektúra | 0.2.0 |
| `OMI-SPEC-340` | Import- és exportmodell | 0.8.0 |
| `OMI-SPEC-350` | Képesség- és megfelelőségi modell | 0.1.0 |
| `OMI-SPEC-360` | Kutatási projektmodell | 0.1.0 |

{/* current-draft-versions:end */}

**OMI-SPEC-340 Draft 0.8.0:** A 0.8.0-s tervezet a kanonikus adatcsere-architektúra kísérleti szerződéseit és referenciaellenőrzőit konszolidálja (#331–#343; 13.65–13.73. szakasz). A leképezési, verzióegyeztetési, konverziós és veszteségjelentési modellek mellett 135 diagnosztikai kód (angol, magyar és német üzenetekkel), 24 invariáns, három megfelelőségi osztály, 12 kanonikus import/export ág, 36 útvonal és 72 tesztterv készült. A kétlépcsős bizonyítékkezelés, a helyi és külső validátorok, a biztonsági, adatvédelmi és akadálymentességi vizsgálatok, a Studio-adapterszerződések és a 12 kapuból álló megfelelőségi ellenőrző is bekerültek. A konszolidált #338 és #343 valamennyi PR-hez indított CI-munkafolyamata sikeres. Ez nem igazolja az éles konverziót, a teljes natív interoperabilitást vagy a Studio tényleges integrációját. A 34 normatív követelmény, a meglévő séma- és profilazonosítók, a szerződések rögzített verziókötése és a Draft állapot változatlan.

**OMI-SPEC-340 Draft 0.7.0:** A 0.7.0-s tervezet a #297–#329 PR-ekben beépített integrált dokumentum- és vizuális adatcsere-referenciaprofilokat (13.62–13.64.8.10. szakasz) összegzi: szöveg, jegyzetek és csoportos bibliográfia, jegyzeten belüli hivatkozások, összevont és beágyazott táblázatok, formázott cellák és képaláírások, beágyazott raszterképek, vizuális hivatkozások, pontos képkivágás és keretgeometria, elméleti effektív PPI és korlátozott lebegőkép-kezelés JATS/HTML, DOCX/ODT és EPUB/IDML formátumokban. A konszolidált #329 ágon mind a négy CI-munkafolyamat sikeres. Ez korlátozott referenciabizonyíték, nem teljes natív alkalmazás-interoperabilitás, megjelenítési azonosság, kanonikus modellintegráció vagy Studio-megfelelőség. A 34 normatív követelmény, a meglévő séma- és profilazonosítók, valamint a Draft állapot változatlan.

**OMI-SPEC-340 Draft 0.6.0:** a #273–#295 PR-ekben beépített, 13.40–13.61. szakaszokhoz tartozó bibliográfiai és hivatkozási referenciavizsgálatokat összegzi: strukturált közreműködők és csoportos hivatkozások (JATS–HTML, DOCX–ODT, EPUB–IDML), CSL-híd, szövegközi és jegyzetes stílusfeldolgozás, tételenkénti hivatkozási opciók, korlátozott Zotero- és Mendeley-adatkinyerés és normalizálás, BibTeX-, BibLaTeX- és RIS-rekordcsere, tudományos azonosítók és kapcsolatok, többnyelvű változatok és fordítási kapcsolatok. A végső összevont #295 ágon 406 natív adatcsere-teszt és 17 CSL-referencia-renderelési teszt sikeres. Ez korlátozott referenciabizonyíték, nem kanonikus modellintegráció, teljes formátumvalidáció, natív alkalmazások közötti igazolt interoperabilitás vagy Studio-megfelelőség. A 34 normatív követelmény, a meglévő séma- és profilazonosítók, valamint a Draft állapot változatlan.

**OMI-SPEC-340 Draft 0.5.0:** a 13.39. szakaszig beépített referencia-konverziós vizsgálatok (#233–#271), több bekezdéses és formázott jegyzetek, vegyes jegyzettípusok, tízes jegyzetkorpusz és strukturált JATS–HTML bibliográfia. A végső fejlesztési ágon 291 natív teszt sikeres; ez nem teljes szabványvalidáció vagy Studio-megfelelőség.

A 0.16.0-s bizonyítékleltár 2026. november 11-i kiegészítése megtartja a 24 modell 2026. október 31-i forrásleltárát. Minden modell Draft marad. A Stúdió 0.3.0-s fájlformátumot használ. A négy alapmodell vizsgált 66 követelményéből 66 részlegesen alátámasztott, 0 teszteletlen és 0 teljesen bizonyított. Az utolsó 11 követelményhez 22 új Stúdió-próba készült. Ez nem teljes megfelelőség vagy termékkészültségi százalék.

Az eredmények egy referencia-megvalósításhoz tartoznak. A részletes jelentés megadja a rögzített kódverziót, a kiválasztott megfigyelési hatókört és a további korlátokat.

<EvidenceLink file="core-remaining-2026-11-11.json">Aktuális közös leltár</EvidenceLink> · <EvidenceLink file="studio-remaining-2026-11-11.json">Stúdió-jelentés</EvidenceLink>

[English evidence matrix](https://openmanuscript.org/docs/governance/implementation-status-matrix/) · <EvidenceLink file="readiness-2026-10-31.json">Machine-readable inventory</EvidenceLink>
