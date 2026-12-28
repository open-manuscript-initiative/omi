---
title: Kutatási modulok az Open Manuscript Stúdióban
sidebar_label: Kutatási modulok
description: Az Open Manuscript Stúdió szakterületi kutatási moduljainak jelenlegi funkciói és korlátai.
slug: /studio/research-modules
---

# Kutatási modulok az Open Manuscript Stúdióban

**Frissítve 2026. december 28-án.** A leírás a [Stúdió forráskódjának](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/43a6f6363984c995edee4d226112ac8c0cc394f7) stabil 1.0.0-s változatát követi. A telepített webes és terjesztett alkalmazásverziókról az [aktuális állapotoldal](/status) tájékoztat.

A Stúdió opcionális kutatási moduljai a tudományos forrásfeldolgozást, az adatgyűjtést és az elemzést támogatják a kézirat készítése előtt és közben. A **Kutatás → Modulok** menüben vagy a kutatási modulok beállításaiban aktiválhatók a szükséges szakterületi eszközök. Az elérhetőséget a telepítés rendszergazdája szabályozza; minden felhasználó maga választja ki az adott munkatérben aktív modulokat. A kéziratszerkesztő eszköztárának kutatási ikonja az ezt támogató felületeken megnyitja a kutatási oldalsávot is, ahol az aktív modulok között lehet váltani és azok sorrendje módosítható.

## Fejlesztés és ellenőrzés

A <a href="/hu/kutatasi-modulok/">modulnyilvántartásban</a> külön követheted a feladatokat, a teszteredményeket, a PR-eket és az útmutatók frissítését. A kezdőadatok a december 20-i állapotot mutatják. A változtatások az adott böngészőben maradnak, a GitHub és a Stúdió adatait nem módosítják. A teljes nyilvántartást JSON-fájlba, a szűrt listát CSV-fájlba mentheted.

<details>
<summary>A munkalista megnyitása ezen az oldalon</summary>

<iframe title="A Stúdió kutatási moduljainak munkalistája" loading="lazy" src="/hu/kutatasi-modulok/" style={{width: '100%', height: '82vh', minHeight: '560px', border: 0}} />

</details>

## Elérhető modulok

A beépített katalógus jelenleg **20 kutatási modult** tartalmaz. Az alábbi lista a magyar megnevezések szerinti ábécérendet követi. A kulturális örökség funkciói a régészeti modulba épültek be. A Transkribus a kritikai szövegkiadás választható eszköze, nem külön modul.

