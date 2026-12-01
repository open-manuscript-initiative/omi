---
id: import-export-model
title: OMI-SPEC-340 — Import- és exportmodell
sidebar_label: Import- és exportmodell
description: Az OMI-SPEC-340 Draft 0.6.0 magyar nyelvű, tájékoztató áttekintése.
---

# OMI-SPEC-340 — Import- és exportmodell

**Állapot:** Draft 0.6.0 — 2026. december 1.

**Ez a magyar oldal tájékoztató összefoglaló, nem a teljes normatív fordítás.** A kötelező követelményeket az [angol nyelvű OMI-SPEC-340](https://openmanuscript.org/docs/specifications/import-export-model/) rögzíti, `REQ-IO-001`–`REQ-IO-034` azonosítókkal. A tervezet még nem minősül stabil szabványnak, és nem igazolja automatikusan a Studio megfelelőségét.

## A modell célja

Az import és az export nem egyszerű fájlátalakítás. A modell szabályozza, hogyan alakulnak át a dokumentumok külső formátumokból a kanonikus OMI-kézirattá, illetve az OMI-kéziratból más formátumokká úgy, hogy az elveszett vagy megváltozott adatok nyomon követhetők legyenek.

A fájlformátum (`OMI-SPEC-320`), a konténer (`OMI-SPEC-330`), a megjelenítés (`OMI-SPEC-240`) és a publikálási folyamat (`OMI-SPEC-230`) külön szabványrétegek. Az import- és exportmodell ezekhez kapcsolódik, de nem helyettesíti őket.

## Fő követelménycsoportok

1. **Azonosítható átalakítás:** a forrás- és célformátum, azok verziója, a leképezési profil, a feldolgozóprogram verziója és a művelet paraméterei rögzítendők.
2. **Szemantikai megfeleltetés:** a címsorok, szakaszok, jegyzetek, idézetek, bibliográfiai rekordok, nyelvi jelölések, kereszt- és eszközhivatkozások kapcsolatainak megőrzését külön kell értékelni.
3. **Veszteségjelentés:** a kihagyott, részlegesen átalakított, ismeretlen vagy nem ellenőrizhető tartalom nem tüntethető fel veszteségmentesként. A felhasználó megkapja a tartalmi érintettséget és a visszaállítás lehetőségét.
4. **Biztonság és forrásmegőrzés:** az eredeti állomány nem írható felül észrevétlenül. A beolvasott állomány nem futtathat kódot, és nem tölthet le önkényesen külső erőforrásokat.
5. **Szerkeszthetőség:** az importált kézirat szövege és címsorai tovább szerkeszthetők. A forrásmegjelölés nem állíthat elő rejtett, törölhetetlen szövegrészeket.
6. **Körbejárhatóság (round trip):** a DOCX → OMI → DOCX, illetve OMI → JATS → OMI folyamatok csak előre meghatározott, ellenőrzött tulajdonságok körében nevezhetők egyenértékűnek. A látványbeli azonosság nem azonos a szemantikai azonossággal.
7. **Titkosság és jogosultság:** a szerkesztői/bírálati adatok, korábbi verziók és nem nyilvános metaadatok kiadását a felhasználó jogosultsága és az exportprofil szabályozza.

## Műveleti modell

A folyamat: eredeti fájl megőrzése → típusfelismerés és biztonságos értelmezés → verziózott leképezés → jelöltek előállítása → ellenőrzés → veszteség- és eredetjelentés → elfogadás vagy visszavonás.

A jelentés megkülönbözteti a **sikeres**, **veszteséggel befejezett**, **hibás** és **megszakított** műveletet. Hiányzó ellenőrzési bizonyíték esetén nem állítható veszteségmentesség.

## Megvalósítandó feladatok

A 0.4.0 tervezet összefoglalja a #227–#232 PR-ekben beépített natív DOCX/ODT/JATS vizsgálatokat. A normatív követelmények és a meglévő sémák azonosítói változatlanok; teljes megfelelőség továbbra sem igazolt.

A 0.2.0 tervezet [gépi ellenőrzési sémát](https://openmanuscript.org/schemas/omi-exchange-review-0.1.schema.json) és [helyi jelentésvalidátort](https://openmanuscript.org/tools/exchange-review-0.1.mjs) vezet be a műveleti állapot, kötelező invariánsok, bizonyítékhiány, adatvesztés, adatvédelmi döntések és oda-vissza konverzióhoz rögzített lenyomatok belső összhangjának vizsgálatára. Ez nem végez tényleges konverziót vagy hash-ellenőrzést, és nem igazolja a Studio megfelelőségét.

A 0.3.0 tervezet [hat formátumhoz leképezési katalógust](https://openmanuscript.org/examples/omi-exchange/0.1.0/mapping-catalog.json), [szemantikai pillanatképsémát](https://openmanuscript.org/schemas/omi-exchange-semantic-snapshot-0.1.schema.json) és [összehasonlító eszközt](https://openmanuscript.org/tools/exchange-semantic-comparison-0.1.mjs) ad. A szöveg, hierarchia, nyelv és hivatkozások ellenőrzése külön előállított pillanatképeken történik; ez nem fájlkonverter vagy teljes megfelelőségi igazolás.

A korlátozott DOCX/ODT/JATS adatkinyerő tényleges ZIP/XML bájtokból állít elő törzsszöveg-pillanatképet, SHA-256 lenyomattal. A jegyzetek és hivatkozások lefedettsége még hiányos, ezért a teljes szemantikai egyezés nem igazolható. A mesterséges tesztállományok nem teljes értékű konverziós bizonyítékok.

A külön jegyzet- és hivatkozáskinyerő a DOCX és ODT láb- és végjegyzeteit, illetve a JATS jegyzeteit és bibliográfiai célpontjait vizsgálja. A jelentés részleges; az egyező megfigyelések sem igazolják a teljes szemantikai azonosságot.

A táblázat- és médiamegfigyelő rögzíti a DOCX, ODT és JATS cellaegyesítési jelöléseit, a képek hivatkozásait és a támogatott csomagon belüli képfájlok SHA-256 lenyomatait. A JATS képaláírások kapcsolata megőrizhető, a DOCX Caption stílusú bekezdései csak jelöltek. A teljes cellatopológia és a képek vizuális azonossága nem igazolt.

A külön rácsrekonstrukciós modul a támogatott téglalap alakú táblázatok DOCX függőleges összevonásait, ODT ismétlődéseit és lefedett celláit, valamint JATS sor- és oszlopkiterjedéseit közös koordinátákra vezeti vissza. A hibás átfedések és hiányzó összevonási célpontok diagnosztizálhatók. A pozíció szerinti egyezés nem teljes szemantikai megfelelőség; a beágyazott és összetett táblázatok még nem igazoltak.

A külön hierarchiamegfigyelő a beágyazott táblázatok szülőcelláját és a cellatartalom sorrendjét rögzíti. A DOCX közvetlen karakterformázási, nyelvi és RTL-jelölései, az ODT stílushivatkozásai és a JATS szemantikai elemei részlegesen megfigyelhetők. A tényleges stílusöröklés, a vizuális írásirány és a beágyazott egyesített cellák teljes rácstopológiája még nem igazolt.

A korlátozott stíluslánc-megfigyelő a DOCX és ODT kijelölt öröklési láncait, közvetlen tulajdonságait és azok eredetét rögzíti. A JATS nyelvi és írásirány-deklarációk öröklését is vizsgálja. A Word kapcsolójellegű stílustulajdonságai, a teljes stíluskaszkád, a betűhelyettesítés és a tényleges RTL-megjelenítés továbbra sem igazolt.

A korlátozott HTML-megfigyelő a szabályosan lezárt, explicit törzsszel rendelkező UTF-8 dokumentumokból szövegblokkokat, nyelvi és írásirány-jelöléseket, szövegközi formázást, explicit jegyzet- és bibliográfiai szerepeket, belső hivatkozásokat és képek alternatív szövegét rögzíti. Nem tölti le a külső erőforrásokat; a böngésző HTML5-hibajavítása, CSS-megjelenítés és teljes szemantikai megfelelőség nem igazolt.

Az EPUB-megfigyelő az EPUB 3 csomag OPF-metaadatait, manifestjét, olvasási sorrendjét, hierarchikus navigációját, kiválasztott XHTML-szövegblokkjait és a csomagban tárolt médiafájlok SHA-256 lenyomatait rögzíti. A külső erőforrások nem töltődnek le; a védett csomagok, alternatív megjelenítések, teljes EPUB-validáció és vizuális megfelelőség nem tartoznak a részleges vizsgálatba.

A korlátozott IDML-megfigyelő a designmap hivatkozásait, oldalpárokat, oldalakat, csoportosított kereteket, kapcsolt szövegkereteket, szövegfolyamokat, bekezdés-, karakter- és objektumstílus-deklarációkat rögzíti. Jelzi a hiányzó hivatkozásokat, az inkonzisztens keretkapcsolatokat és a ciklusokat. A képek külső URI-jait nem másolja és nem követi. A tényleges oldaltördelés, stíluskaszkád, összetett szöveges elemek, médiaállományok és vizuális megfelelőség továbbra sem igazoltak.

A tervezet még nem rendelkezik elfogadott leképezésiprofil-sémával, gépi jelentéssémával, teljes DOCX/JATS/ODT/HTML/EPUB/IDML megfeleltetési táblákkal vagy végleges körbejárási tesztkészlettel. Ezek kidolgozása és független ellenőrzése a következő szabványosítási szakasz feladata.

A tényleges alkalmazási lefedettséget a [megvalósítási mátrix](https://openmanuscript.org/docs/governance/implementation-status-matrix/) külön követi.

A közös natív lexikai leképezés mind a hat formátum megfigyeléseit a meglévő szemantikai snapshot-sémába vetíti, az eredeti SHA-256 lenyomat és a megfigyelési eredet megőrzésével. A helyi azonosítók nem bizonyítanak formátumok közötti azonosságot. Az explicit párosítás szöveg-, elemtípus- és nyelvi eltéréseket jelez; az ismeretlen nyelv és a nem párosított megfigyelés nem igazolt egyezés vagy adatvesztés. Az EPUB csak a lineáris spine-sorrendet, az IDML a deklarált szövegfolyam-sorrendet használja. A teljes dokumentum lefedettsége továbbra is részleges; konverziós megfelelőség nem állapítható meg.

A közös elem- és kapcsolati leképezés a DOCX, ODT, JATS és HTML megfigyelt jegyzeteit, a JATS és HTML bibliográfiai tételeit, valamint az egyértelműen feloldott jegyzet-, idézési és HTML-kereszthivatkozásokat illeszti a meglévő snapshot-sémába. A láb- és végjegyzet eredeti típusa az eredetnyilvántartásban megmarad. A DOCX/ODT/EPUB megfigyelt médiaállományai SHA-256 lenyomattal kerülnek be; külső vagy nem elérhető média URI-ja nem kerül a vetületbe. A kétértelmű vagy hiányzó kapcsolatok diagnosztikát kapnak. A teljes dokumentum megfelelősége, a média tulajdonoskapcsolatai, az EPUB-jegyzetkapcsolatok és az IDML-média továbbra sem igazoltak.

A korlátozott natív eltérésértékelés két önállóan feldolgozott fájl explicit elemmegfeleltetését használja. Az egyező megfigyeléseket megőrzöttnek, az engedélyezett NFC-egyezést normalizáltnak, a megfigyelt eltéréseket módosultnak, a hiányos vagy nem párosított megfigyeléseket nem ellenőrizhetőnek jelöli. Az eseményszámok nem az elveszett objektumok számát jelentik. Az önálló [JSON-séma](https://openmanuscript.org/schemas/omi-native-observed-loss-assessment-0.1.schema.json) kizárja a teljes megfelelőségi állítást; tényleges konverziót nem hajt végre, és nem állapít meg bizonyítatlan adatvesztést.

A [formátumspecifikus vizsgálati mátrix](https://openmanuscript.org/examples/omi-exchange/0.1.0/representability-matrix.json) hat formátum 16 funkcióját különíti el közös snapshotba leképezett, natívan megfigyelt, javasolt és még nem vizsgált kategóriákban. A kötelező és opcionális funkciók alapján összeállíthatók a szükséges ellenőrzések. Az import- és exportadapterek megfelelősége továbbra sem igazolt; a mátrix nem állítja, hogy egy formátum egy adott tulajdonságot képtelen reprezentálni, és nem bizonyít adatvesztést.

A [veszteségi bizonyítékjegyzék](https://openmanuscript.org/schemas/omi-exchange-loss-evidence-0.1.schema.json) és offline ellenőrzője az eredeti, cél- és jelentésfájl tényleges bájtjait SHA-256 lenyomattal kapcsolja össze. A kihagyás és a bizalmas lektorálási adatok szabályzati kizárása deklaráltan teljes, stabil azonosítójú leltárhoz és megfelelő döntéshez kötött. Az átlátszatlan megőrzésnél a külön átadott adat bájtlenyomatát is ellenőrzi. A leltár teljességét, az ellenőrző és a döntéshozó személyét, valamint a célfájlba történő tényleges beágyazást a modul nem hitelesíti; az eredmény csak a benyújtott bizonyítékokkal való összhangot jelzi, nem konverziós megfelelőséget.

A SPEC-180 és SPEC-340 közös ellenőrzőmodulja a célfájl tényleges bájtlenyomatát, a validációs jelentés SHA-256 lenyomatát, a függetlenül megadott elvárt ellenőrzési profilt és a jelentés aktualitását ellenőrzi. A sikeres vagy veszteséggel befejezett művelethez teljes, sikeres jelentett validáció szükséges. A hiányos vagy elavult jelentés nem igazol sikert. A modul a jelentés konzisztenciáját ellenőrzi, nem futtatja a külső validátort, és nem igazolja a teljes konverziós megfelelőséget.

A futtatható referencia-konverter két irányban, JATS–HTML–JATS és HTML–JATS–HTML útvonalon végez tényleges fájlátalakítást egy semleges, bekezdésalapú köztes tesztmodell segítségével. Az eredeti, cél- és visszaalakított fájlok független megfigyelése ellenőrzi az azonosítók sorrendjét, az elemtípust, a szöveget és a nyelvet. A tesztmodell nem kanonikus OMI-dokumentum. Kizárólag egyszerű, explicit azonosítójú és nyelvű bekezdéseket kezel; a Studio adapterei, a teljes formátumvalidáció és a konverziós megfelelőség továbbra sem igazoltak.

A DOCX–ODT–DOCX és ODT–DOCX–ODT referenciaútvonalak tényleges ZIP-csomagokat állítanak elő. A Word hexadecimális bekezdésazonosítója és az ODT XML-azonosítója között visszafordítható előtagos megfeleltetés működik. A három fájlállapot független megfigyelése ellenőrzi a sorrendet, elemtípust, szöveget és deklarált nyelvet. A korlátozott tesztmodell nem igazolja a teljes szabványmegfelelést, a tényleges tipográfiát, az ODF stílusnyelvet, az irodai alkalmazások kompatibilitását vagy a Studio adaptereit.

Az EPUB–IDML–EPUB és IDML–EPUB–IDML referenciaútvonalak tényleges szintetikus csomagokat alakítanak át semleges szövegrekord-modell közvetítésével. Az explicit EPUB-bekezdésazonosító és az IDML-story azonosító megfeleltetése, sorrendje és pontos Unicode-szövege mindhárom fájlállapotban ellenőrzött. Az összetett tartalom és az eltérő csomagszerkezet elutasításra kerül. A nyelvi és vizuális megfelelőség, a teljes szabványvalidáció, az InDesign-kompatibilitás és a Studio-adapterek továbbra sem igazoltak. A hat formátumhoz hat irányított kísérleti referenciaútvonal tartozik, nem valamennyi lehetséges formátumpár.

Az egységes referencia-tesztfuttató a hat irányított útvonalat egyetlen parancsból futtatja, önálló, többnyelvű [szintetikus tesztkorpusz](https://openmanuscript.org/examples/omi-exchange/0.1.0/reference-roundtrip-corpus.json) alapján. A forrás, a cél és a visszaalakított fájl megfigyeléseit előre rögzített elvárt eredményekhez hasonlítja, ellenőrzi a bájtlenyomatokat és külön számolja a sikeres, sikertelen, illetve futási hibás eseteket. A teljes szabványvalidáció és a Studio-adapterek megfelelősége továbbra sem igazolt.

A korlátozott DOCX–ODT lábjegyzet- és végjegyzet-konverter a jegyzet típusát, típusonkénti azonosítóját, szövegét, befogadó bekezdését és a bekezdésen belüli Unicode-kódpontpozíciót vizsgálja mindkét oda-vissza útvonalon. Az eltérő típusú, azonos számú jegyzetek nem ütköznek. A többszörös hivatkozás, az árva jegyzet és a nem támogatott tartalom elutasításra kerül. Az automatikus számozás, a nyomdai elhelyezés, a formázott és több bekezdéses jegyzetek, a teljes szabványvalidáció és a Studio-adapterek még nem igazoltak.

A JATS–HTML jegyzetkonverziós referenciaadapter mindkét oda-vissza útvonalon ellenőrzi a jegyzet típusát, szövegét, azonosítóját, befogadó bekezdését és Unicode-kódpontpozícióját. A HTML DPUB-ARIA szerepeihez a JATS kísérleti profiljának saját `specific-use` jelölései tartoznak; ezek nem normatív JATS jegyzettípusok. Hiányzó vagy ellentmondásos jelölés, árva jegyzet, duplikált hivatkozás vagy nem támogatott tartalom esetén a konverter elutasítja a fájlt. A teljes szabványvalidáció, akadálymentesség, megjelenítés és a Studio-adapterek még nem igazoltak.

Az EPUB–IDML korlátozott lábjegyzet-konverter a szövegrekordok sorrendjét, szövegét, jegyzettartalmát és Unicode-kódpontpozícióját vizsgálja mindkét oda-vissza útvonalon. Az azonosító a story azonosítójából és a jegyzet helyi sorrendjéből képzett tesztazonosító, nem tartós natív azonosító. A végjegyzetet a modul külön hibakóddal elutasítja, nem alakítja át csendben lábjegyzetté. A natív számozás, a nyelv, az elrendezés, az InDesign-kompatibilitás és a Studio-adapterek továbbra sem igazoltak.

Az IDML végjegyzet-megfigyelő ellenőrzi az `Endnote` és `EndnoteRange` kölcsönös hivatkozásait, a külön végjegyzettörténetet és a keretek láncolását. A kiválasztott szövegtartományt SHA-256 lenyomat és kódponthossz képviseli; az ACE jelöléseket külön figyeli, nem értelmezi azok számozását. Ismeretlen szöveges esemény esetén a lenyomat nem igazolható. A szintetikus tesztek nem igazolják a natív végjegyzetgenerálást, az InDesign-kompatibilitást vagy az EPUB–IDML végjegyzet-konverziót; utóbbi továbbra is explicit elutasításra kerül.

A külön EPUB–IDML végjegyzet-tesztadapter mindkét szintetikus oda-vissza útvonalat futtatja. Az EPUB `endnotes` szakasza és helyi `noteref` kapcsolatai, valamint az IDML elkülönített végjegyzettörténete, kerete és kölcsönös hivatkozásai ellenőrzésre kerülnek. A natív számozás, elrendezés, vegyes jegyzettípusok, alkalmazásból exportált tesztcsomagok és a Studio-konverzió még nem igazoltak. A fájlformátum-CI immár a natív exchange tesztek és szkriptek módosításakor is elindul.

A külön több bekezdéses DOCX–ODT jegyzetprofil a lábjegyzetek és végjegyzetek rendezett bekezdéseit, az üres bekezdéseket és azok határait is megőrzi a korlátozott referenciaútvonalakon. A korábbi egysoros profil változatlan. Az eredeti natív megfigyelő jegyzetszövegét és hivatkozásait külön bekezdésszerkezeti ellenőrzés egészíti ki. A formázás, számozás, tördelés, teljes szabványvalidáció és a Studio-adapterek továbbra sem igazoltak.

A külön több bekezdéses JATS–HTML jegyzetprofil mindkét referenciaútvonalon rendezett bekezdéslistát ellenőriz, az üres bekezdéseket is beleértve. A JATS megfigyelő sortöréssel, a HTML megfigyelő elválasztó nélkül fűzi össze a jegyzetszöveget; az új szerkezeti ellenőrzés akkor is felismeri a bekezdéshatárok elvesztését, ha a HTML szöveges megfigyelés változatlan. A korábbi egybekezdéses profil változatlan, a formázás, számozás, akadálymentesség, teljes szabványvalidáció és a Studio-adapterek még nem igazoltak.

A több bekezdéses EPUB–IDML jegyzetprofil mindkét irányban, külön lábjegyzetes és végjegyzetes tesztcsomagokkal vizsgálja a bekezdések sorrendjét, határait és az üres bekezdéseket. Az IDML végjegyzettartományon belüli törésjelölések, kölcsönös kapcsolatok és szöveglenyomatok is ellenőrzöttek a szintetikus profilban. A vegyes jegyzettípusok, formázás, számozás, tördelés, natív alkalmazáskompatibilitás és a Studio-adapterek még nem igazoltak.

A külön DOCX–ODT formázottjegyzet-profil a félkövér, dőlt, egyszeres aláhúzott, felső és alsó index közvetlen karaktertulajdonságait vizsgálja, több bekezdésben és 24 megengedett kombinációban, a formázatlan esetet is beleértve. A DOCX futamtulajdonságaihoz az ODT automatikus karakterstílusai tartoznak; a deklarációkat és a pontos Unicode-kódponttartományokat külön ellenőrzi. Az örökölt tényleges formázás, megjelenítés, bekezdésstílusok, teljes szabványvalidáció és a Studio-adapterek még nem igazoltak.

A külön JATS–HTML formázottjegyzet-profil a félkövér, dőlt, aláhúzott, felső és alsó index közvetlen jelölőelemeit és 24 megengedett kombinációját kezeli mindkét irányban. A natív elemek hierarchiájából meghatározott karaktertartományokat és a több bekezdéses szerkezetet külön ellenőrzi. Az eltérő beágyazási sorrend, ismeretlen attribútumok és CSS kívül esnek a korlátozott profilon. A tényleges megjelenítés, akadálymentesség, teljes szabványvalidáció és a Studio-adapterek még nem igazoltak.

A külön EPUB–IDML formázottjegyzet-profil a félkövér, dőlt, aláhúzott, felső és alsó index közvetlen deklarációit vizsgálja mindkét irányban, külön láb- és végjegyzetes tesztcsomagokkal. Az XHTML jelölőelemeihez az IDML szintetikus FontStyle, Underline és Position deklarációi tartoznak; a pontos Unicode-karaktertartományok, bekezdéshatárok és végjegyzetkapcsolatok ellenőrzöttek a profilban. A 24 megengedett kombináció négy irányított útvonalon 96 tesztesetet ad. A betűváltozatok feloldása, tényleges megjelenítés, vegyes jegyzetek, teljes szabványvalidáció és a Studio-adapterek még nem igazoltak.

A külön DOCX–ODT jegyzet-bekezdésprofil a balra, középre, jobbra és sorkizárt igazítást, a bal és jobb behúzást, az előjeles első soros vagy függő behúzást, a bekezdés előtti és utáni térközt, valamint a fix sormagasságot ellenőrzi mindkét irányban. A méretek egész twipben, az ODT-ben pontos pontértékekkel szerepelnek. A karakterformázás és a bekezdésdeklarációk külön ellenőrzöttek; az automatikus és minimális sorköz, az örökölt tényleges stílus, a tördelés, a teljes szabványvalidáció és a Studio-adapterek még nem igazoltak.

A külön JATS–HTML jegyzet-bekezdésprofil hét explicit tulajdonságot ellenőriz: igazítás, bal és jobb behúzás, előjeles első soros behúzás, előtti és utáni térköz, fix sormagasság. A HTML pontos pontértékeket tartalmazó inline CSS-t, a JATS kísérleti `specific-use` profilmetaadatot használ; ez utóbbi nem natív JATS tördelési utasítás. A karakterformázás, bekezdéshatárok és hivatkozások külön ellenőrzöttek. A tényleges CSS-kaszkád, tördelés, automatikus/minimális sorköz, teljes szabványvalidáció és a Studio-adapterek még nem igazoltak.

A külön EPUB–IDML jegyzet-bekezdésprofil mindkét irányban, külön láb- és végjegyzetes tesztcsomagokkal ellenőrzi a hét explicit bekezdéstulajdonságot. Az EPUB inline CSS-hez az IDML igazítási, behúzási, térköz- és numerikus Leading-deklarációi tartoznak; a szintetikus végjegyzet bekezdését alkotó karaktertartományok deklarációinak egyezniük kell. A 48 kombinációs teszteset pontos twip/pont átváltást vizsgál. A tényleges sorképzés, tördelés, automatikus/minimális sorköz, vegyes jegyzetek, teljes szabványvalidáció és a Studio-adapterek még nem igazoltak.

A külön vegyes EPUB–IDML jegyzetprofil mindkét irányban, egy dokumentumon belül őrzi meg a láb- és végjegyzeteket, a típusonkénti pozicionális azonosítókat, a közös hivatkozási sorrendet, az azonos Unicode-pozícióra eső hivatkozásokat, a bekezdés- és karakterdeklarációkat. Az árva, ismételt és hibás célú hivatkozások elutasítottak. A közös erőforráskorlátok mindkét típusra együtt érvényesek. A natív automatikus számozás, tényleges tördelés, teljes szabványvalidáció és a Studio-adapterek még nem igazoltak.

Az egységes jegyzetkonverziós referencia-tesztkorpusz tíz rögzített esetet futtat hat irányított útvonalon: DOCX–ODT és JATS–HTML vegyes jegyzetekkel, EPUB–IDML külön láb-, külön vég- és vegyes jegyzetekkel, mindkét irányban. A kézzel összeállított natív bemeneti minták mellett külön JSON tartalmazza az elvárt megfigyeléseket. A futtató a forrás, a köztes modell, a cél és a visszaalakított állomány ellenőrzőösszegét, a szemantikai invariánsokat és az elvárt eredményeket ellenőrzi. Az összes lehetséges formátumpár, a teljes szabványvalidáció és a Studio-adapterek még nem igazoltak.

A külön JATS–HTML bibliográfiai referenciaadapter mindkét irányban megőrzi a rendezett, szöveges bibliográfiai tételeket, azonosítóikat és nyelvi jelöléseiket, a még nem idézett tételeket, a szövegközi hivatkozások helyi céljait, ismétlődéseit, Unicode-kódpontpozícióit és látható idézetjelöléseit. A strukturált bibliográfiai mezők, DOI-szemantika, csoportos idézetek, hivatkozási stílusfeldolgozás, jegyzetekkel való együttes konverzió, teljes szabványvalidáció és a Studio-adapterek még nem igazoltak.

A külön strukturált JATS–HTML bibliográfiai profil folyóiratcikkek és könyvek rendezett személynévadatait, címét, folyóiratát, évét, kiadóját, évfolyamát, füzetszámát, kezdő és záró oldalszámát, DOI-, ISBN- és ISSN-mezőit őrzi meg. A JATS elemeihez kísérleti HTML `data-omi-*` mezőjelölések tartoznak; a hiányzó opcionális mezőket nem egészíti ki. A mezőhatárokat és a szerzők sorrendjét az összefűzött szövegtől külön ellenőrzi. Az azonosítók érvényessége, feloldása, a publikációra kész bibliográfiai megjelenítés, egyéb kiadványtípusok, csoportos idézetek, teljes szabványvalidáció és a Studio-adapterek még nem igazoltak.

A Draft 0.5.0 a #233–#271 PR-ekben beépített, 13.9–13.39. szakaszokhoz tartozó referencia-vizsgálatokat és konverziókat összegzi: hat formátum, formázott és vegyes jegyzetek, egységes jegyzetkorpusz, szöveges és strukturált JATS–HTML bibliográfia. A végső fejlesztési ágon 291 natív teszt sikeres volt. A 34 normatív követelmény, a meglévő séma- és profilazonosítók, valamint a Draft állapot változatlan. A teljes szabványvalidáció és a Studio-megfelelőség továbbra sem igazolt.

A Draft 0.6.0 a #273–#295 PR-ekben beépített, 13.40–13.61. szakaszokhoz tartozó bibliográfiai és hivatkozási referenciavizsgálatokat összegzi: strukturált közreműködők és csoportos hivatkozások (JATS–HTML, DOCX–ODT, EPUB–IDML), CSL-híd, szövegközi és jegyzetes stílusfeldolgozás, tételenkénti hivatkozási opciók, korlátozott Zotero- és Mendeley-adatkinyerés és normalizálás, BibTeX-, BibLaTeX- és RIS-rekordcsere, tudományos azonosítók és kapcsolatok, többnyelvű változatok és fordítási kapcsolatok. A végső összevont #295 ágon 406 natív adatcsere-teszt és 17 CSL-referencia-renderelési teszt sikeres. Ez korlátozott referenciabizonyíték, nem kanonikus modellintegráció, teljes formátumvalidáció, natív alkalmazások közötti igazolt interoperabilitás vagy Studio-megfelelőség. A 34 normatív követelmény, a meglévő séma- és profilazonosítók, valamint a Draft állapot változatlan.
