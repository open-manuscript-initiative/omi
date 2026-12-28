---
id: implementation-status-matrix
title: Megvalósítási állapotmátrix
---

import StudioSpecChanges from '@site/src/components/StudioSpecChanges';
import EvidenceLink from '@site/src/components/EvidenceLink';

## A Stúdió 1.0.0 vizsgálati eredményei {/* #studio-1-0-0 */}

A [stabil kiadás](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/43a6f6363984c995edee4d226112ac8c0cc394f7) 2026. december 28-án a [26 tesztcsomag mind a 389 próbáján](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52279513833/job/161676025861) megfelelt. A nyilvántartásban **795 követelmény** szerepel. Egy próba több szabályt is érinthet, de akár egyetlen követelménynek csupán egy részét vizsgálhatja.

Az összevetés 24 tesztcsomaghoz rendel konkrét követelményeket. A **SPEC-220** próbái bibliográfiai mintarekordok keresését, a **SPEC-310** próbája a kliens szerverváltását ellenőrzi. Ez a két eredmény csak kapcsolódó bizonyíték. A helyi rekordütközések kezelése és a szerveroldali jogosultságvizsgálat külön ellenőrzést igényel.

A [két tár közös közzétételi vizsgálatában](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52279513833/job/161676349363) az [OMI 8cde89d változatával](https://github.com/open-manuscript-initiative/omi/tree/8cde89d70a73264e264c3cbd3123f220d013a599) mind a 63 mesterséges próba sikerült a REQ-PRJ-021 és a REQ-PRJ-022 körében. A kijelölt sorok sorrendjének külön összehasonlítása is sikerült. Ezeket a próbákat a 389 stúdióbeli esettől elkülönítve számoljuk.

<EvidenceLink file="studio-spec-reconciliation-2026-12-28.json">A Stúdió 1.0.0 értékelése és a részletes teszteredmények (JSON)</EvidenceLink>. Az oldal tetején minden modellnél külön láthatók a stabil kiadás, az aktuális fejlesztés és az OMI referenciatesztjeinek eredményei.

### Kiegészítő vizsgálat a stabil kiadás után {/* #studio-220-310 */}

A [Stúdió #1665-ös PR-jének futásában](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52363165270/job/161960050761) mind a 404 próba sikerült. A két bővített csomag a korábbi és az új eseteket együtt futtatta.

- **SPEC-220 · 17/17.** A 7 új próba többek között azt ellenőrzi, hogy egyező DOI mellett az idézések újranyitás után is a megfelelő helyi rekordra és oldalra mutatnak-e.
- **SPEC-310 · 9/9.** A 8 új próba a szerver üzenetkezelését és a kapcsolódási jegyeket vizsgálja jogosultságváltozáskor. A munkamenetek és az adattár mesterségesek.

A <EvidenceLink file="studio-spec-220-310-2026-12-28.json">kiegészítő jelentés (JSON)</EvidenceLink> a két csomag érintett követelményeit sorolja fel. A vizsgálat csak a kipróbált viselkedést igazolja.

## A Stúdió változásainak vizsgálata {/* #studio-changes */}

A legutóbb elfogadott jelentés azokat a specifikációkat emeli ki, amelyeket a Stúdió módosításai miatt érdemes felülvizsgálni. A megváltozott fájlok és tesztek száma önmagában nem igazol megfelelést, és nem módosítja a tervezet állapotát. A fájlok és a besorolatlan hivatkozások a JSON-jelentésben szerepelnek.

<StudioSpecChanges locale="hu" />

### SPEC-350 és SPEC-360 · Közzétételi ellenőrzések

A [Stúdió #1625](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1625) és az [OMI #436](https://github.com/open-manuscript-initiative/omi/pull/436) a metaadatok, gráfok, mechanikai és kódfuttatási eredménytáblák, valamint diagramok exportját ellenőrzi. Egy kihagyott adat módosítása is érvényteleníti a jóváhagyást. Külön helyi vizsgálat jelzi, érinti-e a változás a kijelölt adatokat. A mechanikai modul a 0.1.0-s projektformátumon belül az 1-es és a 2-es erőforrás-verziót is kezeli.

A SPEC-350 és a SPEC-360 sorában külön látható a Stúdió saját tesztje és a két tár közös exportellenőrzése. A futás hivatkozásán érhetők el a mesterséges tesztesetek eredményei. A legutóbb elfogadott szerkesztői jelentés korábbi változatra is vonatkozhat. A sikeres teszt nem ad közzétételi engedélyt és nem igazol teljes megfelelést.

### SPEC-360 · Kapcsolt projektfájl mentésének ellenőrzése

A Stúdió írás után bájtról bájtra ellenőrzi a kiválasztott fájlt. A **Mentési igazolás letöltése** gombbal külön elmentheted a fájl méretét és SHA-256-lenyomatát. Az [offline ellenőrző](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph/visual) a mentett fájlt az igazolással és igény szerint egy külön megőrzött eredetivel is összeveti. A helyi gyorsítótárazásról nem készül ilyen igazolás. Az egyezés nem bizonyítja a felhőbe feltöltés befejezését.

A Stúdióban a **Mentési igazolás ellenőrzése** résznél újraolvashatod a kapcsolt fájlt, vagy importálás nélkül választhatsz másikat. Mindkét ellenőrző jelzi, ha csak a külön megőrzött példány egyezik az igazolással. A fájlok és a függőben lévő döntések változatlanok maradnak.

[Visszaolvasási szabályok](https://github.com/open-manuscript-initiative/omi/blob/main/tests/project-graph/linked-readback.md) · [Az igazolás sémája](https://openmanuscript.org/schemas/linked-project-readback-0.1.schema.json)

### SPEC-360 · Félbehagyott összevezetés folytatása

A [helyi összehasonlító nézetben](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph/visual) a **Döntések mentése** külön fájlba menti a döntéseket és az előzményeket. Nyisd meg ugyanazt a három fájlt azonos sorrendben és azonos forráskezeléssel. A **Döntések betöltése** után ellenőrizd az összesítést, majd válaszd a **Folytatás** gombot. Eltérő változatokhoz a mentés nem használható fel. Projektként csak a teljes, ellenőrzött eredményt töltheted le.

2026. december 21-én mind a 31 mesterséges teszteset sikerült. A fájl döntési előzményeket és digitális lenyomatokat tartalmaz, ezért kezeld bizalmasan. Az ellenőrzőösszeg jelzi a sérülést, de a készítő személyét nem igazolja. A vizsgálat a 0.3.0 tervezet helyi összevezetési kísérletére vonatkozik.

A **Döntések összevetése** funkcióval két szerkesztő ugyanahhoz a három változathoz tartozó döntéseit egyeztetheted. A nyitott kérdésekre adott válaszokat egyszerre kijelölheted. A korábbi döntéseidet csak egyenként, külön kijelöléssel cserélheted le. Minden átvétel külön visszavonható. [Az átvétel szabályai](https://github.com/open-manuscript-initiative/omi/blob/main/tests/project-graph/reconciliation.md)

A **Döntések betöltése** ablakban egyszerre 2–8 fájlt is kiválaszthatsz. Együtt csak azokat a nyitott kérdéseket jelölheted ki, amelyekre minden fájl ugyanazt a választ adta. Hiányzó vagy eltérő válasz és korábbi döntés módosítása esetén egyenként dönthetsz. Hibás fájlnál az eddigi munkád változatlan marad.

Ha közben módosul a kapcsolt projekt, az **Összevetés frissítése** gombbal beolvashatod az új változatot. A **Korábbi válaszok áttekintése** csak akkor ajánl fel egy döntést, ha az adott kérdésnél mindhárom érték változatlan. Az átvételt külön jóvá kell hagynod. A régi döntésfájlhoz továbbra is az eredeti változatok kellenek.

Újranyitás után a **Korábbi döntések helyreállítása** funkcióval a másik változat korábbi példányából és 1–8 hozzá tartozó döntésfájlból visszanyerheted a változatlan kérdésekre adott válaszokat. A közös alapot, a saját változatot és a forrássorok beállítását őrizd meg. A külön másolat a teljes projektet tartalmazza, ezért kezeld bizalmasan.

Az első döntéstől a Stúdió és az offline összevető hét napra menti az előzményeket ezen az eszközön. Váratlan bezárás után ugyanabban a profilban nyisd meg ugyanazokat a változatokat azonos forráskezeléssel. A **Helyi mentés áttekintése** gombbal ellenőrizheted az utolsó befejezett mentést, majd folytathatod a munkát vagy átveheted a kiválasztott válaszokat. A kapcsolt projekt változatlan marad. Biztonsági másolatként őrizz meg külön döntésfájlt.

<EvidenceLink file="graph-review-checkpoint-2026-12-21.json">A folytatás tesztjelentése</EvidenceLink> · [A döntésfájl sémája](https://openmanuscript.org/schemas/graph-review-checkpoint-0.1.schema.json)

### SPEC-360 · Gráfváltozatok vizuális összevetése

A [helyi összehasonlító nézet](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph/visual) egymás mellett mutatja a közös alapot és a két szerkesztett kutatási projektet. A gráfteszt eredményei közül letölthető magyar HTML-fájlban mintaprojektet vagy három saját JSON-fájlt nyithatsz meg. A nyitott kérdéseknél az előnézet átmenetileg a másik változatot mutatja. Új összevetés indításáig vagy az oldal bezárásáig a döntések visszavonhatók és megismételhetők. Csak a teljes, ellenőrzött eredményt töltheted le külön másolatként. A próbaverzió nem ír a Stúdióba vagy a felhőbe.

### SPEC-360 · Névváltozatok, források és gráfattribútumok elemenkénti összevezetése

2026. december 21-én mind a 46 új és a 80 korábbi rekord- és mezőszintű próba sikerült. A referencia-megvalósítás egyesítette a külön hozzáadott névváltozatokat, megőrizte az azonos nevű, eltérő azonosítójú forrásfájlokat, és együtt kezelte a Gephi-attribútumok értékét és típusát. További 4225 beszúrási próbában mindkét szerkesztő sorrendjét megtartotta, összeegyeztethetetlen sorrend esetén pedig döntést kért.

A forrásszöveg csak külön beállítással kezelhető soronként egy hivatkozásként. Ha az elemek nem párosíthatók egyértelműen, a teljes listáról kell dönteni. A vizsgálat Linuxon, mintaadatokkal, a Stúdió projektolvasójával történt. Az élő közös szerkesztés külön vizsgálatot igényel.

<EvidenceLink file="project-graph-items-2026-12-21.json">A három összevezetési mód vizsgálati jelentése</EvidenceLink> · [Elemenkénti döntések](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph#item-level-decisions)

### SPEC-360 · Mezőszintű összevezetés a gráfban

2026. december 21-én mind a 40 mezőszintű és a 40 korábbi rekordszintű próba sikerült. Amikor az egyik szerkesztő a születési dátumot javította, a másik pedig a forrást adta meg, a Stúdió projektolvasója helyi mentés után mindkét adatot visszaolvasta. Két eltérő születési dátum esetén csak a dátumról kellett dönteni. A személy vagy kapcsolat többi, egymástól független módosítása megmaradt.

Az ellenőrző együtt kezeli a kapcsolat végpontjait, irányát, típusát, a leszármazás jellegét és a család azonosítóját. Kézi döntés után újra ellenőrzi a gráfot. A vizsgálat a referencia-megvalósításra terjedt ki Linuxon, mintaadatokkal. A Stúdió élő közös szerkesztése külön vizsgálatot igényel.

<EvidenceLink file="project-graph-fields-2026-12-21.json">A rekordok és mezők vizsgálati jelentése</EvidenceLink> · [Mezőszintű döntések és példák](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph#field-level-decisions)

### SPEC-360 · Ugyanazon gráf párhuzamos szerkesztése

2026. december 21-én a [Stúdió gráfmodelljével](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/aff72b32d19a25f2b6a401ec5494c95210867acf/src/modules/genealogy) végzett mind a 40 próba sikerült. Az ellenőrző azonosító alapján egyesítette a csomópontok és kapcsolatok egymástól független módosításait. Az ütköző rekordoknál külön döntést kért. A hiányzó végpontot és a körkörös leszármazást akkor is felismerte, ha a hibát kézi döntés okozta volna. A Stúdió projektolvasója a feltételes SQLite-mentés után újra megnyitotta az egyesített projektet. Mindkét eredeti változat megmaradt.

A mérés Linuxon, mintaadatokkal történt. A Stúdió élő közös szerkesztése és a felhőalapú tárolás külön vizsgálatot igényel.

<EvidenceLink file="project-graph-2026-12-21.json">A gráfvizsgálat jelentése</EvidenceLink> · [Döntési szabályok és a mérés megismétlése](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph)

### SPEC-360 · Párhuzamos szerkesztés és verzióütközések

2026. december 21-én a referencia-ellenőrző mind a 24 próbán megfelelt. A tartó és a gráf külön módosításaiból mindkét sorrendben azonos közös változatot javasolt. Ha ugyanazt az erőforrást eltérően szerkesztették, a rendszer döntést kért. Egy korábbi verzióra adott jóváhagyást újabb változatra nem fogadott el.

Öt SQLite-próbában két szerkesztő ugyanazt a verziót olvasta be, majd egyszerre kapott engedélyt a mentésre. Csak az egyik első mentés lépett érvénybe. Újranyitáskor mindkét változat megmaradt. Egy harmadik mentés után a korábbi javaslat akkor is érvényét vesztette, ha a visszavonás visszaállította a fájl eredeti tartalmát. A mérés Linuxon, helyi mintaadatokkal történt. A Stúdió élő közös szerkesztése és a felhőszolgáltatók külön vizsgálatot igényelnek.

<EvidenceLink file="project-concurrency-2026-12-21.json">A párhuzamos szerkesztés vizsgálati jelentése</EvidenceLink> · [Döntési szabályok és a mérés megismétlése](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-concurrency)

### SPEC-360 · Projektarchívumok és helyi mentési visszaigazolások

2026. december 21-én a referenciaolvasó mind a 21 archívumpróbán megfelelt. Az 1703 bájtos mintában a tartó adatai a projektleírásban maradtak, a gráf és az ismeretlen típusú erőforrás külön fájlba került. A projekt és mindhárom erőforrás azonosítója megmaradt. Az olvasó kibontás nélkül felismerte a hiányzó, a jegyzékből kimaradt és a módosított fájlokat.

A helyi mentés visszaolvasásának mind a 11 próbája sikerült. Külön folyamat írta lemezre a fájlt. Az olvasó az eredeti csomaggal vetette össze a visszaigazolást és a visszaolvasott adatokat. A régebbi változatot a hozzá tartozó helyes visszaigazolással együtt is elutasította. A mérés egy korlátozott ZIP-profilra vonatkozik Linuxon. A Stúdió archívumkezelése, a felhőbe mentés és az áramkimaradás utáni helyreállítás külön vizsgálatot igényel.

<EvidenceLink file="project-archive-2026-12-21.json">Az archívumok és a mentések vizsgálati jelentése</EvidenceLink> · [A profil és a mérés megismétlése](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-archive)

### SPEC-360 · Helyreállítás a Nextcloud újraindítása után

2026. december 21-én a [Stúdió WebDAV-adaptere](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/72bbfcc6ef587c8bdf710d0951b60b347145cbe6/server/src/cloud/providers/webdav/WebDavProvider.ts) egy elkülönített Nextcloud 33.0.12.2 példányon mind a nyolc próbán megfelelt. A konténer újraindítása után a két fiók az azonos nevű fájlok közül a saját példányát kapta vissza. A helyreállítási ellenőrzés elutasította a csonka mentést és a másik projektet. Az ellenőrzött vegyes projektet a mechanikai modul új helyi folyamatban is megnyitotta.

Tíz offline próba vizsgálta a OneDrive-, Dropbox- és Google Drive-adaptereket, valamint a beállítások ellenőrzését. A külső fiókos mérés még hátravan. A Nextcloud-próba a REQ-PRJ-010, 011, 026 és 027 követelmények egy részére terjedt ki. Lemezvesztés utáni helyreállítást nem vizsgáltunk.

<EvidenceLink file="project-provider-nextcloud-2026-12-21.json">Nextcloud-jelentés</EvidenceLink> · [Futtatás](https://github.com/open-manuscript-initiative/omi/actions/runs/50738389166) · [Külső fiókok csak olvasható vizsgálata](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-recovery/providers)

### SPEC-360 · Böngészős és felhős helyreállítás

2026. december 21-én [két külön GitHub-futtatón](https://github.com/open-manuscript-initiative/omi/actions/runs/50729652418), Linuxon, Chrome 159 alatt mind a 17 próba sikerült. Az első futtató egy 1127 bájtos, mesterséges adatokból álló projektet exportált. A második letöltötte a fájlt a GitHub Actions tárhelyéről, összevetette a méretét és az SHA-256-ellenőrzőösszegét a külön kapott adatokkal, majd üres böngészőprofilba állította vissza. Újraindítás után a módosított tartó, a családfa és az ismeretlen típusú erőforrás is megegyezett a várt változattal.

| Vizsgálat | Sikeres | Eredmény |
|---|---:|---|
| Böngésző | 5/5 | Az újraindítás, az elkülönített tárolókulcsok, a kvóta kimerülése, a sérült bejegyzés és a teljes export próbája is sikerült. |
| Helyi WebDAV | 5/5 | Hálózat nélkül megmaradt a helyi példány. Az elavult verzióval kezdeményezett felülírást a kiszolgáló 412-es HTTP-kóddal elutasította, és mindkét változat megmaradt. |
| Felhős átvitel | 7/7 | A visszaállítás elutasította a csonka, módosított, más projekthez tartozó vagy elavult mentést. Az addigi helyi adatok sértetlenek maradtak. |

A teszt a Stúdió projektkezelőjét külön adatátviteli tesztprogrammal vizsgálta. A REQ-PRJ-010, 011, 013, 014, 026 és 027 követelmények egy részét ellenőrizte. Az eredmény nem terjed ki a külső WebDAV-, OneDrive-, Dropbox- és Google Drive-kapcsolatokra, a teljes kezelőfelületre vagy az áramkimaradás utáni helyreállításra.

<EvidenceLink file="project-portability-send-2026-12-21.json">A küldő jelentése</EvidenceLink> · <EvidenceLink file="project-portability-receive-2026-12-21.json">A fogadó jelentése</EvidenceLink> · [A mérés megismétlése](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-recovery/browser)

### SPEC-360 · Projekt helyreállítása újraindítás után

2026. december 21-én a [Stúdió mechanikai moduljának projektkezelője](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/72bbfcc6ef587c8bdf710d0951b60b347145cbe6/src/modules/mechanics/project.ts) mind a 13 próbán megfelelt Linuxon, Node 24 alatt, fájlban tárolt adatokkal. Amikor a második projekt mentése és aktívvá tétele között megszakítottuk a folyamatot, újraindításkor a korábbi projekt nyílt meg. A tartó terhelésének módosítása után a családfa és az ismeretlen típusú erőforrás is megmaradt. Hat hibás vagy hiányzó bejegyzésnél a program hibát jelzett, és nem nyitott meg másik projektet.

A vizsgálat a REQ-PRJ-011, 026 és 027 követelmények egy részére terjedt ki. A SPEC-350 szerinti értékelés kizárólag erre a programváltozatra és a helyi próbaadatokra érvényes. Ez a korábbi folyamatpróba nem terjedt ki a böngészőre, a felhőre és az áramkimaradásra. <EvidenceLink file="project-recovery-2026-12-21.json">Mérési jelentés</EvidenceLink> · [A mérés megismétlése](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-recovery).

## A Stúdió 1.0.0 vizsgálatához használt specifikációk – 2026. december 28.

A nyilvántartásban 26 aktív tervezet szerepel. A korábbi vizsgálatok eredményei az akkor ellenőrzött verziókra vonatkoznak. [Canonical registry](https://openmanuscript.org/docs/governance/specification-registry/).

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
| `OMI-SPEC-230` | Publikálási modell | 0.4.0 |
| `OMI-SPEC-240` | Megjelenítési és publikációs profilmodell | 0.4.0 |
| `OMI-SPEC-300` | Bővítményarchitektúra | 0.2.0 |
| `OMI-SPEC-310` | Platform API | 0.2.0 |
| `OMI-SPEC-311` | Open Compute Interface | 0.1.0 |
| `OMI-SPEC-320` | Fájlformátum | 0.3.0 |
| `OMI-SPEC-330` | Konténerarchitektúra | 0.2.0 |
| `OMI-SPEC-340` | Import- és exportmodell | 0.8.0 |
| `OMI-SPEC-350` | Képesség- és megfelelőségi modell | 0.3.0 |
| `OMI-SPEC-360` | Kutatási projektmodell | 0.3.0 |

{/* current-draft-versions:end */}

A jegyzékben 795 követelményazonosító szerepel. A SPEC-350 elkülöníti a modul, a művelet és a futtatási környezet mérési eredményeit. A SPEC-360 az egyetlen erőforrásra korlátozott módosítást, az adatmegőrzést és a helyreállítást szabályozza. A [mechanikai modul](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/82d41af73c1a926bbbe94c3a36a5c58d708e93eb/src/modules/mechanics/project.ts) forráskódját vizsgáltuk. Az akkori áttekintés során a programot nem futtattuk. <EvidenceLink file="module-review-2026-12-20.json">Kiegészítő felülvizsgálat</EvidenceLink>.

A [SPEC-311 megfelelőségi tesztjei](/docs/specifications/open-compute-interface/#offline-coverage) már mind a 39 követelménycsoporthoz tartalmaznak futtatható eseteket. Az eredeti tesztcsomag 26 csoportot részben fed le. A további 13 csoporthoz 187 szimulált eset készült. A független együttműködési és üzemi vizsgálatok még hátravannak. [Tesztek követelményenként](https://openmanuscript.org/examples/open-compute/coverage-1.json).

### SPEC-311 – A referencia-szolgáltatók vizsgálata

Egy Python-kliens HTTPS-en kapcsolódott a Stúdió három helyben futó szolgáltatásához. A [linuxos mérésben](https://github.com/open-manuscript-initiative/omi/actions/runs/50692343308/job/156422258995) az eredeti indítóprogramokat és Unix-foglalatokat használtuk. A kliens szolgáltatónként először 1, majd 4, 8 és 16 kérést indított egyszerre. A legnagyobb terhelés így összesen 48 egyidejű beküldés volt.

| Profil | Beküldés | Ellenőrzött PDF | Foglalt (429) | A kéréscsoport feldolgozási ideje |
|---|---:|---:|---:|---:|
| Rögzített minta | 29 | 4 | 25 | 2,66–2,91 mp |
| Intézményi | 29 | 4 | 25 | 2,62–2,88 mp |
| Személyes | 29 | 4 | 25 | 2,65–2,91 mp |

Mindegyik szolgáltató egyszerre egy feladatot dolgozott fel. Az időmérés az első feltöltéstől a törlés utáni ellenőrzésig tartott, a PDF vizsgálatát is beleértve. Megszakítás után sem az intézményi, sem a személyes szolgáltató nem adta ki a későn elkészült fájlt. A feldolgozó leállításakor mindkettő 503-as választ adott már a feltöltés előtti ellenőrzésnél. Ezeket a próbákat és a négy elutasított forrást külön számoltuk. A tartós üzemi kapacitás és az operációs rendszer szintjén biztosított elkülönítés további mérést igényel.

[Unix-foglalatos mérés](https://openmanuscript.org/evidence/compute-loopback-311-unix-1.json) · [Külön mérés szabványos adatfolyamokkal](https://openmanuscript.org/evidence/compute-loopback-311-stdio-1.json)

**Draft 0.4.0.** A SPEC-230 képes JATS-átadási és részleges sikerre vonatkozó követelményeket kapott. A SPEC-240 az azonosító látható szövegét és kattintható célját külön ellenőrzi. Az eredmények nem jelentenek éles fogadóoldali vagy független megfelelőségi igazolást.

**SPEC-230 Draft 0.3.0.** Az ellenőrző megkülönbözteti az ismeretlen átadási kimenetelt, a fogadó által jelzett újrahasználatot, a két nyugtával igazolt azonos próbafájlt és az ütközést. Az azonos nevű nyomdai és interaktív PDF-ek ismételt átvitelét a tesztek egy OJS-cikken és egy teljes OMP-monográfián ellenőrzik mindkét rendszer 3.5.0-6-os verziójában.

**December 9-i kiegészítés · SPEC-170 Draft 0.3.0.** Három referenciateszt ellenőrzi a több bekezdésre bontott fordítás mentését és újranyitását, a jóváhagyás megőrzését javításkor, valamint az angol és a német változat újraértékelését a közös magyar forrás módosításakor. A következő próba a mentett adatok megnyitása egy második megvalósítással.

## Összevetés a Studio fejlesztéseivel — 2026. december 14. {/* #studio-reconciliation-2026-12-14 */}

Mind a 25 akkor regisztrált tervezetet összevetettük a Studio főágának [e18ddd5](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e18ddd5df85357dfc3abd415a973ddd99058500c) állapotával, az [LCC-01–13 felülvizsgálatával](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/lcc-program-review.md) együtt. A december 14-i jegyzékben 750 követelményazonosító szerepelt. Ez dátumhoz kötött áttekintés, nem követelményenkénti megfelelőségi eredmény. A korlátozott bizonyíték konkrét Studio-viselkedésre mutat. A kapcsolódó változás nem új megvalósítási állítás. A „nincs új állítás” nem jelent támogatáshiányt.

<EvidenceLink file="studio-spec-reconciliation-2026-12-14.json">Géppel olvasható áttekintés, rögzített forráshivatkozásokkal</EvidenceLink>.

{/* studio-spec-review:start */}

| Specifikáció | Bizonyíték szintje | Határ vagy következő próba |
|---|---|---|
| `OMI-SPEC-000` | Kapcsolódó változás | A helyi feldolgozás és a külön jóváhagyás erősíti a határt; független exportálókkal kell összevetni a védett kimeneteket. |
| `OMI-SPEC-100` | Kapcsolódó változás | Az offline olvasó csak olvasásra szolgál. A szerkeszthető szerkezetet és a jegyzetazonosítókat külön kell ellenőrizni hideg indítás után. |
| `OMI-SPEC-110` | Nincs új állítás | Nincs új horgonyfeloldási szerződés; közös mintán ellenőrizendő a bontás, egyesítés és a Unicode-tartomány újrakötése. |
| `OMI-SPEC-120` | Kapcsolódó változás | A cikk, a lapszám, a megjelenítés és a csatolt kép azonosítója külön marad a PKP-átadáskor. A hordozható objektumazonosság külön ellenőrzendő. |
| `OMI-SPEC-130` | Kapcsolódó változás | Az olvasói kimenetek nyilvános vetületet alkalmaznak; minden kiadási célon ellenőrizendő a bizalmas bírálat és megjegyzés kizárása. |
| `OMI-SPEC-140` | Korlátozott bizonyíték | Az OJS külön adja át a cikk- és lapszám-DOI-t. A megjelenő értéket, a linket és a metaadatot azonos forráshoz kell mérni; ez nem regisztrációs bizonyíték. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/adr-038-live-publication-ojs-handoff.md) |
| `OMI-SPEC-150` | Kapcsolódó változás | Az intézményi natív export csak szimulációban vizsgálja a tagságot. A tagsági és jogosultsági változásokat később valós környezetben kell ellenőrizni. |
| `OMI-SPEC-160` | Korlátozott bizonyíték | A kétböngészős próba kiszűri az együttszerkesztés elavult exportját. Ez nem igazolja a hordozható verziótörténetet. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/lcc-program-review.md) |
| `OMI-SPEC-170` | Korlátozott bizonyíték | A Studio bekezdésbontása a korábbi Draft eseteit követi. Ugyanazt a rendezett fordítást másik megvalósításban is meg kell nyitni és ellenőrizni. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/adr-029-translation-export-and-application-boundaries.md) |
| `OMI-SPEC-180` | Korlátozott bizonyíték | A helyi JATS/EPUB-ellenőrzés a kimenet lenyomatához kötött; a fogadó rendszer és a független PDF/X-ellenőrző megállapítása külön bizonyíték. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/local-publication-validation.md) |
| `OMI-SPEC-190` | Kapcsolódó változás | A feldolgozó kiválasztása nem ad kiadási vagy intézményi jogosultságot. A visszavonást a tényleges tagsági tárolón kell ellenőrizni. |
| `OMI-SPEC-200` | Kapcsolódó változás | A PKP próbafájl-átadás nem bírálat és nem jóváhagyás. Külön OJS/OMP-szereplőkkel és bizalmas/nyilvános nézettel ismétlendő. |
| `OMI-SPEC-210` | Nincs új állítás | A PDF-hivatkozás nem igazol új idézetleképezést; natív mentés után ellenőrizendők a csoportos helymegjelölések. |
| `OMI-SPEC-220` | Nincs új állítás | A kiadvány DOI-linkje nem bibliográfiai azonosság-összevonás. Az ütköző forrásállításokat külön kell ellenőrizni. |
| `OMI-SPEC-221` | Nincs új állítás | Az idézetkönyvtár-csere bizonyítéka külön kezelendő a kiadvány renderelésétől és a gyorsítótár újrafelhasználásától. |
| `OMI-SPEC-225` | Kapcsolódó változás | Az export pontos bemenete kéziratot és beágyazott elemeket tartalmazhat; bizalmasan kezelendő, a lenyomat nem igazolja a forrásjogokat. |
| `OMI-SPEC-230` | Korlátozott bizonyíték | A natív lapszám-PDF/HTML külön átadás a cikkenkénti JATS-tól és képektől. A részleges siker, az azonos fájlnév elkülönítése, a névtelen letöltés és az aratás külön ellenőrzés. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/adr-038-live-publication-ojs-handoff.md) |
| `OMI-SPEC-240` | Korlátozott bizonyíték | A helyi előnézet, a PDF-tördelés, a DOI-szöveg és -link, valamint a kimeneti bájtok külön vizsgálandók a szolgáltatói nyilatkozattól és a nyomdai megfeleléstől. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/pdf-environment.md) |
| `OMI-SPEC-300` | Kapcsolódó változás | Az aláírt munkaállomáscsomag kezelése nem hordozható OMI-bővítmény-életciklus; a telepítés és visszaállítás csomagolt rendszerenként tesztelendő. |
| `OMI-SPEC-310` | Korlátozott bizonyíték | Az egyeztetett feldolgozói szerződés és bájtkötés nem igazol szolgáltatók közti végrehajtást vagy távoli véglegesítést. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/pdf-compute-provider.md) |
| `OMI-SPEC-320` | Nincs új állítás | A szolgáltatói nyugták, csomagmetaadatok és csak olvasható olvasói pillanatképek nem módosítják a kanonikus konténersémát. |
| `OMI-SPEC-330` | Kapcsolódó változás | A helyi munkaállomás-archívumok külön bizalmi és telepítési szabályokat alkalmaznak; nem kéziratkonténerek. |
| `OMI-SPEC-340` | Korlátozott bizonyíték | A korlátozott PDF-rekonstrukció importsegédlet, nem oda-vissza megőrzés és nem OCR. A forrásbájtok megtartandók, az olvasási sorrend és tördelés vesztesége jelzendő. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/local-pdf-import.md) |
| `OMI-SPEC-350` | Korlátozott bizonyíték | Az automatizált próbák, a konkrét fájl mérései, a fizikai eszközpróbák és a független validálás külön szintek. Nincs életciklus-előrelépés. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/lcc-program-review.md) |
| `OMI-SPEC-360` | Nincs új állítás | Az offline kiadványolvasó nem igazolja a kutatási projekt erőforrásainak tartós azonosságát és helyreállítását. |

{/* studio-spec-review:end */}

A helyi renderelés forgalmi mérése nem szünteti meg a hitelesítés, együttszerkesztés és publikálás hálózati forgalmát. Referenciaszolgáltató vagy intézményi szimuláció nem igazol éles intézményi feldolgozót. A natív fájlátvételi nyugta nem igazol nyilvános elérhetőséget vagy külső JATS-aratást. Az állapot módosítása előtt a tényleges fogadót a pontos telepített verziókkal kell próbálni.

## A 25 modell felülvizsgálata – 2026. december 8.

Az akkor aktív 25 tervezetben 740 követelményazonosító szerepelt. A táblázat modellenként mutatja a megvizsgált példákat és a következő ellenőrizhető lépést. A 240-es, 350-es és 360-as modellhez futtatható PDF-, lefedettségi és projektellenőrzés tartozik. A CI a forrásváltozathoz kötött követelményjegyzéket `core-requirement-inventory.json` néven teszi elérhetővé.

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