| Modul | Jelenlegi funkciók |
| --- | --- |
| **Családfák és genealógia** | Személyek, intézmények, események, helyek, rokonsági kapcsolatok és forráshivatkozások szerkesztése, generációk ábrázolása. A Kapcsolati hálók modullal közös hordozható gráfprojekt; GEDCOM-, GEXF- és GraphML-import, SVG- és CSV-export. |
| **Irodalomtudomány** | TXT- és Markdown-import; kiadások, források és jogok nyilvántartása; motívumok, narratíva, poétika és intertextualitás annotálása; művek kapcsolatai, konkordancia és szógyakoriság. JSON-projekt- és annotációs CSV-export. |
| **Jogi források és hivatkozások** | Joghatóság, hivatkozás, dátum, forráslink és mentett jogszabályváltozatok nyilvántartása; két változat összevetése. Külső EUR-Lex-, InfoCuria-, ENSZ-szerződéstári, római jogi és vatikáni kánonjogi keresések. |
| **Kapcsolati hálók** | Személyek, intézmények és más entitások közötti kapcsolatok szerkesztése és vizualizálása; GEDCOM-, GEXF- és GraphML-import, hordozható projekt mentése és megnyitása, SVG- vagy kapcsolati CSV-export. Közös adatkészlet a Családfák és genealógia modullal. |
| **Kísérleti és laboratóriumi kutatás** | Vizsgálatok, protokollok, anyagok, műszerek és kalibrálás, kísérleti eljárások, mérések és kutatási eredményfájlok nyilvántartása; JSON-import és -export. Adatbázis-keresés: INSPIRE-HEP, PubChem, GBIF, OpenAlex, USGS ScienceBase és ERIC. |
| **Korpusz és nyelvészeti annotáció** | DOCX-, TXT- és Markdown-import; konkordanciakeresés szövegkörnyezettel, nyelvészeti annotáció és párhuzamos szövegek illesztése; JSON- és CSV-export. Keresés a CLARIN Virtual Language Observatory katalógusában. |
| **Kritikai szövegkiadás (a felületen: Kritikus szövegkiadás)** | Kézirati tanúk, átírások és szöveghelyhez kötött variánsok rögzítése; olvasatok összevetése és kritikai apparátus; JSON- és TEI XML-export. OpenAlex-keresés és opcionális Transkribus-felismerés beállított fiókkal. |
| **Kutatási adatok és reprodukálhatóság** | Kutatási eredmények összekapcsolása verziókkal, repozitóriumokkal, tartós azonosítókkal, licencekkel és megjegyzésekkel; SHA-256 fájlellenőrzőösszeg készítése a fájltartalom tárolása nélkül. JSON-export és Zenodo-keresés. |
| **Matematika** | LaTeX-képletek létrehozása tört-, gyök-, összeg-, integrál-, mátrix- és más sablonokkal, valamint megjelenített előnézettel; szerkeszthető egyenletek beszúrása a kéziratba opcionális címkével és képaláírással. Szerkeszthető függvényábrák, közös tengelyhatárok és mentett mintapontok. |
| **Mechanika** | Statika, gerendák, rácsos tartók, szilárdságtan, rezgések és lineáris végeselemes számítások. A Mohr-kör és az ideális Euler-féle kihajlás vizsgálata a modell feltételei mellett értelmezhető. [Magyar útmutató](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/43a6f6363984c995edee4d226112ac8c0cc394f7/docs/mechanics.hu.md). |
| **Orvostudomány és egészségtudomány** | Vizsgálati terv, regisztráció, beavatkozás, összehasonlítás, végpontok, összesített eredmények, nemkívánatos események és etikai adatok dokumentálása. PubMed-, Europe PMC- és ClinicalTrials.gov-keresés, kiválasztott bibliográfiai hivatkozások átvétele utólagos ellenőrzéssel. JSON-export; nem betegnyilvántartó vagy diagnosztikai eszköz. |
| **Paleográfia és kézírás-felismerés** | Szkennelt képek és PDF-oldalak feldolgozása; ellenőrzött írásminták, sorfelismerés, kiegyenesítés és korrekció, betű- és szócsoportok szerkesztése, hasonló írásképek keresése és átírás. Kísérleti helyi HTR-modellek tanítása, külön tesztlapon mérése és önálló mentése. JSON-projekt- és TXT-olvasatexport. Minden javaslatot kutatónak kell ellenőriznie. |
| **Pszichológia** | Mérőeszközök, verziók, nyelvek, használati jogok, pontozási és hiányzó válaszokra vonatkozó szabályok, a kutató által megadott pszichometriai eredmények és etikai adatok rögzítése. PubMed-, Europe PMC- és ClinicalTrials.gov-keresés; külső PsychArchives-, APA PsycInfo- és WHO ICTRP-hivatkozások. JSON-export; nincs automatikus diagnózis vagy pszichometriai pontszámítás. |
| **Régészet és kulturális örökség** | Régészeti kontextusok, rétegek, leletek, minták és források rögzítése. A beépített kulturálisörökség-munkatér tárgyakat, jogokat, provenienciát és képrészleteket kezel. JSON-adatcsere; külső keresés a Pleiades, ARIADNE és Open Context portálokon. |
| **Statisztikai elemzés és adatok** | CSV-/TSV-adatok vagy laboratóriumi mérések importja; mintanagyság becslése és randomizálás, kutatási terv és eltérések rögzítése; leíró statisztika, hisztogram, Welch-féle t-próba, egyutas ANOVA és lineáris regresszió. JSON-jelentés és randomizálási CSV; külső Eurostat- és uniós nemzeti statisztikai hivatali keresések. |
| **Társadalomtudományi kutatási adatok és módszerek** | Kutatási terv és etikai megjegyzések, kódkönyv és kiválasztott átiratrészletek kódolása. ERIC- és OpenAlex-keresés; csak anonimizált kutatási adatokkal használható. |
| **Térbeli kutatás és GIS** | Térbeli objektumok, korszakok, koordináták, források és megjegyzések kezelése. GeoJSON-import és -export, WGS 84 koordináták. Kutatási adatkezelő, nem teljes körű GIS-alkalmazás. |
| **Történelem és levéltár** | Keresés a Stúdióban az Europeana és az amerikai National Archives Catalog adatbázisában. További választható levéltári források külső kereséshez: eLevéltár, román nemzeti levéltárak, olasz Archivi Nazionali (ICAR), SIUSA és más európai portálok. |
| **Vallási szövegek és források** | Keresés a Sefaria zsidó szöveg- és kommentárgyűjteményében, rövid hivatkozott részletek megjelenítése. Biblia-, Korán- és buddhista szövegportálok külső hivatkozással. |
| **Zenetudomány** | Tömörítetlen MusicXML és támogatott MIDI-hangesemények importja; zenei események nyilvántartása ütem, ütés, szólam, hangmagasság, időtartam és felvételi időpont szerint. JSON-export; külső RISM- és MusicBrainz-keresés. Kottát nem jelenít meg. |

## Mechanika két terhelési példán {/* #mechanics */}

