---
title: Open Manuscript Studio – az OMI-SPEC-240 megvalósítási profilja
sidebar_label: A Stúdió OMI-SPEC-240 profilja
sidebar_position: 3
description: Az OMI-SPEC-240 0.4.0 tervezetének 58 követelménye, a Stúdió megvalósítási állapota és a nyomdai próbák mérési eredményei.
---

# Open Manuscript Studio – az OMI-SPEC-240 megvalósítási profilja

| Adat | Érték |
|---|---|
| A megvalósítási profil verziója | `0.3.1` |
| Vizsgált specifikáció | `OMI-SPEC-240@0.4.0` – aktív tervezet |
| Vizsgált Stúdió-kiadás | [1.0.0, `43a6f63`](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/43a6f6363984c995edee4d226112ac8c0cc394f7) · [5692-es webes build](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52279513799/job/161689318250) |
| Korábbi webes megfigyelés | [1.0.0-rc.8, 4890-es build, `05e9171`](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/05e91718205b6ca80e945eab6ebe2c5ca0d70be5) |
| Felülvizsgálat | 2026. december 28. |
| Minősítés | **Részleges megvalósítás** |
| Formális megfelelőségi nyilatkozat | Nincs. Jóváhagyott megfelelőségi tesztcsomag még nincs közzétéve. |

A [megjelenítési és kiadványprofil-modell](../specifications/rendering-publication-profile-model.md) szabályozza, hogyan lesz a kéziratból a kiadói profil, a stílus és a célformátum alapján kiadvány. A Stúdió a nyomtatási és interaktív PDF-et, a szemantikus HTML-t és a CSS-stílusexportot külön kezeli. A JATS-kiadást is ellenőrzi. Az eredeti kézirat szövegétől elkülönítve tárolja a tördelési korrekciókat.

## A Stúdió 1.0.0 eredményei

Mind a [nyolc profilteszt](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52279513833/job/161676025861) sikerült. A [tesztek](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/43a6f6363984c995edee4d226112ac8c0cc394f7/tests/publication-profile.test.ts) ellenőrzik, hogy a profil alkalmazása megőrzi a kézirat szakaszait (REQ-RPP-001). Vizsgálják a hiányzó szerzői adatokat, a feloldatlan hivatkozásokat, a stílusbeállítások felülírását és a profilexport megismételhetőségét is.

