# Az LCC-13 nyílt számítási interfésze — OMI-SPEC-311 foglalási javaslat

**Magyar ismertető a 0.1.1 szerkesztési csomagrevízióhoz · 2026. december 14.**

**A műszaki javaslat, a követelménykészlet és a séma-/tesztszerződés változatlanul 0.1.0.**

Ez az ismertető az [angol normatív tervezetet](draft.md) magyarázza. Az angol szöveg az irányadó a javasolt műszaki szerződés értelmezésénél. A csomag az **OMI-SPEC-311 — Open Compute Interface** azonosító lefoglalását javasolja a regiszter 0.17.0 változatában, **Reserved allokációval és Exploratory életciklussal**. A felülvizsgálati ágon/PR-ben előkészített foglalás még nem szerepel hivatalosan a main regiszterében. A normatív megfogalmazású követelmények továbbra is felülvizsgálatra szánt javaslatok; a foglalás nem jelent hivatalos Draft állapotot vagy beolvasztást.

## 1. Mit javasol a csomag?

A javaslat azt rögzíti, hogyan adhat át a kliens egy dokumentumfeldolgozási feladatot a felhasználó által kiválasztott számítási szolgáltatónak úgy, hogy ellenőrizhető legyen a bemenet, az engedélyezés, a szolgáltató vállalása, a feladat állapota és a visszakapott eredmény. Az első részletesen leírt művelet a saját erőforrásait tartalmazó HTML-ből készülő, szokásos PDF előállítása.

A kézirat, a hozzá tartozó beágyazott elemek és az elkészült PDF közvetlenül a kliens és a számítási szolgáltató között halad. A koordináló Studio API közben továbbra is végezhet hitelesítést és jogosultságellenőrzést. Az intézményi esetben a konkrét bemenet hash-éhez kötött engedélyt is kiállíthat. Ettől még nem válik a kézirat vagy a PDF közvetítőjévé.

A felhasználói szándék az egész feladat alatt megmarad: egy jóváhagyás egy pontos pillanatképre, célra és feltételrendszerre vonatkozik. Hiba esetén a rendszer nem küldi át automatikusan a dokumentumot másik szolgáltatóhoz. Az új próbálkozáshoz új azonosító és új jóváhagyás tartozik.

A szolgáltatófüggetlenség itt azt jelenti, hogy a nyíltan leírt szerződést más fejlesztő is megvalósíthatja. A jelenlegi PDF-profilok a renderer nevét és verzióját rögzítik; ettől még nem lesz automatikusan kompatibilis bármely felhőszolgáltatás vagy PDF-motor. A további motorokhoz és műveletekhez új, pontosan meghatározott profil és annak tesztjei szükségesek.

## 2. Melyik állapotból indult az elemzés?

