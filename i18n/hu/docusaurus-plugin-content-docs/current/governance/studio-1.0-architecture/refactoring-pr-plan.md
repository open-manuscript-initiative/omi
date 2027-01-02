---
title: Open Manuscript Studio 1.0 — Refaktorálási és PR-terv
sidebar_label: Refaktorálási és PR-terv
description: Függőségtudatos, kis és visszagörgethető pull requestekre bontott terv a Studio 1.0 stabilizálásához.
---

# OMI Studio 1.0 Refactoring and PR Plan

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

Az 54 tervezett egység változatlan: a hitelesítés B10/D01 és biztonsági bizonyíték, a munkamenet az ADR-030 perzisztencia és D01, a connectorbeállítás/csomag C06–C09/D08 és E02–E05 körébe tartozik. Először a két adatbázismentést és ellenőrzött migrációt kell igazolni; az élő/szolgáltatói próbák nem jelölhetők késznek.

## Személyes GitHub-identitás, izolált munkaterület és dokumentációkiadás — 2026. december 29.

**ADR-012/015/016/017/042 — személyes GitHub-bejelentkezés.** A [Studio #1669](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9334be11d077bd9348cb8f38a0654c588e8a142d) opcionális, külön GitHub.com OAuth Appot vezet be. Az Identity adatbázis az új `GITHUB` identitás hiteles forrása (additív enum-migráció); a kulcs a numerikus szolgáltatói felhasználóazonosító, nem a változó név vagy e-mail. Új fiókhoz igazolt elsődleges e-mail kell; meglévő fiókkal való egyezéskor hitelesített, explicit összekapcsolás szükséges. A szerver rögzített szolgáltatói végpontokat, `user:email` hatókört, PKCE S256-ot, tízperces egyszer használható állapotot, böngészős kötősütit vagy kétperces, alkalmazásbizonyítékhoz kötött natív jegyet, összekapcsoláskor az eredeti munkamenetet használja. A hozzáférési token eldobandó. A bejelentkezés nem ad intézményi, bírálati, szerzőségi vagy repository-jogosultságot. A [Studio #1670 javasolt javítása](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1670) hozzáadja a `/api/v1/auth/github/start` és `/api/v1/auth/github/native/exchange` útvonalakat közös régi kezelőkkel, állapottal és kvótával. A meglévő `/api/auth/github/callback` regisztráció érvényes marad; beállított v1 callback is használható. A #1669 Identity-migrációja az API, az API pedig az új kliens előtt telepítendő. A szolgáltató előléptetéséhez valódi OAuth-hozzájárulás, webes/natív visszatérés, leválasztás és PostgreSQL-bizonyíték szükséges. Hitelesítési adat nem kerül a kéziratba vagy hordozható állapotba.

**ADR-016/017/019/043 — izolált fejlesztői munkaterület (Preview).** A [Studio #1666](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43eac98ac3cfdc49670af9bb1f2349c5ab32ef0) ellenőrzött offline, csak forrásból álló npm-függőségeket, eldobható feladatokat és deklaratív v1 bővítményleírókat (tetszőleges szerkesztőplugin, telepítési hook és hálózat nélkül), valamint veszteséges Jupyter format-4 importot/exportot és korlátozott Python-kernelfuttatást ad. Saját SSH-alagúton csak kiválasztott forrás kerülhet a megbízható távoli munkaállomásra explicit előnézeti feladatokhoz, egyszeri parancsokhoz, pillanatképekhez, notebookokhoz és diagnosztikához. SSH-módban tiltott a publikálható eredmény futtatása, LaTeX-fordítás és állapottartó terminál/hibakereső; a Studio szerver nem távoli futtatási jogosultságforrás. SSH-hitelesítő adatot a Studio nem tárol. A [Studio #1667](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/fa0a79f918e695d29b37fe826e45bd19378ef056) és [Studio #1668](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/39823fac6c62a5309c69a1a37ffeef04ffeaca0c) helyi állapottartó PTY- és Python DAP-munkameneteket ad külön, rögzített image-azonosítójú, hálózat nélküli, nem root konténerekben, host-csatolás és visszaírás nélkül. Típusonként két munkamenet, 20 perc tétlenség, négy óra teljes idő és 90 másodperc kapcsolatvesztés utáni törlés. A kimenet előnézet, nem hiteles kutatási bizonyíték. A böngészős worker korlátai és az egyszeri feladatok külön keretei változatlanok. A valódi konténerizoláció és eszközátvétel elkülönül az egységtesztektől. Ez nem SPEC-311 szerverfuttatás vagy ADR-020 általános pluginrendszer.

**ADR-004/008/017/019/023/042 — ellenőrzött dokumentációcsere (Preview).** A [Studio #1666](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43eac98ac3cfdc49670af9bb1f2349c5ab32ef0) egyedi OMI blokkazonosítóval és inline-tartalmi SHA-256-tal köt natív bekezdést a forrás hashéhez a meglévő rejtett projektmanifestben. Az `omi-native-documentation/1` korlátozott, kiválasztott formázott inline vetület az `omi-manuscript-paragraphs.json` fájlban; nem kanonikus AST, teljes kézirat vagy helyreállítási archívum. Elavult, hiányzó vagy többértelmű kötés új ellenőrzést kíván, a szerző szerkesztését nem tiltja. Az opcionális GitHub-kiadás külön ideiglenes PAT-ot, pontos fájlellenőrzést, önálló gyökércommit/fa visszaellenőrzését, piszkozatot, majd külön tag- és publikálási jóváhagyást használ; ág nem módosul, felülírás nincs. Natív bekezdéscsomag csak privát repositoryba kerülhet, már a piszkozat előkészítésekor elhagyja az eszközt. Hibánál részleges távoli objektumok maradhatnak, újrapróbálás előtt ellenőrizendők. A javasolt javítás minden új pillanatképnél törli a célt, hitelesítőt és távoli jóváhagyást, megszakítja az előző kérést. Az új, ismétlés nélküli dokumentációs böngészőpróba a meglévő kötelező editor regressziós job része, nem új E02 munkafolyamat vagy kézi kapu. A stabil 1.0.0 átvétele a kiadott commitra vonatkozik; a későbbi főági képességek stabil átvétele ebből nem következik. A core/container verziók, PKP connector szerződések és meglévő kiadási kapuk változatlanok.

A Studio kísérő javítását a HTTP- és ismétlés nélküli böngészős regressziók után kell beolvasztani. Telepítési sorrend: meglévő Identity-migráció, API, kliens; mindkét callback-konfiguráció, útvonalak közti visszajátszás, fiókütközés és natív bizonyíték próbája. A valódi Docker-munkafolyamatban PTY/DAP watchdog-takarítás, SSH-tiltások, notebook/feladat izoláció ellenőrzendő. Az új pillanatkép jóváhagyásának törlését és privát csomag korlátozását a meglévő editor kapuban kell vizsgálni. A baseline a kísérő megvalósítás CI-ja után egyesítendő; Preview előléptetés vagy jelölthöz kötött bizonyíték elengedése nélkül.

## LaTeX-jegyzetek kompatibilitása, exportellenőrzés és kiadási bizonyíték — 2026. december 27.

**ADR-001/004/005/006/008 — mentett Preview mezők.** [Studio #1644](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9a130aec4c4c619aa8949dc21c180ce33b7bedd9), [#1645](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f890ed5653182b758ed1749610701e8f534280e3), [#1650](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/de3a741b62b933740797c6422c70428bd13e9725) explicit és beágyazott lábjegyzetszámozást, jegyzetbeli képlet- és hivatkozáskötéseket, bibliográfiai forrástulajdonlást és csoportos hivatkozásokat vezet be. A bájtra változatlan 1. profil mellett külön kísérleti [2. kompatibilitási profil](https://openmanuscript.org/schemas/studio-latex-authoring-2.schema.json) jelenik meg. A Draft 0.3 annotáció nemnegatív, literális `noteExplicitNumber` értéket fogad el (maximum 2147483647), az egyedi jellel kölcsönösen kizáró módon. Az ismert mezők ellenőrzése a jelenlegi és megőrzött állapotokra, a formázott jegyzettartalomra is kiterjed; a hiányzó és elavult kötéseket kézi javításra meg kell őrizni. A beágyazott jegyzet a befogadó annotációhoz tartozik. A forrásszándék leíró adat, nem identitásigazolás vagy új kanonikus AST. A szerző teljes szerkesztési lehetősége megmarad.

**ADR-006/008/009 — export előtti ellenőrzés.** Az alkalmazás exportmunkamenete felel a LaTeX-lefedettség ellenőrzéséért és a pontosan rögzített forrásállapotra vonatkozó elfogadásért. Ismert célformátumnál a rá vonatkozó figyelmeztetések érvényesek; meg nem adott célnál minden érintett figyelmeztetés megjelenik. A felület bemutatja az eredményt és döntést kér; megváltozott forrás vagy elutasítás megszakítja az előkészítést. Az általános exportjelentés figyelmeztetési kódokat és eredményt tárol privát fájlnevek vagy TeX-részletek nélkül. Nincs automatikus fordítás, publikációs jogosultságátadás vagy új kiadási kapu.

**ADR-019/043 — bizonyíték.** [RC15](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d4ede032105c1d35ba26713f304e474b64576296) normál kiadási bizonyítéka rendelkezésre áll, azonban a [Readiness futás](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52001377870) szigorú átvételi lépése kimaradt. A pontos jelölt teljes E02 átvétele és kézi Go/No-Go döntése nem igazolt; a terjesztési csatornák elérhetősége és az opcionális valódi Docker-próba külön bizonyíték. A hét kötelező munkafolyamat és 15 kézi kapu változatlan. Későbbi főági futás nem rendelhető az RC15-höz. Nincs core/container verzióemelés, adatbázis-migráció, API-v1 vagy PKP connector változás.

## Kapcsolt LaTeX-szerkesztés és a privát archívum határa — 2026. december 26.

**ADR-001/004/005/006/008 — Preview szerkesztés, nem új dokumentumhatóság.** [Studio #1638](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0aef9cbc1fae93fd70dcb9f488f0069f495dc5db), [#1639](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f25a5d6d422236996760287cb8be0c6fe99e0824), [#1642](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0be24cff6e83b342656db00f180a791edd20b57c) kapcsolt LaTeX-blokkszerkesztést, statikus makróértelmezést, natív lábjegyzeteket, többfájlos forrásokat, ellenőrzött visszaírást és bináris mellékleteket (PDF-ábrákat is) ad hozzá. Az átmeneti szerkesztői kódolás a forrást kiadásból kizárt kódblokkokban, az `omiLatexMap` (1-es és 2-es változat) és `omiLatexAssets` (eredeti/csere bájtok, hash) JSON-szövegekben, valamint az `omiInlineMath` jelölésben őrzi. Külön kísérleti 1-es kompatibilitási profil ([séma](https://openmanuscript.org/schemas/studio-latex-authoring-1.schema.json), [szintetikus példa](https://openmanuscript.org/examples/studio-latex-authoring/1.json)) írja le az ismert dekódolt mezőket; ez nem a kanonikus OMI AST. Alak- és méretellenőrzés az aktuális és megőrzött revíziókon. Az elavult vagy hiányzó kapcsolat nem érvényteleníti a szerkeszthető kéziratot; automatikus visszaírás csak az aktuális forráson ellenőrzött újrajátszással történhet. Az ismeretlen jövőbeli térképverzió méretkorláton belül átlátszatlanul megőrzendő. Útvonal-, méret-, hash-, ütközés- és hivatkozásellenőrzés a visszaolvasás/export előtt. A szerző továbbra is szabadon szerkesztheti a kéziratot és a forrást; a sikertelen regenerálás diagnosztika, nem szerkesztési zárolás. Nyitott marad a veszteségjelentés, a kanonikus ContentCodec, az interoperábilis melléklettárolás és a független körútbizonyíték. Nincs OMI-SPEC-320-, core/container-verzióváltás vagy adatbázismigráció.

**ADR-006/008/009/017/042 — privát átadás.** A külön kérhető `% OMI-ARCHIVE/1` `.omi.tex` burkoló a látható forrás mögé ágyazza a teljes, titkosítatlan OMI ZIP-et, külön SHA-256 kötésekkel és bájthosszal. Privát helyreállítási állomány; nem publikációs formátum, új hatósági container vagy fordítóbemenet. Változatlan archívum helyreállítása ellenőrzött natív importtal; külső szerkesztés csak megfelelő aktuális alap mellett, felülvizsgálva. A teljes mentés és az eredeti/frissített kapcsolt forrás exportja `PRIVATE-` fájlnévvel és kifejezett figyelmeztetéssel történik; a privát metaadat és a nem publikálandó melléklet akkor sem kerül nyilvános vetületbe, ha a kódblokkot láthatóvá teszik. A privát burkoló tartalmát/jelölését és a `.omi.tex` kiterjesztést a generikus forrásátadás és helyi fordító/LSP utasítsa vissza, átnevezés esetén is. A szokásos `.omi` mentés GitHub-átadása továbbra is csak privát tárba engedélyezett. A szokásos LaTeX-forrás és a látható ábrák csomagja külön kezelendő; publikálás előtt hűségvizsgálat szükséges.

**ADR-016/017/019/043 — helyi adapter bővítése.** [Studio #1634](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43ec723089beb009dffff6bf5c9f317bfdfcab1) / [#1636](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ecd35173323641c33ee6c10f1e7412bc5fb6ef0a) kifejezett importkérés-követést ad hozzá 19 módban. A párosított képfájl külön indítható pdfLaTeX, XeLaTeX és LuaLaTeX fordítást és kiválasztott makrómegfigyelést kínál. Változatlan a képfájl-azonosító, az origin- és munkamenetkulcs-ellenőrzés, a friss nem root, hálózat nélküli container, a kvóták és a hostcsatolás tilalma. A LuaLaTeX a vendégben Lua-kódot is futtathat, a shell-escape tiltása önmagában nem sandbox. Csak rögzített motorok. Megmarad a 6 MiB kérés, 256 fájl, 256 KiB/forrás, 4 MiB összes forrás, 30 s futtatás/megfigyelés és 45 s elemzés/fordítás; csak a `latex` művelet válaszkerete 9 MiB, benne legfeljebb 6 MiB PDF és 10 000 forráspozíció, valamint legfeljebb 32 kijelölt melléklet / 3 MiB. Más válaszok 512 KiB-osak. A mérések tanácsadó pillanatképek, felülvizsgálatot igényelnek; a fordítás kifejezett művelet. A helyi PDF előnézet, nem hitelesített kiadási build, PDF/X-bizonyíték vagy PKP-átadási jog. Nincs API-v1-, identitás/lektorálási vagy connectorváltozás.

A profil/séma PR-t a Studio bájtrögzítése előtt kell beolvasztani. Az összesített Build és valamennyi kiadási kapu megmarad. Kötelező az alakellenőrzés és a negatív adatvédelmi teszt; előléptetés előtt külön mindhárom valós Docker-motor, hibás melléklet/válasz és célplatformos párosítás elfogadási vizsgálata szükséges.

## Párosított helyi eszközkészlet, futtatókörnyezet-azonosítás és kiadási bizonyíték — 2026. december 25.

1. **ADR-043/016/017:** [Studio #1628](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5aa718e9b30855df33336cf99ffb681bceceffaa)–[Studio #1632](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/59c7f6714328f6bef56911bf5d6dc451ba64aeac) választható helyi Preview képességek összehangolása. CI után egyesítendő [Studio #1633](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1633) ([javasolt commit](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/3baf232c63e7a0766e226e94de7e851f8ee1f39e)). A helyi image-azonosítót hídmunkamenetenként rögzíteni kell, elutasítani az eltérő/hiányzó válaszazonosságot, az azonosítót a meglévő futási rekordba menteni, megtartani a régi rekordokat és a szerző szerkesztési jogát. Tesztelendő a címkecsere, hiányzó image, vendégazonosító-hamisítás, a régi párosítás/rekord, a böngészős futtatók függetlensége, megszakítás, kijelölt források és elavult szerkesztés elutasítása.

2. **ADR-019:** maradjon a kötelező Build összesítés és az új Java/.NET stdio lépés; külön kell valódi Docker smoke tesztet futtatni egyetlen rögzített image-azonosítóval, valamint dokumentálni a natív/böngészős párosítást, izolációt, erőforráskorlátokat és hibából helyreállást a Stable minősítés előtt. Nincs új kötelező workflow-osztály vagy meglévő kapu gyengítése.

3. **ADR-042:** maradjon a rögzített API-n átmeneti felhasználói tokennel végzett, csak olvasható előzmény/ágtávolság-lekérdezés. Megőrzendő a kifejezett forráscsere és jogosultsági határ.

## Privát ellenőrzési forrás cseréje és független publikációs diagnosztika – 2026. december 24.

1. **ADR-008/009/022/036:** [Studio #1621](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e41acaa468a739c4f8835bbe1af8d3a658113622) / [Studio #1626](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/bfc24f70d58cdedc834431e46c689dd80436f7cb) maradjon külön, kifejezett privát mentés, kiválasztás vagy jóváhagyás előfeltétele és nyilvános repositoryba/szolgáltatóhoz átvitel nélkül. Tesztelendő a forrás/lenyomat korlátja, figyelmeztetés/megszakítás, célhelyvédő és elavult kötött forrás elutasítása. Kódfuttatási visszaépítés ugyanarra a kötésre és rögzített időre korlátozandó.

2. **ADR-019/021/022/036:** megőrzendő a korábbi/aktuális/kizárólag forrásra vonatkozó független ellenőrzés ([OMI #431](https://github.com/open-manuscript-initiative/omi/commit/dda455ac4b458da4d972cd87f81e1d40eab3ec9d), [OMI #432](https://github.com/open-manuscript-initiative/omi/commit/f3ff265f1bb2b0b19d99a3376944e1c71d2fd65b), [OMI #433](https://github.com/open-manuscript-initiative/omi/commit/25156081c2d2fd2ee85f19b76637d0a3b82a457d), [OMI #434](https://github.com/open-manuscript-initiative/omi/commit/740ce88335ac8112f773bab5b6bc93cb14d5099d)); [Studio #1620](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6548b089f33e8c806d523d24c43de899c6c0934f) csak új szerkeszthető kiválasztást nyithat meg törölt gráfcímke-engedéllyel. [Studio #1624](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/83c04321c6578cf9cdb121b08c056bdc8e86bd0c) / [OMI #435](https://github.com/open-manuscript-initiative/omi/commit/acb524b3f5eba7b0182c09f364a7f0290e494726), [Studio #1625](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5612cca0bab75bd4ff564954d28fc269b2b84a46) / [OMI #436](https://github.com/open-manuscript-initiative/omi/commit/8f0c7c93096c6fb3723291213bf37cd03abe0a1f), [Studio #1627](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/92eeef8ddafd6ec5cff397026ddac510c88e465b) / [OMI #439](https://github.com/open-manuscript-initiative/omi/commit/6abb472bf2be7408a66bdd999103fca43bbe4b49) diagnosztikaként tesztelendő, jóváhagyás nem öröklődik; minden forrásváltozásnál, a kihagyott adatnál is, új pontos forrás/döntés/kimenet felülvizsgálat szükséges.

3. **ADR-019/021:** a meglévő OMI viszontellenőrző workflow-ban a sorátrendezési tesztfájl pontos bájtegyezése és a tényleges Studio/OMI összevetés `OMI_COMPARE_ROW_ORDER=1` beállítással szükséges. Mindkét revízió rögzítendő, kimaradt próba nem siker, a 63 próba és a sorátrendezési megfigyelés külön marad. A meglévő E02 és éles/platformátvételi követelmények megmaradnak.

Nem változik az OMI mag/konténer vagy kutatási projektboríték verziója, a Tiptap-határ, az alkalmazásállapot tulajdonjoga, az API-v1, az identitási/felülvizsgálati jogosultság, az adatbázis, a PKP-connector szerződése vagy az E02 kötelező kiadási kapuja. A nyilvános vetület kísérleti marad; a nyilvános tárhely, hozzáférés-vezérlés, visszavonás, független szolgáltatói és fizikai platformátvétel nyitott.

## Nyilvános eredménydiagnosztika, mentőmásolat és platform/compute bizonyíték – 2026. december 23.

1. **ADR-008/019/022/036:** CI után a [Studio #1617](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1617) és a független CLI-javítás együttes bevezetése. Maradjon a pontos forrás/döntés/kimenet jóváhagyása, a diagramtípus/oszlop-kompatibilitás és azonos szintetikus kulcsos esetek (beszúrás/törlés, relatív sorrend, numerikus token, típus). [Studio #1605](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/54a77b1c7549d5937ae2bd68a6f98365bf42189e), [Studio #1606](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e44ae26ac8594aebcfb427daed8d7e5809f56924), [OMI #425](https://github.com/open-manuscript-initiative/omi/commit/030252b4198ea630ca09c0a2314e133d591c88eb) kísérleti; [Studio #1607](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/921973edb82098148862ce63d223d8919042e9d8), [Studio #1610](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e9f70f0e509b123ad73b40729f550c67d45aa7ac), [Studio #1612](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c0d0aca0cdbbe689b1d9ee3453e3653a44de4430) szerkeszthető kiválasztás/előnézet, nem nyilvános tárhely vagy jogosultság.

2. **ADR-006/013/036:** [Studio #1613](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/138a5e103be1d095f6cb87744b72f79a0eea819e) / [Studio #1615](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/68a67fcc9760fdd3bb0de1f240dbf58e7ab3e537) külön ellenőrzött újfájl-mentést ad böngészőben/asztali gépen. Tesztelendő a pontos igazolás, hibás másolat, felülírás tiltása, megszakítás, hely/tartósság figyelmeztetés és nem támogatott fájlrendszer; mobil/szolgáltató/fizikai eszköz kapui megmaradnak.

3. **ADR-016/019 (D05):** [Studio #1614](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0c62b6b276891d1bc95753cabd7f529b0e621162) emulált WebKit PR/main smoke és aláírt IPA előtti pontos commit natív szimulátorbuild. A tényleges required-check beállítás ellenőrzése; régi kötelező check cseréje csak ha jelen van, az új ellenőrzése után. Natív/fizikai átvétel és E02 külön.

4. **ADR-039/019:** [Studio #1616](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/dd173b01d66d6cfe39ae6f422850abfd2a00ec16) lezárja az azonosított szigorú, korlátozott kérés/rekord-olvasási útvonalakat a régi szerződés, jogosultság és közvetlen payload megváltoztatása nélkül. Független interoperabilitás és fennmaradó REQ-OCI hatókör ellenőrzése a minősítés előtt.

E checkpoint nem változtatja meg az OMI mag/konténer vagy kutatási projektboríték verzióját, a Tiptap-határt, az alkalmazásállapot tulajdonjogát, az API-v1-et, az adatbázist, a PKP-connector szerződését és az E02 kötelező kapuit; Stable-minősítést sem jelent.

## Kapcsolt kutatási gráfok és publikációs vetületek – 2026. december 22.

1. **ADR-005/006/008/013/036:** a gráffelülvizsgálat, 0.1.0 checkpoint és helyi automentés ([Studio graph review](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/32a30d18417408a3cac2c57ccf9b9ddb329cbd90), [checkpoint](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/184e2fabcd19e827056f54133e0b6e4225ae5de5), [autosave](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7e19e75b50d5bcc076a148707b4409e2f16fd052)) után a [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) CI-jét követően merge-elhető. Különüljön el a régi formátum kifejezett importja a kanonikus kapcsolt olvasástól/írástól. Tesztelendő a hibás fájl írás előtti elutasítása, az eredeti és a helyi módosítás megőrzése, leválasztás, eltérő összevetés/hatókör/mód, lejárat, ütköző automentés és elavult frissítés. Maradjon az immutábilis sémarögzítés, a Studio és az OMI offline olvasó pontos három bemenettel végzett keresztellenőrzése, a kifejezett alkalmazás.
2. **ADR-006/013/019/036:** a [readback](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f87112317400b19bef849db7e5939ff01214552f) ellenőrzése eltérő bájtokkal, hibás írással, külön eredeti alapján végzett helyreállítással. Külön helyi mentés, fájlbizonylat és szolgáltatói változatigazolás; böngészős/natív, archívum- és szolgáltatói elfogadás külön.
3. **ADR-008/009/017/019/021/022/036:** a [Studio #1601](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1729138333566a06146d439180ebd09cf0796353), [OMI #421](https://github.com/open-manuscript-initiative/omi/commit/996ffffa4cfd13101a9afa6a508d2f2f12ae63d0) és [OMI #422](https://github.com/open-manuscript-initiative/omi/commit/ff4a8cd2c453963557ce81a54cdeb7e7d1fcff8f) profiljainak független forrás/döntés/kimenet összevetése, jogosulatlan plusz mezők, elavult állapot, méret/azonosítókorlátok és natív célfájl ellenőrzése. A privát bizonyíték külön, kifejezett mentés; az eredménytábla ideiglenes. Tárhely, index, hozzáférés, frissítés és visszavonás önálló döntés a szabványosítás előtt. A szerzői szerkeszthetőség marad.
4. **ADR-019:** a [SPEC observation workflow](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/204fe28b3c59f4ec3306cb6a3c2e4cfcea6d4ea1) és a szintetikus referenciatesztek további, elkülönített bizonyítékok; a kiadásjelölt kötelező kapuinak köre és pontos commitkötése változatlan.

## Mechanikai kompatibilitás, projektműveletek és Open Compute – 2026. december 21.

1. **ADR-008/022/036:** a [Studio #1590](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c10baa761c27b2e071c4d84434080a1c42ae47e4) beolvasztása sikeres CI után; klasszikus v1 körút, vegyes v2 projekt, korábbi téves v1 mentés átvezetése és eredeti bájtjainak mentése, ismeretlen verzió, hibás célazonosító, sikertelen tárolás/kijelölés, egyéb erőforrások megőrzése. A tehereset-import és a projekt visszaállítása külön művelet.
2. **ADR-036/019:** [SPEC-360/350 Draft 0.3.0](https://github.com/open-manuscript-initiative/omi/commit/4a648541679354b0a5a2eee377b8dc7cd20a1f44) REQ-PRJ-025–027 és REQ-CON-039–041 szerinti tesztek hatókörének, verziójának, műveletének és futtatási helyének rögzítése. Az [izolált Nextcloud](https://github.com/open-manuscript-initiative/omi/commit/26a6bbacb571f26ba1e986640bd6bb9d1dc37f62) bizonyítéka külön kezelendő az üzemi fiókoktól, direkt átvitel és Studio-archívum még átvételre vár.
3. **ADR-039/017/043/019:** a [SPEC-311 0.1.0 Draft](https://github.com/open-manuscript-initiative/omi/commit/33f5855637a1f5e546b092d088298b3538dabd2d) követelményeinek profil szerinti ellenőrzése, szigorú JSON/UTF-8 (032–033), jogosultság, időkorlát, újrajátszás, eredményazonosság, logikai törlés, terhelés és tényleges izoláció. Nincs automatikus másik feldolgozó, bizalmas adat vagy új kötelező E02-vizsgálat.

Állapot: javasolt javítás; a célzott unit- és típusellenőrzés sikeres, a böngészős CI és üzemi/eszközös átvétel külön szükséges.

## V3 képprofil, helyi HTR és kiadási átadás — 2026-12-17

1. **A02–A06, B01/B05, C14 / ADR-040:** a [v3](/schemas/studio-image-authoring-3.schema.json) regisztrálása; a v1/v2 változatlan megtartása; a kanonikus commit rögzítése ([OMI #385](https://github.com/open-manuscript-initiative/omi/commit/399018ab2f7d42d2aa43c12c9d6e666aac6021c8) · [Studio #1542](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9e88a201160cf39eabe673211421e367dec2e485)). Maradjanak a vegyes verziójú történet, az ismeretlen profil elutasítása, az eszköz/geometria, a semleges visszaállítás és a raszteres tónus/vektorizálás tesztjei. Nincs konténerváltozás.
2. **ADR-008/013/022/036:** dokumentálni kell a v6/v7 helyi projektet és az önálló HTR-modellfájl/tár szabályait ([Studio #1543](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c23be9207b9af202dd8cbaa6884df9e542240e27) · [#1545](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7de7b092cc170255bf73cdd649052f38a1dbd32b) · [#1556](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/464f8007f944fe37a076adc7d7db7789d042cd0a)). Magánjellegű eszköz, kifejezett megőrzés, forrástörlési és modellátviteli figyelmeztetés, elkülönítés és párhuzamos mentés ellenőrzése. A SPEC-360 integráció előtt projektbeli tulajdonlás, újrahasználat, megőrzés, migráció és független pontosságmérés felülvizsgálata szükséges. Nincs automatikus formátummigráció vagy új kötelező 1.0-kapu.
3. **E02 / ADR-019:** [Studio #1559](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/06506176da2120b10dd2ac807df8740ff5d3b9a9): a demó job helyett a proxy job kötelező. Marad mind a hét osztály és minden más kötelező job/archívum; pontos jelölti bizonyíték, külön üzemi migráció/visszaállítás és WebSocket-átvétel.
4. **ADR-016/019:** [Studio #1554](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f339663210fa441539e39c16c2de29011d3ebdb1): a Play-átadás pontosítása. Marad az aláírt build és minden E02-követelmény; külön igazolás a sávfrissítésről, beküldésről és elérhetőségről. A CI-siker nem készülék- vagy áruházi átvételi igazolás.

## Szkennelési képprofil v2 és nyomdai kiadási bizonyíték — 2026-12-16

1. **A02–A06, B01/B05, C14:** a [v2 képprofil](/schemas/studio-image-authoring-2.schema.json) regisztrálása; a v1 megtartása változatlanul; mindkét séma pontos bájtjainak rögzítése a Studióban. Pozitív és negatív sématesztek, a meglévő geometriai, fájl-, vegyes előzmény- és nyilvános kimeneti ellenőrzések megtartása. Ismeretlen verzió elutasítása bemenetmódosítás nélkül. Nincs automatikus migráció vagy konténerváltozás.
2. **E02 / ADR-019:** mind a hét kötelező workflow marad, köztük a `press-production.yml` és a hosszú lapszám átadási archívuma. A szigorú, tényleges SVG/PDF-diagnosztika önálló `press-vector-fidelity.yml` workflow-ba kerül; nem E02-feltétel. Hűségi állítás előtt az archivált jelentést és PDF-ek kivonatát a vizsgált commithoz kell kötni. A pontosítás nem ad hozzá és nem vesz el kötelező kaput, nem emel támogatási besorolást.

## Szerkeszthető képek, JATS-átadás és PDF-bizonyítékok — 2026-12-15

1. **A02–A06, B01/B05, C14:** a rögzített képséma fordítása; az eredeti, a származék, a vektorizálás, az előzmény, az ismeretlen adatok elutasítása és a nyilvános kimenet ellenőrzése.
2. **C03–C11, C14, E01/E04:** azonos szabályok és minták rögzítése mindhárom fogyasztónál. Azonos védelem mindkét API-útvonalon; tesztelendő a régi raszteres partner, a célváltás, a kivonatok sorrendje és az eltérő OMP-készlet.
3. **E02:** a munkafolyamat bizonyító erejének határát fel kell tüntetni. A szigorú PDF-mérés külön, a vizsgált verzióval együtt archiválandó. Nincs új kötelező kapu vagy támogatási besorolás.

## Külső PDF-feldolgozás és publikációs bizonyítékok — 2026-12-14

[ADR-039](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/47f30412f50c2707b8fb4ec91c49f04b6ae64004/docs/architecture/adr-039-open-compute.md) (javaslat; kísérleti szolgáltatók) · OMI-SPEC-311: Reserved / Exploratory · OMI-SPEC-230 `0.4.0` Draft · OMI-SPEC-240 `0.4.0` Draft

- C03–C05: a v1 sémákat vessük össze a tényleges elutasításokkal. Tesztelendő a letiltott személyes hozzáférés, a tagságváltás, a téves lenyomat, az elavult szerverválasztás és a visszavonás újraindítás után és eszközön is. Bizonytalan POST automatikusan nem ismételhető.
- C06–C09/D08: ellenőrizzük különböző cikkek azonos nevű ábráit, a mellékletek sorrendcseréjét és a részleges átadást. A visszaigazolt, bizonytalan és meg nem kísérelt kimeneteket külön őrizzük meg. Ismétlés előtt ellenőrizzük a célt.
- E02: kimenetenként rögzítsük a PDF lenyomatát, a vizsgálati tervet, a fizikai oldalt, külön a DOI-feliratot és a hivatkozás célját. Ez kiegészítő ellenőrzés. Marad a nyolc kötelező PKP-eredmény az archívumokkal és a 15 kézi feltétel.

## Feldolgozási engedélyek, olvasói export és Windows-telepítés — 2026-12-13

**A09, C03–C05.** A szerver az új és a korábbi útvonalakat is szolgálja ki a kliensek v1-re állítása előtt. Az OpenAPI-leírást a futásidejű sémákkal kell összevetni. Mindkét címen tesztelendők az azonos engedélyek és a kérés törzsének feldolgozása előtti tiltás. A validátor mindkét POST útvonala feldolgozásnak számít, a szabályokat lekérdező GET vezérlőforgalom. A korábbi egyetlen GET-et rögzítő mérés olvasható marad, a kétszeres lekérdezés nem fogadható el. A végleges fájl ellenőrzéséhez külön minősíteni kell a licencelt motort és a profilokat.

**B07, D02–D05.** A [közös kézirat olvasójában](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5fecb6d297747f8da34b2cd6040bd52a77a7e38b) egy másik szerző módosítson a rögzítés és a letöltés között, majd ellenőrizni kell az új exportot. Az [offline újraindítás](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/8ef4963c9762ab40f7139e9f9a19aa772cc8454a) próbája minden támogatott böngészőben térjen ki a hiányzó vagy sérült programra, a többi útvonal érintetlenségére és a fájl kézi újranyitására. Meg kell tartani a Windows-frissítési mátrixot, a telepített WebView2 és a Program Files jogosultságainak vizsgálatát.

**E02.** A Windows-eredmények ugyanahhoz a kiadásjelölthöz tartozzanak. A közös szerkesztési kísérlet kiegészítő bizonyíték. Továbbra is nyolc kötelező PKP-eredmény és a hozzájuk tartozó csomagok, valamint 15 kézi ellenőrzés szükséges.

## Helyi kiadványfeldolgozás és OJS-átadás — 2026-12-12

A meglévő renderelő- és natívadapter-feladatokhoz tartozzon a platformonkénti indítás és leállítás, a megszakított telepítés és a kifejezett helyreállítás, valamint a helyi megszakítás szerveres újraküldés nélkül. Maradjanak CI-ben a laponkénti keret és a pontos bájtegyezés tesztjei; hosszú lapszámon külön mérendő a memória és a teljes feldolgozási idő.

A C06–C09/D08 feladatban külön vizsgálandó a teljes lapszám és a cikk célpontja, a telepítés és a hatókör változása, a részleges eredmények és a képek visszaolvasása vagy cseréje. Az elfogadás adja meg a pontos Studio-, plugin- és PKP-verziót. Az E02 továbbra is nyolc PKP-eredményt és csomagot, valamint 15 kézi kaput ír elő. A jelöltcsomag és a mesterséges teszt ezeket nem váltja ki, és önmagában nem hoz létre új kötelező kaput.

[Munkaállomás](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e2bdf6f9461887c14fced8f7a843313a0fee6445) · [Munkakönyvtár](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/73a5e0ee9edac0a83a01dd4b8574b0dd0d301) · [Kanonikus bájtok](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/639e4135b102a41ac932773a02ec199e1a72a4cf) · [Lapszámgalley](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/da1569013f323dd6af451df11adf8f129409f0f8) · [JATS-képek](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/99b93f8bd92ee5d2ef5c7ce55fdcf5a0a78bd0b7)

## Fordítás és PKP PDF-próbafájl — 2026-12-10

T02/T05 és A06/B06: a munkamenet naplózza a profilváltást. Megmarad a 0.1 olvasása, a 0.2 előzménye és a sorrendezett csoport ellenőrzése. Stabil megfelelőségi vagy adatcsere-állítás előtt külön szerkesztőfüggetlen horgonymegfeleltetés és oda-vissza teszt szükséges. A nyilvános jegyzetek szűrése és a forrásszerkesztés változatlan.

C06–C09/D08: a nyugtát a megvizsgált célponthoz és a pontos fájlhoz kell ellenőrizni. A korábbi igazolt átvételek megmaradnak; bizonytalan eredménynél meg kell állni, és újraküldés előtt a célrendszerben ellenőrizni. A SPEC-230 szerinti tartós műveleti és helyreállítási napló külön feladat. Az E02–E05 nyolc kötelező PKP-feladata és az azokhoz tartozó csomagok, valamint a 15 kézi nyugta megmaradnak. A kétplatformos SPEC-230 teszt kiegészítő bizonyíték; kapuvá emelése külön döntést és a pontos kiadásjelölthöz kötött integrációt igényel.

[Studio #1380](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/77298e83a400eb2ecc95e4f9e9b3ec9cb18d08b5) · [OMI #367](https://github.com/open-manuscript-initiative/omi/commit/7b3ab3cd274b63c057b873ec9324eaee324df2ab) · [OMI #370](https://github.com/open-manuscript-initiative/omi/commit/05a65bafdbf97133964402500fb76671f1f70b4b) · [OMP #39](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/e9f7133861fb5a20f0e099d68ba852c16e9355b5)

A régi jóváhagyások és a próbafájl-nyugták ellenőrzését a [Studio #1384](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1384) javítja. A javítás a beolvasztás után lesz a főág része; ez a dokumentáció nem igazolja az éles működést.

## RC8 architekturális állapot — 2026. december 8.

A kollaboráció elfogadásánál vizsgálandó mindkét útvonal, az aktuális szerep, az elavult módosítás és a pontos forrásrevízió exportja a mentett tördeléssel. A kutatási csomag tesztje fedje le az SVG-be nem kerülő adatokat, a kifejezett beágyazást és a más olvasókkal való megnyitást. Az OJS EPUB bizonyítékot pontos Studio-, plugin- és PKP-verzióhoz kell kötni. A SPEC-360 0.2.0 és a SPEC-240 0.3.0 tervezetek ellenőrzése külön követendő; nem új E02-kapu.

## RC7 architektúra-állapot — 2026-12-02

Maradjon az újrapróbálkozás nélküli Office-helyreállítási CI-teszt. A natív támogatás előléptetése előtt ellenőrizd a mentést, ütközést, külső módosítást, megszakítást és újraindítást a támogatott asztali fájlrendszereken és mobilos szolgáltatóknál. Mérd a memóriahasználatot reprezentatív kéziratokkal, és a bizonyítékot a pontos kiadási SHA-hoz rögzítsd a meglévő kapuk megtartásával.

Az OMI-SPEC-340 Draft 0.8.0 új csere-, független validálási és megfelelőségi felülvizsgálati szerződéseket ad. A Studio-lefedettséget és a független bizonyítékot profilonként kell követni. A Draft nem Stable képesség és nem új RC-kapu. Az RC7 dokumentumformátuma továbbra is OMI-SPEC-320@0.3.0.

[#1148](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/24b1dfd1c537343e8479b30b0edc5a9781b0ee04), [#1141](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/89a57c2a443e865ed955193cd51dab3f4fd981e9), [#1144](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9ed1fa7cc03372954cc9c06baca7938d308df19a), [#1146](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a50dd82d0a22a25b23312b235b0b6ad5e312270c), [OMI #344](https://github.com/open-manuscript-initiative/omi/commit/14501118cbba4e4dd12bc85f26944037b58fc686).

## Élő kiadványszerkesztő → OJS — 2026-11-18

A C03–C06 munka a meglévő renderelőkkel és OJS artifact-adapterrel bővül. Igazolni kell a stílus/kimenet kötést és az elavult kézirat/stílus/szerver elutasítását; részleges receipt megmarad, automatikus újraküldés nincs. Meglévő publication-artifact és asztali/mobil böngészős kapuk, majd E02/E03 valós szolgáltatói elfogadás következik. Nincs új receipt-verzió vagy kapufelmentés.

HTML és/vagy egy PDF-változat választható, előnézettel és külön megerősítéssel. Natív Production-célellenőrzés és meglévő workflow-token kötelező. A helyi kézirat/stílus/szerver változása érvényteleníti az elkészített csoportot. A natív átadás fájlonként atomi; a korábbi sikeres fájl későbbi hiba esetén megmarad. Újrapróbálás előtt új ellenőrzés szükséges; automatikus újraküldés és közzététel nincs. A schema/container/build/connector verziók és az adatbázis-migrációk változatlanok.

Fenntartó által jóváhagyott irány; javasolt implementáció, companion merge/CI és külön éles elfogadás után érvényes. [Studio ADR-038](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/426247b82fd5f3f25167aa020f4b655f155dae6a/docs/architecture/adr-038-live-publication-ojs-handoff.md). [Studio PR #933](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/933).


## Szerkesztőségi gyártás és connector-egyeztetés — 2026-11-18

A natív kézirat-előkészítési és korrektúrafolyamat megmarad, az OJS saját folyamatának authority-je továbbra is az OJS. A production- és connector-API-k kanonikus útvonala additív `/api/v1`; a régi útvonalak ugyanazon kezelők kompatibilitási facade-jai, deprecation-hivatkozással. A Zod kérés/válasz DTO-kból ellenőrzött OpenAPI és kliens-típusok származnak. A szemantikus production repository port mögötti adapter kezeli a zárolást, CAS-t, változatlan fájlokat, forráselfogadást és a kézbesítés/outbox meglévő atomi igénylését.

A natív READY pontos forráshoz és artifacthoz kötött kézbesítési kapu; nem tudományos elfogadás és nem szerkesztési zárolás. A szerző minden dokumentumrészt szerkeszthet; a módosult proof új jóváhagyást igényel. Az OJS workflow/metaadat verziózott profilkiterjesztés, közös `omi-publishing-editorial/1` képességleírás és natív jogosultság-ellenőrzés mögött. Az OMP az új műveleteket kifejezetten nem támogatottként jelzi, korábbi funkciói megmaradnak. Ez nem teljes connector-freeze, külső lektorálási tanúsítvány, automatikus metaadat-újrapróbálás vagy elosztott tranzakció.

Állapot: javasolt összehangolt javítás, merge/CI után érvényes. A meglévő, felülvizsgált production-táblamigráció megmarad; ez a javítás nem ad új migrációt. Az élesítés és valós munkafolyamat-elfogadás külön bizonyíték. Az új tesztek erősítik a kapukat. Az OJS meglévő exact-candidate kézi kapuinak az új folyamatokat és a pontos plugin/csomag azonosságát is igazolniuk kell; mind a hat PKP E02 feladat és a jelenlegi receipt-követelmények kötelezőek. Az OJS 1.8.3 csomag/native-install ellenőrzése önmagában nem igazol éles szerkesztőségi működést.

A [Studio ADR-037](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/7e79e002d1d06c46fef60e40c1dd09017d946d82/docs/architecture/adr-037-editorial-production-and-connector-contract.md) rögzíti a szerződést, alternatívákat, visszaállítást és felülvizsgálati feltételeket. Pontosítja az ADR-005/006/009/010/014/015/017/019/021/032/033 döntéseket. A javítás: [Studio PR #932](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/932).

A javítás a B/C API- és persistence-munkához tartozik; promóció előtt a meglévő E02 és natív production-elfogadás következik. OMP-paritás és metaadat-outbox külön adaptert, negatív/konkurencia-teszteket és valós szolgáltatói bizonyítékot igényel.


## Kutatásiprojekt-szerződés egyeztetése — 2026-11-15

A02/A04/A06/B06 és ADR-008/022/036: központi projekt-envelope/séma/minta rögzítése, natív CSP mellett működő generált validálás, független JSON-fogyasztás és régi formátumok veszteséget jelző migrációja. Előbb projektalapú cache és kifejezett megnyitás/hozzáadás, utána külön bizonyítékkal a közvetlen tárolóadapter, konfliktuskezelés és ellenőrzött nyilvános projekció. Nem engedélyez stabil promóciót vagy kiadási kapu elhagyását.

Állapot: javasolt összehangolt javítás, a kapcsolódó merge/CI még szükséges; a telepítési és providerelfogadás külön lépés. Nem változtatja a kézirat/konténer generációját, és nem igényel adatbázis-migrációt.

[Szerződés, kompatibilitás és jelenlegi megvalósítás (angol)](https://openmanuscript.org/docs/specifications/research-project-model/#20-implementation-status).


## Szövegdobozok és kutatási forráskövetés — 2026-11-13

A02–A06/B06: központi Draft sémaegyeztetés, commit/checksum rögzítés, generált profilvalidálás, régi/jövőbeli tartalom megőrzése és DOCX/JSON/konténer körbejárási tesztek. C11/ADR-022/023: ellenőrzött pillanatkép atomikus forráskövetéssel, előzményekkel és privátadat-szűréssel. A kötelező OMI-SPEC-320 bizonyíték továbbra is a pontos kiadásjelölthöz tartozik; az OMI és Studio módosítását össze kell hangolni.

Állapot: javasolt összehangolt javítás; a merge/CI és a telepítési elfogadás külön lépés. Nem jár adatbázis-migrációval, új konténergenerációval vagy lektorálási jogosultsággal.

[Profil, döntés és elfogadási követelmények (angol)](https://openmanuscript.org/docs/governance/studio-1.0-architecture/text-box-and-research-provenance-2026-11-13/).


## Privacy/API határjavítás — 2026-11-08

Az A09/A10 feladata az új privacy/fiókmásolat felületre is érvényes: additív v1 és közös legacy mount; szigorú Zod DTO-ból OpenAPI/kliens típus; szabványos olvasási hibák/korreláció; injektált repository port az alkalmazás és az identity Prisma között. A session-izoláció, szűk mezőválasztás, korlátok, opcionális szereposzlop kompatibilitása és a részlegesség jelzése maradjon meg.

Ellenőrzés: `npm run test:privacy`, szerver/frontend build, opcionális munkaszerep login-/projection-regresszió és privacy böngészőtesztek. A meglévő CI-lépés tartalmazza a DTO/OpenAPI-egyezést, a két mount közös kvótáját/izolációját és a natív origin ellenőrzését. A pontos RC-commithoz kötött és kézi üzemeltetői gate-ek nem gyengülnek. API → web/natív kliens telepítési sorrend; nincs új migráció vagy szerkesztési korlát.

Merge és CI előtt javaslat. Hiányzó adatkezelői tényeket nem lehet kitalált adatokkal helyettesíteni, a részleges fiókmásolat pedig nem teljes érintetti export.

[Studio ADR-034](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/2f65195633542fe194c9dc37760fd47ecfb95a46/docs/architecture/adr-034-privacy-api-and-account-overview.md); [Studio PR #886](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/886).


## PKP-támogatás és kiadási bizonyíték — 2026-12-10

Az OJS 3.5.0-4 és 3.5.0-7 közötti négy verzió Stable besorolású. Az OMP ugyanezen négy verziója Preview besorolású. Az E02 rendszer- és verziópáronként külön teszteredményt és archívumot ír elő, összesen nyolcat. A 15 kézi átvételi ellenőrzés közé bekerült az `ojs-3.5.0-7`.

Ez a bizonyítékkör vonatkozik a C06–C09, D08 és E02–E05 egységekre. Az eredeti 54 egység és függőségi sorrend megmarad. [Aktuális támogatási döntés](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/).


## Publikációs változat határa — 2026-11-04

Az eredeti 54 feladat marad. B01/B03/B07 az alkalmazás/session/history bekötés; B05/B06 a forrás ContentCodec feladata, nem a szerkeszthető publikációs változat megszüntetése. C03–C05 a forrás–publikáció leképezés, változatlan buildbemenet és veszteségjelentés specifikálása/tesztelése. C15/E03 az adott tartalomhoz kötött lektoráltság, adatvédelem, kifejezett frissítés/konfliktus, recovery és teljesítmény. A dokumentáció nem implementálja ezeket, és nem enyhíti E02–E05 követelményeit.

[Ellenőrzött forrás, döntés és elfogadási feladatok](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/publication-renditions-2026-11-04/).




## Outbound védelem és elfogadási checkpoint — 2026-11-02

Az eredeti 54 A01–F03 egység és függőségeik megmaradnak. C12/C13 a merge-elt pinned transportot stabilizálja, nem új rendszert vezet be. A D fázis a közös UID/szolgáltatás-cgroup és a külön PDF-worker tényleges elfogadását rögzíti. E02 továbbra is azonos candidate workflow/artifact és owner/manual receipt bizonyítékot igényel; az issue lezárása ezt nem helyettesíti.

**Aktuális bizonyítékforrás:** [biztonsági és elfogadási checkpoint](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/security-acceptance-2026-11-02/). Ez felülírja az alábbi korábbi állításokat, amelyek #765/#774 nyitott állapotát vagy a connection-time pinning implementációjának hiányát írják. A régi megállapítások történetiek; lezárt issue nem pótolja a hiányzó RC-receiptet.

> Történeti checkpoint: **2026-11-01**. Az eltérő régi checkpointok történeti bejegyzések. A javítás merge/CI-t igényel; valós elfogadás külön szükséges.

## Session, integráció és kiadási evidence egységesítése — 2026-11-01

Ellenőrizhető javítások: [Studio #813](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/813) · [Studio #814](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/814) · [Studio #815](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/815) · [Studio #816](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/816) · [Studio #817](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/817). Közben a [Studio #812](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/812) bevezette az E02 collectort. A #817 ezt a meglévő latest-attempt/azonos-SHA/job/archive gate-et használja, az OMI-SPEC-320 conformance-szal együtt; candidate-only buildet, tényleges publikációs byte-hash-t és kézi receipt-bekötést ad hozzá. Nem vezet be párhuzamos workflow-leltárt.

Az R01–R07 javítások a meglévő **54 elemű A–F tervet egészítik ki**, nem számozzák át. Az editor, Yjs, revision és rendererek maradnak.

| Javítás / fázis | Cél / fájlok | Előfeltétel | Kötelező teszt | Breaking / technikai kockázat |
|---|---|---|---|---|
| R01 / D | Opaque Office sandbox, iframe + embed host + CSP | Meglévő owner launch | Valós host/browser parent/storage/API tiltás; Windows/Android mentés/újranyitás | Páros API/native rollout; közepes, javítatlan security magas |
| R02 / B | DocumentSessionManager, store adapter, App/recovery, native ID-helyek | Meglévő store/history | Két pending dokumentum, batched open, selection/checkpoint/recovery, tényleges mockolt native A/B írás | Nincs portable változás; közepes |
| R03 / C | Extension v1/legacy közös router/service/repository és kliens | Meglévő manifest validator | 401/validáció/owner/parity | Additív; alacsony–közepes |
| R04 / A+C | Szerializációs profil, pontos history, két repó közös golden és 330 implementációs megjegyzés | 320/330 reader és v1 digest | Reader + független ZIP/CRC/hash, historical digest és unknown-profile denial | Kísérleti additív profil; közepes |
| R05 / D | Production socketkövetelmény, worker local executor és guide | Meglévő systemd socket | Production hiány/false opt-out tiltás, nincs fallback, valós host/secret/resource/network elfogadás | PDF nem elérhető konfigurációig; közepes |
| R06 / E | RC evidence script, prior-build és JSON input, pontos artifact reuse | Strict issue gate és tényleges elfogadás | Hiányzó/idegen SHA/run/gate/hash elutasítása; sikeres azonos-SHA build/CI/CodeQL/PKP/readiness | Beta marad; közepes technikai, magas kiadásbiztonsági súly |
| R07 / A | Öt EN/HU baseline, ADR-030, nem normatív 330 profil | R01–R06 konkrét kód és fixture | EN/HU build, 54-unit roadmap gate, fixture-egyezés | Nincs schema/DB/release bump; alacsony |

Az adapterek külön visszavonhatók, a userfájl/recovery/pontos history megőrzendő. Office rollback csak biztonságos páros API/native verzióval. Globális mentési útvonal, külső fő-WebView script, production PDF fallback és release bypass nem állítható vissza. Valós kézi/device/provider/host bizonyítékot nem gyártunk teszteredményből.


> Aktuális egyeztetés: **2026-11-01** — [bizonyítékalapú megvalósítási felülvizsgálat](./implementation-review-2026-11-01.md). A korábbi checkpoint történeti adat; javasolt javításhoz merge/CI kell, helyi bizonyíték nem telepítési elfogadás.


## 2026-11-01 – az ütemterv felülvizsgálata

A [részletes új állapotjelentés](./implementation-review-2026-11-01.md) elkülöníti a működő, részben igazolt, előkészített és külső elfogadásra váró feladatokat. Az A01–F03 ütemtervben **54 tervezési egység** szerepel (A=10, B=13, C=15, D=8, E=5, F=3), nem 53. A Studio [#811-es PR-je](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/811) csak az A10 függőségi határellenőrzés első, körülhatárolt részét készíti el. A már merge-elt [#810](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/810) a kiadási kaput szigorítja, de nem teljes E02-aggregátor. A #765/#774 VPS-elfogadása, #271 glib, a hordozható AST/ContentCodec, natív SecureStorage és a független megfelelőség még nyitott. A régebbi tervezési táblázatok nem aktuális teljesítési nyilatkozatok.

## Draft fordítási, exchange- és jogosultsági checkpoint — 2026-10-31

B06/B07/C01–C05/C11/E02 kiegészítése. Meglévő modellek, rendererek, Yjs és history megtartandó.

| Egység / fázis | Cél / fájl | Előfeltétel | Teszt | Breaking / technikai kockázat |
|---|---|---|---|---|
| T01 — azonnali security | Public-note szűrés a `translationExport.ts` output/readiness előtt; negatív fixture és release-security bekötés. | Meglévő public-note predikátum | Két mód; hidden/editor/workflow/origin; késői láthatóságváltás; új/stale public note; private nem blokkol; eredeti sértetlen | Privát output szándékosan eltűnik; low technikai / high javítatlan privacy |
| T02 — B application | `translationCommands.ts` port, `app/translationActions.ts` facade. | Translationmodell/checkpoint; T01 után review | Plain-session és valódi store, pending event, sourcebasis, reopen/revert és hibás parancs atomicitása | Nincs API/schema-váltás; medium |
| T03 — C exchange | `ExportExchangeSession`, standard panel riportfolyamatának átkötése. | Meglévő report/bájtvizsgáló service | Warning/digest, inspect előtti completion tiltása, fail/cancel; meglévő export/sidecar és build | Helyi riportcontract változatlan; medium |
| T04 — A dokumentáció | Öt EN/HU baseline + Studio ADR-029; ADR-028/core-review összehangolása. | T01–T03 reviewzható eredménye | EN/HU build, kód/fixture/verzió trace | Nincs kompatibilitásváltás; low |
| T05 — későbbi B/C | Registry/port előbb, maradék hívók migrációja utána; editorfüggetlen fordításhorgony verziózott codec-konverzióval. | T02/T03, A06/B06 és normatív profil | Adapterparitás, byte/fidelity diagnosztika, unknown/eltolt path/cross-editor round-trip; külön migration PR | Lehetséges profiltörés; high, csendes átértelmezés tilos |
| T06 — E elfogadás | Kollaboráció reauth/reconnect/privacy, külső interoperabilitás, exact-candidate evidence. | T01–T04 és többi RC-feltétel | Valódi transport downgrade/revoke/unavailable, offline denial, anonim felületek, jóváhagyott profil/független evidence | Hiányában high promóciós kockázat; beta/self-assessment nem tanúsítás |

T01–T03 kis javításként külön commitokban vagy ebben a sorrendben külön PR-okban szállítható. Adapterkiszervezés külön rollbackelhető; privát HTML-szivárgás nem állítható vissza. Privát jegyzet ellenőrzése nem válhat publikus export- vagy szerkesztési feltétellé. Nincs schema/container/DB-migráció. Sessionlokális receipt, teljes célvalidáció/streaming és nem instrumentált export további scope.

## Biztonsági határok egyeztetése — 2026-10-30

A B09–B11/C12 és D/E biztonsági bizonyítékok kis bővítése; nem auth/PDF-újraírás. A Studio [`540f67a`](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/540f67a018b200d21c5c74d98c3fe80ada8260c6) állapotáig merge-elt védelmek megtartandók.

| Egység / fázis | Cél, modulok, várható fájlok | Előfeltétel | Bizonyíték | Változás / rollback kockázat |
|---|---|---|---|---|
| S01 — A/B egyeztetés | Igazolt email/központi auth leírása; `docs/server/security-contract-rollout.md`; két server contract teszt, package script és CI/readiness bekötés. | Bootstrap/Origin/PDF védelem #775-ig merge-elve | Release-security, valódi HTTP Origin/session/parser és mockolt repositorys provisioning, server compile | Low; nincs runtime/DB-változás. Teszt/dokumentáció külön visszavonható, védelem megmarad |
| S02 — A freeze checkpoint | Öt baseline EN/HU, ADR-012/015/016/017/019; környezetszűrés és telepítési sandbox szétválasztása. | S01 review; main-kód önálló ellenőrzése | Dokumentáció/MDX-linkbuild; contract→kód/teszt visszakövetés | Low; nem minden legacy API befagyasztása |
| S03 — D worker/egress | Külön workeridentity/container, titokmentes mountok, CPU/RAM/pid/temp/network korlát; kapcsolódáskori célvédelem (#774/#765). Várható deployment manifest, PDF/network adapter, ops doc; csomagolás a tényleges telepítésekhez. | S01 és operátori deploymentleltár | Host canary: credential/private/metadata tiltás és erőforráskorlát; engedélyezett integrációk/fontok/média/render/recovery | High; font/hálózat/renderer sérülhet. Kontrollált canary és biztonságos artifact rollback; teljes hozzáférés nem állítható vissza |
| S04 — D kapacitás | Közös atomikus admission/lifecycle, ha többpéldányos PDF támogatott; különben deklarált korlát. PDF job/admission repositoryport és deploymentconfig. | S01; támogatott topológia döntése | Többprocesszes konkurens kvóta, felszabadítás/lejárat/restart/ownership | Medium; contract/adapter előbb, migráció külön. A processzmap nem elosztott |
| S05 — E02 RC | Unit/HTTP, privát grantreview/recovery, browser/native/PKP és telepített izoláció/egress ugyanahhoz a commit/digesthez. | S01–S03; S04 ahol kell; E02 többi feltétele | Kötelező pozitív/negatív elfogadás, privát kézirat és credential Git/CI nélkül | High, ha hiányzik; promóció blokkolása, szerkesztés és explicit beta megmarad |

S01: `npm run test:security-boundary-contracts` a backend-függőségek és Prisma-generálás után CI/readiness alatt; a `test:release-security` gyors unit gate megmarad. Mock nem helyettesít valódi host/IdP/adatbázis-tesztet. S01/S02 nem igényel DB-migrációt. Régi grant áttekintése a meglévő adminszabályok szerint történik; nem korlátozhatja a szerző kéziratszerkesztését.

Freeze előtt pontos cookie-kompatibilitás, natív/PKP kivétel, igazolt-email authority, PDF státusz/limit és deployment evidence owner kell. RC előtt sikeres biztonsági bizonyíték is kötelező; a baseline frissítése önmagában nem E02-teljesítés.


**Baseline:** Studio `eca2cf45762116e1c00a89b3397840ed89109511` és a 2026-09-19-i OMI/PKP commitok  
**Cél:** kis, külön tesztelhető, visszagörgethető PR-okkal eljutni `1.0.0-rc.1`, majd `1.0.0` kiadásig.

## 1. Végrehajtási elvek

1. Contract vagy adapter előbb, callsite-migráció utána, régi út eltávolítása legutoljára.
2. Minden PR egyetlen elsődleges architekturális változást végezzen; mechanikus move ne keveredjen szemantikai változással.
3. Magas kockázatú PR előtt characterization/golden fixture kerüljön be.
4. A meglévő fájlformátumot az átmenet alatt dual-read/new-write vagy shadow-validation védi; nincs csendes in-place conversion.
5. A régi route/store facade addig marad, amíg minden ismert kliens/callsite át nem állt.
6. A rollout feature flagje nem kompatibilitási stratégia: az adatformatum és identity/security váltásoknak explicit rollback/forward tervük van.
7. Tesztanyag kizárólag synthetic, nyilvános vagy kifejezetten tesztcélú; privát manuscript cím, szerző, fájlnév, tartalom és lokális path nem kerül Gitbe vagy CI-logba.

## 2. Függőségi kép

```mermaid
flowchart TB
  A["A: contracts and freeze"] --> B["B: core boundaries"]
  A --> C["C: interoperability"]
  B --> C
  B --> D["D: platform hardening"]
  C --> E["E: release candidate"]
  D --> E
  E --> F["F: 1.0 release"]
```

A fázison belül az alábbi PR-számok topologikus sorrendet jelentenek. Párhuzamosítható PR-t külön jelölünk.

## 3. Phase A — Architecture freeze

**Kilépési feltétel:** elfogadott compatibility policy; normatív schema/container/content contract candidate; `/api/v1` és connector contract irány; dependency boundary lint; feature support matrix.

| PR | Cél | Érintett modulok / várható fájlok | Előfeltétel | Kötelező teszt | Breaking-change kockázat | Technikai kockázat |
|---|---|---|---|---|---|---|
| A01 | Rögzítse az 1.0 stable/preview/deferred scope-ot és a három verzióvonalat. | OMI/Studio `docs/architecture`, `docs/release/1.0-scope.md`, ADR-k | nincs | docs link/check; support matrix completeness | nincs runtime break | low |
| A02 | Tegye az OMI 0.2 schema-fixture suite-ot kötelező OMI CI-vé és release artifacttá. | OMI `package.json`, `.github/workflows/website-build.yml` vagy új conformance workflow, `tests/file-format`, schema | A01 | 8 meglévő + új negative/future fixture; schema checksum | schema artifact freeze után breaking | medium |
| A03 | Vendorolja a released sémát a Studioba és vezessen be `OmiEnvelopeClassifier`/validator modult shadow módban. | `src/schemas/*`, új `src/core/omi/format/*`, build sync script, tests | A02 | checksum drift, valid/invalid/future classification; jelenlegi docs shadow report | nincs: még nem blokkol | medium |
| A04 | Vezessen be explicit open policyt és future-schema quarantine/read-only eredményt. | `nativeManuscriptFile.ts`, `omiContainerImport.ts`, új `application/documents/open*`, UI error/read-only state | A03 | new-major/minor/invalid/oversize fixtures; nincs overwrite; raw recovery | user-visible új elutasítás, szándékos | high |
| A05 | Vezessen be pre-save/export validation gate-et és unknown-extension preservation fixture-t. | `exportOmi.ts`, save actions, format serializer, extension bag | A03, A04 | open→save semantic equality; invalid save blocked; unknown payload hash | hibás dokumentum többé nem menthető csendben | high |
| A06 | Fagyassza a SPEC-100 portable content AST candidate-et, és adjon `ContentCodec` contractot a jelenlegi Tiptap JSON fölé. | OMI content spec/schema; Studio új `core/omi/content`, `editor-tiptap/codec`; `richText.ts`, `inlineSemantics.ts` | A01 | legacy text + jelenlegi PM JSON → AST → PM golden; unknown node diagnostics | contract még internal/candidate | high |
| A07 | Fagyassza a SPEC-330 container manifest/path/checksum/security candidate-et a működő Studio parserből. | OMI container spec/schema/fixtures; Studio `omiContainer*.ts`, `simpleZip.ts` | A02, A03 | cross-repo golden containers; corrupt/path/symlink/CRC/SHA/limits | új container writer később breaking | high |
| A08 | Definiálja az egységes diagnostics/fidelity/provenance alapcontractot. | új `src/application/diagnostics`, import/export type shimek | A01 | serialization, redaction, stable code registry | nincs | low |
| A09 | Hozza létre az `/api/v1` transport alapot közös error/idempotency/correlation contracttal, régi route érintése nélkül. | `server/src/api/v1`, Zod/OpenAPI registry, middleware, `app.ts` | A01 | contract test, error envelope, auth middleware ordering | nincs, additív | medium |
| A10 | Vezessen be import-boundary architecture testet és compatibility re-export mintát. | ESLint config/custom rule vagy dependency-cruiser, CI, új barrel modulok | A03, A06, A09 | tiltott core→React/Tiptap/Prisma/fetch import fixtures | CI új hibát jelezhet | low |

**A fázis blocker-ek:** nincs kijelölt owner az OMI schema release-re; SPEC-100 AST nem elég konkrét; SPEC-330 implementáció–spec eltérés nincs lezárva; stable platform/export scope nincs kimondva.

## 4. Phase B — Core refactoring

**Kilépési feltétel:** create/open/save és legalább a fő editing/history út application facade mögött; Tiptap adapter boundary működik; portable/persistence/UI state ownership elkülönült; native credential nem localStorage.

| PR | Cél | Érintett modulok / várható fájlok | Előfeltétel | Kötelező teszt | Breaking-change kockázat | Technikai kockázat |
|---|---|---|---|---|---|---|
| B01 | Hozzon létre application portokat és `StudioApplication` facade-ot a jelenlegi model functionök változtatása nélkül. | új `src/application/ports`, `documents`, `editing`; composition root | A10 | fake repository/clock/ID generator unit tests | nincs | medium |
| B02 | Migrálja a document create/open/save/close/recover use-case-eket a facade mögé. | `newDocumentActions.ts`, `documentLifecycle.ts`, `nativeManuscriptFile.ts`, `lastSessionPersistence.ts`, store delegate-ek | A04, A05, B01 | create/open/save/reopen; invalid/future; close dirty matrix | belső API; UI viselkedés regresszió lehetséges | high |
| B03 | Bontsa szét a Zustand ownershipot domain snapshot, UI, editor session és persistence projection szerint. | `useStudioStore.ts`, új `ui/state/*`, selector compatibility layer | B01, B02 | 441 jelenlegi teszt + selector/action characterization + fake-clock | belső action signatures átmenetileg dual | high |
| B04 | Egyesítse az automatikus checkpoint timereket egy document-scoped schedulerbe. | `useStudioStore.ts`, history/actions, új scheduler | B03 | fake timer, close/switch/reopen, no duplicate commit | nincs külső break | medium |
| B05 | Terelje a Tiptap-content összes olvasását/írását a `ContentCodec` facade mögé. | `BlockEditor.tsx`, continuous doc, citations, notes, xrefs, search, lists, proofing, clipboard, exporterek | A06, B01 | jelenlegi editor/export golden output diff; corrupted node diagnostics | nincs még wire-format break | high |
| B06 | Váltsa az új mentést a portable OMI AST-re; a pre-stable Tiptap-string formátum csak explicit import legyen. | OMI schema/content, codec, serializer, legacy importer, fixtures | B05, A05 | AST round-trip; old experimental fixture import; new-major quarantine | igen: ez az első stable format candidate | high |
| B07 | Vezessen be `RevisionRepository` portot a jelenlegi full-snapshot algoritmus adapterével. | `versioning.ts`, `workingState.ts`, `revisionIntegrity.ts`, IndexedDB/container adapter | B01, B06 | current history suite; materialize/revert/integrity cross-adapter | nincs szemantikai break | medium |
| B08 | Adjon crash-safe atomic save/recovery journal implementációt és opaque `DocumentLocation`-t. | native/browser persistence adapterek, `nativeManuscriptFile.ts`, session state | B02, B07 | kill/fail injection minden írási ponton; backup restore; concurrent digest conflict | path/session internal API változik | high |
| B09 | Formalizálja az identity DB authorityt és a main DB `StudioPrincipal` projectiont. | két Prisma schema/migration, `studioPrincipalBridge.ts`, auth service, reconciliation job | A09 | migration rollback snapshot; idempotent ensure; drift/reconcile; auth flows | DB migration, kompatibilis dual-read szükséges | high |
| B10 | Vezesse be a platform `SecureStorage` portot és migrálja a native bearer tokent. | frontend auth API, native auth handoff, Tauri/Android/Apple adapter/config | B01 | upgrade token migration, logout/revoke, XSS/localStorage absence test | régi natív session kijelentkeztethető fallbackkel | high |
| B11 | Válassza szét account, auth identity, scholarly agent, contribution és evidence mappinget. | `model/identity.ts`, linked identity routes/service, OMI agents UI/API, author signature | B09 | no implicit email/ORCID merge; verified link/revoke; contribution persistence | DTO változás v1 candidate-ben | high |
| B12 | Cserélje a proofing/tracked-change string-offset modellt stable anchor/semantic operationre adapterrel. | `model/proofing.ts`, Tiptap proofing extensions, proofreading API/UI | B05, B06 | concurrent edit/anchor remap; Unicode/grapheme; accept/reject round-trip | portable proofing schema változik a freeze előtt | high |
| B13 | Izolálja vagy távolítsa el az árva workspace alpha store-t és az üres domain placeholder modulokat. | `src/store/workspaceStore.ts`, `model/workspace.ts`, üres model fájlok, exports | A10, B03, usage audit | full build/tests; no import/reference; optional data export note | csak nem támogatott alpha state | low |

**Miért nem egy PR?** B03, B05, B06, B08 és B09 külön rollback domén. Store-refaktor közben nem szabad wire-formatot váltani; schema-váltás közben nem szabad DB authorityt migrálni. A jelenlegi viselkedést B05-ig változatlan codec védi.

## 5. Phase C — Interoperability hardening

**Kilépési feltétel:** közös importer/renderer/connector/review contractok; OJS és OMP ugyanazt a contract suite-ot teljesíti; publication artifact reprodukálható és validált; schema/container conformance kötelező.

| PR | Cél | Érintett modulok / várható fájlok | Előfeltétel | Kötelező teszt | Breaking-change kockázat | Technikai kockázat |
|---|---|---|---|---|---|---|
| C01 | Vezesse be az `Importer` registryt source/probe/progress/abort/diagnostics/fidelity contracttal. | új `application/import`, adapter registry; A08 types | A08, B01, B06 | fake importer, ambiguity/probe, abort, redaction, no store mutation before commit | nincs, wrappers | medium |
| C02 | Csomagolja be az OMI/DOCX/PDF/HTML/table/image/music/reference importereket; javítsa a MIDI routingot. | `docx*`, `pdfImport*`, `officeImport.ts`, `musicImport.ts`, `referenceInterchange.ts`, app actions | C01 | formátumonként golden; MIDI `.mid/.midi`; size/cancel/hostile corpus | import diagnostics változhat, content nem | high |
| C03 | Vezesse be a `Renderer` registryt és válassza le az `ArtifactDeliveryPort`-ot. | `export*.ts`, `exportFileDelivery.ts`, UI export panelek | A08, B05, B06 | minden exporter wrapper contract; delivery fake; nincs picker rendererből | belső API | high |
| C04 | Válassza le a publication profile-t az OMI module augmentationről és építse meg az immutable `RenderingContext`-et. | `publicationProfile.ts`, paragraph styles, publication rendering/build, profile UI/storage | C03 | old embedded profile dual-read; profile version; context golden | új profile storage contract, dual-read kell | high |
| C05 | Pinelje renderer/validator/font/resource verziókat; különítse el semantic és byte reproducibilityt. | build manifest/sidecar, JATS/HTML/PDF rendererek, font service, signature modules | C04 | repeated build hashes; font substitution; timezone/locale; signature cross-runtime | artifact manifest schema változik freeze előtt | high |
| C06 | Készítsen közös Publishing System Connector schema/package-et capability/launch/submission/review/writeback receipt contracttal. | Studio shared types/server; OJS/OMP plugin contract fixtures/docs | A08, A09 | JSON contract fixture mindhárom repo-ban; version negotiation | plugin protocol candidate változás | high |
| C07 | Illessze az OJS klienst és plugint a közös connector API-ra compatibility route-tal. | Studio OJS integrations/routes; OJS plugin routes/services | C06 | supported OJS 3.5.0-4/5 Docker E2E; replay/scope/files/form/recommendation/artifact | régi plugin kompatibilitást meg kell tartani | high |
| C08 | Illessze az OMP klienst és plugint a közös API-ra monograph/chapter extensionökkel. | Studio OMP modules/routes; OMP plugin controllers/services | C06 | OMP Docker E2E; assigned chapter confinement; rounds/stage files/attachments | régi plugin kompatibilitást meg kell tartani | high |
| C09 | Vezessen be durable outbox/idempotent sagát submission/revision/review/artifact writebackra. | Prisma migration, submission/review services, connector worker/status UI | C07, C08, B09 | remote timeout/duplicate/retry/crash; receipt reconciliation; no false rollback | DB/runtime behavior, additive | high |
| C10 | Emelje ki a publishing-system-neutral review domaint és hardenelje az anonymous projectiont. | peer review/review manuscript services, `core/review`, serializers, asset transforms | B11, C06 | role-transition matrix; identity leak corpus; asset EXIF/SVG; cache/log redaction | snapshot DTO v1 candidate változik | high |
| C11 | Vezessen be server-issued `ExecutionGrant` modellt integrations/AI/DeepL/reference manager számára. | integration contracts/execution/routes, provider registry, UI dialogs, credential repo | B09, B11, A09 | denied scope, selection-only payload, confidential review, expiry/replay, audit digest | régi request flag többé nem ad jogot | high |
| C12 | Konszolidálja a credential storage-ot és csomagolja közös connectorba Zotero/Mendeley/ORCID/OIDC/provider secret útvonalakat. | identity/main Prisma, reference manager service, secretCrypto, user integrations | B09, C11 | dual-read migration; encrypt/decrypt/key rotation; revoke; no log | DB migration | high |
| C13 | Illessze a cloud storage providereket egységes remote object store contracthoz ETag/conflict receipt-tel. | `CloudStorageProvider`, OAuth/WebDAV providers, cloud routes/client, local cloud folder | B08, C11 | SSRF redirects, ETag conflict, checksum, token refresh, large/resume behavior | additív adapter; provider UX változhat | medium |
| C14 | Promotálja csak a bizonyított export formátumokat stable-re; a többit jelölje previewként runtime capabilityből. | exporter descriptors, UI, docs, release metadata | C03–C05 | JATS/HTML/DOCX/PDF gates; DTP/EPUB/LaTeX smoke; capability UI | feature label változás | low |
| C15 | Hardenelje a webes kézbesítést és a lektorált/nem lektorált minősítést úgy, hogy a webhely ne váljon workflow-authority-vé; adjon külön DNS-hitelesített publication-venue autoritást domain-admin és szerkesztői szerepkörökkel. | web artifact service/UI, editorial decision és venue-authority service, identity/application Prisma migration, `/api/v1/publications/web`, venue authority API, WordPress/generic adapter, docs | C03–C05, C09–C11 | exact-revision/content evidence, DNS challenge/revalidation, domain-admin delegálás/utolsó admin védelme, editor grant/revoke/concurrency, hamis/hiányzó pecsét, anonimitás, approval grant, idempotency, timeout/retry/reconcile, accessibility, receiver contract | Preview protocol és DB bővítés | high |

**C fázis blocker-ek:** támogatott OJS/OMP verziókhoz nincs elérhető test image; fontlicenc nem engedi a reprodukálható bundle-t; JATS/profile követelmény nincs kijelölve; connector DTO owner nincs kijelölve.

## 6. Phase D — Platform hardening

**Kilépési feltétel:** minden stable platform ugyanazt a core/application suite-ot használja; platformadapter-contractok teljesülnek; teljesítmény és accessibility budget elfogadva.

| PR | Cél | Érintett modulok / várható fájlok | Előfeltétel | Kötelező teszt | Breaking-change kockázat | Technikai kockázat |
|---|---|---|---|---|---|---|
| D01 | Vezesse be a teljes platform port-készletet: picker/filesystem/secure storage/auth handoff/updater/fonts/share/notifications. | `adapters/platform`, jelenlegi services, Tauri/mobile config | B08, B10, C03 | contract fake + web/Tauri adapter tests; tiltott direct import lint | nincs külső, belső importváltás | high |
| D02 | Hardenelje a web file/session/recovery és PWA/browser capability fallbackokat. | browser adapter, IndexedDB, last-session, auth | D01 | Chrome/Firefox/WebKit open/edit/save/reopen; quota/denied permission/offline | nincs | medium |
| D03 | Hardenelje a Windows/Linux/macOS Tauri artifactot és frissítést. | Rust/Tauri capabilities, updater, installer workflows | D01 | install, open-with, atomic save, update/rollback, signed artifact; Win11/Ubuntu stable, mac scope szerint | installer/update behavior | high |
| D04 | Hardenelje Android SAF/auth/update/process-death viselkedést. | Android adapter/project, Tauri mobile bridge, release workflow | D01 | Android 10+ picker permission persistence, large file, process death, update | platform behavior | high |
| D05 | Fejezze be az iOS/iPadOS preview adaptereket, stable promotion nélkül. | Apple Files/Keychain/auth/share adapter, simulator/release workflow | D01 | simulator + device smoke; Files permission, background/resume, privacy | preview only | medium |
| D06 | Állítson be performance budgetet és javítsa a main chunk/editor/renderer lazy loadingot. | Vite config, routes/components, exporter imports, progressive mounting | B03, B05, C03 | 10k/120k/500k benchmark; heap/editor count; main chunk budget; no ineffective dynamic import | nincs, loading UX változhat | medium |
| D07 | Tegye release-blockinggá a kritikus accessibility journey-ket. | React UI/focus styles, Playwright axe, manual checklist | B03, D02 | keyboard-only create/edit/review/export; axe; screen-reader smoke; zoom/contrast | UI kisebb változás | medium |
| D08 | Formalizálja a stable/preview platform capability manifestet és runtime kijelzést. | version/release metadata, UI About/help, docs | D02–D07 | build artifact capability snapshot; docs/runtime equality | nincs | low |

## 7. Phase E — Release Candidate

**Kilépési feltétel:** ugyanazon commitból előállított `1.0.0-rc.1` artifactok; minden mandatory gate zöld; nincs P0/P1 adatvesztési/security/anonymity blocker; acceptance report aláírva.

| PR | Cél | Érintett modulok / várható fájlok | Előfeltétel | Kötelező teszt | Breaking-change kockázat | Technikai kockázat |
|---|---|---|---|---|---|---|
| E01 | Építsen közös hostile-input/security corpust és fuzz harness-t. | JSON/ZIP/XML/HTML/DOCX/assets/JATS parser tests; CI security jobs | A04, A07, C02, C10 | ZIP bomb/traversal/duplicate; XXE/entity; SVG/script; SSRF; malformed JSON; log redaction | nincs | high |
| E02 | Készítsen exact-commit RC aggregator workflow-t path filter nélkül. | `.github/workflows/1.0-rc.yml`, reusable workflows, evidence manifest | minden A–D gate | teljes matrix; artifact/SBOM/provenance hash; rerun policy | nincs | medium |
| E03 | Futtasson synthetic/public real-world acceptance corpust és zárt privát acceptance protokollt tartalomfeltöltés nélkül. | test corpus manifest, local-only acceptance script/report template | C14–C15, D08, E01 | format/platform journeys; private run csak content-free pass/fail/metrics reportot ad | nincs | medium |
| E04 | Zárja le az API/schema/container/connector compatibility baseline-t és generálja a release dokumentációt. | specs, OpenAPI/schema snapshots, changelog, support matrix, deprecation policy | E02, E03 | breaking-diff detector; docs links; fixture checksum | freeze után minden eltérés breaking | high |
| E05 | Készítse el és tesztelje `1.0.0-rc.1` artifactokat. | version files, release workflows, installers, plugin packages, website/schema artifacts | E02–E04 | mandatory gate-ek exact tag commiton; install/update/rollback; signatures | release candidate | high |

### RC soak és exit

- Minimum egy teljes, előre rögzített soak időszak minden stable platformon.
- P0/P1 bug esetén új RC; nincs „waiver” adatvesztésre, credential leakre, anonymity breachre, schema corruptionre vagy signature mismatchre.
- P2 csak dokumentált workarounddal és ownerrel maradhat, ha nem érinti a stable contractot.
- Privát acceptance kézirat helyben marad; Git/CI-be csak content-free mérőszám és issue reproducerként synthetic minimal case kerülhet.

## 8. Phase F — 1.0

| PR | Cél | Érintett modulok / várható fájlok | Előfeltétel | Kötelező teszt | Breaking-change kockázat | Technikai kockázat |
|---|---|---|---|---|---|---|
| F01 | Promotálja a legutolsó változatlan RC commitot `1.0.0`-ra. | release metadata/changelog/tags; nincs funkcionális kód | RC exit aláírva | artifact hash az RC-vel egyezik vagy indokolt rebuild reproducibility igazolt | nincs új break | low |
| F02 | Publikálja a support/deprecation/security response csatornákat és compatibility fixture csomagot. | docs/site/schema releases/plugin releases | F01 | public links/checksums/download install smoke | nincs | low |
| F03 | Nyissa meg az 1.0.x hardening milestone-t kizárólag kompatibilis változásokra. | GitHub milestones/issue templates | F01 | issue template policy | nincs | low |

Az `1.0.0` nem kaphat funkcionális javítást az utolsó RC-hez képest. Ha kód változik, új RC szükséges.

## 9. PR dependency register

| PR | Közvetlen függőség | Párhuzamosítható ezzel |
|---|---|---|
| A01 | — | — |
| A02 | A01 | A08, A09 |
| A03 | A02 | A06, A08, A09 |
| A04 | A03 | A06, A07 |
| A05 | A03, A04 | A07–A10 |
| A06 | A01 | A02–A05, A08–A10 |
| A07 | A02, A03 | A04–A06, A08–A10 |
| A08 | A01 | A02–A07, A09–A10 |
| A09 | A01 | A02–A08 |
| A10 | A03, A06, A09 | — |
| B01 | A10 | — |
| B02 | A04, A05, B01 | B09 |
| B03 | B01, B02 | B09, B10 |
| B04 | B03 | B05, B09–B11 |
| B05 | A06, B01 | B09–B11 |
| B06 | A05, B05 | B09–B11 |
| B07 | B01, B06 | B09–B11 |
| B08 | B02, B07 | B09–B12 |
| B09 | A09 | B02–B08 |
| B10 | B01 | B03–B09 |
| B11 | B09 | B03–B08, B10 |
| B12 | B05, B06 | B07–B11 |
| B13 | A10, B03 | B04–B12 |
| C01 | A08, B01, B06 | C06 |
| C02 | C01 | C03, C06 |
| C03 | A08, B05, B06 | C01, C06 |
| C04 | C03 | C01–C02, C06 |
| C05 | C04 | C06–C08 |
| C06 | A08, A09 | C01–C05 |
| C07 | C06 | C08, C10 |
| C08 | C06 | C07, C10 |
| C09 | C07, C08, B09 | C10–C15 |
| C10 | B11, C06 | C07–C09 |
| C11 | B09, B11, A09 | C07–C10 |
| C12 | B09, C11 | C09–C10, C13–C15 |
| C13 | B08, C11 | C09–C12, C14–C15 |
| C14 | C03–C05 | C09–C13, C15 |
| C15 | C03–C05, C09–C11 | C12–C14 |
| D01 | B08, B10, C03 | — |
| D02–D05 | D01 | egymással |
| D06 | B03, B05, C03 | D02–D05, D07 |
| D07 | B03, D02 | D03–D06 |
| D08 | D02–D07 | — |
| E01 | A04, A07, C02, C10 | D fázis |
| E02 | A–D fázis gate-jei | E01, E03 előkészítése |
| E03 | C14–C15, D08, E01 | E02 |
| E04 | E02, E03 | — |
| E05 | E02–E04 | — |
| F01 | RC exit | — |

## 10. Nagyobb refaktorok indoklása

| Refaktor | Miért nem elég kisebb módosítás? | Miért nem teljes újraírás? |
|---|---|---|
| Tiptap ↔ OMI content boundary | Sok független consumer közvetlenül parse-olja ugyanazt a stringet; egy exporter javítása nem hoz lossless formátumot. | A Tiptap extensionök, editor UI és parsing logika megmarad; codec mögé kerülnek. |
| Zustand/application split | A globális store ownershipja miatt a platformfüggetlen use-case önmagában nem tesztelhető és a timer/persistence/UI együtt mozog. | A jelenlegi action behavior characterization után egyesével delegálható; UI selectorok maradnak. |
| History repository | A full snapshot minden revisionben skálázási gond, de előbb mérést és storage boundaryt igényel. | A revision semantics, IDs, revert és integrity megtartható; csak tároló cserélhető. |
| Identity authority | Két schema ugyanazt a user/session/identity fogalmat hordozza; ad hoc javítás újabb driftet hoz. | Az identity DB és a bridge működik; projection/outbox és fokozatos migration kell, nem új auth rendszer. |
| Connector common API | OJS/OMP capability-k párhuzamos DTO-i később minden új rendszerrel sokszorozódnának. | A két plugin és kliens megmarad adapterként; csak közös contract mögé kerül. |
| Review projection | Anonimitás security boundary, ezért UI field hide nem elég. | A meglévő szerveroldali allowlist/sanitizer a kiindulás; corpus és versioned projection erősíti. |

## 11. Rollback stratégia

- **Schema/open:** A03 shadow validator rollbackelhető; A04 után a régi parser csak explicit legacy-importként marad. Már új formátumba mentett dokumentumot nem downgrade-elünk automatikusan.
- **Content AST:** B05 még változatlan wire outputot ad. B06 aktiválásakor a writer versiont vált; rollback esetén az új fájl read-only/recovery, nem régi writerrel overwrite.
- **Store:** compatibility selector/action facade tartja a UI-t; slice-onként kapcsolható vissza.
- **DB/identity:** expand–migrate–contract séma; először nullable/additive mező, dual-read és reconcile, csak később drop. Minden migrationhez tested down/restore eljárás.
- **Connector/outbox:** connector adapter feature flaggel váltható, de az outbox eventet nem szabad elveszíteni; rollback worker ismeri mindkét payload verziót.
- **Platform:** adapter selection composition rootban; régi adapter csak addig marad, amíg ugyanazt a security policyt teljesíti.

## 12. Milestone-javaslat

| Milestone | Tartalom | Exit artifact |
|---|---|---|
| `1.0-architecture-freeze` | A01–A10 | accepted ADR-k, pinned schema/container/content/API candidates |
| `1.0-core-boundaries` | B01–B13 | app facade, portable content, persistence/history/identity boundaries |
| `1.0-interoperability` | C01–C15 | common import/render/connector/review/web-assurance contracts és evidence |
| `1.0-platform-hardening` | D01–D08 | stable platform matrix és budgets |
| `1.0-rc.1` | E01–E05 | signed exact-commit RC artifact + evidence manifest |
| `1.0.0` | F01–F03 | változatlanul promotált RC, public compatibility/support policy |

## 13. Minimális issue-sablon minden PR-hoz

- Contract/ADR hivatkozás.
- Előtte–utána dependency boundary.
- Megtartott jelenlegi viselkedés és szándékos változás.
- Érintett stable/preview capability.
- Synthetic/public fixture linkje.
- Rollback feltétel és adatkompatibilitási megjegyzés.
- Teszt evidence, performance/security hatás.
- Dokumentáció/spec eltérés, amelyet a PR lezár vagy nyitva hagy.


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


## Függőséghelyes integrációjavítás — 2026-10-18

1. **C16a — perzisztencia, high:** additív EuroOfficeSave és RecognitionExecution migráció; session baseRevision; régi sessionök lejáratása. Telepítés előtt az aktív szerkesztőket le kell zárni. Szintetikus PostgreSQL-migráció, párhuzamos CAS/receipt és accounttörlési teszt kötelező.
2. **C16b — service és parser, medium:** a működő editor-config és felismerési kliens megőrzése, EuroOffice use-case-ek leválasztása; streamelt DOCX/ZIP/XML-korlátok. Részmentés helyreállítási pillanatkép, végleges head csak revision-feltétellel. Előfeltétel C16a; owner-only recovery és hostile-input tesztek blokkolnak.
3. **C16c — contractok és intent, medium:** v1 előbb, majd kliensek; legacy adapterek; közös platformtransport; fizetős POST előtt intent, bizonytalan kimenetel megőrzése. Előfeltétel C16a/b; replay, payloadütközés, grantlejárat, accountizoláció és token/originváltás tesztelendő.
4. **C16d — elfogadás, high:** valódi EuroOffice részmentés/lezárás/reopen/crash és Transkribus megszakított beküldés/egyeztetés, Android/web és tulajdonosi recovery. Preview-promóció csak bizonyíték után; külső exactly-once számlázás nem ígérhető.

A közösen telepítendő sémát és szolgáltatásváltást koordinált PR külön commitjaiként lehet vizsgálni. Rollback előtt az EuroOffice és a fizetős Transkribus-végrehajtás letiltása és az aktív szerkesztők lezárása szükséges: a régi kód nem ír kötött sessionmezőket és nem tartja tiszteletben az intentnaplót. Az új táblák és a megőrzött mentések/ismeretlen intentek nem törölhetők; újraengedélyezés csak sématudatos, biztonságos API-val. OMI-formátummigráció nincs. Az RC-aggregátor továbbra is E02.


## 2026-10-21 — Federált szerverjegyzék javítása (ADR-026)

A szerverjegyzék külön discovery-authority: nem account-, kézirat-, lektorálási vagy publikációs jogosultságforrás. A DNS a domain feletti rendelkezést igazolja. Az „online” kizárólag friss hitelesített heartbeatet jelent; nem szolgáltatás-egészség, kompatibilitás, kapacitás vagy megbízhatóság igazolása. A böngésző a kiválasztott originre lép; a natív kliens megtartja az origin/token határt. Nincs kézirat- vagy fióktovábbítás és automatikus terheléselosztás.

Új contract: `/api/v1/server-registry`; a régi útvonal azonos handlerre és rate limitre mutató facád. A route → application service → repository, illetve GitHub audit adapter felelősségek különválnak. A nyilvános DNS-érték mellett külön titkos kérelmezői capability szükséges, 24 órás lejárattal. Atomikus PENDING → VERIFYING → ACTIVE állapotátmenet véd; bizonytalan audit esetén nincs automatikus újraküldés. Az aktív regisztrációk megmaradnak, a korábbi függőket újra kell indítani. A tokenrotáció, visszavonás és heartbeat az aktuális állapotot és tokenhash-t is összehasonlítja.

Ez javítási javaslat, nem lezárt 1.0 garancia. Kötelező a negatív és két útvonalas teszt, a tényleges PostgreSQL-migráció és konkurens lifecycle-teszt, valamint kontrollált DNS/GitHub elfogadási és helyreállítási próba. Telepítési sorrend: migráció → API → kliensek/CLI/honlap. Addig Preview. A natív SecureStorage és originhez kötött account/cache ownership külön nyitott feladat.

| PR | Goal / files | Dependency | Tests | Phase / risk |
|---|---|---|---|---|
| C17a | Add registry proof/expiry migration, conditional repository and service; shared v1/legacy routes; CLI/client update | A09, existing registry | negative proof, replay, concurrency, PostgreSQL migration/lifecycle | C / high |
| C17b | ADR-026 and five baseline documents; website v1 read and heartbeat wording | C17a API deployed before website | EN/HU docs and site builds; operator acceptance | C / medium |
| C17c | Controlled DNS/GitHub acceptance and quarantine/lost-response recovery rehearsal | C17a–b | recorded synthetic instance, revoke, audit timeout and outage | E blocker before Stable / medium |


## 2026-10-22 — Dokumentumszintű importeredet pontosítása (ADR-023)

Ez a pontosítás felülírja a teljes kézirat sajátmű-nyilatkozatának tartalomhoz horgonyzását. Az OMI-SPEC-225@0.2.0 megengedi saját mű importját bibliográfiai forrásmegjelölés nélkül. A szerző kifejezett sajátmű-választása DOCX/ODT/PDF importnál a `https://openmanuscript.org/extensions/manuscript-import-origin/1` dokumentumkiterjesztésben marad meg: `version: 1`, `sourceFormat`, `importedAt`, `assertion: author-declared:self-authored-outside-omi`. Ez önnyilatkozat, nem hivatkozás vagy igazolt szerzőség. Fájlnév, elérési út, URL, accountazonosító, szakasz-, blokk- és horgonyazonosító nem kerül bele. Más importutak objektumonkénti szabályai megmaradnak.

A dokumentum minden része szabadon szerkeszthető, cserélhető, mozgatható és törölhető. A rekord dokumentummetaadat, nem tartalomkapcsolat; az összes importált tartalom cseréje sem hoz létre hibás horgonyt. Történeti importnyilatkozatot rögzít, nem a későbbi módosítások szerzőségét. A munkafájl, a revision snapshot és a history nélküli core-snapshot megőrzi a meglévő névteres kiterjesztésben, sémaverzió-emelés nélkül. A nyilvános publikációs projekció kihagyja a rekordot az eredeti módosítása nélkül; az anonim szerveroldali review-projekció továbbra is allow-list alapján készül, és nem tartalmazza.

Ellenőrzés: saját DOCX/ODT/PDF import, tartalom és címsor törlése/cseréje, mentés–újranyitás, history nélküli core-snapshot round-trip, revision snapshot, nyilvános export és anonim review-szűrés. A meglévő szerkesztő, importparser és history engine megtartandó. Adatbázis-migráció és régi jelölések konverziója nem szükséges. A javítás a Studio PR merge-je és CI-ellenőrzése előtt tervezett állapotú.

## 2026-10-25 — Kiadói profilimport javítása (ADR-009)

A fájl-, URL- és katalógusimport közös, mélyebb contractvalidátoron haladjon át aktiválás előtt: kötelező szabálycsoportok, enumok, véges és korlátos méretek, hivatkozásstílusok, védelmi mezők, csatolt stílus szerkezete és JSON-komplexitás; prototípuskulcsok elutasítandók. Hibás adat nem menthető és nem aktiválható. Mindhárom útvonal a ténylegesen fogadott bájtok SHA-256 értékét rögzíti. Katalógusimportnál ez egyezzen a katalógus digestjével is. A hash tartalomazonosító, nem kiadói személyazonosság-igazolás. Az importált védelmi metaadat nem jogosultsági bizonyíték.

A generikus és bölcsészeti profilok új bibliográfiai/jegyzetalapértékei 0.2.0 verziót kapnak. Az explicit 0.1.0 definíciók megmaradnak; hiányzó verzió nem helyettesíthető csendben újabbal. A meglévő publication-build manifest továbbra is a feloldott profil digestjét őrzi. A renderelési alapértékek változása új profilverziót igényel. Ehhez a javításhoz alkalmazásverzió-emelés és OMI-sémamigráció nem szükséges.

Ellenőrzés: hibás beágyazott bemenetek, checksumeltérés, hibás UTF-8, determinisztikus bájthash, régi/új profilfeloldás, meglévő publication-build és renderer tesztek. Ez az alpha profilmodell alkalmazási contractja, nem új befagyasztott OMI-séma. A streamelt hálózati méretkorlátok és a független kiadói aláírás további stabilizálási feladatok. A checkpoint a Studio PR merge-je és CI-je előtt tervezett állapotú.