A [nyomdai teszt](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52279513958) PDF/X-4 és PDF/X-1a mintákat állított elő. Az elkészült fájlok [külön ellenőrzése](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52279513958/job/161676747844) részleges bizonyíték a REQ-RPP-243 követelményhez. Az alábbi geometriai mérések továbbra is az eredeti próbanyomatokra vonatkoznak. [A kiadás összesített értékelése](./implementation-status-matrix.md#studio-1-0-0) ismerteti a vizsgálat határait.

## Mit igazolnak a nyomdai próbák?

A két jelölési próbanyomat a [Stúdió RC8 nyomdai előkészítőjével](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/fce4885d861db1473b76d5cbc065e9949ad3842c/server/src/services/pressPdfPython.ts) készült, a végső nyomdai konverzió előtt. Ezeket külön OMI-eszköz mérte meg. Az oldalhatárok és a tükrözött margók referenciaellenőrzéséhez más programmal készültek a minták.

| Próbanyomat | Forrás | Mérési eredmény |
|---|---|---|
| [A5-ös oldalhatárok](https://openmanuscript.org/examples/omi-spec-240/page-box-review/a5-proof.pdf) | ReportLab | 2 oldal, 148 × 210 mm vágott méret, élenként 3 mm kifutó és további 5 mm a papír széléig. A tűrés 0,05 mm. |
| [Vágójelek](https://openmanuscript.org/examples/omi-spec-240/crop-mark-review/a5-crop-proof.pdf) | Studio RC8 | Mindkét oldalon 8 látható vonalszakasz, összesen 16. |
| [Illesztőjelek](https://openmanuscript.org/examples/omi-spec-240/registration-mark-review/a5-registration-proof.pdf) | Studio RC8 | Mindkét oldalon 4 látható illesztőjel, összesen 8. A mérés az összetett képre vonatkozik. |
| [Tükrözött margók](https://openmanuscript.org/examples/omi-spec-240/facing-margin-review/a5-facing-proof.pdf) | LibreOffice Writer | A bal margó három egymást követő oldalon megközelítőleg 26, 16 és 26 mm. A tűrés 0,20 mm. |

A [specifikáció magyar oldaláról](../specifications/rendering-publication-profile-model.md) elérhetők a minták és a beállításaik. Az oldalhatárok, a látható jelek és a szövegtükör külön mérést igényelnek. A nyomdai festékek színkivonatai és a végleges PDF/X megfelelősége külön vizsgálattal igazolhatók.

## Követelményenkénti állapot

A **megvalósítva** minősítés a megjelölt Stúdió-funkcióra vonatkozik. A **részleges** sorok megnevezik a további vizsgálatot igénylő eseteket. A **nem igazolt** állapothoz hiányzik a megfelelő Stúdió-bizonyíték. A **referenciamérés** az OMI külön ellenőrzőjének eredménye.

Az első 37 követelmény besorolása a [2026. szeptemberi Stúdió-vizsgálatból](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/63e391d8a3e0191ec2b24e494664df30d66f43e3) származik. A decemberi felülvizsgálat a 232–252. követelménnyel egészíti ki ezt a felmérést.


### Kézirat és kiadványprofil

| Követelmény | Állapot | Igazolt működés és korlátok |
|---|---|---|
| `REQ-RPP-001` | **Megvalósítva** | A kiadvány a kanonikus kéziratból készül. A kiadványstílus és a tördelési korrekció a kiadványrétegben marad. |
| `REQ-RPP-002` | **Megvalósítva** | A kiadói adatok és szabályok az újrafelhasználható tipográfiai stílustól elkülönítve szerkeszthetők. |
| `REQ-RPP-003` | **Nem igazolt** | Az ismeretlen profil- és stílusbővítmények változatlan visszaexportálása még ellenőrizendő. |
| `REQ-RPP-004` | **Részleges** | A JATS-, HTML- és PDF-kimenet jelzi az ismert hibákat. A nem támogatott stílusszabályok jelzése még nem egységes. |
| `REQ-RPP-005` | **Részleges** | A kézirat, a profil és a renderelő bemenetei azonosíthatók. Az összes erőforrás és célformátum kombinációjára nincs megismételhetőségi próba. |

### Kiadói adatok és újrafelhasználható stílusok

| Követelmény | Állapot | Igazolt működés és korlátok |
|---|---|---|
| `REQ-RPP-010` | **Megvalósítva** | A névvel ellátott stílusok között mindig megmarad legalább egy érvényes, kiválasztható stílus. |
| `REQ-RPP-011` | **Megvalósítva** | A kiadói adatok a szerzői és közreműködői adatoktól elkülönülnek. |
| `REQ-RPP-012` | **Megvalósítva** | A kiadó arculata, azonosítói és jogi közlései a kézirattól és a tipográfiától függetlenül módosíthatók. |
| `REQ-RPP-013` | **Megvalósítva** | A tipográfia és az oldalgeometria a stílusban szerkeszthető, a kiadói és kéziratadatok megőrzésével. |
| `REQ-RPP-020` | **Megvalósítva** | A megjelenítés a kézirat szemantikai szerepeihez igazodik. Az IDML-stílusnevek az importáláskor segítik a megfeleltetést. |
| `REQ-RPP-021` | **Megvalósítva** | A stílus alkalmazása megőrzi az objektumok, szerzők és hivatkozások azonosítóit. |
| `REQ-RPP-022` | **Részleges** | A bekezdésstílusok örökölhetők. A körkörös öröklés elutasítását még minden importálási útvonalon ellenőrizni kell. |
| `REQ-RPP-023` | **Megvalósítva** | Az IDML-stílusok újrafelhasználható OMI-szerepekhez rendelhetők. |

### Célformátumok, erőforrások és felülírások

| Követelmény | Állapot | Igazolt működés és korlátok |
|---|---|---|
| `REQ-RPP-030` | **Megvalósítva** | A nyomtatási és az interaktív PDF eltérő célformátum, saját hivatkozáskezeléssel. |
| `REQ-RPP-031` | **Megvalósítva** | A szemantikus HTML-ből kimarad a rögzített lapméret, az élőfej, az oldalszámozás és a kényszerített oldaltörés. |
| `REQ-RPP-040` | **Részleges** | A betűhelyettesítés és a renderelési bemenetek azonosítása rendelkezésre áll. Egyes tördelést módosító helyettesítések jelzése még ellenőrizendő. |
| `REQ-RPP-041` | **Megvalósítva** | A kereskedelmi betűkészleteket a kiadó külön erőforrásként biztosíthatja. |
| `REQ-RPP-050` | **Részleges** | A stílus, profil, célformátum és egyedi felülírás sorrendje a vizsgált esetekben meghatározott. A teljes tulajdonságkészlethez még hiányoznak a próbák. |
| `REQ-RPP-051` | **Megvalósítva** | A tördelési felülírások eltávolíthatók, és a kiadványrétegben maradnak. |

### Hivatkozások és jegyzetek

| Követelmény | Állapot | Igazolt működés és korlátok |
|---|---|---|
| `REQ-RPP-060` | **Megvalósítva** | Az idézés megjelenése módosítható, miközben a hivatkozott mű és a pontos hely azonosítója megmarad. |
| `REQ-RPP-061` | **Részleges** | A lábjegyzetek és végjegyzetek kapcsolata megmarad a vizsgált kimeneteken. A teljes célformátumonkénti ellenőrzés hiányzik. |

### Hibakezelés

| Követelmény | Állapot | Igazolt működés és korlátok |
|---|---|---|
| `REQ-RPP-100` | **Megvalósítva** | A megjelenítés és a sikertelen IDML-import megőrzi a kanonikus kéziratot. |
| `REQ-RPP-101` | **Részleges** | A kiadási ellenőrzés jelzi az ismert korlátozásokat és helyettesítéseket. A jelzések még nem fednek le minden tulajdonságot. |
| `REQ-RPP-102` | **Nem igazolt** | Az utolsó érvényes állapot megőrzése sikertelen szerkesztés vagy import után még nem minden útvonalon igazolt. |

### Biztonság, adatvédelem és a kimenet eredete

| Követelmény | Állapot | Igazolt működés és korlátok |
|---|---|---|
| `REQ-RPP-200` | **Megvalósítva** | Az importálás és a kiadványkészítés a kéziratot, a profilt és az IDML/XML-adatokat külső bemenetként kezeli. |
| `REQ-RPP-201` | **Megvalósítva** | Az importált parancsfájlok és aktív tartalmak végrehajtását az érintett feldolgozási utak kizárják. |
| `REQ-RPP-202` | **Megvalósítva** | Az IDML/XML-import elutasítja a veszélyes deklarációkat. A JATS-ellenőrzés rögzített helyi erőforrásokat használ. |
| `REQ-RPP-203` | **Részleges** | A PDF-renderelő korlátozza a külső erőforrások betöltését. Az összes célformátumra közös szabály még hiányzik. |
| `REQ-RPP-204` | **Részleges** | A szerepkörökhöz és a kettős anonim bírálathoz eltérő nézetek tartoznak. A személyes adatok kizárása minden kiadványkimeneten külön vizsgálatra vár. |
| `REQ-RPP-205` | **Megvalósítva** | Az IDML-feldolgozás biztonságos hibaüzeneteket jelenít meg. |
| `REQ-RPP-206` | **Részleges** | A kiadási kísérőfájl azonosítja a kéziratot, a profilt, a kimenetet és a renderelőt. Az archív hitelesítés külön feladat. |

### Akadálymentesség és nyelvi beállítások

| Követelmény | Állapot | Igazolt működés és korlátok |
|---|---|---|
| `REQ-RPP-220` | **Megvalósítva** | A szemantikus kimenet megőrzi a címsorokat, a támogatott képleírásokat és a táblázatok szerkezetét. |
| `REQ-RPP-221` | **Megvalósítva** | A HTML-csomag olvasható dokumentumszerkezetet ad át. |
| `REQ-RPP-222` | **Nem igazolt** | A címkézett, akadálymentes PDF szerkezete és olvasási sorrendje további ellenőrzést igényel. |
| `REQ-RPP-223` | **Részleges** | Az interaktív kimenet megőrzi a támogatott hivatkozásokat. A hivatkozásszövegek, célok és billentyűzetes kezelés teljes tesztje még hiányzik. |
| `REQ-RPP-230` | **Részleges** | A betűhelyettesítési sorrend beállítható. A hiányzó írásjelek és betűalakok jelzése csak részben igazolt. |
| `REQ-RPP-231` | **Megvalósítva** | A nyomtatási elválasztás nyelvfüggő és megőrzi a kézirat karaktereit. |

### Nyomdai előállítás és referenciaértékelés – a 0.2.0 újdonságai

| Követelmény | Állapot | Igazolt működés és korlátok |
|---|---|---|
| `REQ-RPP-232` | **Részleges** | A Stúdió rögzíti a profil és a renderelő bemeneteit. A hiányzó szülőstílus és a hibás stílusverzió elutasítása csak részben igazolt. |
| `REQ-RPP-233` | **Nem igazolt** | A referenciaellenőrző megkülönbözteti a hiányzó, a törölt és a nulla értéket. Ennek megőrzése a Stúdió importálási, szerkesztési és exportálási útvonalain még ellenőrizendő. |
| `REQ-RPP-234` | **Részleges** | A nyomdai feldolgozás külön kezeli a vágott méretet, a kifutót és a papírméretet. A közzétett mérés egy A5-ös beállítás minden élére kiterjed. |
| `REQ-RPP-235` | **Részleges** | A Stúdió kezeli az oldalpárokat. A háromoldalas Writer-minta a margók referenciaellenőrzését igazolja. A Stúdió kimenetéhez külön kalibrációs minta szükséges. |
| `REQ-RPP-236` | **Részleges** | Az oldalstílusok szakaszonkénti élőfejet és generált oldalszámot kezelnek. A beillesztett üres oldalakhoz célformátumonkénti ellenőrzés szükséges. |
| `REQ-RPP-237` | **Részleges** | A jegyzet folytatása beállítható. Az átfedés, a levágás és a szövegvesztés kizárását még nem ellenőrizték minden elrendezésben. |
| `REQ-RPP-238` | **Részleges** | A nyomtatási elválasztás figyelembe veszi a kézirat nyelvét. A helyettesítő betűforrás azonosítása és jelzése célformátumonként még hiányos. |
| `REQ-RPP-239` | **Részleges** | A Stúdió kezeli a négyszínnyomás és a direkt színek beállításait. A megnevezett festékek tényleges megjelenését a színkivonatokon külön kell ellenőrizni. |
| `REQ-RPP-240` | **Megvalósítva** | A nyomdai feldolgozó SHA-256-ellenőrzőösszeggel azonosítja az ICC-profilt, és ellenőrzi a nyomdai PDF-be ágyazott kimeneti profilt. |
| `REQ-RPP-241` | **Részleges** | Két külön Stúdió-próbanyomat igazolja a vágójelek és az illesztőjelek elhelyezését. A színskála, az oldalinformáció és a jelek levágása további próbákat igényel. |
| `REQ-RPP-242` | **Részleges** | A raszterezés és a rácsozás beállításai a kívánt kimenetet rögzítik. A tényleges rácsozást a levilágító vagy a raszterfeldolgozó eredménye igazolhatja. |
| `REQ-RPP-243` | **Részleges** | A nyomdai szolgáltatás jelzi, hogy lefutott-e a független PDF/X-ellenőrzés. Az előkészítési mintákhoz nincs PDF/X- vagy PDF/A-minősítés. |
| `REQ-RPP-244` | **Nem igazolt** | Az OMI referenciaeszköze külön, verzióhoz kötött képességigazolást fogad. Ez a Stúdió egyes renderelőinél még ellenőrizendő. |
| `REQ-RPP-245` | **Részleges** | A Stúdió jelzi az ismert kiadási akadályokat. Még ellenőrizni kell, hogy minden érvényes, de nem támogatott szabály megakadályozza-e a teljes hűségűnek minősítést. |
| `REQ-RPP-246` | **Részleges** | A kiadási kísérőfájl és a nyomdai jelentés rögzíti az ellenőrzőösszegeket és az eredményeket. Az igényelt és a ténylegesen végrehajtott műveletek elkülönítését minden célformátumban vizsgálni kell. |
| `REQ-RPP-247` | **Referenciamérés** | A helyi OMI-ellenőrző korlátozott méretű konfigurációkat vizsgál. Az eredmény erre az ellenőrzőre vonatkozik. |

### A PDF fizikai méreteinek ellenőrzése – a 0.3.0 újdonságai

| Követelmény | Állapot | Igazolt működés és korlátok |
|---|---|---|
| `REQ-RPP-248` | **Referenciamérés** | A referenciaeszköz a konkrét PDF és a konfiguráció ellenőrzőösszegéhez köti az oldalszámokat, az elvárt és mért méreteket, a mértékegységet és a tűrést. |
| `REQ-RPP-249` | **Referenciamérés** | Az ellenőrző fizikai élenként mér, figyelembe veszi az elforgatást és a PDF koordinátaegységét. A mért eltérés akkor is megmarad, ha másik adat hiányzik. |
| `REQ-RPP-250` | **Referenciamérés** | A jelentés feltünteti a mérési korlátokat és a bizonytalan eredményt. A látható jelek, a tükrözött margók és a PDF/X-megfelelőség külön vizsgálatot igényel. |

### A DOI-szöveg és a link vizsgálata – a 0.4.0 újdonságai

| Követelmény | Állapot | Bizonyíték és korlát |
|---|---|---|
| `REQ-RPP-251` | **Részleges** | A Studio teszteli a megfelelő cikkhez mutató DOI-linket és annak elhagyását. A tényleges lapszámban és a kivágott cikkben a látható feliratot is ugyanahhoz az OJS-adathoz kell mérni. |
| `REQ-RPP-252` | **Referenciamérés** | Az [OMI ellenőrző](../specifications/rendering-publication-profile-model.md) a pontos PDF-et és vizsgálati tervet köti a fizikai oldalakhoz. Nem igazolja a felirat és kattintható terület egybeesését, a DOI feloldását vagy a Studio teljes megfelelőségét. |

## Mi szükséges a teljes megfelelőség igazolásához?

A fennmaradó feladatok közé tartozik az ismeretlen stílusbővítmények, a körkörös öröklés és az erőforrás-helyettesítés ellenőrzése. A jegyzeteket és az olvasási jogosultságokat minden támogatott kimeneten vizsgálni kell. Az akadálymentes PDF-hez a címkézés és az olvasási sorrend önálló tesztet igényel. A nyomdai kimenetnél további Stúdió-próbanyomat szükséges a tükrözött margókhoz, a színkivonatokhoz és a független PDF-ellenőrzéshez.

A kiadvány munkafolyamatát az OMI-SPEC-230 írja le. Az itt szereplő minősítés az OMI-SPEC-240 szerinti megjelenítésre vonatkozik. A [részletes angol profil](https://openmanuscript.org/docs/governance/studio-omi-spec-240-implementation-profile/) felsorolja a vizsgált forrásfájlokat és a kiadási bizonyítékokra vonatkozó feltételeket is.

## Változások

- **2026. december 28. · 0.3.1** – A stabil Stúdió 1.0.0 profiltesztjei és nyomdai vizsgálata. A korábbi mérések eredeti hatóköre változatlan.

- **2026. december 14. · 0.3.0** – A 0.4.0 tervezet mind az 58 követelményének besorolása, a korábbi próbák változatlan megőrzésével.
- **2026. december 8. · 0.2.0** – A profil az OMI-SPEC-240 0.3.0 tervezetének mind az 56 követelményét lefedi, a négy nyomdai próba eredetével és mérési eredményével együtt.
- **2026. szeptember 18. · 0.1.0** – Az első felmérés az OMI-SPEC-240 0.1.0 tervezetében szereplő 37 követelményt vizsgálta.