Az alap a [Studio #1391 fejlesztési issue-ja](https://github.com/open-manuscript-initiative/open-manuscript-studio/issues/1391), valamint a 2026. december 13-án merge-elt #1482–1486 csomag. A vizsgált Studio-pillanatkép a #1486 merge-je: `1ae90cc26017e20815b8438cc8308232bbc8cd68`.

| Fejlesztés | A javaslat szempontjából releváns eredmény |
| --- | --- |
| [#1482](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1482) | Helyi PDF-feladat kötése a pontos kéréshez és válaszhoz; egyeztetett `render-pdf/1` profil, SHA-256, feladatazonosító, renderer- és méretellenőrzés |
| [#1483](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1483) | A teljes lapszámból kivágott cikkek lábjegyzethivatkozásainak megőrzése és céloldalaik átvezetése |
| [#1484](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1484) | Külső HTTPS-szolgáltató felderítése és aszinkron feladat-életciklusa, kizárólag rögzített próbával |
| [#1485](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1485) | Egy intézmény által előzetesen jóváhagyott, nem bizalmas kéziratpillanatkép egyszeri exportja, aláírt engedéllyel |
| [#1486](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1486) | Saját VPS vagy szolgáltató választása; ár-, méret-, futásidő- és megőrzési korlát; az ajánlathoz kötött HMAC-igazolás |

A #1391 **issue, nem PR**. A feladatlistája változhat, ezért a forrásjegyzék az elemzéskor olvasott állapotot és a konkrét merge-commitokat külön kezeli. A későbbi natív és virtuális módok fejlesztéseit a csomag nem vetíti vissza erre a december 13-i alapra. Azok később külön implementációs mellékletként értékelhetők.

Az OMI regiszterének alapja az angol forrás `d3cc789ecf760c1b6daa012057ee9bfde24e51dc` commitja. Ebben a regiszter **0.16.0**, a 230 és 240 **Draft 0.4.0**, a 310 és 350 **Draft 0.2.0**. A webes fordítás vagy a gyorsítótárazott oldal korábbi szöveget mutathat; a javaslat ezért commitra rögzített hivatkozásokat használ. A részletes bizonyítékláncot az [implementációs megfeleltetés](implementation-map.md) és az [átfedéselemzés](overlap-analysis.md) tartalmazza.

## 3. Mit jelent az OMI-SPEC-311 foglalási javaslata?

A korábban fájlként kiadott 0.1.0 csomag azonosító nélkül készült, és történeti változatként megmarad. A felhasználó újabb engedélye alapján a 0.1.1 szerkesztési csomagrevízió már egyetlen közös specifikációazonosító, az **OMI-SPEC-311** lefoglalását kéri. A szám a 310-es API-specifikáció mellett jelöli ki a számítási interfész önálló tárgykörét. A négy kompatibilitási profil és a hét séma nem kap külön OMI-SPEC-számot.

A javasolt **Reserved / Exploratory** állapot az azonosító és a tárgykör előkészített foglalását jelenti, nem a műszaki szabályok elfogadását. A foglalás a regisztermódosítás elfogadása után válhat hivatalossá; jelenleg az ág/PR jóváhagyásra vár, és nincs merge. A Reserved specifikációra nem lehet elfogadott OMI-megfelelőséget állítani. A későbbi Draft-promóció külön felülvizsgálatot igényel.

A teljes tervezet a `proposals/open-compute-interface/` könyvtárban marad. A tervezett `docs/specifications/open-compute-interface.md` oldal informatív foglalási tájékoztató, amely a részletes csomaghoz vezet. A `OCI-*` követelményjelölések és a sémák `example.invalid` címei változatlanok. A csomagrevízió 0.1.1, de a műszaki javaslat, a követelménykészlet, valamint a séma- és tesztszerződés továbbra is 0.1.0; a tesztjelentés `proposalVersion` és `suiteVersion` mezői ezért 0.1.0 maradnak. A hálózati protokollok verziójelölései és útvonalai változatlanok. A `draftSha256` a friss szerkesztett szöveg pontos lenyomatát rögzíti.

A közös végrehajtási szerződés továbbra is a 310 általános API-szabályaira és a 350 bizonyítéki különbségtételeire épül. A PDF-művelet kimeneti szemantikáját a 240, a publikálási jogosultságot és kiadási állapotot a 230 őrzi. Az azonosítófoglalás ezeket a határokat nem változtatja meg.

## 4. A négy kapcsolódó specifikáció határa

| Specifikáció | Amit továbbra is ez szabályoz | Amit az új javaslat ad hozzá |
| --- | --- | --- |
| **230 — Publikációs modell** | Kiadásazonosság, forrásrevízió, publikálási állapot, jogosultság, OJS/OMP-handoff és a tényleges kézbesítés nyugtája | Az elkészült számítási eredmény biztonságosan átadható bemenet lehet; a compute receipt önmagában nem publikálási engedély |
| **240 — Renderelési és publikációs profilok** | Tördelés, oldalak, stílusok, lábjegyzetek, hivatkozások, betűkészletek, nyomdai profilok és kimeneti hűség | Egy konkrét feldolgozási hívás és a pontos bemeneti/kimeneti bájtok összerendelése |
| **310 — API** | Hitelesítés és jogosultság szétválasztása, hatókör, idempotencia, bizonytalan kimenetel, hibák, korlátok és verziózás | Konkrét számítási útvonalak, állapotok, engedélyezési profilok és bájthoz kötött visszaellenőrzés |
| **350 — Képesség és megfelelőség** | Deklarált képesség, megfigyelt tesztbizonyíték és független ellenőrzés; hatókör és hiányzó tesztek | A kezdeti számítási profilok zárt képességrekordjai és az ezekhez készített tesztanyag |

Különösen fontos, hogy a 350-hez jelenleg nincs elfogadott, általános megfelelőségi nyilatkozat- vagy tanúsítási séma. A csomag saját tesztjelentésének sémája ezért kizárólag a mellékelt tesztfuttatás adatait írja le. Nem válik „OMI-tanúsítvánnyá”.

A #1483 jó példa a határokra. Egy cikk PDF-je lehet sértetlenül átvitt, helyes hash-ű fájl úgy is, hogy a belső lábjegyzethivatkozásai elvesztek. A protokoll ellenőrzi a bájtazonosságot; a hivatkozások helyességét a kimeneti profil és a hozzá tartozó teszt bizonyítja. A javítás ezért releváns a javaslathoz, de nem indokol új távoli „PDF-darabolás” műveletet ebben az első változatban.

## 5. Négy profil, eltérő jogosultsági modell

### Párosított helyi feldolgozó

A helyi kapcsolat a meglévő loopback-párosítást használja. A kliens a `render-pdf/1` támogatást egyezteti, majd egy POST-tal elküldi a kérést. A válasz ugyanahhoz a feladatazonosítóhoz és bemeneti hash-hez kötött PDF. A renderer verzióját, a méretet, a PDF-keretet és a tényleges kimeneti hash-t is ellenőrizni kell.

Ennek a profilnak **nincs feladatnyilvántartása és állapotlekérdező API-ja**. Ha a válasz elveszik, nem lehet biztosan tudni, hogy a feldolgozás megtörtént-e. A kliens ezért nem küldi újra automatikusan a dokumentumot. Régi, profilt nem hirdető feldolgozóval megmaradhat a korábbi működés, de azt a felületnek külön, feladatonkénti ellenőrzés nélküli kapcsolatként kell megjelenítenie.

### Külső szolgáltató próbája

A próbaprofil csak az előre rögzített, kétoldalas magyar mintát fogadja. Nem kaphat valódi kéziratot. A szolgáltató képességei kulcs nélkül lekérdezhetők; egy külön próbához kiadott kulcs és egyszeri jóváhagyás engedélyezi a feladatot.

Itt már létezik feladatállapot, eredménylekérés és törlés. A próba az együttműködési útvonalat ellenőrzi, és nem választja ki automatikusan a szolgáltatót későbbi kéziratokhoz. Az itt használt kulcs nem használható fel intézményi vagy személyes kéziratexportra.

### Intézményi export

Ebben a profilban az intézmény előzetesen engedélyezi a konkrét, nem bizalmas pillanatképet, a felhasználó pedig jóváhagyja az egyszeri átadást. A koordináló API Ed25519-aláírással látja el a célhoz, országhoz, feladathoz, bemeneti hash-hez, nonce-hash-hez és időponthoz kötött engedélyt.

A kliens saját egyszer használatos véletlen értéket ad az engedélyhez. Ennek eredeti értéke nem jut el a koordináló API-hoz; csak a hash-e. A szolgáltató a feltöltés előtt ellenőrzi az engedélyt. Az API így segíti a jogosultsági döntést anélkül, hogy kéziratot vagy önmagában használható szolgáltatói belépési adatot kapna.

A meglévő aláírt mezősor nem tartalmazza a hívó Origin értékét: azt a szolgáltató külön, a konfigurált engedélyezési listával ellenőrzi. Ez olyan részlet, amelyet nem szabad általános leírásban észrevétlenül átírni.

### Saját VPS vagy személyes szolgáltató

A felhasználó itt a cél mellett országot, maximális árat, bemeneti/kimeneti méretet, futásidőt és megőrzést határoz meg. A szolgáltató teljes ajánlatát újra ellenőrizni kell közvetlenül a feltöltés előtt. **Az olcsóbbá vált ajánlat is változott ajánlat**, ezért új jóváhagyást kér.

A külön szolgáltatói titokból HMAC-SHA-256 igazolás készül. A titok maga nem kerül a hálózati kérésbe. A kliens `job` irányú igazolását a szolgáltató eltérő, `admit` irányú igazolással válaszolja meg. Ettől a kliens saját kérésének egyszerű visszatükrözése nem minősül szolgáltatói elfogadásnak.

Az igazolás mindkét origint, a teljes ajánlatot, a feladatot, a bemeneti hash-t és az időpontot is köti. Ez a profil cent pontosságú egész összeget használ: **1 cent = 10 000 euro-mikroegység**, tehát 0,25 EUR = 250 000 `costMicros`. A korlát egy próbálkozásra vonatkozik; nem számlázási rendszer és nem havi költési plafon.

## 6. Mi számít sikeres feladatnak?

A távoli szolgáltató hat mezőt küld az állapotnyugtában: protokoll, feladatazonosító, bemeneti hash, állapot, előrehaladás és kimeneti hash. A `completed` állapothoz 100-as előrehaladás és kimeneti hash kell; a többi állapotnál az előrehaladás 0–99, a kimenet pedig `null`.

A futó feladat nem léphet vissza sorban álló állapotba. Az aktív előrehaladás nem csökkenhet; a sikertelen vagy megszakított végállapot visszaadhat alacsonyabb értéket. A kliens egy befejezett nyugtából még nem készít letölthető eredményt. Előbb a tényleges PDF-bájtokat és a kötéseiket is ellenőrzi.

A három távoli profil esetében az elveszett feltöltési válasz után az eredeti azonosítóval megengedett egy állapot-helyreállító lekérdezés. Ha abból érvényes nyugta érkezik, a normál, korlátozott állapotkövetés folytatható. A „nem található” válasz nem bizonyítja, hogy a dokumentum soha nem érkezett meg, ezért nem enged automatikus újrafeltöltést.

A szolgáltató a saját dokumentált megőrzési ablakán belül felismerheti az ismételt feladatot, és visszaadhatja annak korábbi nyugtáját. Ez nem jelenti azt, hogy a kliensnek ismételnie kellene. A jelenlegi ideiglenes nyilvántartásból nem következik tartós, minden újraindításon és több szerveren át érvényes „pontosan egyszer” végrehajtási garancia.

## 7. Három különböző hash

A megoldás értelmezéséhez három adatot kell megkülönböztetni:

1. **A nyers HTML hash-e:** a publikációs build forrásához tartozhat.
2. **A teljes JSON-kérés hash-e:** az átadás és az engedélyezés pontos bemeneti kötése, a fájlnévvel és a tényleges kódolással együtt.
3. **Az elkészült PDF hash-e:** a visszakapott végső fájl azonossága.

A JSON átformázása, a mezők más sorrendje vagy egy plusz sortörés megváltoztatja a második hash-t akkor is, ha a HTML szövege egyébként azonos. A kliensnek és a szolgáltatónak a tényleges, jóváhagyott bájtokat kell ellenőriznie.

Ha később egy teljes lapszámból egy cikket kivágunk, az új PDF új hash-t kap. A származtatási kapcsolatot meg kell őrizni, de a teljes lapszám nyugtáját nem lehet a kivágott cikk változatlan eredményazonosságaként használni. Ez kapcsolja össze a compute javaslatot a 230 és 240 modelljével.

## 8. Időkorlát, megszakítás és törlés

Az engedély és a feladat több, különböző órához kötődik. A felhasználó még fel nem használt jóváhagyása két percig érvényes. A privát feladat felvételének és feltöltésének az igazolás kiadásától számított 30 másodpercen belül kell megtörténnie. A kliens teljes próbálkozásának, a worker futásának és a szolgáltató megőrzésének külön időkorlátja van.

A törlés önálló, öt másodperces időkeretet kap. Akkor is meg kell próbálni, ha a feldolgozás időkorlátja lejárt, vagy a felhasználó megszakította az exportot. A törlés sikertelenségét láthatóan kell jelezni.

Ha a PDF ellenőrzése időben befejeződött, de a feldolgozás órája csak a külön törlési művelet alatt jár le, az önmagában nem teszi érvénytelenné a már ellenőrzött fájlt. A felhasználó újabb megszakítása vagy a dokumentum/jogosultsági környezet megváltozása viszont továbbra is megakadályozza a kiadást.

A 204-es törlési nyugta azt jelenti, hogy a szolgáltató megszüntette az API-n keresztüli hozzáférést. A már elindított izolált worker még leállhat vagy kifuthat; az eredményét ilyenkor el kell dobni, és a kapacitását a biztonságos befejezésig foglaltnak kell tekinteni. **A nyugta nem igazol fizikai adattörlést vagy a biztonsági másolatok eltűnését.**

## 9. Mit tartalmaznak a sémák és a tesztek?

A csomag hét JSON Schema 2020-12 sémát tartalmaz: a képességrekordokhoz, a renderelési kéréshez, a feladatnyugtához, a tesztben rögzített artifact-metaadatokhoz, a kliens eseménysorához, a szolgáltatói megfigyeléshez és a tesztjelentéshez. A megfigyelési sémák tesztbemenetek, nem új hálózati üzenetek. A három távoli profil eltérő mezőkészlete külön érvényesül: például `currency` és `maxRenderSeconds` csak a személyes ajánlatban szerepel.

A sémák az alakot, típust, felsorolást és határértékeket ellenőrzik. A megfelelőségi kód ezek mellett szemantikai vizsgálatokat is végez: hash-egyezést, aláírási és HMAC-kötéseket, előrehaladási és végállapot-szabályokat, jóváhagyási feltételeket, árkorlátot, eredmény-ellenőrzést és a rögzített életciklus eseményeit.

A pozitív példák mellett szándékosan hibás esetek szerepelnek. Ilyen a módosított PDF, az idegen feladatazonosító, a rossz renderer, a lejárt jóváhagyás, a tükrözött HMAC, a megváltozott szolgáltatói ajánlat, a duplikált JSON-kulcs és az automatikus második feltöltés.

Az általános duplikáltkulcs-elutasítás **új szigorításként** szerepel. A megvizsgált implementáció ezt nem ellenőrzi minden képesség- és nyugtaválasznál egységesen. A javaslat ezt nyíltan hiányként kezeli; nem állítja, hogy már mindenhol megvalósult. Ugyanígy új szigorítás a helyi worker teljes, zárt kéréssémájának és szigorú UTF-8-fogadásának ellenőrzése: a vizsgált helyi fogadó ennél megengedőbb.

A futtatási parancsokat és a bemeneti megfigyelési formátumot a [tesztútmutató](conformance/README.md) adja meg. A futtató a csomag mintáit és a beadott, leválasztott megfigyeléseket vizsgálja. Önmagában nem bizonyít élő intézményi telepítést, fizikai eszközön való működést, független szolgáltatói interoperabilitást vagy nyomdai megfelelőséget.

## 10. Mit kell még elvégezni az elfogadáshoz?

Az első lépés a szerződés és a követelményhatárok maintainer-felülvizsgálata. Ezt követheti egy másik fejlesztő önálló szolgáltatója vagy kliense, és a két megvalósítás közötti vizsgálat. A mostani tesztanyag ehhez kiindulópontot és ellenőrizhető elvárásokat ad.

További profilban kell meghatározni a több renderer és betűkészlet/ICC-készlet egyeztetését, az új műveleteket, a tartós és több kiszolgálóra kiterjedő ismétlésvédelmet, a több felhasználós jogosultsági rendszert, a bizalmas kéziratok kezelését és a natív platformok részletes biztonsági kötéseit. A fizetős szolgáltatás számlázási és lemondási feltételei szintén külön követelményeket igényelnek.

A csomag így a meglévő PDF-profilokra épülő, megvalósítható és tesztelhető műszaki javaslatot kapcsol az OMI-SPEC-311 előkészített foglalásához. A most kért Reserved / Exploratory regiszterbejegyzés elfogadása, a későbbi hivatalos Draft állapot, a műszaki megfelelőségi állítás és a beolvasztás külön döntés. A 0.1.1 csomagrevízió kizárólag az allokáció metaadatait módosítja; a 0.1.0 műszaki szerződés változatlan.