1. Nyisd meg a **Mechanika** kezdőmodelljét. A 6 méteres gerendát középen 12 kN erő terheli. Mindkét támasznál 6 kN a függőleges reakció, középen 18 kN·m a hajlítónyomaték.
2. Készíts másolatot a teheresetről. Töröld a pontterhet, majd adj meg a teljes hosszon egyenletes, lefelé ható terhet (−2 kN/m). A két támaszerő változatlan, a legnagyobb hajlítónyomaték 9 kN·m-re csökken.
3. Mentsd a teheresetet a forrásával együtt. A **Beszúrás → Kutatási modulok** menüben ellenőrizd a kivonatot. Ha később módosítod a terhelést, az új eredményt ismét be kell illesztened. A számítás megismétléséhez őrizd meg a JSON-fájlt is.

A gerenda végeselemes modellje lineáris, tömör téglalap keresztmetszettel számol. Az Euler-féle kritikus erő ideális, egyenes, központosan nyomott rúdra vonatkozik. A számítás önmagában nem igazolja a szabvány szerinti megfelelést.

## Projekt, kód és kapcsolt eredmények {/* #code-results */}

Az **Új projekt** lehetőséggel több forrásfájlt kezelhetsz együtt. A **Projekt ellenőrzése** megmutatja a hiányzó fájlokat és a körkörös függőségeket. Válaszd ki az **Indítófájl** mezőben a futtatandó programot, majd indítsd el a **Helyi futtatás** műveletet.

A Stúdió Python-futtatójában így ábrázolhatsz két függvényt.

```python
import omi
omi.plot(["sin(x)", "cos(x)"], -6.28, 6.28)
```

Ugyanezt kód nélkül a **Beszúrás → Kutatási modulok → Matematika → Függvényábra** menüben próbálhatod ki. Írd külön sorba a `sin(x)` és a `cos(x)` kifejezést. Legfeljebb négy görbét rajzolhatsz közös tengelyekre. A kézirat a képleteket és a mintapontokat is megőrzi. A mintavétel kihagyhat keskeny csúcsokat vagy szakadásokat, ezért ellenőrizd az ábrát a kérdéses helyeken.

Ha táblázatot vagy grafikont kapcsolsz egy kódblokkhoz, újrafuttatás után összevetheted a két eredményt. Jóváhagyás után frissül a kézirat. A GitHubra külön kiválaszthatod a jóváhagyott forrásfájlokat. A teljes `.omi` csomagot csak saját, helyi, meg nem osztott projektből mentheted privát tárolóba. [A kódszerkesztő részletes útmutatója](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/43a6f6363984c995edee4d226112ac8c0cc394f7/docs/code-editor.hu.md)

## LaTeX-projekt szerkesztése {/* #latex */}

1. A **Munkaterület** menüben nyisd meg a **LaTeX-forrás** nézetet. A **Kódszerkesztő** felől is ugyanezt a piszkozatot éred el. Ha ZIP-fájlt nyitsz meg, tartsd meg az eredetit, válaszd ki a fő `.tex` fájlt, majd ellenőrizd a fejezetek, az ábrák és a bibliográfiai fájlok listáját.
2. Szerkeszd az egyik fejezetet. Az előnézetben nézd át a lábjegyzeteket, a kereszthivatkozásokat, a bibliográfiai kulcsokat és a PDF-ábrákhoz kiválasztott oldalakat. Az **Alkalmazás a kéziratra** gombbal vezesd át a változásokat. A frissített ZIP-et külön mentsd el.
3. Helyi PDF-készítéshez párosítsd a [Dockerben futó eszközöket](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/43a6f6363984c995edee4d226112ac8c0cc394f7/scripts/code-tools/README.md). Csak megbízható projektet fordíts. Választhatsz pdfLaTeX, XeLaTeX és LuaLaTeX között, a bibliográfiához pedig BibTeX vagy Biber használható.

Kapcsolt eredmények összevetéséhez válassz egy vagy több kulcsoszlopot. A sorok átrendezése azonos értékek mellett is megváltoztathatja a vonaldiagramot. Csere előtt nézd át az ábrát.

## ReadCube-hivatkozások átvétele {/* #readcube */}

A hivatkozások vagy az integrációk között nyisd meg a **ReadCube (Papers)** panelt. Keress a helyben megnyitott CSV-, RIS- vagy BibTeX-fájlban, majd válaszd ki az átvenni kívánt tételeket. A kézirat hivatkozásait vagy csak az irodalomjegyzéket külön is exportálhatod.

Az Enterprise-kapcsolat előzetes funkció. Használatához intézményi hozzáférés és szerveroldali beállítás szükséges. A lekérés csak olvasásra szolgál. Az új és módosult rekordok közül te választod ki, melyeket alkalmazza a Stúdió.

