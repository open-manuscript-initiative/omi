---
title: Open Manuscript Studio 1.0 — Célarchitektúra
sidebar_label: Célarchitektúra
description: Az Open Manuscript Studio 1.0 javasolt célarchitektúrája a működő implementáció kontrollált stabilizálásához.
---

# OMI Studio 1.0 Target Architecture

A [stabil 1.0.1 kiadás](https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/tag/v1.0.1) a [4e5c8b7 kódváltozatból](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/4e5c8b76fc08cb9ebc9d06218574094c49c10833) készült. A kézi jóváhagyás előtt sikerült a [szigorú kiadási ellenőrzés](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52817062851/job/163498276730) és az [E02 vizsgálat](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52901985219). Lásd az [aktuális ütemtervet](../../roadmap-to-omi-1.0/). A dátumozott szakaszok a korábbi vizsgálatok eredményeit őrzik.

## 1.0.1 utáni felülvizsgált kötegelt terminálcsere — 2027. január 2.

**ADR-005/006/016/017/019/043 — kifejezett kötegelt felülvizsgálat (Preview).** A december 31-i egyfájlos átvitel továbbra is rendelkezésre áll; a [Studio #1692](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/97c5264e80dee9d879a50c44515e67def2d4ff7a), [#1693](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/82467442dda90b2d12cbda38f7d975661240a36a), [#1701](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/01acde18ef12ae30ef35379dab7e75b4f45e3427) és [#1704](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1a605fd270c59394c90296b448ad3edbe21b758c) kiterjeszti ezt kijelölt, már létező fájlokra, soronkénti eltérések megjelenítésével és a bejövő, kimenő vagy háromutas egyesítés kifejezett felülvizsgálatával. A projektpiszkozatot és a terminálmásolatot az eltárolt közös előzményükhöz kell hasonlítani; minden kijelölt konfliktushoz ellenőrzött előzmény és kifejezett feloldás szükséges. A hiányzó vagy a gyorsítótárból kiszorult előzmény, illetve a túllépett előnézeti keret nem jogosít kötegelt egyesítésre; ilyen esetben egyenkénti felülvizsgálat szükséges. Egyoldalú listázásból nem következhet létrehozás vagy törlés; az üresre egyesített forrás szerkesztés. Egyedi fájlútvonalak és forrásazonosítók, érvényes UTF-8, a meglévő 256 KiB/fájl és 256 fájlos korlát, továbbá irányonként 4 MiB az előnézetben megtartott szövegre és külön 4 MiB az egyesített eredményekre. A mentett kézirat feletti rendelkezés nem kerül át sem a felülvizsgálathoz, sem a terminálhoz.

**Alkalmazási és visszavonási határ.** A felülvizsgált konfliktustervek változtathatatlanok, a jóváhagyott eredmény rögzítése az aszinkron I/O előtt történik. Minden kijelölt terminálfájl újbóli beolvasása és nyers SHA-256 lenyomatának, valamint normalizált szövegének ellenőrzése szükséges; bármely szerkesztői változtatás előtt az aktív munkaterületet, a piszkozatok pontos azonosítóját és tartalmát, valamint a közös előzmények lenyomatát is újra ellenőrizni kell. Sikertelen előellenőrzés esetén egyik kijelölt piszkozat sem változik. Sikeres alkalmazáskor csak a szerkesztői piszkozatok módosulnak, önálló visszavonási előzményekkel az aktív, osztott és háttérbe tett füleken; a mentés külön kifejezett művelet. A felülvizsgált terminálpillanatkép lesz az új közös előzmény, akkor is, ha a felhasználó a projektváltozat megtartását választja; a visszavonás a piszkozatot módosítja, a szinkronizálási előzményt nem állítja vissza és nem ír a terminálba. Újabb küldés előtt újra kell vizsgálni a fájlokat. A kimenő köteg előbb a teljes kijelölést ellenőrzi, majd sorban, lenyomat-újraellenőrzéssel írja a fájlokat; hiba vagy elveszett nyugta esetén a már elküldött vagy nem visszaigazolt fájlok módosulhattak. Fájlonkénti eredményjelzés és újraellenőrzés szükséges, automatikus visszagörgetés vagy újrapróbálkozás nélkül. A sorban végzett olvasás nem egyidejű többfájlos pillanatkép, a vendégrendszer írásai nem többfájlos tranzakciók. Felülvizsgálat előtt le kell állítani a párhuzamos vendégoldali író folyamatokat. Megmarad a rögzített azonosítójú, nem rootként futó, hálózat nélküli helyi vendég `/work` mappája, az útvonal- és privátadat-korlátozás és a kifejezett felhasználói engedély; nincs háttérszinkronizálás, publikációs jogosultság vagy hozzáférés a gazdagép fájlrendszeréhez.

**Elfogadás és kiadás.** Megtartandó a teljes kijelölés előellenőrzésére, a nyers lenyomat változására, a hiányzó előzményekre, a duplikált/érvénytelen/túlméretes kijelölésekre és az üres eredményekre vonatkozó egységteszt, valamint a soronkénti eltérések felülvizsgálatának, az automatikus és kézi konfliktusfeloldásnak, az elavult fájl elutasításának, a felülvizsgálat bezárásának és az önálló visszavonásnak a böngészős regressziós próbája. A [Studio main CI/CD](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/53244173592) és a [Docker-elfogadási próba](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/53244173749) sikeres volt a #1704 esetén; a szintetikus böngészős és a valódi futtatókörnyezeti bizonyíték külön kezelendő. A Preview státuszból történő előrelépéshez valódi vendégfájlokon végzett teljes kötegelt felülvizsgálat, megszakadt küldés próbája és a releváns natív/eszközös elfogadás szükséges. A kötegelt funkció nem változtat az OMI sémán/containeren, az API-v1 szerződésen, a PKP-képességeken, az identitási/bírálati hatáskörön vagy a kötelező kiadási feltételeken. A január 1-i aláírás-tulajdonosi és API-javítást ([Studio #1702](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/413ed709f3df3e1355d539fca343a84d280a28e3)) azóta merge-elték; a korábbi javasolt státusz történeti adat, az ott rögzített telepítési és elfogadási feltételek érvényesek. E main commitok a jóváhagyott 1.0.1 után keletkeztek.

## Szerzői bizonyíték, publikációs életciklus és PKP-képek az 1.0.1 után — 2027. január 1.

**ADR-007/009/012/015/017/018/019 — elkülönített szerzői és publikációs bizonyíték (Preview).** A [Studio #1695](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/15748b3178965f77494622003bf3b3966efc172e) bevezeti az `OMI-PUBLICATION-SIGNATURE` 0.3.0 szerzői bizonyítékot (WebAuthn ES256 és ML-DSA-65), hibrid Ed25519/ML-DSA-65 kibocsátói igazolással. A pontos mentett kéziratrevízió állapotlenyomatához és a kibocsátó szerver által hitelesített ORCID-identitáshoz kötődik; nem ad lektori, fiók- vagy publikálási jogot. A régebbi ellenőrizhető bizonyítékok maradjanak meg; külön értékelendő a kriptográfiai érvényesség, a beállított kibocsátói bizalom, a kulcs lezárása és visszavonása. A szerzői revízióbizonyíték különbözik az ADR-009/018 szerinti kiadványfájl-manifeszt aláírásától. Opcionális Studio-bizonyítékgyűjteményként a validált `.omi` csomag `manuscript/history.json` bejegyzésében, illetve a régi JSON-boríték `publicationSignatures` mezőjében található, a szemantikai revíziópillanatképeken és állapotlenyomatokon kívül. A csomagvalidáció önmagában nem igazolja hitelességét. Nincs OMI core/container verzióemelés; ez Studio-kompatibilitási kiterjesztés, nem normatív OMI-SPEC-320/330 aláírási modell. A Stable interoperabilitási állítás előtt külön verziózott bizonyítékprofil és több implementációs fixture kell. Az importált bizonyíték nem választhat bizalmi végpontot. A szerző bármely jogosult részét szerkesztheti; az új szerkesztés a revíziót változtatja, nem a történeti bizonyítékot.

**ADR-005/006/013/015/017/018 — javasolt tulajdonosi és API-javítás.** A [Studio #1702](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1702) ([javasolt commit](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/22bd8014f8051a81ab68cfdc9d44c73db21cf365)) megszünteti a fiókhoz nem rendelt böngészős aláírástár automatikus hozzákapcsolását. A munkakézirat kizárólag saját bizonyítékát exportálja; a régi tár érintetlen marad. Kifejezett visszanyeréshez az aktuális, szerveren hitelesített ORCID-kibocsátó/subject, a beállított megbízható kibocsátó és a pontos revízió kriptográfiai ellenőrzése szükséges. A nem egyező vagy nem támogatott bájtokat elkülönített helyreállításhoz meg kell őrizni. A megváltozott fiókhoz vagy dokumentumhoz érkező késői művelet nem alkalmazható; a fájl bizonyítékai és a korábban aláírt revíziók maradjanak meg. A kanonikus `/api/v1/signatures` és a kompatibilis `/api/signatures` azonos kezelőket, jogosultságokat és korlátokat használ. A szerver a kliensek előtt vagy velük együtt frissítendő; a javítás nem igényel új DB-migrációt. Tesztelendő a hordozható JSON/container másik eszközön, a módosított revízió, fiókváltás, régi bizonyíték visszanyerése, mindkét API-útvonal és az elutasítások. A javítás még javasolt.

**ADR-012/017/018/019 — opcionális bizonyítékmegőrzés.** A [Studio #1696](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/8f1c060f1431ef8970643b1958e15d7735feb2f7) függetlenül ellenőrzött RFC 3161 láncot és különálló CAdES-minősítést, a [Studio #1697](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/837dfe69528e9fc9bf1a45642d8beb10cc44afd6) külön hozzájárulású ütemezett megújítást, korlátos foglalást és ismétlést, aláírásonkénti ütemezést ad; a [Studio #1698](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c860a821bdb1bdc6ce96a0597555816672afd324) szinkronizálás előtt ellenőrzi a lánc kiterjesztését, az eredeti bizonyítékot nem cseréli leválasztott frissítésre. A bizalmi gyökerek és szolgáltatói beállítások a szerveren maradnak; nincs hordozható hitelesítő adat, ütemezés, függő kérés vagy privát kulcs. A kezdeti TSA, a megújítás és minősített ellenőrzés opcionálisan konfigurált; a beállított kezdeti TSA kötelező az új aláírásnál. A [Studio #1699](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/835f72b5c66c29d91fbce29d02959d873e98ebed) kifejezett, korlátos TSA- és DSS-elfogadási parancsokat ad; a konfigurációs eredmény nem elfogadás, a próbakérések díjasak lehetnek, a szintetikus fixture nem igazol valós minősítést. A #1695/#1696/#1697/#1700 négy ellenőrzött SQL-migrációja előtt igazolt Studio- és Identity-adatbázismentés és futtatókörnyezet-mentés kell. A hibrid migráció lezárja a régi kibocsátói kulcsokat, de megőrzi nyilvános bizonyítékaikat. A mesterkulcsot külön kell őrizni; új hibrid szerzői kulcs szükséges, a futtatókörnyezet visszaállítása nem fordítja vissza a DB-módosításokat és kulcslezárást. Díjas éles szolgáltatás engedélyezése előtt valós szolgáltatói elfogadás szükséges, de ez nem új univerzális E02-kapu.

**ADR-009/010/011/012/014/015/017/018 — PKP-megfigyelés és kiadói igazolás.** A [Studio #1700](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b69993fcb28d597ea1452c24932dd3f4ed04c16f) helyi üzemeltetői CLI-t ad az aláírási hivatkozás, a pontos revízió és aláírási dokumentum lenyomata, a kiadó által ellenőrzött végleges PDF és/vagy HTML, közreműködők, azonosítók és egy adott HTTPS OJS/OMP-telepítés, mentett személyes kapcsolat, beküldési/publikációs azonosító és nyelv kifejezett összekötésére. A szerkesztői és publikálási autoritás a PKP-nál marad. Kizárólag `editor.workflow.read` olvasás a mentett kapcsolattal; az igazoláshoz egyező szolgáltató és mindkét azonosító, 3-as beküldési és publikációs állapot, nem jövőbeli megjelenési dátum és nyelvi cím kell. A DOI/ARK, közreműködők, nyilvános URL és végleges bájtok ellenőrzése a kiadó feladata; ezeket a munkafolyamat API nem igazolja. Az opcionális háttérfigyelés alapból ki van kapcsolva; a lezárás történeti megfigyelés, nem a későbbi visszavonás követése vagy közzétételi utasítás. Leállítja a normál automatikus és új kézi szerveres megújítást, kizárja a késői válaszokat, a személyes külső fájlcserét megtartja. Az intézményi folytatáshoz intézményi üzemmód, üzemeltetői engedély és külön szerzői hozzájárulás kell aláírásonként. Az archívumi átvétel üzemeltető által ellenőrzött, egyező fájllenyomat és időpont; nem távoli archiválás, az eredeti átvételi igazolást őrizni kell. Az elkülönítetten lezárt `OMI-PUBLICATION-RECEIPT` 1.0 és opcionális `.publication.json` export nem szerkesztői állapot és nem tartalmaz kapcsolati hitelesítő adatokat. Nincs új PKP-írási képesség, publikálási jog, OMI-modellpromóció vagy Tiptap-mapping változás.

**ADR-009/010/014/017/019/033/038/041 — egyeztetett natív JATS-képek.** Az [OJS #67](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/2b77c4bc3a1b0de1acdf232ee1e820add5904735) és az [OMP #42](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/a7a8e52b7abba61e3c9bce9a2a6412e106371541) megvalósította az ADR-041 egyeztetését az újabb pluginforrásokban; az [OJS #70](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/60829584b9f5ae917e46a0a0edc3ee78930e15a7) (`1.16.1.0`) és az [OMP #45](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/2f648e9927f45171323bd04dabb8d6beea893b78) (`1.9.1.0`) tartalmazza a december 30-án már rögzített Gallery-védelmet. A két PHP-profilfájl bájtra azonos az [OMI statikus SVG v1](https://openmanuscript.org/profiles/omi-svg-static-v1.json) profillal. Pontos, biztonságos SVG csak egyeztetett profil és hatókör esetén adható át; kompatibilis, csak raszteres támogatás esetén jelezni kell a biztonságos PNG-konverziót. A veszélyes/túlméretes bemenet már raszterizálás előtt elutasítandó; képátadást nem támogató régi fogadónál tilos az ábrák csendes elhagyása. Átadáskor és visszaolvasáskor ellenőrizni kell a proof és képek lenyomatát. Az OJS privát függő fájljai natív cikkletöltési jogosultság mögött maradnak; az OMP a privát képkészletet a kontextushoz, beküldéshez, publikációhoz, fejezethez, formátumhoz és pontos szülőproofhoz köti, natív katalógusjogosultságon keresztül, ár/vásárlás/regisztráció ellenőrzésével, publikált, jóváhagyott és megtekinthető proof esetén ad át. A nyers privátfájl-útvonal tiltott. Mindkét plugin újraellenőrzi a hatókört és bájtokat, szigorú MIME/CSP/no-store válasszal. Hibás vagy sérült kötésnél elutasít; a képlenyomat nem hitelesítő adat. A két pontos main commit CI- és kompatibilitási futása zöld. Az éles előfizetés/embargó/proxy, katalógusvásárlás, tényleges frissítés/Gallery-jóváhagyás, külső viewer és PDF vektorhűség külön elfogadási feladat. OJS csak a meghatározott támogatási körben Stable, OMP Preview; a natív képátadás nem promóció. Marad a hét E02 workflow-osztály, nyolc PKP-cél és 15 kézi kapu; a stabil 1.0.1 bizonyíték csak a kiadott SHA-ra érvényes.

## Helyi fejlesztői eszközök, helyreállítás, lektorálás és kiadás az 1.0.1 után — 2026. december 31.

**ADR-005/006/016/017/019/043 — kifejezett helyi projektcsere (Preview).** A [Studio #1687](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d0706a4cca4786c0fdb0dda267faf93e208cb80a) az izolált helyi PTY-munkameneteket egyenként felülvizsgált, kétirányú UTF-8 fájlátvitellel bővíti. A forrás tulajdonosa a projekt: a két változat és közös előzményük összehasonlítása, konfliktus esetén megerősítés, lenyomat-újraellenőrzés, visszavonható szerkesztői piszkozat frissítése vagy kifejezetten hozzáadott, publikációból rejtett forrás; a piszkozat külön mentendő. Rögzített segédprogram fut nem rootként a rögzített azonosítójú, hálózat nélküli vendég `/work` mappájában; nincs gazdagépmappacsatolás, háttérfeltöltés vagy automatikus törlés. Rejtett, speciális és hivatkozott fájlútvonalak, privát helyreállítási archívumok kizárva. Fájlonként 256 KiB, listánként 256 találat/2048 mappabejegyzés. Kizárólagos létrehozás és lenyomat-újraellenőrzés előzi meg az atomi cserét, de ez nem atomi összehasonlítás és csere tetszőleges párhuzamos vendégprogrammal szemben; az író folyamatokat előbb le kell állítani. Az át nem vitt vendégadat megszűnik a munkamenettel. A külön debugger 19 futtatható módot támogat: Python debugpy, SQL utasításlépések, a többi 17 mód kooperatív instrumentálás. A megállók, rekonstruált verem és egyszerű értékek hiányosak lehetnek és befolyásolhatják a futást; tudományos eredményhez normál futtatás szükséges, debuggerkimenet nem hitelesített bizonyíték. A helyi párosítás, image-azonosító, kvóták, nem root izoláció, lejárat, SSH-tilalom megmarad. A valódi Docker- és eszközpróbák önálló bizonyítékok. Ez a main commit a jóváhagyott 1.0.1 után keletkezett.

**ADR-001/002/007/008/010/011/015/017 — lektori import és JATS átadás.** A [Studio #1679](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d0abb79bdb67ff9b5f055274ed81877726fc5c22) az opcionális forrásbeli `paragraphIndex` mezőt csak ellenőrzött DOCX-bekezdéssorrendnél használja; a végleges blokkazonosítókat a strukturált import után köti, a bizonytalan megjegyzések a privát `proofing.pendingComments` mezőben maradnak. A kezdő és megőrzött verzióállapotban is megmaradnak; élő kijelöléshez csak kifejezett hozzárendeléssel kapcsolódnak, nem az első blokk becslésével. Az [1-es kísérleti függő korrektúra profil](https://openmanuscript.org/schemas/studio-pending-proofing-1.schema.json) ([mesterséges példa](https://openmanuscript.org/examples/studio-pending-proofing/1.json)) e meglévő tömböt írja le az OMI-SPEC-320 módosítása nélkül. Ellenőrizni kell a mezőalakot, privát láthatóságot, élő horgony hiányát és egyedi azonosítókat a jelenlegi és megőrzött állapotban. A régi forrás- és válaszazonosítók elavulhatnak, nem biztosítanak jogosultságot. A publikációs változat kihagyja a függő lektori szöveget; a szerző minden jogosult tartalmat továbbra is szerkeszthet. Az additív Studio-indítási adat nem változtat a PKP-aláíráson, képességeken, szerkesztőségi vagy anonimitási határon. A JATS a beágyazott képeket is vizsgálja és elutasítja a hiányos vagy kétértelmű médiacsomagot. A [Studio #1683](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/394433bcbd478690ff2c66b2956e87270def9ef7) a DOCX monográfia-olvasót a csomag- vagy kibontott XML-méret alapján választja (4 MiB csomag vagy 8 MiB XML), a tényleges útvonalat rögzíti; szemantikus oda-vissza ellenőrzés szükséges.

**ADR-005/006/013/018/022/030 — mentés és helyreállítás.** A [Studio #1681](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c0d2a4d0beb86cced8f49b7716aaec5ecb0f159f) megőrzi az olvashatatlan vagy ismeretlen verziójú helyi kutatási rekordokat és a mentetlen piszkozatot, visszaellenőrzi a korábbi tárolt értéket, és explicit helyreállítást kínál alapállapottal felülírás helyett. A [Studio #1682](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f522cad4ed4d297089570899ca5f8dc081eb80c6) megvárja az IndexedDB-tranzakció lezárását, megkülönbözteti a csak memóriában lévő és olvashatatlan adatot, minden deklarált mellékletet ellenőriz, és csak ellenőrzött, azonos kéziratú csomagból egyező bájtokat állít helyre. A hiányzó vagy sérült melléklet cseréje előtt ugyanazon tranzakcióban kell összehasonlítani a megfigyelt bájtokat és írni; párhuzamos változás esetén kihagyás és új ellenőrzés, a kéziratszöveg, metaadat és verziótörténet megőrzésével. Nincs automatikus örökölt, tulajdonos nélküli gyorsítótár-hozzárendelés. Fiókgeneráció szerinti elkülönítés megmarad. Valódi megszakadt mentések, helyreállítás, fiókváltás és megőrzött média ellenőrzése célkészülékeken szükséges. Nincs core/container verzióváltás.

**ADR-019/033 — patch kiadási bizonyítékok.** A [Studio #1678](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/3b3e6d43e57ddd39a58ed8f41d67116863baea56) azonos SHA-jú manifestolvasások korlátozott újrapróbálását valósítja meg az architektúra-ellenőrzés megkerülése nélkül. A [Studio #1685](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/4e5c8b76fc08cb9ebc9d06218574094c49c10833) a szigorú main readiness, az ellenőrzött SHA/tag szerinti kifejezett futtatás és a kézi Go/No-Go követelményét minden 1.0.x patch és előzetes kiadásra kiterjeszti. A külön DOCX és publikációs gépelési regressziós workflow kiegészítő bizonyíték, nem nyolcadik E02 workflow-osztály vagy gépfüggetlen időhatár. Mind a hét E02 workflow-osztály, nyolc PKP-cél és 15 kézi kapu változatlan. Az 1.0.1 elfogadása csak a `4e5c8b7` commitra érvényes; a későbbi mainre és a helyi eszközökre nincs új Stable-állítás. Nincs adatbázis- vagy OJS/OMP pluginprotokoll-változás.

## Személyes identitás, fióktulajdonú helyreállítás és PKP Gallery — 2026. december 30.

**ADR-012/015/016/017/019/034 — személyes belépés.** [Studio #1670](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b2076f2ee6caded3128e0adc51081f576310c77f) megvalósította a GitHub v1 aliasokat, [Studio #1671](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ec6e2d7975ee6af73810a4772ac7774ec308520c) rögzítette a migrációt. [Studio #1673](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0ab4fe797327e9e991cd3e916faf9fa74a2975f8) külön engedélyezhető Apple, Facebook, LinkedIn, Discord, GitLab és X belépést ad az additív `SOCIAL` Identity enumon keresztül. A külső azonosító kulcsa `(provider, issuer, subject)`, a végpontok rögzítettek. Apple, LinkedIn és GitLab aláírt kibocsátó/célközönség/lejárat/nonce és egyező UserInfo-azonosító ellenőrzését használja; Facebook, Discord és X tartós szolgáltatói fiókazonosítót. Új fiókhoz mindkét fióktárban szabad, hitelesített e-mail szükséges (Facebook/X esetén előbb kapcsolás); e-mail alapján nincs automatikus összevonás. Az új `/api/v1/auth/social/{provider}/start`, callback és natív csere egyszer használatos tízperces state-et, böngészőkötést vagy kétperces, natív bizonyítékhoz kötött jegyet használ, kapcsoláskor az eredeti munkamenetet ellenőrzi. Az Apple pontos POST callbackje same-site GET-re közvetít; nincs általános Origin-kivétel. Nincs tartós belépési hozzáférési/frissítési token, repository-jog, tudományos szerzőség, intézményi vagy bírálati jog a személyes hitelesítőből. Mindkét enum-migrációhoz ellenőrzött Studio- és Identity-mentés, valamint futtatási pillanatkép szükséges; futtatási rollback nem törli az új enumot vagy azonosítósorokat. API a kliensek előtt; szolgáltatónként valós hozzájárulás, megszakítás, kapcsolás/bontás, natív visszatérés, PostgreSQL-állapot, rollbackhez másik belépési mód és ellenőrzött adatvédelmi tájékoztató szükséges.

**ADR-005/006/013/016/017/030 — fióktulajdonú munkaállapot.** [Studio #1672](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e31d444b96abf820731f0150ae96dc59aba846aa) az editor indítása előtt API-szerver és hitelesített, változatlan felhasználói azonosító szerint választ helyreállítási, lezárási és médiatárat. A generációellenőrzés érvényteleníti a késői műveleteket; fiókváltáskor törlődnek a natív helyasszociációk és befejeződnek a korábbi írások. A régi, tulajdonos nélküli tár megmarad, de nem rendelhető a következő bejelentkezőhöz; frissítés előtt hordozható fájlmentés, régi profil megőrzése és kizárólag igazolt tulajdonos számára, elkülönített másolatból helyreállítás szükséges. [Studio #1677](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/fa289b23f360c25dd7e326bb13125ab5ca7c34e9) önkéntes kijelentkezés előtt a pontos munkaállapot mentését követeli (hibánál újrapróbálás/másolat/kifejezett elvetés); nem visszaigazolt szerveroldali kijelentkezéskor helyi zárolás és újrapróbálás történik. Az ablakok közötti üzenet zárolhat, nem hitelesíthet. Minden fül, az utolsó is, a mentési döntési folyamatot használja. A szerző valamennyi jogosultan szerkeszthető kéziratrészt továbbra is szerkesztheti és mentheti; a hordozható OMI nem tartalmaz fiókcache- vagy natívútvonal-mezőt. A vizsgált főág böngészős regressziói sikeresek; a valós eszközös fiók/szerverváltás, hibás írás, natív újranyitás és régi helyreállítás külön telepítési bizonyíték.

**ADR-010/014/017/019/033 — connectorbizalom.** [OJS #70](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/60829584b9f5ae917e46a0a0edc3ee78930e15a7) (`1.16.1.0` forrásverzió) és [OMP #45](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/2f648e9927f45171323bd04dabb8d6beea893b78) (`1.9.1.0` forrásverzió) HTTPS Studio alapcímet követel; HTTP csak localhost, 127.0.0.1 és `[::1]` esetén elfogadható. Érvényes útvonalprefix megengedett, beágyazott hitelesítő, query, fragment és fordított perjel nem. Hibás korábbi cím esetén az indítás tiltott. Új megosztott titok legalább 32 bájtos; üres mező megőrzi a meglévő nem üres, akár régi gyenge titkot, és sem tárolt, sem elutasított új titok nem jelenik meg az űrlapon. A gyenge korábbi titkot a Stúdióval összehangolva, kifejezetten kell rotálni. A natív beállítási írás megtartja a PKP-adminisztrátori jogosultságot és POST-kezelést. A csomagépítők a tényleges Gallery ZIP/tar archívumokat és SHA-256/MD5 ellenőrzőösszegeket vizsgálják, kizárják a fejlesztői/tesztfájlokat és rögzített ellenőrzőösszegű publikált csomagokról tesztelik a frissítést. Az OJS kiadási tagnek az épített commitra kell mutatnia, a meglévő kiadási fájlok nem írhatók felül. Az aláírt indítás, képességek és szerkesztőségi/privát fájljogosultság változatlan. A pontos forrású CI és kompatibilitási futások sikeresek; a publikálás, Gallery-jóváhagyás és élő frissítési átvétel külön bizonyíték. OJS Stable, OMP Preview marad a meghatározott körben; mind a nyolc mátrixcél és 15 kézi kapu kötelező. [Támogatási döntés](https://openmanuscript.org/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/).

**ADR-019 — kiadási bizonyíték.** A vizsgált [Studio #1677](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/fa289b23f360c25dd7e326bb13125ab5ca7c34e9) főágon a Build, böngészős regressziók és Plesk-telepítés sikeresek; [CI/CD #5729](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52691926639/job/163081623503) hibás lett, mert a frissen feltöltött API-manifest még nem volt olvasható a GHCR-ből, a [Tauri #2924](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52691926525) macOS ARM64 build megszakadt. A javasolt manifest-visszaolvasási javítás megtartja a pontos SHA-képeket és a két architektúra ellenőrzését a beta címkézés előtt; nincs régebbi tagre visszaesés vagy felmentés. A stabil 1.0.0 átvétele a kiadott commitra korlátozódik; a főágra nem terjeszthető ki. A hét E02 munkafolyamat-osztály és 15 kézi kapu változatlan. Nincs OMI core/container verzió-, Tiptap-leképezés- vagy connectorprotokoll-változás.

## Személyes GitHub-identitás, izolált munkaterület és dokumentációkiadás — 2026. december 29.

**ADR-012/015/016/017/042 — személyes GitHub-bejelentkezés.** A [Studio #1669](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9334be11d077bd9348cb8f38a0654c588e8a142d) opcionális, külön GitHub.com OAuth Appot vezet be. Az Identity adatbázis az új `GITHUB` identitás hiteles forrása (additív enum-migráció); a kulcs a numerikus szolgáltatói felhasználóazonosító, nem a változó név vagy e-mail. Új fiókhoz igazolt elsődleges e-mail kell; meglévő fiókkal való egyezéskor hitelesített, explicit összekapcsolás szükséges. A szerver rögzített szolgáltatói végpontokat, `user:email` hatókört, PKCE S256-ot, tízperces egyszer használható állapotot, böngészős kötősütit vagy kétperces, alkalmazásbizonyítékhoz kötött natív jegyet, összekapcsoláskor az eredeti munkamenetet használja. A hozzáférési token eldobandó. A bejelentkezés nem ad intézményi, bírálati, szerzőségi vagy repository-jogosultságot. A [Studio #1670 javasolt javítása](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1670) hozzáadja a `/api/v1/auth/github/start` és `/api/v1/auth/github/native/exchange` útvonalakat közös régi kezelőkkel, állapottal és kvótával. A meglévő `/api/auth/github/callback` regisztráció érvényes marad; beállított v1 callback is használható. A #1669 Identity-migrációja az API, az API pedig az új kliens előtt telepítendő. A szolgáltató előléptetéséhez valódi OAuth-hozzájárulás, webes/natív visszatérés, leválasztás és PostgreSQL-bizonyíték szükséges. Hitelesítési adat nem kerül a kéziratba vagy hordozható állapotba.

**ADR-016/017/019/043 — izolált fejlesztői munkaterület (Preview).** A [Studio #1666](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43eac98ac3cfdc49670af9bb1f2349c5ab32ef0) ellenőrzött offline, csak forrásból álló npm-függőségeket, eldobható feladatokat és deklaratív v1 bővítményleírókat (tetszőleges szerkesztőplugin, telepítési hook és hálózat nélkül), valamint veszteséges Jupyter format-4 importot/exportot és korlátozott Python-kernelfuttatást ad. Saját SSH-alagúton csak kiválasztott forrás kerülhet a megbízható távoli munkaállomásra explicit előnézeti feladatokhoz, egyszeri parancsokhoz, pillanatképekhez, notebookokhoz és diagnosztikához. SSH-módban tiltott a publikálható eredmény futtatása, LaTeX-fordítás és állapottartó terminál/hibakereső; a Studio szerver nem távoli futtatási jogosultságforrás. SSH-hitelesítő adatot a Studio nem tárol. A [Studio #1667](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/fa0a79f918e695d29b37fe826e45bd19378ef056) és [Studio #1668](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/39823fac6c62a5309c69a1a37ffeef04ffeaca0c) helyi állapottartó PTY- és Python DAP-munkameneteket ad külön, rögzített image-azonosítójú, hálózat nélküli, nem root konténerekben, host-csatolás és visszaírás nélkül. Típusonként két munkamenet, 20 perc tétlenség, négy óra teljes idő és 90 másodperc kapcsolatvesztés utáni törlés. A kimenet előnézet, nem hiteles kutatási bizonyíték. A böngészős worker korlátai és az egyszeri feladatok külön keretei változatlanok. A valódi konténerizoláció és eszközátvétel elkülönül az egységtesztektől. Ez nem SPEC-311 szerverfuttatás vagy ADR-020 általános pluginrendszer.

**ADR-004/008/017/019/023/042 — ellenőrzött dokumentációcsere (Preview).** A [Studio #1666](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43eac98ac3cfdc49670af9bb1f2349c5ab32ef0) egyedi OMI blokkazonosítóval és inline-tartalmi SHA-256-tal köt natív bekezdést a forrás hashéhez a meglévő rejtett projektmanifestben. Az `omi-native-documentation/1` korlátozott, kiválasztott formázott inline vetület az `omi-manuscript-paragraphs.json` fájlban; nem kanonikus AST, teljes kézirat vagy helyreállítási archívum. Elavult, hiányzó vagy többértelmű kötés új ellenőrzést kíván, a szerző szerkesztését nem tiltja. Az opcionális GitHub-kiadás külön ideiglenes PAT-ot, pontos fájlellenőrzést, önálló gyökércommit/fa visszaellenőrzését, piszkozatot, majd külön tag- és publikálási jóváhagyást használ; ág nem módosul, felülírás nincs. Natív bekezdéscsomag csak privát repositoryba kerülhet, már a piszkozat előkészítésekor elhagyja az eszközt. Hibánál részleges távoli objektumok maradhatnak, újrapróbálás előtt ellenőrizendők. A javasolt javítás minden új pillanatképnél törli a célt, hitelesítőt és távoli jóváhagyást, megszakítja az előző kérést. Az új, ismétlés nélküli dokumentációs böngészőpróba a meglévő kötelező editor regressziós job része, nem új E02 munkafolyamat vagy kézi kapu. A stabil 1.0.0 átvétele a kiadott commitra vonatkozik; a későbbi főági képességek stabil átvétele ebből nem következik. A core/container verziók, PKP connector szerződések és meglévő kiadási kapuk változatlanok.

## LaTeX-jegyzetek kompatibilitása, exportellenőrzés és kiadási bizonyíték — 2026. december 27.

**ADR-001/004/005/006/008 — mentett Preview mezők.** [Studio #1644](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9a130aec4c4c619aa8949dc21c180ce33b7bedd9), [#1645](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f890ed5653182b758ed1749610701e8f534280e3), [#1650](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/de3a741b62b933740797c6422c70428bd13e9725) explicit és beágyazott lábjegyzetszámozást, jegyzetbeli képlet- és hivatkozáskötéseket, bibliográfiai forrástulajdonlást és csoportos hivatkozásokat vezet be. A bájtra változatlan 1. profil mellett külön kísérleti [2. kompatibilitási profil](https://openmanuscript.org/schemas/studio-latex-authoring-2.schema.json) jelenik meg. A Draft 0.3 annotáció nemnegatív, literális `noteExplicitNumber` értéket fogad el (maximum 2147483647), az egyedi jellel kölcsönösen kizáró módon. Az ismert mezők ellenőrzése a jelenlegi és megőrzött állapotokra, a formázott jegyzettartalomra is kiterjed; a hiányzó és elavult kötéseket kézi javításra meg kell őrizni. A beágyazott jegyzet a befogadó annotációhoz tartozik. A forrásszándék leíró adat, nem identitásigazolás vagy új kanonikus AST. A szerző teljes szerkesztési lehetősége megmarad.

**ADR-006/008/009 — export előtti ellenőrzés.** Az alkalmazás exportmunkamenete felel a LaTeX-lefedettség ellenőrzéséért és a pontosan rögzített forrásállapotra vonatkozó elfogadásért. Ismert célformátumnál a rá vonatkozó figyelmeztetések érvényesek; meg nem adott célnál minden érintett figyelmeztetés megjelenik. A felület bemutatja az eredményt és döntést kér; megváltozott forrás vagy elutasítás megszakítja az előkészítést. Az általános exportjelentés figyelmeztetési kódokat és eredményt tárol privát fájlnevek vagy TeX-részletek nélkül. Nincs automatikus fordítás, publikációs jogosultságátadás vagy új kiadási kapu.

**ADR-019/043 — bizonyíték.** [RC15](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d4ede032105c1d35ba26713f304e474b64576296) normál kiadási bizonyítéka rendelkezésre áll, azonban a [Readiness futás](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52001377870) szigorú átvételi lépése kimaradt. A pontos jelölt teljes E02 átvétele és kézi Go/No-Go döntése nem igazolt; a terjesztési csatornák elérhetősége és az opcionális valódi Docker-próba külön bizonyíték. A hét kötelező munkafolyamat és 15 kézi kapu változatlan. Későbbi főági futás nem rendelhető az RC15-höz. Nincs core/container verzióemelés, adatbázis-migráció, API-v1 vagy PKP connector változás.

## Kapcsolt LaTeX-szerkesztés és a privát archívum határa — 2026. december 26.

**ADR-001/004/005/006/008 — Preview szerkesztés, nem új dokumentumhatóság.** [Studio #1638](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0aef9cbc1fae93fd70dcb9f488f0069f495dc5db), [#1639](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f25a5d6d422236996760287cb8be0c6fe99e0824), [#1642](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0be24cff6e83b342656db00f180a791edd20b57c) kapcsolt LaTeX-blokkszerkesztést, statikus makróértelmezést, natív lábjegyzeteket, többfájlos forrásokat, ellenőrzött visszaírást és bináris mellékleteket (PDF-ábrákat is) ad hozzá. Az átmeneti szerkesztői kódolás a forrást kiadásból kizárt kódblokkokban, az `omiLatexMap` (1-es és 2-es változat) és `omiLatexAssets` (eredeti/csere bájtok, hash) JSON-szövegekben, valamint az `omiInlineMath` jelölésben őrzi. Külön kísérleti 1-es kompatibilitási profil ([séma](https://openmanuscript.org/schemas/studio-latex-authoring-1.schema.json), [szintetikus példa](https://openmanuscript.org/examples/studio-latex-authoring/1.json)) írja le az ismert dekódolt mezőket; ez nem a kanonikus OMI AST. Alak- és méretellenőrzés az aktuális és megőrzött revíziókon. Az elavult vagy hiányzó kapcsolat nem érvényteleníti a szerkeszthető kéziratot; automatikus visszaírás csak az aktuális forráson ellenőrzött újrajátszással történhet. Az ismeretlen jövőbeli térképverzió méretkorláton belül átlátszatlanul megőrzendő. Útvonal-, méret-, hash-, ütközés- és hivatkozásellenőrzés a visszaolvasás/export előtt. A szerző továbbra is szabadon szerkesztheti a kéziratot és a forrást; a sikertelen regenerálás diagnosztika, nem szerkesztési zárolás. Nyitott marad a veszteségjelentés, a kanonikus ContentCodec, az interoperábilis melléklettárolás és a független körútbizonyíték. Nincs OMI-SPEC-320-, core/container-verzióváltás vagy adatbázismigráció.

**ADR-006/008/009/017/042 — privát átadás.** A külön kérhető `% OMI-ARCHIVE/1` `.omi.tex` burkoló a látható forrás mögé ágyazza a teljes, titkosítatlan OMI ZIP-et, külön SHA-256 kötésekkel és bájthosszal. Privát helyreállítási állomány; nem publikációs formátum, új hatósági container vagy fordítóbemenet. Változatlan archívum helyreállítása ellenőrzött natív importtal; külső szerkesztés csak megfelelő aktuális alap mellett, felülvizsgálva. A teljes mentés és az eredeti/frissített kapcsolt forrás exportja `PRIVATE-` fájlnévvel és kifejezett figyelmeztetéssel történik; a privát metaadat és a nem publikálandó melléklet akkor sem kerül nyilvános vetületbe, ha a kódblokkot láthatóvá teszik. A privát burkoló tartalmát/jelölését és a `.omi.tex` kiterjesztést a generikus forrásátadás és helyi fordító/LSP utasítsa vissza, átnevezés esetén is. A szokásos `.omi` mentés GitHub-átadása továbbra is csak privát tárba engedélyezett. A szokásos LaTeX-forrás és a látható ábrák csomagja külön kezelendő; publikálás előtt hűségvizsgálat szükséges.

**ADR-016/017/019/043 — helyi adapter bővítése.** [Studio #1634](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43ec723089beb009dffff6bf5c9f317bfdfcab1) / [#1636](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ecd35173323641c33ee6c10f1e7412bc5fb6ef0a) kifejezett importkérés-követést ad hozzá 19 módban. A párosított képfájl külön indítható pdfLaTeX, XeLaTeX és LuaLaTeX fordítást és kiválasztott makrómegfigyelést kínál. Változatlan a képfájl-azonosító, az origin- és munkamenetkulcs-ellenőrzés, a friss nem root, hálózat nélküli container, a kvóták és a hostcsatolás tilalma. A LuaLaTeX a vendégben Lua-kódot is futtathat, a shell-escape tiltása önmagában nem sandbox. Csak rögzített motorok. Megmarad a 6 MiB kérés, 256 fájl, 256 KiB/forrás, 4 MiB összes forrás, 30 s futtatás/megfigyelés és 45 s elemzés/fordítás; csak a `latex` művelet válaszkerete 9 MiB, benne legfeljebb 6 MiB PDF és 10 000 forráspozíció, valamint legfeljebb 32 kijelölt melléklet / 3 MiB. Más válaszok 512 KiB-osak. A mérések tanácsadó pillanatképek, felülvizsgálatot igényelnek; a fordítás kifejezett művelet. A helyi PDF előnézet, nem hitelesített kiadási build, PDF/X-bizonyíték vagy PKP-átadási jog. Nincs API-v1-, identitás/lektorálási vagy connectorváltozás.

A privát szerkesztői kompatibilitási adapter különüljön el a publikált AST-től és a kiadási renderertől.

## Párosított helyi eszközkészlet, futtatókörnyezet-azonosítás és kiadási bizonyíték — 2026. december 25.

**ADR-043/016/017/019 – választható helyi adapter.** [Studio #1628](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5aa718e9b30855df33336cf99ffb681bceceffaa) és [Studio #1629](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c30bca50e0084eb46a016b443e1d52cb66a991f8) a hat meglévő rögzített böngészős WASI-mód mellé 13 választható natív nyelvi módot ad. [Studio #1630](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b5a4b49bb262f9a9aca0b12c5b9029d82e0fb087) korlátozott helyi projektnyelvi szervereket, az `omi.lock.json` fájlban pontos, kizárólag forrásokra vonatkozó `types` rögzítéseket és hét módban kifejezett típusmérést ad. [Studio #1631](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/310be95ac8685da2f08a7a293d647b551be30abd) a kijelölt forrásokon hivatkozáskeresést és ellenőrzött, egy művelettel visszavonható szemantikus átnevezést, [Studio #1632](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/59c7f6714328f6bef56911bf5d6dc451ba64aeac) 19 nyelvi módban helyi függvénysegítséget, formázást és korlátozott javítási/importjavaslatokat ad. Ezek Preview képességek. A helyi adapter nem SPEC-311 szerverfuttató, általános bővítmény-nyilvántartás vagy a kéziratállapot új jogosultsági forrása.

A párosítás a rögzített IPv4 loopback végponton, pontos originnel és munkamenethez kötött bearer kulccsal történik. A képességpróba nem küld forrást. Csak kifejezett futtatási/elemzési kérés továbbíthatja az aktív piszkozatot és a bejelölt társított fájlokat, legfeljebb 256 fájlt, fájlonként 256 KiB-ot, összesen 4 MiB-ot, 6 MiB-os kérés és 512 KiB-os válasz korláttal. Minden feladat friss Linux-konténerben, helyi Docker socketen fut; nincs hálózat, host könyvtárcsatolás, környezeti hitelesítő adat vagy csomagtelepítés; csak olvasható gyökér, nem root felhasználó, elvont képességek, ideiglenes munkaterület, 2 CPU, 1 GiB memória, 128 folyamat, két egyidejű feladat, 30 s futtatás/típusmérés és 45 s elemzés. Kiegészítés, formázás és dokumentumnyitás nem indíthat futtatást. A statikus elemzés és a minta csak tájékoztat, a mérési adatok a szerkesztő memóriájában maradnak; az átnevezés/javítás ellenőrzött alkalmazása azonos pillanatképhez kötött. A pontos típusrögzítés csak a kijelölt forráspéldányokat választja ki, hálózati csomagfeloldás nélkül. A szerző szerkesztési és ellenőrzési jogosultsága megmarad.

**Futtatási eredet – javasolt kapcsolódó javítás.** A módosítható helyi címke nem azonosítja a mentett tudományos eredmény futtatókörnyezetét. [Studio #1633](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1633) ([javasolt commit](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/3baf232c63e7a0766e226e94de7e851f8ee1f39e)) első használatkor feloldja a rögzített címkét a helyi Docker-konfiguráció image-azonosítójára, a híd munkamenetére ezt rögzíti, és letöltés vagy címkére visszaesés nélkül ezzel indítja a konténert. Csak a forrás nélküli képességpróba állapíthatja meg a párosított azonosítót; a kliens ehhez ellenőrzi a későbbi válaszokat. A kapcsolt vizuális eredmények a hostból származó azonosítót a meglévő korlátos `runtime` mezőben őrzik, profil- vagy sémaváltás nélkül. A régi, csak címkét tartalmazó rekordok olvashatók és szerkeszthetők, de elavultak; az image-azonosító helyi azonosítás, nem aláírás, registry-digest, bizalmi bizonyíték vagy reprodukálható build tanúsítása. Újraépítés után újra kell indítani a hidat és párosítani.

**ADR-019 – bizonyíték.** A kötelező összesítő `Build` továbbra is a `Compile and test Studio` és a hét meglévő további feladattól függ; [Studio #1630](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b5a4b49bb262f9a9aca0b12c5b9029d82e0fb087) a fordítási feladatba Java 17/.NET 10 előkészítést és projekt-LSP stdio teszteket tett. Ezek a Build részeként kötelezők; a 13 mód valódi konténerét és a hét típusmérést vizsgáló külön Docker smoke továbbra is üzemeltetői/fejlesztői bizonyíték. A stdio/mock eredménye nem helyettesíti a céleszköz Docker- és böngésző/webview-izolációját; sikertelen/hiányzó kötelező futás nem minősíthető tájékoztatóvá. A pontos kiadásjelölt CI-ja, a valódi Docker és a natív/böngészős párosítás elfogadása elkülönül. Nincs OMI core/container verzióváltás, adatbázis-migráció, API-v1-, identitás-/ellenőrzési jogosultság- vagy PKP connector-módosítás.

**ADR-042 – csak olvasható GitHub-előzmény.** [Studio #1628](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5aa718e9b30855df33336cf99ffb681bceceffaa) repository/útvonal/head sor-előzményt és ágak távolságának lekérdezését adja a rögzített GitHub API-n, a felhasználó meglévő átmeneti hitelesítő adatával. Az előzménylekérdezés nem küld forráspiszkozatot, a válasz nem ad szerkesztési, átviteli vagy identitásjogosultságot.

## Privát ellenőrzési forrás cseréje és független publikációs diagnosztika – 2026. december 24.

**ADR-008/009/022/036 — elkülönített privát fájlok.** [Studio #1621](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e41acaa468a739c4f8835bbe1af8d3a658113622) és [Studio #1626](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/bfc24f70d58cdedc834431e46c689dd80436f7cb) külön, kifejezett mentésként bevezeti a `PRIVATE-current-source.json` fájlt (az aktuális ellenőrzési forrás pontos UTF-8-bájtjai, legfeljebb 8 MiB), valamint a `PRIVATE-source-fingerprint.json` fájlt (`omi-private-source-fingerprint` 0.1.0; kanonikus JSON formátum/verzió, UTF-8-bájthossz és SHA-256; legfeljebb 256 bájt). Egyikhez sem kell kiválasztás, előnézet vagy jóváhagyás. Az aktuális munkaterületről újjáépített kötött forrás mentését figyelmeztetés előzi meg, a natív célhelyválasztás alatt is érvényes az aktuális állapot és a mentési jogosultság ellenőrzése. A titkosítatlan teljes pillanatkép kihagyott jegyzeteket, eredeti importokat, más projekterőforrásokat és privát eredménycellákat is tartalmazhat; nyilvános kimenettől, repositorytól és CI-tól elkülönítve tárolandó. A lenyomat nem tartalmaz tartalmat vagy identitást, de azonos privát forrás példányait összekapcsolhatja. Régi bizonyítékból származtatott lenyomat nem igazolja az aktualitást. Nincs automatikus átvitel vagy tartós projekterőforrássá minősítés. Kódfuttatásnál a rögzített borítékidő csak ugyanazon kötött eredmény újjáépítésekor őrizhető meg; új boríték azonos cellák mellett is eltérő lenyomatot adhat.

**ADR-019/021/022/036 — független megfigyelések és emberi döntési jogosultság.** [OMI #431](https://github.com/open-manuscript-initiative/omi/commit/dda455ac4b458da4d972cd87f81e1d40eab3ec9d), [OMI #432](https://github.com/open-manuscript-initiative/omi/commit/f3ff265f1bb2b0b19d99a3376944e1c71d2fd65b), [OMI #433](https://github.com/open-manuscript-initiative/omi/commit/25156081c2d2fd2ee85f19b76637d0a3b82a457d), [OMI #434](https://github.com/open-manuscript-initiative/omi/commit/740ce88335ac8112f773bab5b6bc93cb14d5099d) elkülöníti a korábbi kimenet/bizonyíték ellenőrzését, a külön átadott aktuális forráson futó `--check-current`, az ellenőrzött páron és külön lenyomaton futó `--check-fingerprint`, valamint a kizárólag forrást és lenyomatot vizsgáló `--check-source-fingerprint` (publikációt nem ellenőriz) módokat. A `--source-impact` a rögzített vetületet külön átadott forrással veti össze: [Studio #1624](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/83c04321c6578cf9cdb121b08c056bdc8e86bd0c) / [OMI #435](https://github.com/open-manuscript-initiative/omi/commit/acb524b3f5eba7b0182c09f364a7f0290e494726) gráf/metaadat, [Studio #1625](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5612cca0bab75bd4ff564954d28fc269b2b84a46) / [OMI #436](https://github.com/open-manuscript-initiative/omi/commit/8f0c7c93096c6fb3723291213bf37cd03abe0a1f) eredménymátrix/diagram esetén; [Studio #1627](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/92eeef8ddafd6ec5cff397026ddac510c88e465b) / [OMI #439](https://github.com/open-manuscript-initiative/omi/commit/6abb472bf2be7408a66bdd999103fca43bbe4b49) külön jelzi a kiválasztott soregyüttes azonos elemeinek eltérő sorrendjét, megőrizve a duplikátumok számát, típust és pontos numerikus tokeneket. A diagnosztika pozíciókat/darabszámokat és besorolásokat ad, privát értékeket nem; a sorrend a megjelenítést is befolyásolhatja. A kiválasztáson kívüli változás is érvényteleníti a korábbi forráskötést. A pontos egyezés csak új, szerkeszthető kiválasztást tesz lehetővé ([Studio #1620](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6548b089f33e8c806d523d24c43de899c6c0934f)); a gráfcsomópontok/élek címkéinek külön engedélyezése törlődik, nem áll vissza a jóváhagyás vagy előnézet, és nincs import az élő munkaterületre. A bájteltérés formázás esetén is eltérés. A független ellenőrző nem futtat kódot, nem hitelesíti az eredetet, az élő aktualitást, a hozzájárulást, a publikációs jogosultságot vagy a szolgáltató állapotát; nem ad jóváhagyást. A felülvizsgálatra jogosult személynek az új, pontos forrás/döntés/kimenet hármast kell jóváhagynia a nyilvános kimenet mentése előtt.

**ADR-019/021 — korlátozott hatókörű bizonyíték.** A [Studio main keresztellenőrzése](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/51470316868/job/159057648439) 63 szintetikus ellenőrzése sikerült az OMI `c2f4d5c8263b6922d1434e56307a0b4050176b90` revíziójával; a külön row-order-v1 próba kimaradt, mert abban a referenciában még nem szerepelt a tesztfájl. Az [OMI viszontellenőrzése](https://github.com/open-manuscript-initiative/omi/actions/runs/51510046102/job/159189011956) sikeresen futtatta a producer/pár/olvasó próbákat az újabb OMI revízióval, de még nem futtatta a Studio sorátrendezési keresztellenőrzését. Az OMI viszontellenőrző workflow immár bájtra összeveti a `row-order-v1.json` fájlt és a szomszédos OMI checkouttal kifejezetten `OMI_COMPARE_ROW_ORDER=1` beállítással futtatja a Studio publikációs tesztcsomagját. Azonos rögzített revíziópáron tényleges siker kell; kimaradt/hiányzó bizonyíték nem siker. A 63 próbás riport és a külön row-order-v1 megfigyelés elkülönül; ez korlátozott, szintetikus SPEC-350/360 bizonyíték, nem éles vagy független szolgáltatói átvétel, nyilvános tárhelyre jogosítás, Stable-minősítés vagy az E02 kötelező kapujának változása.

Nem változik az OMI mag/konténer vagy kutatási projektboríték verziója, a Tiptap-határ, az alkalmazásállapot tulajdonjoga, az API-v1, az identitási/felülvizsgálati jogosultság, az adatbázis, a PKP-connector szerződése vagy az E02 kötelező kiadási kapuja. A nyilvános vetület kísérleti marad; a nyilvános tárhely, hozzáférés-vezérlés, visszavonás, független szolgáltatói és fizikai platformátvétel nyitott.

## Nyilvános eredménydiagnosztika, mentőmásolat és platform/compute bizonyíték – 2026. december 23.

**ADR-008/009/019/021/022/036 — felülvizsgált nyilvános eredmények.** [Studio #1605](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/54a77b1c7549d5937ae2bd68a6f98365bf42189e), [Studio #1606](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e44ae26ac8594aebcfb427daed8d7e5809f56924), [OMI #425](https://github.com/open-manuscript-initiative/omi/commit/030252b4198ea630ca09c0a2314e133d591c88eb) a kísérleti `omi-public-project-resource` 0.1.0 profilt a kiválasztott kódfuttatási táblákra/diagramokra és kéziratban tárolt, alkalmazott eredményekre bővíti (`org.example.result-chart`, `1` sémaverzió, `result-chart` vetület, meglévő `result-table` kiválasztás). A kézi kéziratmódosítás megmarad; a teljes forrás, futás, kapcsolat, függőség és kihagyott sor külön privát bizonyíték. Az aktuális forrás és mentési jogosultság ellenőrzése a natív dialógus után is szükséges, ellenőrzéskor nincs kódfuttatás. A független CLI a rögzített forrást/döntést/kimenetet vizsgálja, élő forrást és jogosultságot nem. A régebbi kísérleti olvasók elutasíthatják az új típust. [Studio #1607](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/921973edb82098148862ce63d223d8919042e9d8) pontos egyezéskor csak új, szerkeszthető kiválasztást állít vissza; [Studio #1610](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e9f70f0e509b123ad73b40729f550c67d45aa7ac) kizárólag a nyilvános előnézetben keres/lapoz, [Studio #1612](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c0d0aca0cdbbe689b1d9ee3453e3653a44de4430) legfeljebb 500 sort enged kifejezetten kiválasztani, változtatás/visszavonás után új jóváhagyással. Nincs tárhely, nyilvános keresőindex vagy tartós projekterőforrássá minősítés. [Studio #1609](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ca487e410b45b36c90a69cbe13f0212570950d7) / [OMI #426](https://github.com/open-manuscript-initiative/omi/commit/58cd738fff9bb282182ee517b89958560b71da4b) eltérően kezelte a beszúrást/törlést és a számok eredeti reprezentációját. A páros javítás ([Studio #1617](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1617) és a független ellenőrző javítása) a közös kulcsok relatív sorrendjét, pontos numerikus tokeneket, típusos kulcsokat, kompatibilis diagramtípust és oszlopmetaadatokat használ; az üres/ismétlődő kulcsot elutasítja, és csak pozíciókat közöl (Studio: egytől, CLI: nullától). Az összevetés nem jóváhagyás vagy korábbi hozzájárulás visszaállítása; a bájteltérés formázás esetén is eltérés.

**ADR-006/013/036 — elkülönített mentőmásolat.** [Studio #1613](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/138a5e103be1d095f6cb87744b72f79a0eea819e) / [Studio #1615](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/68a67fcc9760fdd3bb0de1f240dbf58e7ab3e537) böngészős letöltést, illetve Windows/Linux/macOS alatt külön natív újfájl-mentést kínál, ha a külön másolat mérete és SHA-256-lenyomata pontosan egyezik az igazolással, és kanonikus projektként olvasható. A natív parancs az OS-dialógus előtt ellenőrzi a bájtokat, ideiglenes fájlba ír és visszaolvas, majd atomi módon, eddig nem használt `.omi-project.json` néven ment, felülírás és közvetlen írási visszaesés nélkül. A kapcsolt fájl, kötés, projektidentitás és függő döntés változatlan; kifejezett újranyitás és újraellenőrzés kell. Az igazolás a megfigyelt bájtokra vonatkozik; nem frissességre vagy tartósságra. Hely/könyvtár-tartóssági figyelmeztetés, nem támogatott fájlrendszer külön kezelendő. Android/iOS esetén e mentési út csak olvasási összevetést nyújt; natív fájlválasztó, szolgáltató és fizikai eszköz átvétele külön bizonyíték.

**ADR-016/019, D05 — iOS bizonyítékok szétválasztása.** [Studio #1614](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0c62b6b276891d1bc95753cabd7f529b0e621162) a PR-onkénti macOS szimulátorbuildet PR/main Linux Playwright WebKit telefonos és álló/fekvő tabletes emulált smoke tesztre cseréli, melynek hibája megbuktatja a workflow-t; megmarad az ütemezett/kézi natív Apple Silicon szimulátorbuild és a kézi kiadási workflow-ban az aláírt IPA előtti pontos commiton végzett natív build. A böngészőemuláció nem natív WKWebView-, érintés-, fájlszolgáltató-, aláírás- vagy eszközátvétel; a natív build sem indít szimulátort. A PR nem módosította a branch protection beállításait; ha a korábbi job kötelező volt, az adminisztrátori ellenőrzés után a megfelelő új WebKit-checket kell megadni. Az E02 hét workflow-osztálya és pontos SHA/utolsó próbálkozás szabálya változatlan.

**ADR-039/019 — Open Compute.** [Studio #1616](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/dd173b01d66d6cfe39ae6f422850abfd2a00ec16) a tárgyalt párosított munkaállomás PDF-kérésében a kanonikus, két szövegmezős UTF-8 borítékot kényszeríti ki; futtatás előtt elutasítja az ismétlődő/többletmezőt, BOM-ot, záró adatot és a dekódolt HTML méretkorlátjának túllépését, az ideiglenes elemzőmemóriát is figyelembe veszi; az érvénytelen kötött kérés hibája `COMPUTE_ENVELOPE_INVALID`. A korábbi kötetlen kérési szerződés megmarad. A Studio discovery/receipt/coordination olvasói korlátozott lapos skalárrekordokat tokenizálnak; elutasítják a dekódolt ismétlődő mezőt, hibás UTF-8/BOM-ot, nem egész vagy nem biztonságos számot a szolgáltató megkeresése/elfogadása előtt, ahol alkalmazható. A REQ-OCI-032–033 megvalósítási bizonyítéka e konkrét útvonalakra vonatkozik; a szolgáltatóindítók, más környezetek, független interoperabilitás, erőforrás/izoláció/takarítás és teljes SPEC-311 Draft 0.1.0 megfelelés továbbra is külön értékelendő. A jogosultság, közvetlen payload és fallback szabálya változatlan.

E checkpoint nem változtatja meg az OMI mag/konténer vagy kutatási projektboríték verzióját, a Tiptap-határt, az alkalmazásállapot tulajdonjogát, az API-v1-et, az adatbázist, a PKP-connector szerződését és az E02 kötelező kapuit; Stable-minősítést sem jelent.

## Kapcsolt kutatási gráfok és publikációs vetületek – 2026. december 22.

**ADR-036/005/006/008/013 — kapcsolt gráf felülvizsgálata.** [Studio graph review](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/32a30d18417408a3cac2c57ccf9b9ddb329cbd90), [checkpoint](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/184e2fabcd19e827056f54133e0b6e4225ae5de5), [autosave](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7e19e75b50d5bcc076a148707b4409e2f16fd052) és [readback](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f87112317400b19bef849db7e5939ff01214552f) a SPEC-360 Draft 0.3.0 korlátozott részét valósítja meg. A kiválasztott fájl a tárhelyi adatforrás; a projektazonosítóhoz kötött helyi gyorsítótár és az utolsó ellenőrzött közös alap támogatja a háromoldalú összevetést. Csak teljes, érvényes és kifejezetten alkalmazott eredmény írható vissza, a módosult fájl bájtjainak újraellenőrzésével. Nem megfelelő alap, azonosító vagy más erőforrás esetén külön, teljes példányválasztás szükséges. A böngészős és natív operációs rendszerbeli fájladapter nem biztosít atomi szolgáltatói feltételes írást. A [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) javaslata csak kanonikus, egyértelmű JSON-t enged kapcsolt olvasáskor és íráskor, megőrzi a helyi módosításokat és biztosítja a leválasztást; a korábbi formátumok kifejezett importja továbbra is lehetséges.

A privát, kísérleti `omi-graph-review-checkpoint` 0.1.0 (rögzített [checkpoint schema](https://github.com/open-manuscript-initiative/omi/blob/6755afe3e3d05e7460464925f5f95f7222405a6c/static/schemas/graph-review-checkpoint-0.1.schema.json)) lenyomatokat, döntéseket és visszavonási/újraalkalmazási történetet tárol, projektadatot, elérési utat vagy jogosultságot nem. Korlát: 4096 konfliktus, 1024 megőrzött művelet, 512 KiB. A külön IndexedDB-automentés fiókhoz, munkaterülethez, panelhez, pontos összevetéshez és módhoz kötött; változatellenőrzött tranzakció, hét napos lejárat (takarítás a következő megfelelő felülvizsgálatkor), kifejezett folytatás/törlés. Nincs automatikus alkalmazás. A korábbi távoli teljes példány külön privát fájl. A linked-project-readback 0.1.0 igazolás a kiválasztott fájl írás után visszaolvasott bájtjait, méretét és SHA-256-lenyomatát igazolja. A helyi gyorsítótár, egyszerű olvasás vagy importált igazolás nem hoz létre ilyet; nincs szolgáltatói tartóssági vagy szerzőségi igazolás.

**ADR-008/009/017/019/021/022/036 — felülvizsgált nyilvános export.** [Studio #1601](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1729138333566a06146d439180ebd09cf0796353) megvalósítja a [OMI #421](https://github.com/open-manuscript-initiative/omi/commit/996ffffa4cfd13101a9afa6a508d2f2f12ae63d0) és [OMI #422](https://github.com/open-manuscript-initiative/omi/commit/ff4a8cd2c453963557ce81a54cdeb7e7d1fcff8f) kísérleti 0.1.0 profiljait. Kezdetben semmi sincs kijelölve: metaadatmezők (cím, leírás, nyelv, kulcsszavak), gráfrekordok és címkék, kijelölt végpontok közötti élek, illetve mechanikai eredménytábla sorai/oszlopai választhatók. A jóváhagyás a pontos forrás-, kiválasztás- és kimeneti bájtokhoz kötött, változáskor érvénytelen. Külön nyilvános JSON menthető, az eredeti privát projekt, belső azonosítók és nem kiválasztott mezők automatikus átadása nélkül. A privát bizonyíték teljes forrást és döntést tartalmaz; külön figyelmeztetés után menthető, nem publikálandó. Az eredménytábla ideiglenes erőforrás. A [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) a referenciaprofil azonosítókorlátját is egységesíti. A helyi jóváhagyás nem igazol identitást, anonimizálást vagy közzétételi jogosultságot. A kereshető webes csomag, index, tárhely, hozzáférés, frissítés és visszavonás még nyitott. A kézirat szerkesztése és más exportműveletek külön maradnak.

**A SPEC-360 tájékoztató implementációs határa.** A közzétett [Draft 0.3.0 forrása](https://github.com/open-manuscript-initiative/omi/blob/85ef9d38f1b4ff39a92ae48db11dfb00e7706ca8/docs/specifications/research-project-model.md) bájtról bájtra változatlan marad, hogy a forráshoz kötött korábbi bizonyítékok reprodukálhatók legyenek. Ez a szakasz kiegészíti az implementációs megjegyzéseket. A [gráffelülvizsgálati referencia](https://github.com/open-manuscript-initiative/omi/tree/6755afe3e3d05e7460464925f5f95f7222405a6c/tests/project-graph) a REQ-PRJ-010/011/014/015/019/025–027 egyes részeit fedi le. Az ellenőrzőpont importjához ugyanaz a három pillanatkép és forrásmód szükséges; frissített összevetésbe csak kifejezetten kiválasztott, változatlan válasz vihető át. A visszaolvasási igazolás külön megőrzött példány alapján, helyreállítás nélkül ellenőrizhető. A kapcsolt fájl feldolgozása a JSON értékszemantikáját őrzi meg, nem az eredeti formázást vagy tetszőleges számábrázolást. A [publikációs referenciaprofilok](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-publication) a gráfvetületben helyi azonosítókat, a táblázatban a támogatott tartományon belül pontos számtokeneket használnak. A független összevetéshez a pontos privát forrás, döntés és nyilvános kimenet bájtjai szükségesek. Ez a REQ-PRJ-021/022/025 egyes részeit fedi le, tudományos érvényességet, anonimizálást vagy általános megfelelést nem igazol.

**Státusz és bizonyíték.** Az alapimplementáció merge-elt; a [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) további szigorítása javaslat, CI-re vár. Nem változik az OMI mag-, konténer- vagy projektboríték-verzió, az API-v1, a PKP-képesség vagy a kötelező E02. A független fogyasztói, böngészős/natív és valódi szolgáltatói átvétel külön feladat. A [SPEC observation workflow](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/204fe28b3c59f4ec3306cb6a3c2e4cfcea6d4ea1) tanácsadó bizonyíték, nem kiadási engedély.

## Mechanikai kompatibilitás, projektműveletek és Open Compute – 2026. december 21.

**ADR-008/022/036 — Kutatási projektek.** A [Studio #1590](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c10baa761c27b2e071c4d84434080a1c42ae47e4) javaslata a klasszikus esetek v1-es verzióját és az 1-es erőforrássémát megőrzi. Az öt szilárdságtani modell (profile, plane, shaft, thermal, plastic) v2-es eset; a vegyes projekt mechanikai erőforrásának sémaverziója 2. A korábban hibásan v1-ként jelölt adatok ismert változata átvezethető az eredeti helyi bájtok megőrzésével. Nincs automatikus visszaminősítés; az ismeretlen vagy hibás változat eredeti adatai exportálhatók. A [SPEC-360 Draft 0.3.0](https://github.com/open-manuscript-initiative/omi/commit/4a648541679354b0a5a2eee377b8dc7cd20a1f44) REQ-PRJ-025–027 szerint a módosítás a projekt- és erőforrás-azonosítóhoz, típushoz, médiatípushoz és verzióhoz kötött. Más erőforrás és metaadat megmarad; az új kijelölés csak sikeres helyi mentés után lép érvénybe. A 0.1.0 projektboríték és a kézirat szerkesztési szabadsága változatlan.

**ADR-039/017/019/043 — Open Compute.** A [SPEC-311 Draft 0.1.0](https://github.com/open-manuscript-initiative/omi/commit/33f5855637a1f5e546b092d088298b3538dabd2d) aktív, 39 követelménycsoporttal, a korábbi fenntartott státusz helyett. A PDF-profilok kísérletiek: nem bizalmas bemenet, külön jóváhagyás, közvetlen adatút, rögzített jogosultság, eredményellenőrzés, korlátozott helyreállítás és törlés, automatikus másik feldolgozó nélkül. A helyi tudományos kódfuttatás külön marad. A zárt kérés, szigorú UTF-8 és ismétlődő JSON-kulcsok ellenőrzése (032–033) még nem minden érintett feldolgozónál/kliensnél igazolt.

**Bizonyíték.** A [SPEC-350 Draft 0.3.0](https://github.com/open-manuscript-initiative/omi/commit/4a648541679354b0a5a2eee377b8dc7cd20a1f44) modulhoz, verzióhoz, művelethez, futtatási helyhez és buildhez köti a bizonyítékot. Az [izolált Nextcloud-teszt](https://github.com/open-manuscript-initiative/omi/commit/26a6bbacb571f26ba1e986640bd6bb9d1dc37f62) és a referenciaarchívum vizsgálata részleges igazolás; nem bizonyít teljes Studio-felhőszinkront vagy archívumtámogatást. A kötelező E02 változatlan.

## V3 képprofil, helyi HTR és kiadási átadás — 2026-12-17

**ADR-040 — v3 képszerkesztési profil.** [OMI #385](https://github.com/open-manuscript-initiative/omi/commit/399018ab2f7d42d2aa43c12c9d6e666aac6021c8) · [Studio #1542](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9e88a201160cf39eabe673211421e367dec2e485). Az opcionális [v3](/schemas/studio-image-authoring-3.schema.json) a v1 műveleteit és az opcionális v2 perspektívakorrekciót nem semleges raszteres tónuskorrekcióval (`recipe.tone`) egészíti ki. Raszteres forrást igényel; szerkeszthető vektor csak a fejlett tónus visszaállítása után hozható létre. Minden aktuális és megőrzött történeti állapotban ellenőrizni kell a fekete/fehér szintek sorrendjét, a korlátozott RGB-erősítést, a gammát, a monoton görbét, a geometriát és az eszközhivatkozásokat. A semlegesítés az aktuális profilt v1/v2-re vagy profil nélküli állapotra állíthatja vissza; a történet változatlan. A v1/v2 sémabájtjai és az eredeti forrás megmaradnak. Nyilvános kimenetbe csak a kiválasztott rendíció kerül. A kijelző-RGB korrekció nem bizonyít ICC-színhűséget vagy PDF/X-megfelelést. A core séma, az OMI-SPEC-320 konténer, az API és a Tiptap-határ nem változik.

**ADR-008/013/022/036 — paleográfia és helyi HTR.** [Studio #1543](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c23be9207b9af202dd8cbaa6884df9e542240e27) · [#1545](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7de7b092cc170255bf73cdd649052f38a1dbd32b) · [#1556](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/464f8007f944fe37a076adc7d7db7789d042cd0a). A helyi `omi-palaeography` JSON v1–v7 formátumot fogad el (v6: sávgeometria; v7: betű- és szócsoportok). Az olvasatok a kézirattól elkülönülnek; a helyi forrásképmásolat választható és kimarad a projektexportból. A HTR-modellek újrahasználható, bizalmas kutatási eszközök: a helyi fiók/munkatér/modul szerint, írnoki kéz, írásirány és modellprofil alapján különülnek el. Az `omi-palaeography-htr` IndexedDB-tárban a megőrzés választható; az aktív súlyokat, egy visszavonási állapotot és mérési összesítést verziózott, párhuzamos felülírást megakadályozó rekord tárolja. A külön modell-JSON átvitele kifejezett művelet; az érintett alapmodell, kéz és irány egyezése szükséges. A súlyok tanult információt hordozhatnak: a lap vagy képmásolat törlése nem vonja vissza a tanítást. Az érintett modelleket és fájlmásolatokat külön kell törölni. Forrásszerkesztéskor nincs automatikus modelltörlés. A kéziratba csak ellenőrzött, forrásjelölt részlet kerül. Ez helyi, kézi adatátviteli részmegvalósítás; nem az OMI-SPEC-360 szerinti projekt-erőforrástár, felhőszinkron vagy Stable HTR-igazolás. A későbbi projektintegrációhoz az identitás, hozzáférés, migráció és törlés felülvizsgálata szükséges.

**ADR-019 — együttműködési kiadási ellenőrzés.** [Studio #1559](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/06506176da2120b10dd2ac807df8740ff5d3b9a9): a szintetikus demonstráció megszűnt. Az E02 és az összesítő Build kötelező eleme a `Collaboration proxy checks` a korábbi `Collaboration demo checks` helyett. A hét munkafolyamat-osztály, a többi kötelező job és archívum, valamint a pontos SHA/legutóbbi kísérlet szabálya megmarad. Az üzemi `/collaboration/ws` proxy, a kézirat jogosultságkezelése, a PostgreSQL és a tényleges kétklienses átvétel külön igazolandó. A régi Plesk-telepítéseknél felülvizsgált egyszeri migráció, visszaállítási lehetőség és mindkét telepítési WebSocket-próba szükséges; a régi demójelölők közé került üzemi helyet is meg kell őrizni.

**ADR-016/019 — Android-terjesztés.** [Studio #1554](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f339663210fa441539e39c16c2de29011d3ebdb1): az aláírt csomag, a Google Play sávfrissítés elfogadása, az ellenőrzésre küldés és a tényleges elérhetőség külön állapot. Az automatikus verziókiadás és az alapértelmezett kézi indítás a Play Console-ban végzendő beküldést használja; kifejezett kézi automatikus beküldés csak a Google engedélyével. A sáv és verziókód szerinti elérhetőség külön igazolandó. Az E02 Android APK-követelménye, az aláírás és a sávhoz tartozó jogosultságok nem változnak.

## Szkennelési képprofil v2 és nyomdai kiadási bizonyíték — 2026-12-16

**ADR-040, v2 szkennelési geometria.** Az [IMG-04](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ffd5523dd737fe8d4cc0f4da81a085319383da3) által bevezetett [v2 képszerkesztési profil](/schemas/studio-image-authoring-2.schema.json) a változatlan v1 mellett használható. Csak kifejezett perspektívakorrekció választja a v2-t az aktuális képnél; raszteres eredeti és az EXIF szerint tájolt forrás bal felső sarkától óramutató járásával egyezően négy normalizált képpontszél-koordináta szükséges. A sémán túl ellenőrizni kell a konvexitást, a feloldható éleket, a méretkorlátokat és a fájlokat. A perspektívakorrekció a kivágás és a vektorizálás előtt történik, legfeljebb az eredeti képpontszámnak megfelelő területen. Az eltárolt vektort nem szabad kétszer vetíteni. Megőrzendő az eredeti, a műveleti leírás, a származék és az előzmény. Ismeretlen verziót szerkeszthető importkor el kell utasítani a bemenet átírása nélkül; meg kell tartani kompatibilis olvasó számára. A perspektíva eltávolítása az aktuális változatban visszatérhet v1-re, az előzmény átírása nélkül. Nyilvános kimenetbe csak a származék kerül. Az alapséma, az OMI-SPEC-320 konténer és a Tiptap szerepe változatlan.

**ADR-019.** A hét meglévő, azonos commitra vonatkozó E02-workflow között a [december 7. óta](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a88824bec947fb8b962ecff2030921cbf88a25ca) kötelező `press-production.yml` nyomdai mintái, független szerkezeti vizsgálatai és hosszú lapszám átadási archívuma is szerepelnek. A szigorú, tényleges vektorhűségi mérés külön `press-vector-fidelity.yml` workflow-ban fut, kiegészítő bizonyíték. Hiánya vagy hibája nem változtatja az E02-t, a zöld E02 pedig nem igazolja a vektorhűséget, színhűséget vagy PDF/X-megfelelést. A meglévő kötelező vizsgálatok és archívumok nem hagyhatók el.

## Szerkeszthető képek, JATS-átadás és PDF-bizonyítékok — 2026-12-15

**ADR-040.** A jelenlegi és a történeti képek szerkesztési állapota opcionális. A v1 séma mellett ellenőrizni kell a fájlhivatkozásokat, a dekódolt méretet, a kivágást és az SVG nézetét. Az eredeti, a műveletek és az esetleges vektorizált változat megőrzendő. A `data-omi-vector-*` réteg-, név- és zárolási mezők szerkesztési jelzések, nem jogosultságok. Nyilvános kimenetbe csak a származtatott kép kerül. Az OMI-SPEC-320 konténer és a Tiptap szerepe nem változik.

**ADR-041.** A `POST /api/v1/integrations/connections/{connectionId}/publication-artifact` és a korábbi útvonal közös kezelőt használjon. A cél és a hitelesítés ellenőrzése után a `publication.jats.svg.write` feltétele a megfelelő `omi-jats-images/1` médiatípus, az `omi-svg-static/1` korlátai és az írási jogosultság. Az átadott bájtokat, az XML-hivatkozásokat és a nyugta SHA-256 sorrendjét ellenőrizni kell. Az OJS tervezett lapszám cikkéhez és a galley függő fájljaihoz köt. Az OMP privát próbafájl-jegyzéke önálló kiadványhoz vagy konkrét fejezethez és digitális formátumhoz tartozik, nem a teljes szerkesztett kötethez. A friss `jatsImageSet` értéket vissza kell igazolni. Csak biztonságos, nem támogatott ábra alakítható PNG-vé, előzetes jelzéssel, az írás előtt. Veszélyes tartalom elutasítandó. Nincs automatikus ismételt írás.

Böngészős nyomtatás előtt meg kell várni a beágyazott képeket és betűket. A renderelőnkénti objektum- és látványvizsgálat külön bizonyíték az E02 mellett.

## Külső PDF-feldolgozás és publikációs bizonyítékok — 2026-12-14

[ADR-039](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/47f30412f50c2707b8fb4ec91c49f04b6ae64004/docs/architecture/adr-039-open-compute.md) (javaslat; kísérleti szolgáltatók) · OMI-SPEC-311: Reserved / Exploratory · OMI-SPEC-230 `0.4.0` Draft · OMI-SPEC-240 `0.4.0` Draft

A három beépített út megmarad. A közvetlen külső PDF-export külön választható, ellenőrzött, nem bizalmas pillanatképhez. A Studio nem közvetíti a HTML-t, a szolgáltatói kulcsot vagy a PDF-et. A platformadapter rögzíti a hívót és a szerverválasztást; küldés előtt újra ellenőrizni kell őket. A próba csak rögzített mintát használhat.

- Személyes webes és natív kliens: a hitelesített `GET /api/v1/publication/personal-pdf` csak a telepítés kifejezett engedélyét és a fiók jogosultságát ellenőrzi. A célt és a feladatot külön jóvá kell hagyni; a HMAC-kulcs a szolgáltatónál vonható vissza.
- Intézményi web: a `GET /api/v1/publication/institutional-pdf` a célt adja meg. Ugyanitt a POST együtt ellenőrzi az aktuális tagságot és a jóváhagyott lenyomatot. A rövid életű Ed25519-engedély a célhoz, régióhoz, feladathoz, bemenethez és igazoláshoz kötött. A natív intézményi szimuláció offline marad.

A cikk XML-jének és a kapcsolódó fájlok rendezett listájának lenyomatait a telepítéshez, publikációhoz és buildhez kell kötni. Minden kimenet eredménye külön tárolandó. A DOI-felirat és a hivatkozás ugyanazon komponens adatából származzon; mindkettőt külön ellenőrizni kell a végleges PDF-en és minden kivágaton. A nyugta nem engedélyezi a publikálást.

## Feldolgozási engedélyek, olvasói export és Windows-telepítés — 2026-12-13

**Szerveres szabályok.** Minden új szerveres feldolgozás előtt a kiválasztott szerveren kell ellenőrizni az engedélyt. Ha az engedély hiányzik vagy nem ellenőrizhető, a művelet leáll. A `coordination-only` módban az API hitelesítés után, még a kérés törzsének feldolgozása előtt elutasítja az önálló feldolgozási kéréseket. Az együttműködés és a kiadványok átvétele továbbra is a saját szabályait követi. A hét engedély közül a `pressPdf` vonatkozik a validátor lekérdezésére és a rögzített mintafájl vizsgálatára is. Egyik eredmény sem igazolja a végleges PDF/X megfelelőségét.

**Verziózott API.** Az RC13 tartalmazza a [Studio #1478](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1478) módosítását. Az [API-leírás](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/caa790b39a5e3edeaca70264e9ad0abcab340590/docs/api/publication-compute-v1.openapi.json) szerint a `GET /api/v1/publication/compute-policy` kézirat küldése nélkül, nyilvánosan kérdezhető le. A `POST /api/v1/publication/validate/press-connection` hitelesített munkamenetet igényel. A próbát az elkülönített feldolgozó végzi.

Először a szervert frissítsd. A korábbi `/api/publication` útvonalakon ugyanazok a hozzáférési szabályok érvényesek. A kliens csak a Stúdió `404 NOT_FOUND` JSON-válasza esetén kéri le egyszer a szabályokat a régi címen. A két GET-kérésre együtt öt másodperc jut. A validátor POST-kérését a kliens nem ismétli meg automatikusan.

**Olvasói export.** Az offline újraindításhoz csak a méret és SHA-256 alapján ellenőrzött nyomtatóprogram kerül a gyorsítótárba. A felhasználó helyi fájlt nyit meg, kizárólag böngészős nyomtatásra. A közösen szerkesztett kézirat prezentációs olvasója megnyitáskor és frissítéskor sem ír a kéziratba. Csak a kifejezetten kért PDF-export rögzíti a helyi revíziót, és az ellenőrző JSON-t a revízió állapotához, a profilhoz, a HTML-hez és a PDF-hez köti. Ha közben a forrás, a munkamenet vagy a feldolgozó megváltozik, a függőben lévő átadást érvényteleníteni kell. A már megkezdett natív mentéshez viszont el kell készíteni a hozzá tartozó kísérőfájlt is. Ettől a revízió nem válik közösen elfogadottá, és az asztali tördelés jogosultságai sem változnak.

**Windows.** A gépszintű MSI alapértelmezett célja a Program Files. A telepítő nem örökli a HKCU felhasználói útvonalait, de a rendszergazda külön megadhat másik könyvtárat. Az eszköz nyelvi beállítása elkülönül a kézirat tartalmától.

[Studio #1470](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/29169d5792839bd8ef0658a862f9c7c4f2e7049d) · [Studio #1476](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/937de69f0c34e4b748ee221ed97babec7d7648e1) · [Studio #1460](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/8ef4963c9762ab40f7139e9f9a19aa772cc8454a) · [Studio #1475](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5fecb6d297747f8da34b2cd6040bd52a77a7e38b) · [Studio #1469](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f8378fc5ead6dc0dbdc69f010c10d1e89b25aebd) · [Studio #1474](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/777af33ca31c9c7692c1b0c7f43dff0d22a0360e) · [Studio #1477](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ac0866ea5071b09f70a1f268e3435f39110ce4dd)

## Helyi kiadványfeldolgozás és OJS-átadás — 2026-12-12

Három végrehajtási út különül el: a böngészőben készülő előnézet, a kifejezetten kiválasztott és párosított helyi munkaállomás, valamint az izolált szerveres feldolgozó. A munka végig a kiválasztott célhoz kötött; helyi hiba nem jogosít szerveres újraküldésre. A natív csomag indításához és telepítéséhez beállított bizalmi kulcs kell; az opcionális aláírt katalógus külön terjesztési csatorna. A feladatonként elkülönített könyvtár nem operációs rendszer szintű homokozó.

A kiadványpróba előkészítése foglaltság vagy túl nagy kimenet miatt még a teljes fájl beolvasása előtt leállhat. Az aszinkron metaadat-kódolásnak a szinkron referenciával azonos kanonikus bájtokat és buildazonosítót kell adnia. A cikkátadás és a teljes lapszám PDF/HTML galleyjének átadása külön OJS-művelet. A natív cikk-JATS pontos kivonathoz kötött képeket is vihet, ha a telepített fogadó ezt jelzi. A közzétételről továbbra is az OJS dönt.

[Munkaállomás](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e2bdf6f9461887c14fced8f7a843313a0fee6445) · [Munkakönyvtár](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/73a5e0ee9edac0a83a01dd4b8574b0dd0d301) · [Kanonikus bájtok](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/639e4135b102a41ac932773a02ec199e1a72a4cf) · [Lapszámgalley](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/da1569013f323dd6af451df11adf8f129409f0f8) · [JATS-képek](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/99b93f8bd92ee5d2ef5c7ce55fdcf5a0a78bd0b7)

## Fordítás és PKP PDF-próbafájl — 2026-12-10

A Studio a meglévő `urn:omi:studio:translation:1` névtérben a kísérleti `studio-translation-0.2` profilt írja. A sorrendezett célbekezdéseket és a nyelvi változathoz kötött felülvizsgálatot a meglévő alkalmazásmunkamenet és revíziótörténet kezeli. A 0.1 megnyitása nem írja át a fájlt. A 0.2-be mentett, kötetlen régi jóváhagyás csak történeti adat; felülvizsgált exporthoz külön csoportjóváhagyás kell. A Tiptap-útvonal továbbra is átmeneti helyazonosító. A SPEC-170 Draft 0.3.0 külön pillanatképprofilja nem az OMI-SPEC-320 kézirat- vagy konténerszerződése.

A PKP PDF-nyugta szerkesztőségi próbafájl átvételét jelzi. Az OJS galley- és fájlazonosítót, az OMP kiadványformátum- és fájlazonosítót ad vissza. A teljességében átadott OMP-monográfia Preview marad; az új próbafájl nem jóváhagyott, nem elérhető és nem megtekinthető. Hiányzó vagy eltérő válasz esetén az átvétel nincs igazolva; újabb, külön megerősített küldés előtt a célrendszerben kell ellenőrizni. A SPEC-230 Draft 0.3.0 bizonyítékprofilja nem üzemi műveleti napló és nem új kiadási kapu.

[Studio #1380](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/77298e83a400eb2ecc95e4f9e9b3ec9cb18d08b5) · [OMI #367](https://github.com/open-manuscript-initiative/omi/commit/7b3ab3cd274b63c057b873ec9324eaee324df2ab) · [OMI #370](https://github.com/open-manuscript-initiative/omi/commit/05a65bafdbf97133964402500fb76671f1f70b4b) · [OMP #39](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/e9f7133861fb5a20f0e099d68ba852c16e9355b5)

A régi jóváhagyások és a próbafájl-nyugták ellenőrzését a [Studio #1384](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1384) javítja. A javítás a beolvasztás után lesz a főág része; ez a dokumentáció nem igazolja az éles működést.

## RC8 architekturális állapot — 2026. december 8.

A közös tördelés külön, verziózott állapotként kapcsolódik egy rögzített kéziratrevízióhoz. Az export ehhez a forráscsomaghoz, előzményekhez és eszközökhöz kötődik; a későbbi szövegeditek nem kerülnek bele automatikusan. A hozzáférést az aktuális kollaborációs tagság szabályozza; a tördelési jogosultság nem ad publikálási vagy lektorálási jogot. A kiadványvégpontok tervezett kanonikus útvonala a `/api/v1/collaboration`; az RC8 útvonalai kompatibilitási címek maradnak. Az OJS cikkenkénti EPUB 3 átadása Preview, a teljes lapszám letöltése külön művelet.

[Studio #1362](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1362), [Studio #1363](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1363), [Studio #1365](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1365), [OJS #62](https://github.com/open-manuscript-initiative/omi-ojs-plugin/pull/62).

## RC7 architektúra-állapot — 2026-12-02

A natív JSON-mentés sorosítja az azonos útvonalra írást, SHA-256 alapján ellenőrzi a külső változást, és visszaolvassa az írt UTF-8 bájtokat. Saját eszközön a felülíráshoz visszaigazolt IndexedDB-helyreállítási pont kell. A külön új példány támogatott asztali fájlrendszereken atomi; a felülírásra és a mobilos szolgáltatói írásra ez a garancia nem vonatkozik.

Az OMI-SPEC-340 Draft 0.8.0 új csere-, független validálási és megfelelőségi felülvizsgálati szerződéseket ad. A Studio-lefedettséget és a független bizonyítékot profilonként kell követni. A Draft nem Stable képesség és nem új RC-kapu. Az RC7 dokumentumformátuma továbbra is OMI-SPEC-320@0.3.0.

[#1148](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/24b1dfd1c537343e8479b30b0edc5a9781b0ee04), [#1141](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/89a57c2a443e865ed955193cd51dab3f4fd981e9), [#1144](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9ed1fa7cc03372954cc9c06baca7938d308df19a), [#1146](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a50dd82d0a22a25b23312b235b0b6ad5e312270c), [OMI #344](https://github.com/open-manuscript-initiative/omi/commit/14501118cbba4e4dd12bc85f26944037b58fc686).

## Élő kiadványszerkesztő → OJS — 2026-11-18

Az élő kiadványrenderelés explicit, rögzített stílus/kiadói állapotot kap. A meglévő profile publicationStyle digest és artifact/renderer-input lenyomat az elkészült HTML/PDF-et a rögzített kézirathoz köti. Az application facade minden kijelölt fájlt elkészít a távoli írás előtt; a szakasz-, szerep- és közzétételi authority az OJS-ben marad.

HTML és/vagy egy PDF-változat választható, előnézettel és külön megerősítéssel. Natív Production-célellenőrzés és meglévő workflow-token kötelező. A helyi kézirat/stílus/szerver változása érvényteleníti az elkészített csoportot. A natív átadás fájlonként atomi; a korábbi sikeres fájl későbbi hiba esetén megmarad. Újrapróbálás előtt új ellenőrzés szükséges; automatikus újraküldés és közzététel nincs. A schema/container/build/connector verziók és az adatbázis-migrációk változatlanok.

Fenntartó által jóváhagyott irány; javasolt implementáció, companion merge/CI és külön éles elfogadás után érvényes. [Studio ADR-038](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/426247b82fd5f3f25167aa020f4b655f155dae6a/docs/architecture/adr-038-live-publication-ojs-handoff.md). [Studio PR #933](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/933).


## Szerkesztőségi gyártás és connector-egyeztetés — 2026-11-18

A natív kézirat-előkészítési és korrektúrafolyamat megmarad, az OJS saját folyamatának authority-je továbbra is az OJS. A production- és connector-API-k kanonikus útvonala additív `/api/v1`; a régi útvonalak ugyanazon kezelők kompatibilitási facade-jai, deprecation-hivatkozással. A Zod kérés/válasz DTO-kból ellenőrzött OpenAPI és kliens-típusok származnak. A szemantikus production repository port mögötti adapter kezeli a zárolást, CAS-t, változatlan fájlokat, forráselfogadást és a kézbesítés/outbox meglévő atomi igénylését.

A natív READY pontos forráshoz és artifacthoz kötött kézbesítési kapu; nem tudományos elfogadás és nem szerkesztési zárolás. A szerző minden dokumentumrészt szerkeszthet; a módosult proof új jóváhagyást igényel. Az OJS workflow/metaadat verziózott profilkiterjesztés, közös `omi-publishing-editorial/1` képességleírás és natív jogosultság-ellenőrzés mögött. Az OMP az új műveleteket kifejezetten nem támogatottként jelzi, korábbi funkciói megmaradnak. Ez nem teljes connector-freeze, külső lektorálási tanúsítvány, automatikus metaadat-újrapróbálás vagy elosztott tranzakció.

Állapot: javasolt összehangolt javítás, merge/CI után érvényes. A meglévő, felülvizsgált production-táblamigráció megmarad; ez a javítás nem ad új migrációt. Az élesítés és valós munkafolyamat-elfogadás külön bizonyíték. Az új tesztek erősítik a kapukat. Az OJS meglévő exact-candidate kézi kapuinak az új folyamatokat és a pontos plugin/csomag azonosságát is igazolniuk kell; mind a hat PKP E02 feladat és a jelenlegi receipt-követelmények kötelezőek. Az OJS 1.8.3 csomag/native-install ellenőrzése önmagában nem igazol éles szerkesztőségi működést.

A [Studio ADR-037](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/7e79e002d1d06c46fef60e40c1dd09017d946d82/docs/architecture/adr-037-editorial-production-and-connector-contract.md) rögzíti a szerződést, alternatívákat, visszaállítást és felülvizsgálati feltételeket. Pontosítja az ADR-005/006/009/010/014/015/017/019/021/032/033 döntéseket. A javítás: [Studio PR #932](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/932).

A production-szolgáltatás a szabályokat, a HTTP-réteg a transportot, a repository/natív connector adapter a tárolást és protokoll-leképezést birtokolja. A szerzői szabadság és a külső szerkesztőségi authority megmarad.


## Kutatásiprojekt-szerződés egyeztetése — 2026-11-15

Az ADR-036 pontosítja az ADR-022-t: a moduladatok tulajdonosa a kutatási projekt; a fiók/munkatér csak a projektazonosítóhoz kötött helyi gyorsítótárat választja ki. Az OMI-SPEC-360 0.3.0-s tervezete megőrzi a gráf- és mechanikai adapterek 0.1.0-s projektformátumát. A megnyitás megőrzi az azonosítót, időbélyegeket és ismeretlen beágyazott erőforrásokat; a rekordhozzáadás a célprojekt azonosítóját tartja meg. A felhő authority csak igazolt tárolóadapter beállítása után érvényes, nem a jelenlegi helyi/kézi mentés állítása.

Állapot: javasolt összehangolt javítás, a kapcsolódó merge/CI még szükséges; a telepítési és providerelfogadás külön lépés. Nem változtatja a kézirat/konténer generációját, és nem igényel adatbázis-migrációt.

[Szerződés, kompatibilitás és jelenlegi megvalósítás (angol)](https://openmanuscript.org/docs/specifications/research-project-model/#20-implementation-status).


## Szövegdobozok és kutatási forráskövetés — 2026-11-13

A grafikus szövegdobozok sémájának tulajdonosa a központi OMI Draft séma. A Studio változtathatatlan upstream commithez és checksumhoz köti a sémát és a mintát; az új tartalmak külön, kísérleti 0.1 bekezdés/futam profilt kapnak. A régi és ismeretlen tartalom visszaállítható marad, a szerzői szerkesztés általános tiltása nélkül. A modul munkaterülete csak kifejezetten ellenőrzött pillanatképet és forrásadatot ad át egyetlen kéziratmódosításban.

Állapot: javasolt összehangolt javítás; a merge/CI és a telepítési elfogadás külön lépés. Nem jár adatbázis-migrációval, új konténergenerációval vagy lektorálási jogosultsággal.

[Profil, döntés és elfogadási követelmények (angol)](https://openmanuscript.org/docs/governance/studio-1.0-architecture/text-box-and-research-provenance-2026-11-13/).


## Privacy/API határjavítás — 2026-11-08

ADR-012/015/016/017/019 pontosítása: új klienscontract az `/api/v1/privacy` és `/api/v1/account/data`. A régi címek ugyanazt a handlert, session-szabályt és közös exportkvótát használják; Deprecation fejléc, utódlink és csak rögzített útvonalnevet tartalmazó használati esemény segíti az átállást. Eltávolítási határidőt ez a javítás nem határoz meg.

A szigorú Zod válasz-/hibasémából származik az ellenőrzött OpenAPI és a kliens típusa. Az alkalmazásszolgáltatás felel a részleges exportért, a dátumokért, az 1000 soros korlátért és az `incompleteSections` jelzésért; a repository adapter kezeli a Prismát és az opcionális munkaszerep-oszlop kompatibilitását. A fiókot kizárólag a session választja ki. Titkok és közös kézirat-/bírálati adatok nem kerülnek ki. A HTTP-réteg kezeli a no-store/nosniff fejléceket, a korrelációs azonosítót és a 401/404/429/500/503 hiba-envelope-okat. Az olvasó GET-hez nem kell írási idempotenciakulcs. A natív letöltés platformtransportot használ; a publikus tájékoztató credential nélkül érhető el.

Az üzemeltető adatkezelői állítása elkülönül az identity-, szerkesztői és lektorálási authority-tól. A részleges fiókáttekintés nem teljes hozzáférési vagy hordozhatósági válasz. API-t a kliensek előtt kell telepíteni. Nincs OMI/container-változás, új migráció, szerkesztési zár vagy release-gate felmentés.

[Studio ADR-034](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/2f65195633542fe194c9dc37760fd47ecfb95a46/docs/architecture/adr-034-privacy-api-and-account-overview.md); [Studio PR #886](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/886).


## PKP-támogatás és kiadási bizonyíték — 2026-12-10

Az OJS 3.5.0-4 és 3.5.0-7 közötti négy verzió Stable besorolású. Az OMP ugyanezen négy verziója Preview besorolású. Az E02 rendszer- és verziópáronként külön teszteredményt és archívumot ír elő, összesen nyolcat. A 15 kézi átvételi ellenőrzés közé bekerült az `ojs-3.5.0-7`.

A támogatási besorolás, a végrehajtható szerverképesség és a kiadási bizonyíték külön marad. A lektorálás és privát fájlok authority-je a PKP-é. [Aktuális támogatási döntés](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/).


## Publikációs változat határa — 2026-11-04

A forráskézirat, a szerkeszthető publikációs változat és az exportált artifact eltérő állapotért hiteles. A tördelés publikáció-előkészítés, nem forrásfeldolgozás: az önálló kerettörténet megengedett publikációs állapot. A szerző minden részt szerkeszthet a meglévő jogosultságokkal; a forrásfrissítés kifejezett egyeztetés, nem a publikációs szerkesztés felülírása. A belső revízió/digest-kötés és a teljes tartalomhűség még implementációs feladat.

[Ellenőrzött forrás, döntés és elfogadási feladatok](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/publication-renditions-2026-11-04/).




## Outbound védelem és elfogadási checkpoint — 2026-11-02

ADR-012/014/016/017: az API megtartja a közös, nem root Plesk-felhasználót. A szolgáltatás cgroupjához kötött IP-szűrés részleges hostvédelmet ad; az alkalmazási HTTP-adapterek külön, a tényleges socket DNS-feloldásánál rögzítik és ellenőrzik a nyilvános célcímeket. A PDF-worker külön OS-identitásban és hálózati névtérben marad. Ezek külön trust boundary-k.

**Aktuális bizonyítékforrás:** [biztonsági és elfogadási checkpoint](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/security-acceptance-2026-11-02/). Ez felülírja az alábbi korábbi állításokat, amelyek #765/#774 nyitott állapotát vagy a connection-time pinning implementációjának hiányát írják. A régi megállapítások történetiek; lezárt issue nem pótolja a hiányzó RC-receiptet.

> Történeti checkpoint: **2026-11-01**. Az eltérő régi checkpointok történeti bejegyzések. A javítás merge/CI-t igényel; valós elfogadás külön szükséges.

## Session, integráció és kiadási evidence egységesítése — 2026-11-01

Ellenőrizhető javítások: [Studio #813](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/813) · [Studio #814](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/814) · [Studio #815](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/815) · [Studio #816](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/816) · [Studio #817](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/817). Közben a [Studio #812](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/812) bevezette az E02 collectort. A #817 ezt a meglévő latest-attempt/azonos-SHA/job/archive gate-et használja, az OMI-SPEC-320 conformance-szal együtt; candidate-only buildet, tényleges publikációs byte-hash-t és kézi receipt-bekötést ad hozzá. Nem vezet be párhuzamos workflow-leltárt.

A javítás megőrzi a működő editort, revision engine-t és renderereket. Forrás: Studio `6139a144`, OMI `65f25c9`. Az alábbi állapot a kapcsolódó PR merge-je, CI-je és valós telepítési elfogadása előtt **javasolt javítás**. A részletes döntések: [Studio ADR-030](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-030-session-integration-and-release-boundaries.md).

| Határ | Szerződés |
|---|---|
| Külső Office → native/API | Opaque-origin iframe, HTML- és HTTP CSP sandbox; nincs same-origin/form/popup jog vagy API-self kapcsolat. A parent null origint, pontos ablakot és véletlen channelt ellenőriz. Csak scoped launch konfiguráció lép át. Az API/native páros telepítése és valós Office/device teszt szükséges. |
| Application → UI/store | Az alkalmazási session manager birtokolja a nyitott manuscriptokat, pending batch-et és selection/proofing állapotot. A Zustand az aktív session adaptere, React snapshotot olvas. A fülváltás eddig is checkpointolt; az új open előtt is őrizzük a kimenő állapotot. Recovery külön cache. |
| Session → native storage | Manuscript ID szerinti futásidejű fájltársítás; A mentése nem használhatja B útvonalát. Natív URI nem kerül OMI-ba/recoverybe. Ismeretlen hely → Save As; shared-device mód minden társítást töröl. |
| Registry → API/repository | Additív `/api/v1/integrations/extensions[/capabilities]`, azonos `/api` kompatibilitási router/service/owner repository. A payload és HTTP verzió külön fogalom. Nincs automatikus pluginaktiválás vagy access grant. |
| Container → history | Explicit Draft Studio szerializációs profil: az aktuális dokumentum preview-ja rekurzívan normalizálható, a történeti snapshot pontos byte/mező/digest jelentése megmarad. Ismeretlen explicit profil elutasítandó; hiányzó régi profil továbbra is olvasható. Közös szintetikus golden fixture mindkét repóban. |
| API → PDF worker | Production esetén kötelező izolált socket, false opt-out sem ad fallbacket. A worker külön helyi executort használ, nem dispatchel saját magának. Test/dev fallback marad. Valós systemd/ACL/resource/network bizonyíték továbbra is kötelező. |
| Evidence → 1.0 kiadás | Pontos korábban elfogadott native build, tényleges fájlhash-ek, azonos SHA-hoz tartozó sikeres main CI/CodeQL/PKP/readiness, kézi elfogadás és strict issue gate a tag előtt. Owner attestation nem független tanúsítás. |

Nincs app-verzióemelés, DB migráció, új OMI séma-generáció, OJS/OMP protokollváltás vagy szerkesztési tiltás. ContentCodec, secure native storage és független interoperabilitás még nyitott. Régi v1 digest-algoritmust nem értelmezünk át csendben a történeti preview-törlés kedvéért.


> Aktuális egyeztetés: **2026-10-31**, alább. A felülírt checkpoint történeti adat; javasolt javításhoz merge/CI kell, helyi evidence nem telepítési elfogadás.

## Draft fordítási, exchange- és jogosultsági checkpoint — 2026-10-31

Auditált Studio: [f41dadf](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f41dadf07f566ea782e9eaf3193271ff9def8e12); OMI: [c9f135f](https://github.com/open-manuscript-initiative/omi/commit/c9f135f018f0a1152d1075b551412ecf32a40292). A javítás merge és sikeres CI előtt javasolt állapot. Nincs schema/container-verzióváltás, API-átnevezés, DB-migráció vagy szerkesztési zárolás.

| Határ | Célcontract / megtartott működés |
|---|---|
| Fordítás → nyilvános HTML | A meglévő public-note predikátum az exportegységek gyűjtése és készültségellenőrzése előtt fusson. Rejtett/workflow/nem-note annotáció, fordítása és horgonya mindkét HTML-ből kimarad. Aktuális láthatóság dönt; privát jegyzet változása nem blokkol. Munkadokumentum, fordítási ledger és history sértetlen; reviewed állapot nem közzétételi jogosultság. |
| Application → sessionadapter | `createTranslationCommands(TranslationSessionPort)` kezeli a fordítási use-case-eket és checkpoint/pending-change folyamatot. Zustand/auth csak composition adapter. Szinkron atomikus frissítés, másik aktív kézirat elutasítása; meglévő history és teljes szerkeszthetőség marad. |
| Editoradapter → helyi portable profil | `urn:omi:studio:translation:1`, `studio-translation-0.1`, `translation.model.set` kísérleti Studio-contract. Tiptap-útvonal átmeneti locator fingerprinttel, nem befagyasztott OMI-horgony/ContentCodec. Későbbi szemantikus váltás explicit verziózott konverzióval és round-trip/eltolt-path fixture-rel. Future profil opaque. |
| Export application → renderer/delivery | `ExportExchangeSession` kezeli a riport életciklusát, warningot, bájt/envelope vizsgálatot, cancel/fail állapotot. UI: választás, értesítés, platformdelivery. Office-receipt service frameworkfüggetlen marad. Renderer/sidecar megtartandó; teljes registry, streaming és szemantikus validator további feladat. |
| Membership-authority → kollaboráció | ADR-028 single-node, whole-manuscript policy: elfogadott aktuális DB-membership + ACTIVE account; belépési/üzenetenkénti és 15 s idle ellenőrzés, 5 s authhatáridő. Downgrade read-only; visszavonás/lejárat/elérhetetlen authority bontás. Új ticket nem enged tiltott lokális írást. Nincs implicit publikációs vagy segmentszintű fordítói jog. |
| Evidence → release | Validation/exchange/self-assessment/core-review/publication-build külön artifact. Envelope nem teljes célvalidáció, fordításellenőrzés nem peer review, hiányos/nem jóváhagyott suite indeterminate. Exact-candidate RC/privacy/security gate megmarad. |

Az új core Draftokra célzó review-validator/schema/fixture megfigyelési profil. A meglévő OMI-SPEC-320 producerdeklaráció és validation-report változatlan; nincs csendes szemantikus átállás. OMI és Studio közös validatora nem független bizonyíték. Részletek: [Studio ADR-029](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-029-translation-export-and-application-boundaries.md).

## Biztonsági határok egyeztetése — 2026-10-30

Ellenőrzött implementáció: Studio [`540f67a`](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/540f67a018b200d21c5c74d98c3fe80ada8260c6), benne az [admin-bootstrap](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f7497cf08c9841e21567aab1e044c3bd4c712380), [Origin/parser védelem](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a2eede7898bd092020a6e1cbb4d45e05d780a6d2) és [PDF-admission](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d81c8c7f67d8a5dd0895039595084b273adb9b9c). A checkpoint felülírja a korábbi, kevésbé pontos biztonsági leírásokat; nem módosít OMI-sémát, konténert, editorhatárt vagy szerzői szerkesztési jogot.

| Határ és tulajdonos | Contract és függőségi irány |
|---|---|
| Hitelesítés → helyi jogosultság (ADR-012/017) | Automatikus központi/intézményi bootstrap: ACTIVE, allow-listes account, kapcsolt OIDC/SAML-profil boolean `emailVerified: true` értékkel és egyező emaillel. Felhasználónév, jelszó, passkey vagy másik SSO-fiók nem elég. A meglévő grant külön, privát felülvizsgálat tárgya. Ez nem szerzőség-, kézirathozzáférés- vagy lektorálási bizonyíték. |
| HTTP → session service → application (ADR-015/017) | Módosító cookie-kéréshez pontosan engedélyezett Origin kell; hiányzó/opaque/idegen érték elutasítandó. Natív marker + bearer csak az Origin-védelmet kerüli meg: a bearer tényleges ellenőrzése kötelező, hibás bearer után nincs cookie-fallback. Csak a két pontos PKP review-launch POST kap további kivételt; session, HMAC, lejárat/nonce és scope ellenőrzés megmarad. A CORS független. |
| HTTP-admission → parser (ADR-015/017) | Rate limit a JSON előtt; az `app.ts` felsorolt nagyméretű dokumentumútvonalain sessionellenőrzés is a JSON előtt. Nyers PDF előtt session/admission, job-beillesztés előtt szinkron kvótaellenőrzés. Legacy és v1 ugyanazt a globális szabályt kapja; tömeges route-átnevezés nem kell. |
| PDF-import application → processzregiszter (ADR-017) | Aktív queued/processing: user 1, processz 2; megőrzött: user 12, processz 100. Userlimit 429, processzlimit 503, strukturált kód és route `Retry-After: 60`. Processzlokális, létrehozástól számított 30 perc után lusta törléssel; újraindításkor elvész. A korai ellenőrzés nem uploadfoglalás. |
| PDF-platformadapter (ADR-016/017) | Poppler/Vivliostyle csak engedélyezett futtatási környezetet örököl, API-titkok és `NODE_OPTIONS` nélkül. Ez nem fájlrendszer-/hálózati sandbox. Külön workeridentity, mountok, CPU/RAM/pid/temp és kapcsolódáskori egress továbbra is telepítési felelősség és RC-gate. |

A működő service-ek és adapterek megtartandók. A célzott javítás [üzemeltetési runbookot](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/server/security-contract-rollout.md) és HTTP/service regressziókat ad, új identity/PDF alrendszer nélkül. Az új tesztek sessionstore-t és repositoryt mockolnak; valódi IdP/PostgreSQL/PKP és telepített sandbox elfogadás külön szükséges.

Nyitott támadási út: azonos OS-userrel olvasható credentialfájl (#774), kapcsolódáskori privát/metadata elérés és DNS rebinding (#765), többprocesszes PDF-kvóta. Telepítésen igazolt lezárásig a gap/PR-regiszterben maradnak. Rollbacknél sem gyengíthető az Origin vagy az igazolt-email követelmény.


**Állapot:** javasolt 1.0 célarchitektúra, döntésre előkészítve  
**Audit időpontja:** 2026-09-19  
**Elsődleges implementációs alap:** `open-manuscript-studio/main` @ `eca2cf45762116e1c00a89b3397840ed89109511`  
**Kapcsolódó források:** `omi` @ `e2f421707f1154c0ed30cb7750e0689a837e9b0a`; `omi-ojs-plugin` @ `6c0842fc1ce6c4a1ea75f7b27660af8011be303b`; `omi-omp-plugin` @ `4f7a2c0a2f29f68e3ad05ac73ca7652bc6410ac7`

## 1. Vezetői döntés

Az Open Manuscript Studio 1.0-nak nem új alkalmazásként, hanem a jelenlegi működő rendszer köré felépített, explicit contractokkal stabilizált architektúraként kell létrejönnie. A kód jelentős része használható: különösen a Tiptap-alapú szerkesztő, a tanulmányonkénti progressive mounting, a versioning szemantikája, a biztonságos OMI-konténer olvasó, a publikációs build/provenance logika, a DOCX/JATS/HTML feldolgozás, a cloud-storage adapterek, a Tauri shell, valamint az OJS/OMP pluginok szerveroldali jogosultság-ellenőrzése.

A legfontosabb 1.0 előtti változtatás nem ezek újraírása, hanem öt jelenlegi határ kijavítása:

1. Az OMI-SPEC-320 szerinti formátum legyen tényleges, futásidőben validált interoperabilitási contract. A Studio jelenleg 0.1-es envelope-ot ír, miközben az OMI repository 0.2.0-s specifikációt és sémát tartalmaz; a Studio vendorizált `src/schemas/omi-manuscript-0.2.json` fájlja üres.
2. A Tiptap/ProseMirror JSON kerüljön az editor-adapter mögé. Jelenleg az `OmiBlock.content` mezőben stringgé alakítva portable domain-adatként viselkedik, és sok exporter/importer közvetlenül értelmezi.
3. A use-case-ek kerüljenek ki a React/Zustand rétegből. A jelenlegi `useStudioStore.ts` egyszerre domain aggregate, alkalmazási service, editor session és UI state.
4. Az identity, review és connector authority legyen explicit. A két Prisma adatbázis, az account–agent kapcsolat és az OJS/OMP writeback jelenleg működik, de részben duplikált és nem alkot egyetlen tranzakciós modellt.
5. Az 1.0 release gate-ek ugyanazon RC commiton, path filter nélkül fussanak; a zöld általános build jelenleg nem bizonyít OMI schema-conformance-t vagy minden platform/integráció aktuális állapotát.

## 2. Kiindulási bizonyíték és értelmezési szabály

Az elemzésben az implementáció volt az elsődleges technikai bizonyíték. A specifikáció normatív kívánt állapotként, a teszt pedig igazolt viselkedésként szerepel. Ha ezek eltérnek, az eltérést külön jelöltük; a működő kódot nem minősítettük automatikusan hibának.

Fő bizonyítékok:

- OMI envelope és domain aggregate: `src/types/omi.ts`, `src/document/createBlankManuscript.ts`, `src/services/exportOmi.ts`.
- Editor-adatfolyam: `src/components/BlockEditor.tsx`, `src/editor/continuousManuscriptDocument.ts`, `src/editor/progressiveStudyMounting.ts`, `src/editor/blockFocusRegistry.ts`.
- Állapot és use-case-ek: `src/app/useStudioStore.ts`, `src/app/*Actions.ts`, `src/app/lastSessionPersistence.ts`.
- Verziózás: `src/model/versioning.ts`, `src/model/workingState.ts`, `src/model/revisionIntegrity.ts`.
- OMI container: `src/services/omiContainer.ts`, `src/services/omiContainerImport.ts`, `src/services/simpleZip.ts`.
- Publication: `src/model/publicationBuild.ts`, `src/model/publicationRendering.ts`, `src/model/publicationProfile.ts`, `src/services/publicationBuildManifest.ts`, `src/services/publicationArtifact.ts`, a `src/services/export*.ts` modulok.
- Backend: `server/src/app.ts`, `server/src/routes/*`, `server/src/services/*`, `server/prisma/schema.prisma`, `server/prisma/identity/schema.prisma`.
- OJS/OMP: a Studio `server/src/integrations/ojs/*` és `omp/*` moduljai, valamint a két PKP plugin route/controller/service rétege.
- Normatív formátum: OMI `docs/specifications/file-format.md`, `static/schemas/omi-manuscript-0.2.schema.json`, `tests/file-format/*`.
- Release evidence: Studio `.github/workflows/*`, `tests/*`, `e2e/*`; OMI `.github/workflows/website-build.yml`.

## 3. Célarchitektúra és dependency direction

```mermaid
flowchart TB
  UI["UI: React + Zustand projections"]
  Platform["Platform adapters: Web / Tauri / Mobile"]
  Connectors["Integration and delivery adapters"]
  Editor["Editor adapter: Tiptap runtime"]
  App["Application core: commands, queries, policies"]
  Domain["OMI domain + portable format contracts"]
  Infra["Persistence, renderers, server repositories"]

  UI --> App
  UI --> Editor
  Platform --> App
  Connectors --> App
  Editor --> App
  Infra --> App
  App --> Domain
  Editor --> Domain
```

Az ábra nyilai függőségi irányt jelentenek. A core portokat definiál, az adapterek implementálják őket. A domain nem importál Reactet, Tiptapot, Zustandot, Tauri API-t, Prisma klienst, OJS/OMP DTO-t vagy hálózati klienst.

### 3.1 Javasolt modulstruktúra

Az első 1.0 refaktor alatt nem szükséges monorepo-package-ekre bontani a projektet. A következő könyvtárhatárok már ugyanabban a repositoryban enforce-olhatók ESLint/import-boundary szabályokkal:

```text
src/
  core/
    omi/
      format/          envelope, schema negotiation, extensions
      manuscript/      aggregate, structure, blocks, metadata
      identity/        agents, contributions, evidence references
      annotations/     annotations, notes, anchors, cross-references
      references/      citations, bibliography, CSL-neutral records
      assets/          asset identity and metadata, not storage
      history/         revisions, changes, checkpoints, corrections
      proofing/        tracked changes and proofing semantics
    review/            publishing-system-neutral review model
  application/
    documents/         create, open, validate, save, close, recover
    editing/           document commands and semantic change recording
    history/           checkpoint, revision, revert, projection
    import/            importer registry and orchestration
    export/            renderer/export registry and delivery
    publishing/        builds, assurance, validation, provenance, submission
    review/            workspace, szerkesztői döntés és writeback orchestration
    references/        lookup and synchronization
    identity/          account-agent linking use cases
    ports/             persistence, clock, crypto, storage, connector ports
  editor-tiptap/
    codec/              OMI content <-> ProseMirror conversion
    runtime/            editor instances, focus, selection, undo
    extensions/         current Tiptap extensions
    mounting/           study lifecycle and progressive mounting
  adapters/
    persistence/        IndexedDB, native file, OMI container, server
    platform/           web, Tauri, Android, Apple
    renderers/          JATS, HTML, DOCX, EPUB, LaTeX, PDF, DTP
    importers/          OMI, DOCX, PDF, HTML, table, media, references
    connectors/         OJS, OMP, webes delivery, Zotero, Mendeley, DeepL, AI
    api/                HTTP clients and transport DTO mapping
  ui/
    state/              Zustand projections/session state
    components/         React
server/
  api/v1/               stable transport contracts and routes
  application/          server use cases
  domain/               server-side review/identity/integration policies
  adapters/             Prisma, PKP clients, render processes, crypto
```

A könyvtárak célállapotot jelentenek, nem egyetlen mechanikus move PR-t. A migráció során re-export shim tarthatja életben a jelenlegi importokat.

### 3.2 Enforce-olt szabályok

| Réteg | Importálhat | Nem importálhat |
|---|---|---|
| `core/omi` | szabványos TS utility, tiszta validation primitives | React, Tiptap, Zustand, Tauri, fetch, Prisma, OJS/OMP |
| `core/review` | az OMI core publikus típusainak minimális részhalmaza | connector DTO, UI, Prisma |
| `application` | core és saját portok | React komponens, konkrét platform/storage/provider |
| `editor-tiptap` | core + application command/query API | Zustand store belső state, persistence adapter |
| `adapters` | application portok + core wire contract | más adapter konkrét implementációja, kivéve composition root |
| `ui` | application facade, editor facade, view-model store | Prisma, file parser, exporter belső modell |
| `server/api` | server application facade + transport schema | közvetlen Prisma művelet route handlerből |

## 4. OMI Core

### 4.1 Határ és tartalom

Az OMI Core a kézirat jelentését és hordozható reprezentációját birtokolja. Ide tartozik:

- manuscript envelope és dokumentumtípus;
- volume/study/section/block struktúra, stabil azonosítók és sorrend;
- scholarly agents és contribution attribution;
- bibliográfiai és lokális metadata;
- annotation, note, citation, bibliography, anchor és cross-reference;
- asset reference, checksum, media type és szemantikai szerep;
- history/revision szemantika, checkpoint és publication correction;
- tracked change/proofing hordozható része;
- namespaced extension adatok és feature/profile deklaráció.

Nem tartozik ide:

- ProseMirror node/mark neve vagy position;
- editor instance, selection, focus, undo stack, viewport/mount state;
- lokális fájlútvonal, browser file handle, cloud object ID;
- account session, OAuth token, OJS/OMP workflow state;
- publication CSS, font telepítési útvonal, UI panel state;
- Prisma rekord vagy API transport wrapper.

### 4.2 Jelenlegi fájlok elhelyezése

| Jelenlegi terület | 1.0 hely | Megjegyzés |
|---|---|---|
| `src/types/omi.ts` | több `core/omi/*` modul | SPLIT; az aggregate, identity, references, assets és history ne egy fájlban legyen |
| `src/model/identity.ts`, `contributorName.ts` | `core/omi/identity` | A scholarly agent marad accountfüggetlen |
| `src/model/citations.ts`, `citationClusters.ts`, `cslRendering.ts` | `core/omi/references`, illetve renderer adapter | A CSL rendering nem domain-logika |
| `src/model/notes.ts`, `noteCitations.ts`, `namedAnchors.ts`, `crossReferences.ts` | `core/omi/annotations` | Stabil anchor contract szükséges |
| `src/model/assets.ts`, `src/services/assetRepository.ts` | asset domain + persistence adapter | A metadata és a byte-store szétválik |
| `src/model/versioning.ts`, `workingState.ts` | `core/omi/history` + application history | A szemantika megtartható; a tárolás port mögé kerül |
| `src/model/proofing.ts` | `core/omi/proofing` | A string-offset és teljes before/after payload átalakítandó |
| `src/model/publicationProfile.ts`, `publicationParagraphStyles.ts` | `application/publishing` vagy renderer contract | Nem OMI manuscript domain |
| üres `src/model/content.ts`, `annotations.ts`, `manuscript.ts`, `contributors.ts` | eltávolítás re-export shim után | Nem lehetnek látszólagos domain entry pointok implementáció nélkül |

### 4.3 OMI-SPEC-320 contract és verziópolitika

Az interoperabilitási szerződés három külön verzióvonalat használ:

| Verzió | Hordozó | Jelentés |
|---|---|---|
| OMI file-format version | `omi.version` | A JSON envelope és a kötelező wire-vocabulary verziója |
| Exact schema identity | top-level `schema` URI | A konkrét JSON Schema dokumentum azonosítója |
| Container version | container manifest | A ZIP csomagolás, pathok, checksumok és entry-szabályok verziója |
| Application/generator version | provenance/generator | Mely Studio/renderer készítette az adatot; nem kompatibilitási séma |
| Manuscript revision | manuscript/history `version`/revision ID | A dokumentum tartalmi állapota; nem file-format verzió |

**Döntés:** nem kell új `schemaVersion` mező. A `schema` URI és az `omi.version` együtt elegendő és szemantikailag tiszta. Egy harmadik, ugyanazt jelentő mező driftet hozna létre. Nyitáskor ellenőrizni kell, hogy a kettő konzisztens-e.

**Source of truth:** a normatív JSON Schema az `omi` repository kiadott, immutable artifactja. A Studio:

1. checksum szerint rögzíti és vendorolja a sémát;
2. ebből generálja a wire TypeScript típusokat vagy codecet;
3. külön tartja a gazdagabb domain típusokat és invariantokat;
4. CI-ben összeveti a rögzített URI-t, verziót és checksumot;
5. ugyanazokat a conformance fixture-öket futtatja, mint az OMI repository.

A JSON Schema önmagában nem elég minden szemantikai invariant kifejezésére. A validation kétlépcsős: `schema validation` + `domain invariant validation`.

### 4.4 Validációs pontok

```mermaid
flowchart LR
  Bytes["Untrusted bytes"] --> Envelope["Envelope + version gate"]
  Envelope --> Schema["JSON Schema"]
  Schema --> Invariants["Domain invariants"]
  Invariants --> Draft["Editable aggregate"]
  Draft --> SaveGate["Pre-save validation"]
  SaveGate --> Artifact["Atomic write / export"]
```

- **Open/import előtt:** byte- és depth-limit, biztonságos JSON parsing, envelope és verzióbesorolás.
- **Editable állapot előtt:** exact schema validation, domain invariant, referential integrity, asset manifest ellenőrzés.
- **Command után:** olcsó lokális invariant; teljes validáció nem szükséges minden billentyűnél.
- **Checkpoint/save/export/submission előtt:** teljes validation és diagnosztika. Hibás state nem írható felül ugyanarra a fájlra.
- **Container restore esetén:** először container biztonság/integritás, utána a benne lévő OMI validation.
- **Server API boundaryn:** transport schema, authorization, majd domain mapping és invariant.

### 4.5 Kompatibilitási mátrix

| Bemenet | Megnyitás | Szerkesztés | Felülírás | Eljárás |
|---|---:|---:|---:|---|
| Első fagyasztott stabil generáció, támogatott verzió | igen | igen | validáció után | normál |
| Azonos major, ismert későbbi minor, explicit forward-policyvel | igen | policy szerint | csak lossless bizonyítás után | capability + unknown-preservation ellenőrzés |
| Azonos major, újabb minor policy nélkül | karantén/read-only | nem | nem | raw export vagy Save As támogatott célba, loss reporttal |
| Újabb major | karantén/read-only | nem | nem | soha nem csendes downgrade/felülírás |
| Régebbi stabil verzió, létező explicit migrationnel | igen | migráció után | új célverzióként | pontos `from -> to` migráció és report |
| Pre-stable kísérleti Studio-formátum | best-effort egyszeri import vagy elutasítás | csak sikeres import után | új stabil fájlba | nincs általános migration framework |
| Ismeretlen/hibás envelope | nem | nem | nem | diagnosztika + raw recovery |

Az első stabil generációtól kezdve minden breaking változáshoz explicit, fixture-rel tesztelt `fromVersion -> toVersion` migráció kell. A migrációk nem láncolhatók implicit módon korlátlanul; az orchestrator ismert, auditált lépéssort állít össze.

### 4.6 Unknown extensions és lossless round-trip

- Az OMI saját jövőbeli mezőit és a vendor extensionöket külön kell kezelni.
- A szabványos extension point egy namespaced `extensions` map legyen, amelynek payloadját a core parse nélkül is megőrzi.
- Az ismert extension codec validálhat és értelmezhet, de a raw payload hashét meg kell őriznie; sikertelen értelmezés nem jelent automatikus adateldobást.
- Forward-minor fájl csak akkor szerkeszthető, ha a compatibility policy kimondja, hogy az ismeretlen core mezők megőrizhetők. Ellenkező esetben read-only.
- Normalizáló serializer nem rendezheti vagy írhatja át az ismeretlen payload szemantikáját. A JSON whitespace és object-key sorrend nem garantált; szemantikai losslessness igen.
- Exportkor a diagnosztika külön jelzi az `unchanged`, `normalized`, `downgraded`, `dropped` és `externalized` eredményt.

## 5. Editor Engine

### 5.1 Tiptap szerepe

Tiptap maradjon az 1.0 editor runtime. A jelenlegi kód bizonyítja, hogy a rich-text editing, semantic marks, citation/note/xref node-ok, continuous editing és study lifecycle erre stabilizálható. Tiptap azonban adapter, nem a portable manuscript wire model.

A célhatár:

```text
Portable OMI content tree
        ⇅ ContentCodec (versioned, tested, loss-reporting)
ProseMirror document / Tiptap extensions
        ⇅ EditorSession
React view + runtime-only state
```

Az első átmeneti `ContentCodec` olvashatja a jelenlegi stringgé alakított Tiptap JSON-t, hogy ne legyen flag-day rewrite. Ezután a callsite-ok átállnak a codec API-ra. Csak ezt követően változik a portable representation a SPEC-100-ban rögzített OMI content AST-re.

### 5.2 Portable és runtime-only adat

| Portable OMI | Runtime-only |
|---|---|
| stabil block/section/study/volume ID | Tiptap `Editor` instance |
| szemantikai block type és content tree | ProseMirror transaction és plugin state |
| inline emphasis, language, link, semantic marks | selection/head/anchor position |
| citation/note/xref/asset ID-k | focus registry és active toolbar state |
| list/table/equation struktúra | viewport, IntersectionObserver, mounted editor set |
| tracked change szemantika, author/evidence hivatkozás | local undo/redo stack |
| annotation anchor, ha stabil domain anchor | decoration és search highlight cache |

### 5.3 Study lifecycle és nagy dokumentumok

A `continuousManuscriptDocument.ts` tanulmányonkénti ProseMirror dokumentuma és a `progressiveStudyMounting.ts` küszöb-alapú mountolása jó 1.0 alap. Megtartandó:

- egy editor host per study;
- stabil OMI ID-k a projectionben;
- viewporthoz közeli mount és távoli unmount;
- fókusz-registry mint runtime service;
- globális szerkesztési sorrend külön domain helperként.

Harden követelmények:

- 500k szavas synthetic fixture-en bounded editor count és memóriabudget;
- selection megőrzése mount/unmount és tab restore alatt;
- cross-study paste/cut atomikus domain commandként;
- virtualizált outline/search result;
- parse/cache invalidation dokumentum-revision és codec-version alapján;
- background import/render Workerben, cancel/progress backpressure-rel.

### 5.4 Undo/redo és revision history

Az editor undo nem azonos a revision historyval:

- **Undo/redo:** session-local, nagy gyakoriságú, ProseMirror tranzakciók; nem interoperabilitási ígéret.
- **Working changes:** szemantikai application commandok, dirty-state és checkpoint előkészítés.
- **Revision:** tartós, azonosított, validált commit author/time/message/provenance adatokkal.
- **Publication correction:** kiadott artifacthoz kapcsolódó, auditálható domain esemény; nem egyszerű undo.

Undo után létrejövő új state checkpointolható, de az undo stack nem kerül az OMI fájlba. Revision revert új revisiont készít; nem törli a történelmet.

## 6. Application Core

### 6.1 Use-case katalógus

| Bounded context | Parancsok/use-case-ek |
|---|---|
| Documents | create, open, validate, save, Save As, close, recover, import study |
| Editing | add/move/delete study/volume/section/block, apply semantic change |
| History | checkpoint, commit revision, revert, integrity verify, prune/externalize cache |
| Import | probe, import, review diagnostics/loss, commit imported draft |
| Export | select renderer, build context, render, validate, deliver |
| Publishing | resolve profile, reproducible build, sign/hash, submit/transfer |
| Review | create anonymous projection, open workspace, save attachment/form, submit recommendation, write back |
| References | lookup, import interchange, synchronize Zotero/Mendeley, reconcile conflicts |
| Identity | link verified account evidence to scholarly agent; never implicit merge |
| Integration | authorize scoped execution, minimize payload, execute, audit, apply suggestion |

### 6.2 Command/query contract

Az application core nem igényel teljes CQRS infrastruktúrát. Egy vékony command/query facade elegendő:

```ts
type CommandResult<T> = {
  value?: T;
  diagnostics: Diagnostic[];
  events: DomainEvent[];
  changedRevision?: RevisionId;
};

interface DocumentApplication {
  open(source: DocumentSource, options: OpenOptions): Promise<OpenResult>;
  execute(command: ManuscriptCommand, expectedRevision: RevisionId): Promise<CommandResult<ManuscriptView>>;
  checkpoint(request: CheckpointRequest): Promise<CheckpointResult>;
  save(target: DocumentTarget, options: SaveOptions): Promise<SaveResult>;
}
```

Minden mutáció optimistic concurrency preconditiont (`expectedRevision` vagy digest) kap. A facade eseményt ad a Zustand projectionnek; a React komponens nem ír közvetlenül domain aggregate-et.

### 6.3 Miért nem elég kisebb módosítás?

A `useStudioStore.ts` több mint ezer sorban összeköti a state ownershipot és a use-case-eket, míg az `app/*Actions.ts` modulok gyakran közvetlen `set/get` callbacket és store-típust kapnak. Egy-egy action tisztítása nem oldja fel ezt a fordított függést. Ugyanakkor teljes state rewrite sem szükséges: először a facade ugyanazokat a jelenlegi pure model functionöket hívja, majd Zustand actionönként delegál az új use-case-re. A store végig működő compatibility facade marad.

## 7. State Management és ownership

| State osztály | Tulajdonos | Élettartam | Példák |
|---|---|---|---|
| Portable domain state | OMI aggregate/application document session | mentésig és revisionig | manuscript, structure, agents, notes, citations, asset refs |
| Durable history | `RevisionRepository` | dokumentum élettartama | revisions, parent, digest, change set/snapshot |
| Editor runtime | `EditorSession` | mount/session | Tiptap editor, selection, undo, focus |
| UI state | Zustand view-model | ablak/tab/session | panel, dialog, selected tree item, zoom |
| Account/session | auth session service | login/session | user projection, role claims; token nem általános store-ban |
| Persistence state | `DocumentSession` | nyitott dokumentum | opaque location, dirty, last saved digest, recovery status |
| Transient cache | cache service | eldobható | rendered citation, search index, parsed PM doc, thumbnails |

Zustand 1.0-ban UI/session projection. Domain object olvasható snapshotként jelenhet meg benne átmenetileg, de mutáció csak application commandon keresztül történik. A jelenlegi 2,5 másodperces automatikus checkpoint timer egyetlen scheduler service-be kerül; komponens/action nem indít párhuzamos timerláncot.

A `src/store/workspaceStore.ts` és `src/model/workspace.ts` alpha együttműködési/workspace modellje nem látszik az aktív UI főútvonalának. 1.0 core-ba nem olvasztandó; usage-bizonyítás után eltávolítandó vagy post-1.0 kísérletként izolálandó.

## 8. Persistence és authority

### 8.1 Adattulajdonosi mátrix

| Adat | Authoritative rendszer | Cache/projection | Megjegyzés |
|---|---|---|---|
| Portable manuscript current state | megnyitott OMI working document; mentéskor OMI file/container | IndexedDB recovery, Zustand view | A cloud provider csak byte-store |
| Revision history | dokumentumhoz kötött `RevisionRepository` | in-memory index; opcionális container entries | Nem az editor undo stack |
| Native working file location | platform `DocumentLocation` | session metadata | Nem portable és nem modulglobális path |
| OMI container manifest/assets | container artifact | local extraction cache | Manifest checksumok authoritative-ok az artifactban |
| Server manuscript snapshot | adott server workflow explicit snapshotja | kliens session | Nem írja felül automatikusan a lokális dokumentumot |
| Account/auth | identity database | main DB `StudioPrincipal` projection, client session | Jelszó/provider/session csak identity DB |
| Scholarly agent/contribution | manuscript OMI | account-agent link evidence | Account és agent nem azonos automatikusan |
| Institution/membership/admin | identity database | authorization claim cache | Expiry/revocation ellenőrzéssel |
| Integration credentials | encrypted credential repository | rövid életű access token cache | Nem manuscript és nem localStorage |
| Review assignment/workflow | Studio review DB vagy külső PKP, a forrás szerint | assignment-scoped workspace snapshot | OJS/OMP workflow mindig PKP authoritative |
| Publication system state | OJS/OMP | connector receipt/status | Studio csak idempotens writebackot kér |
| Lektorálási minősítés | Studio-natív workflownál Studio editor decision; kapcsolt külső rendszernél az external publishing system | revision/state digesthez kötött nyilvános evidence reference | A webhely soha nem review authority |
| Webes kézbesítés | a fogadó webhely csak a külső post állapotára authoritative | Studio outbox és delivery receipt | Nem módosít manuscript semantics-et |
| Publication profile | versioned profile repository/document build input | UI draft | Nem implicit manuscript domain extension |

### 8.2 Portok

```ts
interface ManuscriptRepository {
  load(location: DocumentLocation): Promise<LoadedDocument>;
  saveAtomic(location: DocumentLocation, bytes: AsyncIterable<Uint8Array>, precondition: SavePrecondition): Promise<SaveReceipt>;
}

interface RevisionRepository {
  getHead(documentId: DocumentId): Promise<RevisionRecord | null>;
  commit(commit: RevisionCommit): Promise<RevisionRecord>;
  materialize(revisionId: RevisionId): Promise<OmiManuscript>;
  verify(documentId: DocumentId): Promise<IntegrityReport>;
}

interface AssetByteStore {
  put(stream: AsyncIterable<Uint8Array>, expected?: AssetDigest): Promise<AssetReceipt>;
  get(digest: AssetDigest): Promise<AsyncIterable<Uint8Array>>;
}
```

Native mentésnél temp file + flush/fsync ahol támogatott + atomic replace + előző jó példány/recovery journal kell. Browseren File System Access API vagy explicit download receipt; Android SAF/Apple security-scoped bookmark adapter ugyanazt a portot valósítja meg.

### 8.3 History tárolás

A jelenlegi immutable, lineáris revision szemantika megtartható. A teljes snapshot minden revisionnél és a teljes history egyidejű Zustand/IndexedDB/file tárolása nagy dokumentumnál O(revision × document-size) kockázat. A cél content-addressed snapshot + opcionális delta/checkpoint kombináció, de ezt csak benchmark után kell bekapcsolni. A repository contract lehetővé teszi, hogy az első implementáció továbbra is teljes snapshot legyen.

## 9. Egységes import/export architektúra

### 9.1 Közös import contract

```ts
interface Importer {
  readonly descriptor: ImporterDescriptor;
  probe(source: ImportSource, signal: AbortSignal): Promise<ProbeResult>;
  import(source: ImportSource, context: ImportContext): Promise<ImportResult>;
}

type ImportResult = {
  draft?: OmiManuscriptDraft;
  assets: ImportedAsset[];
  diagnostics: Diagnostic[];
  fidelity: FidelityReport;
  provenance: ImportProvenance;
};
```

`ImporterDescriptor` deklarálja a MIME/ext/signature támogatást, random-access igényt, streaming képességet, max feature szintet, platform követelményt és kimeneti OMI profile-t. A `probe` nem módosít state-et. Az import draft csak explicit review/commit után kerül a dokumentumba.

### 9.2 Közös renderer/exporter contract

```ts
interface Renderer {
  readonly descriptor: RendererDescriptor;
  render(request: RenderRequest, context: RenderExecutionContext): Promise<RenderResult>;
}

type RenderResult = {
  artifacts: PublicationArtifact[];
  diagnostics: Diagnostic[];
  fidelity: FidelityReport;
  validation: ValidationReport[];
  provenance: RenderProvenance;
};

interface ArtifactDeliveryPort {
  deliver(artifacts: PublicationArtifact[], target: DeliveryTarget): Promise<DeliveryReceipt>;
}
```

A renderer byte artifactot gyárt; nem nyit file pickert és nem hív `saveAs`. A delivery adapter kezeli a browser downloadot, native Save Ast, Android SAF-et, Apple Filest, cloud object store-t vagy connector transfert.

### 9.3 Egységes diagnosztika és loss report

`Diagnostic` kötelező mezői: stabil code, severity (`info|warning|error|fatal`), phase, source location/object ID, recoverable flag, human message key, strukturált details. Kéziratszöveg és lokális path alapértelmezésben nem logolható.

`FidelityItem`: semantic path/feature, source representation, target capability, outcome (`preserved|normalized|approximated|externalized|dropped|blocked`), severity, workaround. A UI ezt jeleníti meg, de a report az application contract része.

### 9.4 Formátumok 1.0-beli besorolása

| Formátum | 1.0 architekturális státusz | Megjegyzés |
|---|---|---|
| OMI JSON/container | stabil contract | schema/container freeze és conformance után |
| DOCX import/export | stabilizálható | erős implementáció és fixture-bázis; fidelity contract kell |
| PDF import | best-effort import | explicit loss report; nem garantált szemantikai round-trip |
| HTML import/clipboard | stabilizálható subset | sanitization és remote-resource tiltás |
| spreadsheet/table, image | stabilizálható importer | asset externalization és limit |
| MusicXML | preview→stable evidence szerint | semantic fixture-ek |
| MIDI | jelenleg hibás route | a parser létezik, de `.mid/.midi` nem jut el hozzá az outer extension check miatt |
| RIS/BibTeX/CSL-JSON | stabilizálható | reference normalization és provenance |
| JATS, HTML export | legjobb stabil jelöltek | erős tesztek; exact schema/profile gate |
| Website/WordPress HTML delivery | Preview | ugyanaz a renderer/build contract, explicit lektorálási minősítéssel |
| print PDF | stabil jelölt | pinned Vivliostyle/font környezet és vizuális regression kell |
| interactive PDF | külön capability/profile | ne legyen implicit print PDF ígéret |
| EPUB/LaTeX | preview, amíg fidelity corpus nem teljes | contract már wrapperrel stabilizálható |
| IDML/XPress/MIF/Scribus | 1.0 preview vagy defer stable guarantee | a kód megtartandó; smoke/shape teszt nem elég kompatibilitási garanciához |

### 9.5 Streaming és nagy fájl

Az interface `Blob`, `ReadableStream`, `AsyncIterable<Uint8Array>` és szükség esetén temp/spool handle forrást fogad. A ZIP/DOCX jelenlegi bufferelése kezdetben adapteren belül maradhat, de deklarálnia kell `requiresRandomAccess` és méretlimit képességét. Minden hosszú művelet kap abort signal, progress event, memory/disk budget és deterministic cleanup viselkedést.

## 10. Publication architecture

### 10.1 Végleges pipeline

```mermaid
flowchart LR
  OMI["Validated committed OMI"] --> Context["Rendering context"]
  Context --> Profile["Versioned profile + resources"]
  Profile --> Renderer["Pinned renderer"]
  Renderer --> Validator["Target validators"]
  Validator --> Artifact["Artifact set"]
  Artifact --> Evidence["Manifest, hash, signature"]
```

A javasolt pipeline megfelelő 1.0 alap, két pontosítással:

1. A bemenet csak validált, committed revision lehet; working state publikációja tiltott vagy egyértelműen draft artifact.
2. Validáció kell a rendering előtt és után. A renderer nem validátorhelyettesítő.

### 10.2 Contractok

- `RenderingContext`: immutable manuscript projection, resolved locale, cross-reference map, bibliography view, asset resolver, font/resource manifest, current revision digest. Nem tartalmaz raw Tiptap stringet.
- `PublicationProfile`: profile ID/version, supported document kinds, paragraph/character style mapping, page geometry, author-name typography, target-specific policy és validation profile.
- `RendererDescriptor`: renderer ID/version/build digest, input OMI profile range, output MIME/profile, deterministic settings, platform dependency.
- `PublicationArtifact`: logical role, media type, bytes handle, SHA-256, size, validation receipts.
- `BuildManifest`: input revision digest, exact schema/container/profile/renderer/validator/font/resource versions, parameters, environment facts, artifact hashes.
- `SignatureEvidence`: a manifest és pontos artifact byte digest aláírása; a kulcs/evidence nem kerül ad hoc módon a manuscript rootba.

### 10.3 Publisher profile és stílus

A jelenlegi publication profile/paragraph style/publisher CSS implementáció gazdag és megtartandó, de a `src/model/publicationProfile.ts` által végzett OMI module augmentation rossz ownershipot jelez. A profile külön verziózott build input. A manuscript legfeljebb profile reference-t vagy portable intentet hordozhat; a konkrét CSS, font fallback és page rule a publishing context része.

Author-name typography szemantikai bemenete a structured contributor name; a renderer felelős a sorrendért, inicializálásért, small capsért, locale-ért és target kimenetért. A renderelt string nem írható vissza author identityként.

### 10.4 Reprodukálhatóság

- **Semantic reproducibility:** ugyanazok a fejezetek, hivatkozások, tördelési intentek és output-struktúra.
- **Byte reproducibility:** azonos byte hash. Csak pinned renderer, fontok, timezone/locale, resource és deterministic metadata esetén ígérhető.

A manifest jelzi, melyik szint teljesült. Font substitution, network resource, aktuális dátum vagy platform printer eltérés build warning vagy blocker a profile szerint.

A webes kimenet a végső artefaktumhash kiszámítása előtt
`PublicationAssurance` jelölést kap. A publikációs cél (`public-interest`,
`popular-science`, `newsletter`, `scholarly-article`, `book-chapter`) nem
határozza meg a lektorálási státuszt. A nyilvános jelölés vagy láthatóan és
géppel olvashatóan `not-peer-reviewed`, vagy `peer-reviewed`, szerkesztői
döntési evidence referenciával. A lektorált pecsét nem klienspreferencia: az
authority service-nek ugyanazt a manuscript ID-t, commitolt revíziót és state
digestet kell igazolnia, amelyet a build hordoz. A pecsét workflow-bizonyítékot
jelez, nem tudományos igazságot, és nem tartalmaz lektori identitást vagy
bizalmas review-tartalmat. A körpecsét felirata nyelvfüggetlen:
`OMI · PEER REVIEW · VERIFIED` vagy `OMI · PEER REVIEW · NOT VERIFIED`; a
mellette álló szemantikai magyarázat a kézirat nyelvén jelenik meg.

## 11. Publishing System Connector API

### 11.1 Közös capability contract

```ts
interface PublishingSystemConnector {
  discoverCapabilities(endpoint: ConnectorEndpoint): Promise<ConnectorCapabilities>;
  redeemLaunch(assertion: SignedLaunchAssertion): Promise<ScopedConnectorSession>;
  readSubmission(ref: ExternalSubmissionRef): Promise<SubmissionSnapshot>;
  readMetadata(ref: ExternalSubmissionRef): Promise<MetadataSnapshot>;
  readContributors(ref: ExternalSubmissionRef): Promise<ContributorSnapshot>;
  listFiles(ref: ExternalSubmissionRef, scope: FileScope): Promise<ExternalFile[]>;
  readReviewAssignment(ref: ExternalAssignmentRef): Promise<ReviewAssignmentSnapshot>;
  readReviewForm(ref: ExternalAssignmentRef): Promise<ReviewFormDefinition>;
  saveReviewForm(input: ReviewFormResponse, key: IdempotencyKey): Promise<WritebackReceipt>;
  uploadRevision(input: RevisionUpload, key: IdempotencyKey): Promise<WritebackReceipt>;
  uploadReviewAttachment(input: AttachmentUpload, key: IdempotencyKey): Promise<WritebackReceipt>;
  submitRecommendation(input: RecommendationSubmission, key: IdempotencyKey): Promise<WritebackReceipt>;
  transferArtifact(input: ArtifactTransfer, key: IdempotencyKey): Promise<WritebackReceipt>;
  returnToWorkflow(session: ScopedConnectorSession): Promise<ReturnTarget>;
}
```

Minden hívás scoped grantet, külső resource referenciát, idempotency keyt és strukturált diagnosztikát használ. A capability discovery a `omi-integration/1` közös profile-ját és vendor profile extensiont ad vissza.

### 11.2 Közös és specifikus részek

| Közös | OJS-specifikus | OMP-specifikus |
|---|---|---|
| signed launch, nonce, expiry, scopes | journal/article/galley fogalmak | monograph/chapter/publication format/proof |
| submission metadata/contributors/files | OJS recommendation/version különbségek | stage file és review round association |
| review assignment/form/result | OJS workflow route mapping | chapter-szintű reviewer confinement |
| revision/attachment upload | OJS publication artifact target | OMP native reviewer/author context |
| artifact transfer és receipt | journal return URLs | press/catalog return URLs |

A Studio jelenlegi OJS/OMP clientjei adapterként maradnak. A közös DTO-k egyetlen schema package-ből generálódnak, és ugyanazokat a contract fixture-öket futtatják a két PKP plugin ellen.

### 11.3 Authority és writeback

OJS/OMP authoritative a submission, review round, reviewer assignment, recommendation, editor workflow és publication state tekintetében. A Studio assignment-scoped cache/workspace, nem workflow master.

Külső writeback nem lehet ugyanabban az ACID tranzakcióban a lokális DB-vel. A cél durable outbox/idempotent saga:

1. lokális review/submission állapot tranzakcióban rögzül;
2. outbox esemény ugyanabban a tranzakcióban létrejön;
3. worker idempotens connector hívást végez;
4. receipt és external version mentődik;
5. retry/pending/failed állapot látható; a scholarly submissiont nem „rollbackeljük” memóriában.

A WordPress és az `omi-web-publication/1` végpontok artifact-delivery
adapterek, nem publishing-workflow connectorok. Csak a pontosan jóváhagyott,
a célkonfiguráció verziójához kötött buildet kapják rövid életű execution grant
alapján, és receiptet adnak vissza. A WordPress adapter deklarált article/media
transport projectiont végezhet; a receipt a jóváhagyott önálló artefaktum és a
ténylegesen elküldött projection digestjét is rögzíti.
Nem hozhatnak létre review státuszt, szerkesztői döntést, assignmentet vagy
recommendationt. Így a PKP nélküli szervezetek is használhatják a Studio
lektorálását anélkül, hogy a webhely kapná meg a szerkesztői authority-t.

## 12. Peer-review architecture

```mermaid
flowchart TB
  Source["Committed manuscript"] --> Projection["Server-side anonymous projection"]
  Projection --> Workspace["Assignment-scoped reviewer workspace"]
  Workspace --> Result["Form, attachment, recommendation"]
  Result --> Visibility["Visibility policy"]
  Visibility --> Connector["Idempotent writeback"]
```

### 12.1 Domain objektumok

- `ReviewAssignment`: subject reference, reviewer principal pseudonym, round, deadlines, permissions, authority source.
- `ReviewRound`: immutable round identity és status transition policy.
- `AnonymousManuscriptProjection`: source revision digest, projection policy version, removed/transformed field report.
- `ReviewerWorkspace`: assignment-scoped notes, draft form, attachments, saved revision.
- `ReviewFormDefinition/Response`: kérdés, típus, visibility és required policy.
- `Recommendation`: controlled vocabulary + external mapping.
- `EditorialDecision`: egy exact committed revision/state digest szerkesztői elfogadása, a lezárt review round evidence-ére hivatkozva.
- `PublicationAssuranceEvidence`: nyilvános, reviewer-azonosítótól és bizalmas tartalomtól mentes decision reference.
- `VisibilityPolicy`: reviewer/editor/author visibility; field-szintű és transition-függő.
- `WritebackReceipt`: external IDs, version, digest, accepted time, idempotency key.

Studio-natív workspace-ben a kijelölt forduló minden tudományos assignmentjének
lezártnak, recommendationnel és reviewer-safe source snapshottal rendelkezőnek
kell lennie, mielőtt egy editor elfogadó döntést rögzíthet. A lezárt feladat és
a lektori javaslat evidence; a publikációs authority az editor decision. A
döntés immutable és egyetlen revízió/state digest párhoz kötött, ezért későbbi
módosítás új döntést igényel. OJS/OMP-hez kötött assignment nem használható
Studio-natív döntéshez, mert ott a külső rendszer authoritative.

### 12.2 Double-blind security boundary

A jelenlegi `reviewManuscriptService.ts` szerveroldali, allowlistes article projectionje jó alap. 1.0-ban a projection csak validált committed snapshotból készül, és kötelezően eltávolítja/transzformálja:

- agent/contribution/contact/provider identifier adatokat;
- acknowledgements/funding/conflict mezőket profile policy szerint;
- provenance/generator history azon részeit, amelyek identitást árulnak el;
- asset filename, EXIF/XMP és embedded author metadata;
- külső URL-ek tracking/query adatait;
- document properties és attachment metadata;
- cross-reference vagy bibliography mezőket, ha az anonymity policy szerint önazonosítóak.

Az assetek új assignment-scoped azonosítót kapnak. SVG csak sanitization/rasterization után jelenhet meg. A projection store, cache és endpoint `no-store`/szigorú authorization policyt használ. A kliens nem kérheti „author data nélkül” flaggel ugyanazt a teljes payloadot: a szerver választ projectiont a grantből.

## 13. Identity architecture

Hat külön fogalom:

| Fogalom | Példa | Authority |
|---|---|---|
| Account identity | Studio user UUID, recovery status | identity DB |
| Authentication-provider identity | local credential, ORCID OIDC, Google, Microsoft, institutional OIDC subject | identity DB |
| Scholarly agent identity | OMI agent, ORCID/ROR evidence | manuscript/agent registry |
| Institutional membership | institution, role, validity | identity DB/institution authority |
| Contributor attribution | agent–work role/order/contribution | manuscript OMI |
| Publication identity evidence | verified signature/attestation/key | evidence store + artifact manifest |

Authorization külön policy, amely account principal + memberships + assignment/connector grants alapján dönt. Egy account nem válik automatikusan azonos scholarly agentté azonos email vagy beírt ORCID alapján. A link explicit, bizonyítékkal és visszavonási állapottal készül; a manuscript attribution ettől függetlenül portable marad.

A jelenlegi identity Prisma schema legyen account/auth/institution authority. A main schema duplikált `User`, `UserIdentity`, `UserSession` modelljeit nem kell egyszerre törölni: először a `studioPrincipalBridge.ts` által létrehozott rekordot nevezzük és használjuk explicit `StudioPrincipal` projectionként; az új write-ok az identity DB-be mennek, az olvasás fokozatosan áll át. Kereszt-adatbázis művelethez idempotens ensure + reconciliation/outbox kell, nem látszólagos cross-DB tranzakció.

Browser auth maradhat HttpOnly/SameSite cookie. Native bearer token nem maradhat `localStorage`-ban; platform `SecureStorage` adapteren keresztül Keychain/Keystore/credential vault tárolás kell.

## 14. Integration és plugin architecture

### 14.1 Fogalmak

- `Connector`: provider-specifikus protokoll adapter.
- `Credential`: titkos, rotálható, provider/account/installáció scope-ú adat.
- `Capability`: deklarált művelet, például `reference.read`, `translation.execute`, `review.write`.
- `ExecutionGrant`: actor + connector + document/revision + purpose + data scope + capability + confidentiality + expiry + single-use/idempotency.
- `Execution`: izolált kérés minimális payload-dal, limit/timeout/cancel mellett.
- `AuditEvent`: ki, mikor, mely providert, milyen scope-pal, milyen input/output digesttel hívott.

### 14.2 Permission policy

Default deny. Egy integration nem kap automatikusan teljes manuscript-hozzáférést. A scope lehet selection, block set, metadata subset, bibliography, public manuscript projection vagy review-confidential projection. Review-confidential adat csak szerver által megállapított assignment/grant alapján mehet ki; kliensoldali boolean nem authority.

AI/DeepL output alapértelmezésben suggestion, amelyet a user application commanddal fogad el. Közvetlen domain mutation külön capability és policy, de 1.0-ban nem szükséges engedélyezni. Zotero/Mendeley read/sync reference scope-ot kap; ORCID identity evidence scope-ot; storage provider kizárólag encrypted byte object scope-ot.

A jelenlegi extension registry csak manifest/endpoint regiszter. Általános harmadik fél kód runtime/sandbox nincs. Az 1.0 ne állítsa, hogy tetszőleges executable plugin támogatott; built-in, review-olt connector adapterek legyenek stable, általános plugin runtime post-1.0.

## 15. Storage és cross-platform adapterek

### 15.1 Egységes storage modell

`DocumentLocation` opaque, platform-specifikus handle; nem string path a domainben. Adapterek:

- `BrowserFileAdapter`: File System Access API vagy download/upload fallback;
- `NativeFileAdapter`: Windows/Linux/macOS filesystem és atomic replace;
- `AndroidSafAdapter`: content URI + persistable permission;
- `AppleFilesAdapter`: security-scoped URL/bookmark;
- `SyncFolderAdapter`: a platform által szinkronizált lokális mappa, normál file semantics;
- `RemoteObjectStoreAdapter`: WebDAV/Nextcloud, Dropbox, OneDrive/SharePoint, Google Drive;
- `ContainerRepositoryAdapter`: OMI container byte stream és manifest.

A cloud provider nem értelmezi vagy módosítja a manuscriptot. Upload/download után a Studio ugyanazon schema/container validatoron halad át. Conflict handling ETag/version precondition, nem last-write-wins.

### 15.2 Platform portok

| Port | Web | Desktop/Tauri | Android | iOS/iPadOS |
|---|---|---|---|---|
| File picker/open/save | browser APIs | Tauri dialog/fs | SAF | UIDocumentPicker/Files |
| Secure storage | HttpOnly server session; WebCrypto csak megfelelő threat modellel | OS credential/key store | Android Keystore | Keychain |
| Auth handoff | redirect/cookie | deep link/native handoff | app link/custom tab | universal link/ASWebAuthenticationSession |
| Updater/installer | deployment | signed Tauri updater | signed APK/store route | App Store/TestFlight policy |
| System fonts | CSS/font availability query | native font enumeration | platform fonts | CoreText fonts |
| Share/open-with | Web Share where present | OS shell | Android intents | share sheet/document types |
| Notifications | Web Notification opt-in | native notification | notification channel | UNUserNotificationCenter |

A jelenlegi Tauri allowlist, desktop updater, Android installer és export delivery jó adapter-mag. A `nativeManuscriptFile.ts` modulglobális current pathját session-owned `DocumentLocation` váltja fel; közvetlen Tauri importok fokozatosan composition root mögé kerülnek.

## 16. Backend/API 1.0

### 16.1 Contract stratégia

Új stabil first-party contract: `/api/v1/...`. A jelenlegi `/api/...` és `/integrations/...` route-ok nem nevezendők át egyszerre. Átállás:

1. közös Zod/OpenAPI request/response schema és standard error envelope;
2. `/api/v1` route ugyanarra az application handlerre;
3. régi route compatibility facade + deprecation header/telemetria;
4. kliensek átmigrálása;
5. régi route eltávolítása csak dokumentált 1.x/2.0 policy szerint.

Az external OJS/OMP signed protocol tarthatja a telepített pluginok route-jait, de payload profile/version mezője kötelező; új generációnál `/integrations/v1` is bevezethető adapterrel.

### 16.2 Route és service határ

```text
HTTP route
  -> transport validation
  -> authentication middleware
  -> authorization policy
  -> application use case / transaction
  -> repository + connector ports
  -> response mapper + audit event
```

Route handlerből nincs közvetlen Prisma business mutation. A transaction boundary egy use-case lokális DB-módosításait fedi. Külső hívás outbox után történik. Minden create/submit/upload kap idempotency keyt; update optimistic versiont. Standard hibák: validation, unauthenticated, forbidden, conflict, rate-limited, external-unavailable, integrity-failed.

### 16.3 Secrets és audit

- Credential envelope encryption verziózott key ID-val; kulcs nem DB-ben és nem logban.
- OAuth refresh token rotation/revocation; per-provider scope inventory.
- Audit event append-only: actor, authority, action, target, scope, outcome, request/response digest, correlation ID; manuscript content nélkül.
- Identity/admin/review/integration audit retention külön policy.
- `server.ts` shutdown mindkét Prisma klienst és workert zárja.

## 17. Security trust-boundary térkép

```mermaid
flowchart TB
  Untrusted["Untrusted inputs: JSON, ZIP, DOCX, XML, HTML, assets"] --> Parse["Quota + safe parsers"]
  Parse --> Validated["Validated OMI domain"]
  Validated --> Sensitive["Review / identity / credentials"]
  Validated --> Build["Render sandbox + validators"]
  Sensitive --> External["Scoped connectors"]
  Build --> Artifact["Hashed and signed artifacts"]
```

| Boundary | Jelenlegi kódhely és bizonyíték | 1.0 kontroll |
|---|---|---|
| OMI JSON | `nativeManuscriptFile.ts` jelenleg `JSON.parse` + cast | byte/depth/duplicate-key védelem, version gate, schema+invariant, quarantine |
| OMI ZIP/container | `omiContainerImport.ts` már méret-, entry-, CRC/SHA-, traversal-, symlink-, encryption- és ambiguity-védelmet használ | KEEP; fuzz, nested/archive policy, semantic validation hozzáadása |
| DOCX/XLSX/XML/HTML | `officeImport.ts`, DOCX és PDF service-ek saját limitekkel/sanitizerrel | közös safe ZIP/XML policy, XXE/entity tiltás, no remote fetch, relationship/path quota |
| Binary assets | `assetRepository.ts`, image importer, container assets | MIME magic + decode, checksum, decompression bomb limit, SVG sanitize/rasterize, metadata strip |
| JATS/XML | Studio validator és PKP pluginok entity/DTD/LIBXML_NONET védelme | parser corpus/fuzz, exact schema/profile pinning |
| HTML artifact | HTML exporter és plugin artifact validator/CSP | scripts/iframe/form/event handler/remote URL tiltás, hamis/hiányzó review assurance és build/evidence mismatch blokkolása, CSP integration test |
| OAuth/OIDC | auth, ORCID, federated és cloud routes | PKCE/state/nonce, exact redirect allowlist, short state TTL, token redaction/rotation |
| Connector endpoint | launch verifier, trusted URL/SSRF helpers | signed scoped grant, nonce/replay, redirect-by-redirect SSRF, idempotency, timeout |
| Review data | `reviewManuscriptService.ts`, peer review serializers | szerver projection, assignment ID-space, separate auth/cache/log policy, leak tests |
| AI/translation | `integrationExecution.ts`, AI client | server-minimized payload, purpose/retention consent, confidential grant, content-free audit |
| Extension/plugin | registry jelenleg manifest/endpoint | nincs arbitrary code stable claim; built-in allowlist/signing; future sandbox külön ADR |
| Publication artifact | build manifest, hash és signature modulok | exact byte hash, provenance, validators before transfer, key rotation evidence |
| Logs/CI | privacy release policy | csak synthetic/public fixtures; path/title/author/content redaction és log scanners |

## 18. Tesztarchitektúra

### 18.1 Piramis

| Szint | Kötelező tartalom |
|---|---|
| Domain unit | structure/identity/reference/anchor/assets/history invariants, property-based ID/reorder/revert tests |
| Schema/conformance | OMI valid/invalid fixtures, exact schema checksum, unknown extension, future-version quarantine |
| Migration | minden stabil `from -> to` golden fixture, idempotence ahol értelmes, loss report |
| Import/export fixture | synthetic/public input, deterministic normalized OMI, diagnostics/fidelity golden |
| Round-trip | OMI JSON/container lossless; OMI↔editor semantics; supported DOCX/JATS/HTML subset |
| Application integration | commands, concurrent expected revision, checkpoint/save/recovery, outbox |
| Server/API | `/api/v1` contract, DB transaction, authn/authz negative matrix, secrets/audit redaction |
| Connector contract | közös OJS/OMP fixture suite, capability mapping, idempotency/retry |
| E2E | Playwright core workflows; PKP docker OJS/OMP; real renderer/process paths |
| Platform | web + desktop build/run; Android SAF/install/update; iOS Files/auth/build |
| Security | SAST/dependency/SBOM/secret scan, fuzz/property parsers, SSRF/XXE/ZIP-bomb/upload corpus |
| Accessibility | axe, keyboard-only, focus/selection, screen-reader smoke, contrast/zoom |
| Performance | 10k/120k/500k words, memory/editor count, import/render/save budgets, bundle budget |
| Recovery | kill-during-save, corrupt current file, good backup, IndexedDB restore, outbox retry, update rollback |

### 18.2 Kötelező 1.0 release gate-ek

1. **Format gate:** frozen schema/container artifacts, checksum pin, OMI conformance suite mindkét repositoryban, future major/minor matrix és unknown round-trip.
2. **Data integrity gate:** open/save/container/asset/history round-trip; atomic save and recovery fault injection; nincs csendes overwrite.
3. **Import gate:** DOCX és minden stable importer corpus, diagnosztika/loss golden, size/abort/hostile input teszt.
4. **Publication gate:** JATS schema + kijelölt JATS4R profile; HTML security+a11y; PDF pinned renderer/font és vizuális golden; artifact manifest/hash/signature.
5. **Review gate:** role/visibility transition matrix, anonymous projection leak corpus, attachment metadata, author/reviewer negative access, Studio-natív editorial-decision invariánsok és reviewed/unreviewed webpecsét tamper tesztek.
6. **Connector gate:** OJS és OMP közös contract + támogatott valós verziók E2E, launch replay, scope, retry/idempotency, writeback receipt.
7. **Identity/API gate:** `/api/v1` OpenAPI/schema compatibility, migrations, identity authority/reconciliation, authn/authz tests, native secure token storage.
8. **Platform gate:** a deklarált stable platformok install/open/edit/save/reopen/update smoke-ja. Preview platform hibája nem blokkol, kivéve privacy/data-loss/security regresszió.
9. **Security gate:** CodeQL/SAST, dependency/license/SBOM, secret scan, critical/high triage, parser/security corpus, no-private-fixture log scanner.
10. **Accessibility gate:** kijelölt kritikus user journey-k WCAG 2.2 AA automated + keyboard/screen-reader smoke.
11. **Performance gate:** elfogadott budgetek és 500k szavas synthetic dokumentum; bundle regression budget a jelenlegi kb. 3,76 MB main chunk csökkentésére/korlátozására.
12. **RC evidence gate:** minden fenti workflow ugyanazon exact RC commiton, path filter nélkül fut; az evidence manifest commitot, tool/verziót, artifact hash-t és eredményt rögzít.

## 19. Stabil 1.0 contractok és freeze definíció

### 19.1 Fagyasztandó contractok

- OMI-SPEC-100 portable content grammar szükséges része;
- OMI-SPEC-320 envelope + JSON Schema + compatibility table;
- OMI-SPEC-330 container manifest/path/checksum/security profile;
- OMI-SPEC-160 history exchange boundary, még ha a storage algoritmus belső marad is;
- OMI-SPEC-150 agent/contribution wire subset;
- importer/renderer diagnostics/fidelity/provenance contract;
- publication profile/build manifest/renderer descriptor;
- Publishing System Connector common DTO/profile;
- review projection/visibility/writeback, editorial decision és web-publication assurance contract;
- `/api/v1` public transport és error/idempotency policy;
- platform és persistence portok a core felé.

Nem kell 1.0-ra befagyasztani a teljes aspiratív OMI-SPEC-310 API-t, arbitrary plugin runtime-ot, CRDT/branching historyt vagy minden DTP exporter stabil fidelity ígéretét.

### 19.2 Architecture freeze akkor teljes, ha

1. az összes fenti ADR `Accepted` vagy explicit `Deferred`;
2. a normative schema/container/protocol artifactok release candidateje immutable digesttel elérhető;
3. a dependency boundary lint aktív;
4. az új use-case-ek csak a stabil portokon keresztül érnek adaptert;
5. a kompatibilitási és deprecation policy dokumentált;
6. minden stable/preview/deferred feature mátrixban szerepel;
7. nincs nyitott P0 adatvesztési, anonymity vagy credential blocker.

## 20. Dokumentáció–implementáció eltérések

| Téma | Dokumentáció/spec | Implementáció | Egységesítés |
|---|---|---|---|
| OMI formátum | SPEC-320 0.2.0 envelope/schema | Studio 0.1 URI/version; 0.2 schema fájl üres | OMI schema release pin + codec + explicit pre-stable import/reject |
| Container | governance egyes helyein „not started”; SPEC-330 részben vázlat | működő ZIP manifest/checksum/history/profile/output kód | a bevált implementációból normatív 0.1 container profile és fixture |
| Content model | specifikáció szemantikai modellt céloz | `OmiBlock.content` stringelt Tiptap JSON/legacy text | SPEC-100 grammar freeze + adapter migration |
| Identity | security dokumentáció részben future/Argon2id állapotot ír | identity DB, OIDC/ORCID/admin már létezik; local password scrypt | a működő identity architektúrát dokumentálni, hash policy/versioninget rögzíteni |
| API | SPEC-310 magas szintű | sok működő, de vegyes unversioned route | `/api/v1` additive contract; nem tömeges route rename |
| Review | status matrix elmarad a kódtól | server-side projection, visibility serializer és PKP writeback működik | kódból review contract/fixture; anonymity hardening |
| Release scope | Route A stable/preview mátrix létezik | CI workflow-k részben path-filteresek | exact-RC aggregate evidence workflow |

## 21. Ellenőrzött baseline

Az audit idején:

- Studio unit/pretest suite: **441/441 sikeres**;
- frontend lint és production build: sikeres;
- server Prisma generation, typecheck és build: sikeres;
- publication release tests: **16/16**, direct submission: **15/15**, publication artifact: **13/13**;
- local readiness: **6/6**;
- OMI file-format fixtures: **8/8**; OMI Docusaurus build: sikeres;
- a Studio exact commitján általános CI, CodeQL, desktop/Tauri, Android és promotion workflow zöld volt;
- az OJS és OMP plugin exact commitjain a plugin CI zöld volt.

Korlát: a jelen környezetben PHP/Rust platformtesztek nem futottak lokálisan; ezeknél a repository CI volt a bizonyíték. Az exact Studio commiton a path-filter miatt nem futott minden 1.0-readiness/PKP/iOS workflow. Az OMI website build script nem hívja a `test:file-format` suite-ot, tehát a zöld website CI önmagában nem schema-conformance gate.

## 22. Pinned source references

Az audit reprodukálásához a dokumentum az alábbi immutable commitokra hivatkozik:

- [Open Manuscript Studio commit `eca2cf4`](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/eca2cf45762116e1c00a89b3397840ed89109511)
- [OMI commit `e2f4217`](https://github.com/open-manuscript-initiative/omi/commit/e2f421707f1154c0ed30cb7750e0689a837e9b0a)
- [OMI OJS plugin commit `6c0842f`](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/6c0842fc1ce6c4a1ea75f7b27660af8011be303b)
- [OMI OMP plugin commit `4f7a2c0`](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/4f7a2c0a2f29f68e3ad05ac73ca7652bc6410ac7)

Kiemelt, állításokat közvetlenül alátámasztó források:

- [OMI-SPEC-320 file-format specification](https://github.com/open-manuscript-initiative/omi/blob/e2f421707f1154c0ed30cb7750e0689a837e9b0a/docs/specifications/file-format.md)
- [OMI 0.2 JSON Schema](https://github.com/open-manuscript-initiative/omi/blob/e2f421707f1154c0ed30cb7750e0689a837e9b0a/static/schemas/omi-manuscript-0.2.schema.json)
- [Studio OMI aggregate types](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/eca2cf45762116e1c00a89b3397840ed89109511/src/types/omi.ts)
- [Studio Zustand store](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/eca2cf45762116e1c00a89b3397840ed89109511/src/app/useStudioStore.ts)
- [Studio Tiptap block editor](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/eca2cf45762116e1c00a89b3397840ed89109511/src/components/BlockEditor.tsx)
- [Continuous manuscript projection](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/eca2cf45762116e1c00a89b3397840ed89109511/src/editor/continuousManuscriptDocument.ts)
- [OMI container security parser](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/eca2cf45762116e1c00a89b3397840ed89109511/src/services/omiContainerImport.ts)
- [Revision model](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/eca2cf45762116e1c00a89b3397840ed89109511/src/model/versioning.ts)
- [Anonymous review projection service](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/eca2cf45762116e1c00a89b3397840ed89109511/server/src/services/reviewManuscriptService.ts)
- [Main Prisma schema](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/eca2cf45762116e1c00a89b3397840ed89109511/server/prisma/schema.prisma) és [identity Prisma schema](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/eca2cf45762116e1c00a89b3397840ed89109511/server/prisma/identity/schema.prisma)
- [Studio CI evidence run az auditált commiton](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/35438980348)

## 23. Összegzés

A célarchitektúra a működő implementációt veszi körül stabil határokkal. Nem javasolt a Tiptap, a versioning szemantika, a ZIP biztonsági parser, a publication build, a cloud provider réteg, a Tauri shell vagy a PKP pluginok újraírása. A szükséges mélyebb refaktorok oka konkrét: a portable formátum és a Tiptap összemosása adatvesztési/kompatibilitási kockázat; a store-use-case összekapcsolás tesztelési és platformfüggési probléma; a duplikált identity authority és a kliensvezérelt confidential scope security kockázat; a teljes snapshot history pedig skálázási kockázat.

A helyes út: contractot bevezetni a régi kód elé, ugyanazt a viselkedést conformance fixture-rel lezárni, callsite-onként átállni, majd csak bizonyítottan használaton kívüli vagy hibás utat eltávolítani.

## 24. DNS-hitelesített publikációs hely autoritás — 2026-09-23

Ez az ADR-021 szerinti webes review-assurance határ kiegészítése.

OJS/OMP nélküli folyóirat vagy kiadó egyszer használatos DNS TXT kihívással
igazolhatja a saját domainje feletti rendelkezést. A sikeres ellenőrzés csak
`DOMAIN_ADMIN` szerepet ad; ez szervezeti autoritás, nem peer-review
bizonyíték és nem automatikus szerkesztői jogosultság.

A domain-admin már létező Studio-fiókoknak `EDITOR` vagy
`EDITOR_IN_CHIEF` szerepet adhat. Publisher-verified szerkesztői döntéshez
egyszerre szükséges:

- aktív venue `EDITOR` vagy `EDITOR_IN_CHIEF` szerep;
- a kézirat review-workspace `EDITOR` jogosultsága;
- teljes Studio-natív tudományos lektori forduló;
- a pontos revision ID és manuscript-state digest;
- az assurance-rétegtől független publication-content digest.

A döntés változtathatatlan snapshotként megőrzi a venue, domain, DNS
verification ID/időpont és szerkesztői szerepkör adatait. Új döntés előtt az
elavult DNS-ellenőrzést újra kell validálni; későbbi DNS- vagy
szerepkör-visszavonás nem írja át a történeti provenance-t.


## 2026-10-12 — Az aktuális implementáció egyeztetése

Ez a szakasz felülírja a korábbi keltezett részek aktuális implementációra vonatkozó állításait; a korábbi audit történeti bizonyíték marad. Ellenőrzött Studio main: `6242dbae4e6e7be3f9bff9470f64647554f363d8`; OMI: `bc932272d0cbe18b8e45f758fbdb0d6076344bbf`.

A Studio az OMI-SPEC-320@0.3.0 **Draft** sémát írja és validálja. A schema URI és az omi.version elegendő; az alkalmazás, a konténer és a revision külön verziózott. A korábbi kísérleti 0.2 formátumhoz nem keletkezik új migrációs kötelezettség. Ez nem stabil sémafreeze vagy 1.0 kiadási engedély (ADR-001–003).

Az OMI-SPEC-225 strukturált sourceAttributions kapcsolatokat vezetett be, prov:wasDerivedFrom predikátummal és explicit assertion státusszal. Ezek nem azonosak az idézéssel, technikai importeredettel, licenccel vagy igazolt szerzőséggel. A szemantikus kapcsolat már létezik; a teljes import/export lefedettség még nem (ADR-023).

A [Studio #674 PR](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/674) a blokk és leszármazottai törlésekor egyetlen revision-műveletben rendezi a forráskapcsolatokat. A korábbi history, a bibliográfia és a független kapcsolatok megmaradnak. A történeti revision visszaállítása helyreállítja a forrásgráfot is (ADR-007).

Ugyanez a PR a HTML/JATS exportban source-attribution-not-preserved figyelmeztetést ad minden nem reprezentált kapcsolatnál. A validForExport nem veszteségmentességi igazolás; az OMI megőrzi a teljes gráfot. Nem keletkezik automatikus idézet vagy licencállítás (ADR-008/009/023).

A #674 nyitott javítási javaslat, nem main-garancia. Kötelező teszt: beszúrás → checkpoint → teljes blokkág törlése → checkpoint → mentés/újranyitás → korábbi revision visszaállítása; továbbá export-veszteségjelzés és a forrásdokumentum változatlansága. Csak szintetikus vagy nyilvános fixture használható.

A PR-terv sorrendje: célzott életciklusjavítás (Phase B), exportdiagnosztika (Phase C), baseline-egyeztetés (Phase A), majd a többi törlési/összevonási útvonal, konténeres round-trip, anonimizált projekció és exporter-leképezések bizonyítása RC előtt. Az eredeti A02–A08/B05–B07/C03–C05/E02 kapuk továbbra is érvényesek. A működő szerkesztőt, snapshot historyt és renderereket meg kell tartani; teljes újraírás nem indokolt.


## 2026-10-13 — ODT: előzetes biztonsági és hűségi besorolás

A korábbi #674 forráséletciklus-javítás már main-ban van (`5825c15a1bc3860a3371eaa1c20111bfe4b74ea5`); a korábbi javaslati státusz történeti adat.

Az ODT import/export a Studio #675-ben került main-ba (`5417e19cb26550508b66c780107eea87382b5f2f`). Ez interoperabilitási formátum, nem új OMI-séma vagy tartós munkafájl. Besorolása **Preview / előzetes**; Stable előtt független ODF-validáció, irodai programok közötti kompatibilitás és valós dokumentumos elfogadás szükséges.

A [Studio #678 PR](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/678) két reprodukált hiány javítását javasolja: a ZIP deklarált méretével megkerülhető kvótát és az exportból jelzés nélkül elvesző sourceAttributions kapcsolatokat. A PR nyitott javaslat, nem main-garancia.

A javasolt importhatár: 200 MiB bemeneti csomag, 25 MiB kibontott részenként, 100 MiB összes kibontott adat és 4096 bejegyzés. A tényleges bájtszámlálás megszakítja a kibontást a korlátnál. Fejléc-, határ-, CRC32-, duplikált/veszélyes útvonal- és átfedésellenőrzés védi a parser előtti határt; titkosított, symlinkes, ZIP64 és többkötetes csomag nem támogatott. Az ismételt olvasás gyorsítótárat használ; a CRC integritásvizsgálat, nem hitelességi aláírás (ADR-008/017).

Az exporter kapcsolatanként source-attribution-not-preserved diagnosztikát és látható figyelmeztetést ad. Az OMI megőrzi a forrásgráfot/historyt; nem keletkezik kitalált idézet, licenc vagy szerzőségi bizonyíték (ADR-008/009/023).

Kötelező regresszió: hamis STORE/DEFLATE méret, tényleges kibontási megszakítás, összesített/bejegyzéskvóta, CRC- és fejlécsérülés, duplikált útvonal, csonkolás, szabályos data-descriptor csomag és változatlan OMI melletti forrásveszteség-jelzés. Csak szintetikus vagy nyilvános fixture használható. Az előzetes besorolás nem mentesít a biztonsági kapuk alól (ADR-019).

PR-sorrend: #675 után a célzott #678 javítás, majd független ODF- és irodai kompatibilitási bizonyíték Stable előtt. A schema/API/ContentCodec/natív biztonság/exact-commit RC kapuk megmaradnak; teljes újraírás nem szükséges.


## Architektúrajavítási ellenőrzőpont — 2026-10-15: munkatérmód és passkey

ADR-001/002/005: az egyszerű szerkesztési mód kéziratazonosítóhoz kötött, helyben tárolt Studio-munkatérbeállítás. Új dokumentumban és revision snapshotban nem szerepel `editorMode`; a Studio 0.3 sémájának egyeznie kell az OMI forrásával. A már importált ismeretlen mezők megőrzése továbbra is érvényes: a javítás nem töröl kiterjesztést és nem értelmezi jogosultságként. Másik telepítésre átvitt fájl nem viszi magával a helyi módbeállítást. Az egyszerű vizuális szerkesztő megmarad.

ADR-012/015/016/017: a passkey meglévő helyi accountot hitelesít; nem tudományos identitás és nem publikációs bizonyíték. A klienscontract `/api/v1/auth/passkeys`; a korábbi `/api/auth/passkeys` azonos handlereket és rate limitet használó kompatibilitási adapter. A route kezeli a HTTP-választ és cookie-t, a szolgáltatás a WebAuthn use-case-eket, a repository adapter az identity-adatbázist. Megmarad a lejáró, egyszer használható challenge, az RP/origin/user handle és user verification ellenőrzése. Credential nem kerül OMI-ba.

A támogatás webes originre korlátozott, külön capability adapterrel. Tauri-origin nem hirdeti ezt a folyamatot támogatottnak. A natív támogatás ellenőrzött böngésző–alkalmazás hitelesítési átadást és contractteszteket igényel. A PostgreSQL-migráció, valódi authenticator-regisztráció/belépés/visszavonás, negatív origin/RP/aláírásteszt és natív átadás továbbra is kiadási követelmény; mockolt routeteszt ezt nem igazolja.

A javítás ellenőrzése: dokumentumonkénti módizoláció, változatlan hordozható bájtok és history, sémaegyezés, natív-origin elutasítása és v1/legacy route-egyezés replay-elutasítással. Ez merge és CI előtti javítási terv, nem kész 1.0 freeze.


## Külső szerkesztő és kreditfogyasztó felismerés — 2026-10-18

Az EuroOffice DOCX-dokumentumai elkülönülnek a hordozható OMI-kézirattól. A kanonikus bájtok és revision a Studio tulajdonában vannak, az élő szerkesztési session a külső szerkesztőé. Csak lezáráskori status-2 mentés frissítheti a headet az induló revision ellenőrzésével, adatbázis-sorzár mellett. A status-6 részmentések és az ütköző végleges mentések változtathatatlan helyreállítási pillanatképek. Az ismételt callback nem alkalmazható újra; a késői részmentés nem írhatja felül a frissebb headet. A korábbi head mentése és a callback nyugtája egy tranzakcióban készül. A tulajdonos listázhatja és letöltheti a pillanatképeket; a letöltés nem automatikus visszaállítás.

A bejövő DOCX-nél tényleges streamelt 25 MiB-os korlát, ZIP/OPC-integritás és kötelező XML-részek ellenőrzése szükséges: 25 MiB kibontott részenként, 100 MiB összesen, legfeljebb 4096 elem; ZIP64, titkosítás, symlink, DTD és entity nem támogatott. Ez nem teljes OOXML-sémakonformancia. A callback célja fix HTTPS-origin, redirect tiltott; szolgáltatói URL vagy dokumentumtartalom nem kerül hibalogba.

A klienscontract `/api/v1/eurooffice`, illetve `/api/v1/integrations/transkribus` és `/api/v1/modules/critical-text-edition/transkribus`; a korábbi útvonalak közös handlereket hívó adapterek. A két integráció közös platformtransportot használ, kérésenként kiválasztott szerverrel és tokennel.

A Transkribus-szolgáltatás lejáró grantet ellenőriz, majd beküldés előtt tartós intentet ír: account/workspace/request key, kapcsolat, provider-origin, modell, képdigest, cél, uploaded-image scope, grantazonosító és lejárat. Kép, jelszó, token és felismert szöveg nem része a naplónak. ACCEPTED esetén a process ID megmarad; bizonytalan beküldés UNKNOWN/SUBMITTING állapotból ugyanazzal a kulccsal nem indul újra. Az elfogadott ismétlés meglévő jobot olvas, eltérő payload ütközés. A kliens beküldés előtt menti a kulcsot. Ez nem engedély bizalmas kézirat vagy lektori adat automatikus továbbítására.

Mindkét képesség Preview marad valódi szolgáltatói/platform-elfogadásig. ADR-024/025 egészíti ki az ADR-006/007/008/014/015/016/017 döntéseket. Ez merge, migráció és CI előtti javítási terv, nem kész stabil garancia.


## 2026-10-21 — Federált szerverjegyzék javítása (ADR-026)

A szerverjegyzék külön discovery-authority: nem account-, kézirat-, lektorálási vagy publikációs jogosultságforrás. A DNS a domain feletti rendelkezést igazolja. Az „online” kizárólag friss hitelesített heartbeatet jelent; nem szolgáltatás-egészség, kompatibilitás, kapacitás vagy megbízhatóság igazolása. A böngésző a kiválasztott originre lép; a natív kliens megtartja az origin/token határt. Nincs kézirat- vagy fióktovábbítás és automatikus terheléselosztás.

Új contract: `/api/v1/server-registry`; a régi útvonal azonos handlerre és rate limitre mutató facád. A route → application service → repository, illetve GitHub audit adapter felelősségek különválnak. A nyilvános DNS-érték mellett külön titkos kérelmezői capability szükséges, 24 órás lejárattal. Atomikus PENDING → VERIFYING → ACTIVE állapotátmenet véd; bizonytalan audit esetén nincs automatikus újraküldés. Az aktív regisztrációk megmaradnak, a korábbi függőket újra kell indítani. A tokenrotáció, visszavonás és heartbeat az aktuális állapotot és tokenhash-t is összehasonlítja.

Ez javítási javaslat, nem lezárt 1.0 garancia. Kötelező a negatív és két útvonalas teszt, a tényleges PostgreSQL-migráció és konkurens lifecycle-teszt, valamint kontrollált DNS/GitHub elfogadási és helyreállítási próba. Telepítési sorrend: migráció → API → kliensek/CLI/honlap. Addig Preview. A natív SecureStorage és originhez kötött account/cache ownership külön nyitott feladat.


## 2026-10-22 — Dokumentumszintű importeredet pontosítása (ADR-023)

Ez a pontosítás felülírja a teljes kézirat sajátmű-nyilatkozatának tartalomhoz horgonyzását. Az OMI-SPEC-225@0.2.0 megengedi saját mű importját bibliográfiai forrásmegjelölés nélkül. A szerző kifejezett sajátmű-választása DOCX/ODT/PDF importnál a `https://openmanuscript.org/extensions/manuscript-import-origin/1` dokumentumkiterjesztésben marad meg: `version: 1`, `sourceFormat`, `importedAt`, `assertion: author-declared:self-authored-outside-omi`. Ez önnyilatkozat, nem hivatkozás vagy igazolt szerzőség. Fájlnév, elérési út, URL, accountazonosító, szakasz-, blokk- és horgonyazonosító nem kerül bele. Más importutak objektumonkénti szabályai megmaradnak.

A dokumentum minden része szabadon szerkeszthető, cserélhető, mozgatható és törölhető. A rekord dokumentummetaadat, nem tartalomkapcsolat; az összes importált tartalom cseréje sem hoz létre hibás horgonyt. Történeti importnyilatkozatot rögzít, nem a későbbi módosítások szerzőségét. A munkafájl, a revision snapshot és a history nélküli core-snapshot megőrzi a meglévő névteres kiterjesztésben, sémaverzió-emelés nélkül. A nyilvános publikációs projekció kihagyja a rekordot az eredeti módosítása nélkül; az anonim szerveroldali review-projekció továbbra is allow-list alapján készül, és nem tartalmazza.

Ellenőrzés: saját DOCX/ODT/PDF import, tartalom és címsor törlése/cseréje, mentés–újranyitás, history nélküli core-snapshot round-trip, revision snapshot, nyilvános export és anonim review-szűrés. A meglévő szerkesztő, importparser és history engine megtartandó. Adatbázis-migráció és régi jelölések konverziója nem szükséges. A javítás a Studio PR merge-je és CI-ellenőrzése előtt tervezett állapotú.

## 2026-10-25 — Kiadói profilimport javítása (ADR-009)

A fájl-, URL- és katalógusimport közös, mélyebb contractvalidátoron haladjon át aktiválás előtt: kötelező szabálycsoportok, enumok, véges és korlátos méretek, hivatkozásstílusok, védelmi mezők, csatolt stílus szerkezete és JSON-komplexitás; prototípuskulcsok elutasítandók. Hibás adat nem menthető és nem aktiválható. Mindhárom útvonal a ténylegesen fogadott bájtok SHA-256 értékét rögzíti. Katalógusimportnál ez egyezzen a katalógus digestjével is. A hash tartalomazonosító, nem kiadói személyazonosság-igazolás. Az importált védelmi metaadat nem jogosultsági bizonyíték.

A generikus és bölcsészeti profilok új bibliográfiai/jegyzetalapértékei 0.2.0 verziót kapnak. Az explicit 0.1.0 definíciók megmaradnak; hiányzó verzió nem helyettesíthető csendben újabbal. A meglévő publication-build manifest továbbra is a feloldott profil digestjét őrzi. A renderelési alapértékek változása új profilverziót igényel. Ehhez a javításhoz alkalmazásverzió-emelés és OMI-sémamigráció nem szükséges.

Ellenőrzés: hibás beágyazott bemenetek, checksumeltérés, hibás UTF-8, determinisztikus bájthash, régi/új profilfeloldás, meglévő publication-build és renderer tesztek. Ez az alpha profilmodell alkalmazási contractja, nem új befagyasztott OMI-séma. A streamelt hálózati méretkorlátok és a független kiadói aláírás további stabilizálási feladatok. A checkpoint a Studio PR merge-je és CI-je előtt tervezett állapotú.