## Kutatási adatok, kéziratba illesztés és hordozhatóság

A kutatási rekordok többsége a kézirattól elkülönítve, felhasználóhoz és munkatérhez kötött helyi tárhelyen marad. Modultól függően JSON-projekt vagy szakterületi formátum (például CSV, TEI XML vagy GeoJSON) exportálható. A statisztikai adatkészletek lehetőség szerint IndexedDB-t használnak. A paleográfiai munkatér helyben megőrizheti a forrásképeket; az eredeti felvételeket külön is tartsuk meg, és a projektről készítsünk biztonsági másolatot. Részletes [paleográfiai útmutató](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/464f8007f944fe37a076adc7d7db7789d042cd0a/docs/palaeography.hu.md).

A paleográfiai projekt JSON-formátuma (legfeljebb v7) az olvasatokat és a sorgeometriát tartalmazza; a forrásképeket és modellsúlyokat nem. A HTR-modellek választható, helyi fiókhoz/munkatérhez rendelt eszközök: külön exportálhatók, betölthetők és helyben megőrizhetők. A modellfájlokról és az eredeti forrásokról külön készítsünk biztonsági másolatot. A forrás törlése nem vonja vissza a tanítást. Ha a tanult információt el kell távolítani, külön töröljük az érintett modelleket és az exportált másolatokat. A modellfájlok tanult forrásinformációt hordozhatnak; kezeljük bizalmasan.

Tanítás előtt tegyél félre egy oldalt ugyanattól a kéztől. Csak a többi lap ellenőrzött soraival tanítsd a modellt. Minden kör után mérd meg a félretett lapon a karakterhibák arányát. Ha nőtt, vond vissza az utolsó kört. A magyar modell mesterségesen előállított írásmintákon tanult. Eredeti magyar kéziratokon még nem mérték a pontosságát.

A családfa és a kapcsolati háló közös, szerkeszthető, hordozható kutatási projektet használ. Választható felhőfájl-kapcsolatuk a modul megnyitása alatt szinkronizálja a kiválasztott projektfájlt; ütközés esetén felhasználói döntésig szünetel. A párhuzamos szerkesztés kerülendő. A behozatal, mentés, szinkronizálás és beillesztés részletei a [kutatási projektek útmutatójában](/docs/studio/research-projects) olvashatók.

A kézirat kutatási beszúróeszközével a támogatott részletek kiválaszthatók, előnézetben ellenőrizhetők, majd a forrás megadásával vagy jóváhagyásával és kifejezett megerősítéssel beszúrhatók. A matematikai modul közvetlenül szerkeszthető egyenletet illeszt be. A gráfdiagram beillesztésekor külön dönthető el, hogy a teljes szerkeszthető adatkészlet is bekerüljön-e a kéziratba. A modul aktiválása önmagában nem másolja át a kutatási adatokat a kéziratba, és nem szinkronizálja azokat az eszközök között.

## Nemzetközi adatbázisok, források és korlátok

Meg kell különböztetni a Stúdióban megjelenő találatokat azoktól a keresésektől, amelyek a szolgáltató saját oldalát nyitják meg. Beépített keresés érhető el az Europeana, az amerikai National Archives Catalog, a Sefaria, a táblázatban jelzett egészségügyi és kutatási adatbázisok, a CLARIN és a Zenodo esetében. A levéltári és jogi portálok, az Eurostat és a nemzeti statisztikai hivatalok, valamint a megnevezett régészeti és zenetudományi portálok külső keresést vagy portálmegnyitást kínálnak; adatkészleteik nem kerülnek automatikusan a Stúdióba. Az egészségügyi adatbázis-keresések rekordmetaadatokat és hivatkozásokat adnak vissza, nem teljes cikkeket. A Transkribus külön fiókbeállítást és szolgáltatáshozzáférést igényel.

A keresőkifejezés a kiválasztott szolgáltatóhoz kerülhet. A forrásazonosítót, hivatkozást, szövegváltozatot és felhasználási jogokat mindig ellenőrizni kell a forrásnál, mielőtt az anyagot beillesztjük vagy publikáljuk. Az egészségügyi és társadalomtudományi modulokba csak anonimizált vagy összesített adatok kerüljenek: a helyi tárhely nem titkosított betegnyilvántartás, a külső keresésbe pedig ne kerüljön bizalmas vagy azonosításra alkalmas adat. Az egészségügyi munkaterekből kutatási részletként csak kifejezetten kiválasztott nyilvános összefoglaló illeszthető be. A modulok kutatási segédeszközök: nem hitelesítik a forrásokat, nem igazolják a jogi hatályt, a kutatásetikai jóváhagyást, a statisztikai feltételek teljesülését, az orvosi döntéseket vagy a tudományos következtetéseket.
