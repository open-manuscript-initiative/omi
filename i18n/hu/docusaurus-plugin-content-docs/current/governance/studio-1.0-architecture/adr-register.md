---
title: Open Manuscript Studio 1.0 — ADR-nyilvántartás
sidebar_label: ADR-nyilvántartás
description: A Studio 1.0 architektúra döntési nyilvántartása és a Phase A architecture freeze során elfogadandó döntések.
---

# OMI Studio 1.0 ADR Register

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

A pontosítások megtartják az ADR-azonosítókat és elfogadási státuszukat. Az ADR-043 felülvizsgálandó szélesebb távoli jogosultság, hosthozzáférés vagy tartós futtatás előtt; ADR-042 megosztott adatközlés, hitelesítőadat-tárolás vagy háttérkiadás előtt; ADR-012/015 új identitásjogosultság vagy szolgáltatói szerződés esetén.

## LaTeX-jegyzetek kompatibilitása, exportellenőrzés és kiadási bizonyíték — 2026. december 27.

**ADR-001/004/005/006/008 — mentett Preview mezők.** [Studio #1644](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9a130aec4c4c619aa8949dc21c180ce33b7bedd9), [#1645](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f890ed5653182b758ed1749610701e8f534280e3), [#1650](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/de3a741b62b933740797c6422c70428bd13e9725) explicit és beágyazott lábjegyzetszámozást, jegyzetbeli képlet- és hivatkozáskötéseket, bibliográfiai forrástulajdonlást és csoportos hivatkozásokat vezet be. A bájtra változatlan 1. profil mellett külön kísérleti [2. kompatibilitási profil](https://openmanuscript.org/schemas/studio-latex-authoring-2.schema.json) jelenik meg. A Draft 0.3 annotáció nemnegatív, literális `noteExplicitNumber` értéket fogad el (maximum 2147483647), az egyedi jellel kölcsönösen kizáró módon. Az ismert mezők ellenőrzése a jelenlegi és megőrzött állapotokra, a formázott jegyzettartalomra is kiterjed; a hiányzó és elavult kötéseket kézi javításra meg kell őrizni. A beágyazott jegyzet a befogadó annotációhoz tartozik. A forrásszándék leíró adat, nem identitásigazolás vagy új kanonikus AST. A szerző teljes szerkesztési lehetősége megmarad.

**ADR-006/008/009 — export előtti ellenőrzés.** Az alkalmazás exportmunkamenete felel a LaTeX-lefedettség ellenőrzéséért és a pontosan rögzített forrásállapotra vonatkozó elfogadásért. Ismert célformátumnál a rá vonatkozó figyelmeztetések érvényesek; meg nem adott célnál minden érintett figyelmeztetés megjelenik. A felület bemutatja az eredményt és döntést kér; megváltozott forrás vagy elutasítás megszakítja az előkészítést. Az általános exportjelentés figyelmeztetési kódokat és eredményt tárol privát fájlnevek vagy TeX-részletek nélkül. Nincs automatikus fordítás, publikációs jogosultságátadás vagy új kiadási kapu.

**ADR-019/043 — bizonyíték.** [RC15](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d4ede032105c1d35ba26713f304e474b64576296) normál kiadási bizonyítéka rendelkezésre áll, azonban a [Readiness futás](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52001377870) szigorú átvételi lépése kimaradt. A pontos jelölt teljes E02 átvétele és kézi Go/No-Go döntése nem igazolt; a terjesztési csatornák elérhetősége és az opcionális valódi Docker-próba külön bizonyíték. A hét kötelező munkafolyamat és 15 kézi kapu változatlan. Későbbi főági futás nem rendelhető az RC15-höz. Nincs core/container verzióemelés, adatbázis-migráció, API-v1 vagy PKP connector változás.

## Kapcsolt LaTeX-szerkesztés és a privát archívum határa — 2026. december 26.

**ADR-001/004/005/006/008 — Preview szerkesztés, nem új dokumentumhatóság.** [Studio #1638](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0aef9cbc1fae93fd70dcb9f488f0069f495dc5db), [#1639](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f25a5d6d422236996760287cb8be0c6fe99e0824), [#1642](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0be24cff6e83b342656db00f180a791edd20b57c) kapcsolt LaTeX-blokkszerkesztést, statikus makróértelmezést, natív lábjegyzeteket, többfájlos forrásokat, ellenőrzött visszaírást és bináris mellékleteket (PDF-ábrákat is) ad hozzá. Az átmeneti szerkesztői kódolás a forrást kiadásból kizárt kódblokkokban, az `omiLatexMap` (1-es és 2-es változat) és `omiLatexAssets` (eredeti/csere bájtok, hash) JSON-szövegekben, valamint az `omiInlineMath` jelölésben őrzi. Külön kísérleti 1-es kompatibilitási profil ([séma](https://openmanuscript.org/schemas/studio-latex-authoring-1.schema.json), [szintetikus példa](https://openmanuscript.org/examples/studio-latex-authoring/1.json)) írja le az ismert dekódolt mezőket; ez nem a kanonikus OMI AST. Alak- és méretellenőrzés az aktuális és megőrzött revíziókon. Az elavult vagy hiányzó kapcsolat nem érvényteleníti a szerkeszthető kéziratot; automatikus visszaírás csak az aktuális forráson ellenőrzött újrajátszással történhet. Az ismeretlen jövőbeli térképverzió méretkorláton belül átlátszatlanul megőrzendő. Útvonal-, méret-, hash-, ütközés- és hivatkozásellenőrzés a visszaolvasás/export előtt. A szerző továbbra is szabadon szerkesztheti a kéziratot és a forrást; a sikertelen regenerálás diagnosztika, nem szerkesztési zárolás. Nyitott marad a veszteségjelentés, a kanonikus ContentCodec, az interoperábilis melléklettárolás és a független körútbizonyíték. Nincs OMI-SPEC-320-, core/container-verzióváltás vagy adatbázismigráció.

**ADR-006/008/009/017/042 — privát átadás.** A külön kérhető `% OMI-ARCHIVE/1` `.omi.tex` burkoló a látható forrás mögé ágyazza a teljes, titkosítatlan OMI ZIP-et, külön SHA-256 kötésekkel és bájthosszal. Privát helyreállítási állomány; nem publikációs formátum, új hatósági container vagy fordítóbemenet. Változatlan archívum helyreállítása ellenőrzött natív importtal; külső szerkesztés csak megfelelő aktuális alap mellett, felülvizsgálva. A teljes mentés és az eredeti/frissített kapcsolt forrás exportja `PRIVATE-` fájlnévvel és kifejezett figyelmeztetéssel történik; a privát metaadat és a nem publikálandó melléklet akkor sem kerül nyilvános vetületbe, ha a kódblokkot láthatóvá teszik. A privát burkoló tartalmát/jelölését és a `.omi.tex` kiterjesztést a generikus forrásátadás és helyi fordító/LSP utasítsa vissza, átnevezés esetén is. A szokásos `.omi` mentés GitHub-átadása továbbra is csak privát tárba engedélyezett. A szokásos LaTeX-forrás és a látható ábrák csomagja külön kezelendő; publikálás előtt hűségvizsgálat szükséges.

**ADR-016/017/019/043 — helyi adapter bővítése.** [Studio #1634](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43ec723089beb009dffff6bf5c9f317bfdfcab1) / [#1636](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ecd35173323641c33ee6c10f1e7412bc5fb6ef0a) kifejezett importkérés-követést ad hozzá 19 módban. A párosított képfájl külön indítható pdfLaTeX, XeLaTeX és LuaLaTeX fordítást és kiválasztott makrómegfigyelést kínál. Változatlan a képfájl-azonosító, az origin- és munkamenetkulcs-ellenőrzés, a friss nem root, hálózat nélküli container, a kvóták és a hostcsatolás tilalma. A LuaLaTeX a vendégben Lua-kódot is futtathat, a shell-escape tiltása önmagában nem sandbox. Csak rögzített motorok. Megmarad a 6 MiB kérés, 256 fájl, 256 KiB/forrás, 4 MiB összes forrás, 30 s futtatás/megfigyelés és 45 s elemzés/fordítás; csak a `latex` művelet válaszkerete 9 MiB, benne legfeljebb 6 MiB PDF és 10 000 forráspozíció, valamint legfeljebb 32 kijelölt melléklet / 3 MiB. Más válaszok 512 KiB-osak. A mérések tanácsadó pillanatképek, felülvizsgálatot igényelnek; a fordítás kifejezett művelet. A helyi PDF előnézet, nem hitelesített kiadási build, PDF/X-bizonyíték vagy PKP-átadási jog. Nincs API-v1-, identitás/lektorálási vagy connectorváltozás.

Döntéspontosítás: a privát forráshelyreállítás legyen független a publikációs vetülettől, generikus archívumátadás tilos, helyi fordítás kifejezett döntéssel. Felülvizsgálat a stabil profil/AST, a vendégképesség, a hatáskör vagy a publikációs hűség változásakor.

## Párosított helyi eszközkészlet, futtatókörnyezet-azonosítás és kiadási bizonyíték — 2026. december 25.

**ADR-043/016/017/019 – választható helyi adapter.** [Studio #1628](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5aa718e9b30855df33336cf99ffb681bceceffaa) és [Studio #1629](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c30bca50e0084eb46a016b443e1d52cb66a991f8) a hat meglévő rögzített böngészős WASI-mód mellé 13 választható natív nyelvi módot ad. [Studio #1630](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b5a4b49bb262f9a9aca0b12c5b9029d82e0fb087) korlátozott helyi projektnyelvi szervereket, az `omi.lock.json` fájlban pontos, kizárólag forrásokra vonatkozó `types` rögzítéseket és hét módban kifejezett típusmérést ad. [Studio #1631](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/310be95ac8685da2f08a7a293d647b551be30abd) a kijelölt forrásokon hivatkozáskeresést és ellenőrzött, egy művelettel visszavonható szemantikus átnevezést, [Studio #1632](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/59c7f6714328f6bef56911bf5d6dc451ba64aeac) 19 nyelvi módban helyi függvénysegítséget, formázást és korlátozott javítási/importjavaslatokat ad. Ezek Preview képességek. A helyi adapter nem SPEC-311 szerverfuttató, általános bővítmény-nyilvántartás vagy a kéziratállapot új jogosultsági forrása.

A párosítás a rögzített IPv4 loopback végponton, pontos originnel és munkamenethez kötött bearer kulccsal történik. A képességpróba nem küld forrást. Csak kifejezett futtatási/elemzési kérés továbbíthatja az aktív piszkozatot és a bejelölt társított fájlokat, legfeljebb 256 fájlt, fájlonként 256 KiB-ot, összesen 4 MiB-ot, 6 MiB-os kérés és 512 KiB-os válasz korláttal. Minden feladat friss Linux-konténerben, helyi Docker socketen fut; nincs hálózat, host könyvtárcsatolás, környezeti hitelesítő adat vagy csomagtelepítés; csak olvasható gyökér, nem root felhasználó, elvont képességek, ideiglenes munkaterület, 2 CPU, 1 GiB memória, 128 folyamat, két egyidejű feladat, 30 s futtatás/típusmérés és 45 s elemzés. Kiegészítés, formázás és dokumentumnyitás nem indíthat futtatást. A statikus elemzés és a minta csak tájékoztat, a mérési adatok a szerkesztő memóriájában maradnak; az átnevezés/javítás ellenőrzött alkalmazása azonos pillanatképhez kötött. A pontos típusrögzítés csak a kijelölt forráspéldányokat választja ki, hálózati csomagfeloldás nélkül. A szerző szerkesztési és ellenőrzési jogosultsága megmarad.

**Futtatási eredet – javasolt kapcsolódó javítás.** A módosítható helyi címke nem azonosítja a mentett tudományos eredmény futtatókörnyezetét. [Studio #1633](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1633) ([javasolt commit](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/3baf232c63e7a0766e226e94de7e851f8ee1f39e)) első használatkor feloldja a rögzített címkét a helyi Docker-konfiguráció image-azonosítójára, a híd munkamenetére ezt rögzíti, és letöltés vagy címkére visszaesés nélkül ezzel indítja a konténert. Csak a forrás nélküli képességpróba állapíthatja meg a párosított azonosítót; a kliens ehhez ellenőrzi a későbbi válaszokat. A kapcsolt vizuális eredmények a hostból származó azonosítót a meglévő korlátos `runtime` mezőben őrzik, profil- vagy sémaváltás nélkül. A régi, csak címkét tartalmazó rekordok olvashatók és szerkeszthetők, de elavultak; az image-azonosító helyi azonosítás, nem aláírás, registry-digest, bizalmi bizonyíték vagy reprodukálható build tanúsítása. Újraépítés után újra kell indítani a hidat és párosítani.

**ADR-019 – bizonyíték.** A kötelező összesítő `Build` továbbra is a `Compile and test Studio` és a hét meglévő további feladattól függ; [Studio #1630](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b5a4b49bb262f9a9aca0b12c5b9029d82e0fb087) a fordítási feladatba Java 17/.NET 10 előkészítést és projekt-LSP stdio teszteket tett. Ezek a Build részeként kötelezők; a 13 mód valódi konténerét és a hét típusmérést vizsgáló külön Docker smoke továbbra is üzemeltetői/fejlesztői bizonyíték. A stdio/mock eredménye nem helyettesíti a céleszköz Docker- és böngésző/webview-izolációját; sikertelen/hiányzó kötelező futás nem minősíthető tájékoztatóvá. A pontos kiadásjelölt CI-ja, a valódi Docker és a natív/böngészős párosítás elfogadása elkülönül. Nincs OMI core/container verzióváltás, adatbázis-migráció, API-v1-, identitás-/ellenőrzési jogosultság- vagy PKP connector-módosítás.

**Megvalósítási ellenőrzőpont (ADR-042) – csak olvasható GitHub-előzmény.** [Studio #1628](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5aa718e9b30855df33336cf99ffb681bceceffaa) repository/útvonal/head sor-előzményt és ágak távolságának lekérdezését adja a rögzített GitHub API-n, a felhasználó meglévő átmeneti hitelesítő adatával. Az előzménylekérdezés nem küld forráspiszkozatot, a válasz nem ad szerkesztési, átviteli vagy identitásjogosultságot.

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

ADR-036 felülvizsgálandó elfogadott vetületprofil, automatikus publikáció, megosztott jóváhagyási jogosultság, szolgáltatói CAS vagy mobil mentőmásolat előtt; ADR-016/019 tényleges kötelező ellenőrzések módosítása vagy natív átvétel állítása előtt; ADR-039 szolgáltatói jogosultság bővítése vagy megfelelőségi állítás előtt. E checkpoint nem változtatja meg az OMI mag/konténer vagy kutatási projektboríték verzióját, a Tiptap-határt, az alkalmazásállapot tulajdonjogát, az API-v1-et, az adatbázist, a PKP-connector szerződését és az E02 kötelező kapuit; Stable-minősítést sem jelent.

## Kapcsolt kutatási gráfok és publikációs vetületek – 2026. december 22.

**ADR-036 pontosítása (ADR-005/006/008/013/017/019).** [Studio graph review](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/32a30d18417408a3cac2c57ccf9b9ddb329cbd90), [checkpoint](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/184e2fabcd19e827056f54133e0b6e4225ae5de5), [autosave](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7e19e75b50d5bcc076a148707b4409e2f16fd052) és [readback](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f87112317400b19bef849db7e5939ff01214552f): kifejezett háromoldalú gráffelülvizsgálat egy támogatott inline erőforráson. A privát verziózott checkpoint segédartefaktum: három lenyomat, mód, döntések és korlátozott történet, nem szerzőségi igazolás. Az automentés az eszköz/fiók/munkaterület/panel/összevetés/mód hatókörébe tartozik, változatellenőrzött tranzakcióval, hét napos lejárattal és kifejezett folytatással/törléssel. Nem projekttulajdonos és nem automatikus merge-engedély. A korábbi teljes távoli példány privát. A fájlbizonylat ténylegesen visszaolvasott méretet és lenyomatot igazol; nem távoli tartósságot, identitást vagy frissességet. A [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) kanonikus biztonságos kapcsolt olvasást/írást és leválasztási helyreállítást javasol, a kézi import változatlan. Az OS-fájlírás nem atomi szolgáltatói művelet. Felülvizsgálat szükséges atomi szolgáltatói írás, több erőforrás, archívum, közös döntési jogosultság, új checkpoint vagy tartóssági állítás előtt.

**ADR-036 publikációs pontosítása (ADR-008/009/017/019/021/022).** [Studio #1601](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1729138333566a06146d439180ebd09cf0796353): csak kifejezetten kiválasztott nyilvános JSON, a [OMI #421](https://github.com/open-manuscript-initiative/omi/commit/996ffffa4cfd13101a9afa6a508d2f2f12ae63d0) és [OMI #422](https://github.com/open-manuscript-initiative/omi/commit/ff4a8cd2c453963557ce81a54cdeb7e7d1fcff8f) kísérleti 0.1.0 profiljai szerint. A forrás, kiválasztás, erőforrás és kimenet pontos bájtjaihoz kötött döntés; változáskor újbóli jóváhagyás. A teljes privát bizonyíték külön, figyelmeztetéssel menthető. A mechanikai eredmény ideiglenes erőforrás. Nincs implicit projektközzététel, személyazonosság-, jogosultság- vagy anonimizálási igazolás. A forrás és a kézirat szerkeszthető marad. Normatív profil, automatikus/szerveroldali publikálás, tárhely/index/hozzáférés/frissítés/visszavonás vagy Stable-minősítés előtt új felülvizsgálat. A kötelező kiadási kapuk változatlanok.

## Mechanikai kompatibilitás, projektműveletek és Open Compute – 2026. december 21.

**ADR-008/022/036 — Verzió és célazonosítás.** A [Studio #1590](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c10baa761c27b2e071c4d84434080a1c42ae47e4) a klasszikus v1 eseteket megőrzi, az öt új szilárdságtani esetet és az ilyen projekt erőforrását v2-ben kezeli. Az ismert, téves v1 mentés átvezetése az eredeti bájtok megőrzésével történik, automatikus visszaminősítés nélkül. A szerkesztés a projekt- és erőforrás-azonosító, típus, médiatípus és verzió együttes ellenőrzésével történik; a többi erőforrás és metaadat megmarad. Az új kijelölés csak sikeres helyi tárolás után aktív. Új erőforrásverzió, több mechanikai erőforrás, archívum vagy direkt felhőtárolás esetén új felülvizsgálat szükséges.

**ADR-039/017/043 — Open Compute.** A [SPEC-311 Draft 0.1.0](https://github.com/open-manuscript-initiative/omi/commit/33f5855637a1f5e546b092d088298b3538dabd2d) aktív, a 39 követelménycsoport a kísérleti PDF-profilokat szabályozza. A nem bizalmas bemenet, jóváhagyás, közvetlen adatút, jogosultság, eredményellenőrzés, törlés és automatikus visszalépés tilalma megmarad. A helyi tudományos kód külön képesség. A szigorú JSON/UTF-8 feldolgozás (032–033) és üzemi izoláció még nem teljesen igazolt.

**ADR-019 — Bizonyíték hatóköre.** A [SPEC-350/360 Draft 0.3.0](https://github.com/open-manuscript-initiative/omi/commit/4a648541679354b0a5a2eee377b8dc7cd20a1f44) modul- és műveletspecifikus bizonyítékot, kötött szerkesztést és helyreállítást igényel. Az [izolált Nextcloud-vizsgálat](https://github.com/open-manuscript-initiative/omi/commit/26a6bbacb571f26ba1e986640bd6bb9d1dc37f62) és a referenciaarchívumok nem teljes Studio-felhőátvitel vagy archívumtámogatás bizonyítékai. A kötelező E02 változatlan.

## Helyi kódfuttatás és projektátadás – 2026. december 20.

A 041-es számot az eredeti JATS-képátadási döntés tartja meg. A #392-ben ugyanezzel a számmal jelölt kódfuttatási javaslatra az ADR-043 azonosítóval hivatkozzunk.

**ADR-042 — GitHub-adatcsere (javaslat).** A kijelölt források átadásához külön jóváhagyás szükséges. A teljes projekt csak saját, meg nem osztott helyi példányból menthető privát tárolóba.

**ADR-043 — Helyi kódszerkesztés és tudományos számítás (javaslat).** A [kísérleti séma](https://openmanuscript.org/schemas/studio-code-authoring-1.schema.json) a mentett kódadatokat írja le. A helyi futtatás erőforráskorlátai, a külső számítás engedélyezése és a publikálás külön vizsgálandó.

## V3 képprofil, helyi HTR és kiadási átadás — 2026-12-17

**ADR-040 — Képszerkesztés v3 (javasolt pontosítás).** [OMI #385](https://github.com/open-manuscript-initiative/omi/commit/399018ab2f7d42d2aa43c12c9d6e666aac6021c8) · [Studio #1542](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9e88a201160cf39eabe673211421e367dec2e485). Az opcionális, kizárólag raszteres [v3](/schemas/studio-image-authoring-3.schema.json) a változatlan v1/v2 mellett áll. A nem semleges fejlett tónus választja ki a v3-at; vektorizálás előtt visszaállítás szükséges, perspektíva választható. A séma mellett ellenőrizni kell az értéksorrendet, a korlátozott görbét és az eszközhivatkozásokat. Az aktuális profil v1/v2-re vagy profil nélküli állapotra állítható vissza, de az ismeretlen vagy történeti profil nem dobható el. A nyilvános rendíció, a core/konténer és a szerkesztési tulajdonlás változatlan. Új színkezelés, transzformáció vagy kompatibilitási változás előtt felülvizsgálandó.

**ADR-022/036 — Helyi kutatási eszközhatár (javasolt pontosítás).** [Studio #1543](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c23be9207b9af202dd8cbaa6884df9e542240e27) · [#1545](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7de7b092cc170255bf73cdd649052f38a1dbd32b) · [#1556](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/464f8007f944fe37a076adc7d7db7789d042cd0a). A hordozható paleográfiai JSON v1–v7 az olvasatok és geometria rekordjait tárolja; a forrásmásolat és a HTR-modell elkülönül. A helyi fiók/munkatér/modul választja ki az újrahasználható HTR-tárat, kéz/irány/profil szerint külön súlyokkal és visszavonási állapottal. Választható helyi megőrzés, külön modellfájl; nincs implicit átvitel vagy kéziratbeli tulajdonlás. A modell és exportált másolatának törlése külön művelet a forrás vagy projekt eltávolításától, mert tanult információ maradhat. Megmarad a párhuzamos írást védő ellenőrzés, a verzió/identitás ellenőrzése és a kézi forrásjelölt jóváhagyás. A SPEC-360 elfogadott projekt-erőforrás célja változatlan. Projekt/felhő integráció, megosztás, új hordozható formátum, automatikus beszúrás vagy Stable szint előtt felülvizsgálandó.

**ADR-019 — kötelező együttműködési job cseréje.** [Studio #1559](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/06506176da2120b10dd2ac807df8740ff5d3b9a9). A szintetikus demó megszűnik, helyét a `Collaboration proxy checks` veszi át. Nem enyhül a többi pontos SHA-hoz kötött munkafolyamat/archívum vagy üzemeltetői bizonyíték. Az üzemi jogosultságok és tartósság megmaradnak; a proxy migrációját és a tényleges együttműködést igazolni kell.

**ADR-016/019 — Google Play átadás pontosítása.** [Studio #1554](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f339663210fa441539e39c16c2de29011d3ebdb1). Az aláírt AAB és az elfogadott sávfrissítés köztes állapot. Alapértelmezett a Play Console-ban végzett ellenőrzésre küldés; kifejezett kézi automatikus beküldés a Google engedélyétől függ. Az elérhetőség külön ellenőrizendő. Nincs új E02-osztály, felmentés, aláírási változás vagy éles sávra emelés.

## Szkennelési képprofil v2 és nyomdai kiadási bizonyíték — 2026-12-16

**ADR-040 — Képszerkesztés v2 (a v1 javasolt pontosítása).** A [v2](/schemas/studio-image-authoring-2.schema.json) opcionális verziózott kiterjesztés a változatlan [v1](/schemas/studio-image-authoring-1.schema.json) mellett. Raszteres eredeti és négy rendezett normalizált pont határozza meg a perspektívakorrekciót a meglévő műveletek és vektorizálás előtt. Az eredeti és a változatlan előzmények megőrzendők; a séma mellett ellenőrizendő a geometria és a fájlazonosság. Nem támogatott verzió szerkesztéskor elutasítandó, nem értelmezhető át és nem törölhető. A perspektíva eltávolításakor az aktuális szerkesztés kifejezetten visszatérhet v1-re. Nyilvános kimenetben továbbra is csak a származék jelenik meg. Más geometriai/kompatibilitási változás vagy alapsémába emelés előtt új vizsgálat szükséges. Forrás: [IMG-04](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ffd5523dd737fe8d4cc0f4da81a085319383da3).

**ADR-019 — A meglévő nyomdai bizonyíték pontosítása.** A [december 7-i](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a88824bec947fb8b962ecff2030921cbf88a25ca) E02-szerződésben a rendes `press-production.yml` már kötelező. A munkái és a futási kísérlethez kötött hosszú lapszám átadási archívuma továbbra is kötelező. A szigorú SVG/PDF-hűségi diagnosztika külön, kézi `press-vector-fidelity.yml` bizonyíték, saját eredménnyel és commitazonosítóval. Nem helyettesítheti és nem ronthatja el a kötelező workflow-k összesítését. A kötelező kapuk körének változtatásához továbbra is külön döntés kell.

## Szerkeszthető képek, JATS-átadás és PDF-bizonyítékok — 2026-12-15

**ADR-040 — Képszerkesztés v1 (javaslat; ADR-001/003/004/008/018/023/035).** A `visual.imageEditing` [verziózott kiterjesztés](/schemas/studio-image-authoring-1.schema.json). Az eredeti, a választható szerkeszthető vektor és a származtatott kép külön marad. Ismeretlen szerkesztési adatot tilos észrevétlenül átírni. Inkompatibilis módosítás vagy az alapsémába emelés előtt új döntés szükséges.

**ADR-041 — JATS-képek átadása v1 (javaslat; ADR-009/010/014/015/017/038).** A [képképességet](https://openmanuscript.org/schemas/omi-jats-images-1.schema.json) és a [statikus SVG-profilt](https://openmanuscript.org/profiles/omi-svg-static-v1.json) az adott publikációra kell egyeztetni. A képesség nem ad írási vagy közzétételi jogot. A megengedett tartalom, cél vagy hozzáférés változásakor felülvizsgálandó.

**ADR-009/019.** A szigorú PDF-vektorvizsgálat külön marad az E02-től. Az egységteszt és a reprodukálható minta nem igazolja a nyomdai geometriát, a színhűséget vagy a PDF/X-megfelelést.

## Külső PDF-feldolgozás és publikációs bizonyítékok — 2026-12-14

[ADR-039](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/47f30412f50c2707b8fb4ec91c49f04b6ae64004/docs/architecture/adr-039-open-compute.md) (javaslat; kísérleti szolgáltatók) · OMI-SPEC-311: Reserved / Exploratory · OMI-SPEC-230 `0.4.0` Draft · OMI-SPEC-240 `0.4.0` Draft

**ADR-039 (az ADR-008/009, 014–017 és 019 pontosítása).** A helyi előnézet, a párosított munkaállomás és az elkülönített közös feldolgozás mellett külön választható a nem bizalmas HTML közvetlen exportja. Tilos automatikusan más feldolgozóra váltani. Az intézményi engedély a tagsághoz és a bemenethez kötött. A személyes jogosultság nem ad megbízáshoz kötött engedélyt. A személyes kulcsot a szolgáltató ellenőrzi; a Studio közbeiktatása kiterjesztené a bizalmi határt. Bizalmas használat, új művelet, tartós helyreállítás vagy stabil besorolás előtt új döntés kell. A 311-es azonosító lefoglalása nem igazol megfelelést.

**ADR-010/019/021.** Az átadás, a nyilvános visszaolvasás és a megjelenítés hűsége külön bizonyítandó. A REQ-PUB-025/026 célhoz kötött nyugtát és részleges eredményeket, a REQ-RPP-251/252 külön felirat- és célvizsgálatot ír elő. Ezek az E02 kiegészítései; a kötelező feltételek módosításához külön döntés kell.

## Feldolgozási engedélyek, olvasói export és Windows-telepítés — 2026-12-13

**ADR-015/017 — API és bizalmi határok.** A szabályok lekérdezését és a validátor próbáját is ugyanaz a kód kezelje a v1 és a korábbi címeken. A régi GET kérés egyszer, kizárólag a kiválasztott Studio szerver `404 NOT_FOUND` válasza után, az eredeti határidőn belül, változatlan hitelesítéssel engedhető meg. Tiltás vagy igazolatlan engedély esetén nincs feltöltés. A kliens nem ismételhet meg feldolgozási POST kérést másik címen vagy feldolgozón. A mintafájl és a végleges PDF ellenőrzése külön bizonyítékot igényel (ADR-009).

**ADR-005/007/009 és [Studio ADR-028](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5fecb6d297747f8da34b2cd6040bd52a77a7e38b/docs/architecture/adr-028-draft-exchange-capability-permission-models.md).** Az olvasó exportjoga nem ad szerkesztési jogot. Csak a kifejezett PDF-kérés hoz létre helyi export-ellenőrzőpontot. A PDF és kísérőfájlja a rögzített bemenetekhez tartozik, nem igazol közösen elfogadott revíziót vagy szerkesztőségi jóváhagyást.

**ADR-008/016/017/019.** Az offline nyomtatóprogramot a felhasználó fájljaitól elkülönítve kell tárolni. Kézirat gyorsítótárazása vagy offline szerkesztés előtt új döntés szükséges. Gépszintű Windows-telepítéskor az alapértelmezett célkönyvtárat ne a felhasználó HKCU-beállításai határozzák meg. A frissítés és az adatmegőrzés vizsgálata a meglévő Windows-ellenőrzést bővíti. A kiadási mátrix vagy a támogatási szint módosítása külön döntést igényel.

## Helyi kiadványfeldolgozás és OJS-átadás — 2026-12-12

ADR-008/009/016/017/019: külön képesség a böngészős előnézet, a kiválasztott és párosított munkaállomás, valamint a szerveres feldolgozás. Az aláírt desktop csomag és katalógus kompatibilis, ellenőrzött kód terjesztésére szolgál. A párosítás feldolgozást enged, közzétételt nem. A privát munkakönyvtár, a folyamat leállítása és a csomagellenőrzés nem igazolja az éles gép izolációját. A két kivonatolási út buildazonosítója és pontos bájtjai maradjanak azonosak; a kapacitáshiány nem engedhet gyengébb ellenőrzést vagy másik feldolgozási célt.

ADR-010/014/015 és Studio ADR-038: a natív OJS-lapszámgalley írása, a cikkpróba és a végső közzététel külön művelet. Bizonytalan eredmény után új célvizsgálat szükséges. A cikk-JATS képei külön, kivonathoz kötött mellékletek; a hozzáférést az OJS ellenőrzi.

[Munkaállomás](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e2bdf6f9461887c14fced8f7a843313a0fee6445) · [Munkakönyvtár](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/73a5e0ee9edac0a83a01dd4b8574b0dd0d301) · [Kanonikus bájtok](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/639e4135b102a41ac932773a02ec199e1a72a4cf) · [Lapszámgalley](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/da1569013f323dd6af451df11adf8f129409f0f8) · [JATS-képek](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/99b93f8bd92ee5d2ef5c7ce55fdcf5a0a78bd0b7)

## Fordítás és PKP PDF-próbafájl — 2026-12-10

Az ADR-004/005/007 és a Studio ADR-029 szerint a 0.2 helyi bővítmény sorrendezett célazonosítókat és ellenőrző kivonatot használ; a szerkesztő útvonalai nem válnak kanonikussá. Új fordítási íráskor a 0.1 jóváhagyása előzményként marad meg; abból nem következik csoportjóváhagyás vagy tudományos lektorálás. A láthatósági vetítésre továbbra is az ADR-011/017/023 vonatkozik.

Az ADR-010/014/019 és a Studio ADR-038 elkülöníti az élő OJS-átadást, a különálló Preview OMP-próbafájl-adaptert és az offline SPEC-230 egyeztetési profilt. A natív nyugta az átvételről szól; az újrafelhasználás jelzése gyengébb bizonyíték, mint kétszer megfigyelni ugyanazokat az azonosítókat. Nincs automatikus újraküldés; az E02 szabálya megmarad. Felülvizsgálandó tartós üzemi napló, fejezetszintű bizonyíték, élő OMP-paritás vagy kötelező SPEC-230 összesítés esetén.

[Studio #1380](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/77298e83a400eb2ecc95e4f9e9b3ec9cb18d08b5) · [OMI #367](https://github.com/open-manuscript-initiative/omi/commit/7b3ab3cd274b63c057b873ec9324eaee324df2ab) · [OMI #370](https://github.com/open-manuscript-initiative/omi/commit/05a65bafdbf97133964402500fb76671f1f70b4b) · [OMP #39](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/e9f7133861fb5a20f0e099d68ba852c16e9355b5)

A régi jóváhagyások és a próbafájl-nyugták ellenőrzését a [Studio #1384](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1384) javítja. A javítás a beolvasztás után lesz a főág része; ez a dokumentáció nem igazolja az éles működést.

## RC8 architekturális állapot — 2026. december 8.

ADR-005/006/007/015/017: a revízióhoz kötött tördelési állapot különül el a szerzői állapottól; a kiadványvégpontokra a meglévő additív API-döntés vonatkozik. ADR-008/023/035: a látható SVG és a szerkeszthető kutatási adatok tudatos beágyazása külön mód; a Studio-mező nem normatív OMI-szerződés. ADR-009/010/014/019/038: az EPUB képességvizsgálathoz, natív engedélyhez és pontos fájlellenőrzéshez kötött Preview kimenet, automatikus publikálás nélkül. A 360 és a 240 tervezetek támogatását profilonként kell felülvizsgálni.

## RC7 architektúra-állapot — 2026-12-02

Az ADR-006/013 elkülöníti a visszaigazolt helyreállítási mentést, az ellenőrzött felülírást és az atomi új példányt. A megszakadt mentés köztes példánya csak kifejezett választással és validálás után nyitható meg, és nem válik felülírási céllá. Az ADR-008/019 külön kezeli a böngészős, natív és kiadási bizonyítékokat; az ADR-001/004 séma- és codec-határa megmarad.

Az OMI-SPEC-340 Draft 0.8.0 új csere-, független validálási és megfelelőségi felülvizsgálati szerződéseket ad. A Studio-lefedettséget és a független bizonyítékot profilonként kell követni. A Draft nem Stable képesség és nem új RC-kapu. Az RC7 dokumentumformátuma továbbra is OMI-SPEC-320@0.3.0.

[#1148](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/24b1dfd1c537343e8479b30b0edc5a9781b0ee04), [#1141](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/89a57c2a443e865ed955193cd51dab3f4fd981e9), [#1144](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9ed1fa7cc03372954cc9c06baca7938d308df19a), [#1146](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a50dd82d0a22a25b23312b235b0b6ad5e312270c), [OMI #344](https://github.com/open-manuscript-initiative/omi/commit/14501118cbba4e4dd12bc85f26944037b58fc686).

## Élő kiadványszerkesztő → OJS — 2026-11-18

Az ADR-038 pontosítja az ADR-009/010/014/017/019/032/037 döntéseket: választható HTML/PDF, rögzített élő stílusbemenet, pontos fájlonkénti receipt és részleges eredmény explicit egyeztetése. Nem ad natív OJS-jóváhagyást vagy külső lektorált pecsétet. Keretváltozat-export, OMP-támogatás, tartós receipt vagy batch-outbox/atomicitás esetén felülvizsgálandó.

HTML és/vagy egy PDF-változat választható, előnézettel és külön megerősítéssel. Natív Production-célellenőrzés és meglévő workflow-token kötelező. A helyi kézirat/stílus/szerver változása érvényteleníti az elkészített csoportot. A natív átadás fájlonként atomi; a korábbi sikeres fájl későbbi hiba esetén megmarad. Újrapróbálás előtt új ellenőrzés szükséges; automatikus újraküldés és közzététel nincs. A schema/container/build/connector verziók és az adatbázis-migrációk változatlanok.

Fenntartó által jóváhagyott irány; javasolt implementáció, companion merge/CI és külön éles elfogadás után érvényes. [Studio ADR-038](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/426247b82fd5f3f25167aa020f4b655f155dae6a/docs/architecture/adr-038-live-publication-ojs-handoff.md). [Studio PR #933](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/933).


## Szerkesztőségi gyártás és connector-egyeztetés — 2026-11-18

A natív kézirat-előkészítési és korrektúrafolyamat megmarad, az OJS saját folyamatának authority-je továbbra is az OJS. A production- és connector-API-k kanonikus útvonala additív `/api/v1`; a régi útvonalak ugyanazon kezelők kompatibilitási facade-jai, deprecation-hivatkozással. A Zod kérés/válasz DTO-kból ellenőrzött OpenAPI és kliens-típusok származnak. A szemantikus production repository port mögötti adapter kezeli a zárolást, CAS-t, változatlan fájlokat, forráselfogadást és a kézbesítés/outbox meglévő atomi igénylését.

A natív READY pontos forráshoz és artifacthoz kötött kézbesítési kapu; nem tudományos elfogadás és nem szerkesztési zárolás. A szerző minden dokumentumrészt szerkeszthet; a módosult proof új jóváhagyást igényel. Az OJS workflow/metaadat verziózott profilkiterjesztés, közös `omi-publishing-editorial/1` képességleírás és natív jogosultság-ellenőrzés mögött. Az OMP az új műveleteket kifejezetten nem támogatottként jelzi, korábbi funkciói megmaradnak. Ez nem teljes connector-freeze, külső lektorálási tanúsítvány, automatikus metaadat-újrapróbálás vagy elosztott tranzakció.

Állapot: javasolt összehangolt javítás, merge/CI után érvényes. A meglévő, felülvizsgált production-táblamigráció megmarad; ez a javítás nem ad új migrációt. Az élesítés és valós munkafolyamat-elfogadás külön bizonyíték. Az új tesztek erősítik a kapukat. Az OJS meglévő exact-candidate kézi kapuinak az új folyamatokat és a pontos plugin/csomag azonosságát is igazolniuk kell; mind a hat PKP E02 feladat és a jelenlegi receipt-követelmények kötelezőek. Az OJS 1.8.3 csomag/native-install ellenőrzése önmagában nem igazol éles szerkesztőségi működést.

A [Studio ADR-037](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/7e79e002d1d06c46fef60e40c1dd09017d946d82/docs/architecture/adr-037-editorial-production-and-connector-contract.md) rögzíti a szerződést, alternatívákat, visszaállítást és felülvizsgálati feltételeket. Pontosítja az ADR-005/006/009/010/014/015/017/019/021/032/033 döntéseket. A javítás: [Studio PR #932](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/932).

Az ADR-037 a felsorolt ADR-eket pontosító javasolt implementációs döntés. Új persistence-modell, OMP-paritás, távoli metaadat-újrapróbálás, proof-formátum, assurance-authority vagy capability-promóció esetén felülvizsgálandó.


## Kutatásiprojekt-szerződés egyeztetése — 2026-11-15

Az ADR-036 elfogadott célarchitektúrája az ADR-022-t hordozható projekttulajdonlással és tervezett közvetlen tárolással pontosítja. A korlátozott beágyazott JSON-javítás egyezteti a tényleges formátumot, megtartja az ismeretlen adatokat és az eredeti prototípusforrást, és elválasztja a projektmegnyitást a gráfimporttól. A helyi cache nem felhőmentési igazolás. Új erőforrás, archívum, providerátvitel, párhuzamos módosítás vagy publikálás esetén felülvizsgálandó; az ADR-008/019 bizonyítékai megmaradnak.

Állapot: javasolt összehangolt javítás, a kapcsolódó merge/CI még szükséges; a telepítési és providerelfogadás külön lépés. Nem változtatja a kézirat/konténer generációját, és nem igényel adatbázis-migrációt.

[Szerződés, kompatibilitás és jelenlegi megvalósítás (angol)](https://openmanuscript.org/docs/specifications/research-project-model/#20-implementation-status).


## Szövegdobozok és kutatási forráskövetés — 2026-11-13

Az ADR-035 pontosítja az ADR-001/002/004/008/018/019/022/023 döntéseit: központi Draft sémabájtok eredete, külön verziózott kísérleti szövegdobozprofil, régi/jövőbeli adatok megtartása kifejezett szerkesztési konverzióval, valamint ellenőrzött diagramátadás külső forrással vagy sajátmunkanyilatkozattal. Elutasított: eltérő séma, átnevezett editor-JSON, automatikus gráfpublikálás és általános szerkesztési zárolás. Új profil, szinkronizáció vagy hatósági bizonyíték esetén felülvizsgálandó.

Állapot: javasolt összehangolt javítás; a merge/CI és a telepítési elfogadás külön lépés. Nem jár adatbázis-migrációval, új konténergenerációval vagy lektorálási jogosultsággal.

[Profil, döntés és elfogadási követelmények (angol)](https://openmanuscript.org/docs/governance/studio-1.0-architecture/text-box-and-research-provenance-2026-11-13/).


## Privacy/API határjavítás — 2026-11-08

Az ADR-034 az ADR-012/015/016/017/019 pontosítása: additív v1 privacy/fiókmásolat contract, közös legacy handler/kvóta, szigorú Zod-ból OpenAPI és kliens típus, application/repository határ, szabványos hibák/korreláció és natív kiválasztott-origin transport. Az identity adatbázis authority-ja változatlan. Az üzemeltető adatkezelői tényei nem megfelelőségi tanúsítások és nem identity-/szerkesztői-/bírálói grantok. A másolat kifejezetten részleges.

Elvetett alternatíva: törő URL-átnevezés, eltérő legacy policy, teljes User szerializálása és teljes érintetti export állítása. A meglévő pontos RC-commithoz kötött API/privacy gate-ek maradnak. Újravizsgálat: export-/sémabővítés, közös/bírálati adat, új identity authority vagy legacy eltávolítás. Státusz: javasolt javítás, merge/CI és külön éles elfogadás szükséges.

[Studio ADR-034](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/2f65195633542fe194c9dc37760fd47ecfb95a46/docs/architecture/adr-034-privacy-api-and-account-overview.md); [Studio PR #886](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/886).


## PKP-támogatás és kiadási bizonyíték — 2026-12-10

Az OJS 3.5.0-4 és 3.5.0-7 közötti négy verzió Stable besorolású. Az OMP ugyanezen négy verziója Preview besorolású. Az E02 rendszer- és verziópáronként külön teszteredményt és archívumot ír elő, összesen nyolcat. A 15 kézi átvételi ellenőrzés közé bekerült az `ojs-3.5.0-7`.

Az ADR-010 és ADR-019 pontosítása; a [Studio ADR-033](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-033-pkp-support-and-release-evidence.md) rögzíti a javasolt egyeztetést, következményeket és felülvizsgálati feltételeket. [Aktuális támogatási döntés](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/).


## Publikációs változat határa — 2026-11-04

Az ADR-032 pontosítja ADR-004/005/007/008/009/018/019/021 határát: a kanonikus forrás és az önállóan szerkeszthető publikációs változat együtt létezhet. A forrásrevízió és publikáció/build eredetkapcsolata belső adat; a név/ORCID látható szerzőjelölés, nem revízióazonosító, aláírás vagy lektoráltsági jogosultság. A módosított publikációs tartalom nem örökölhet lektoráltságot pusztán forráshivatkozásból. A hiányzó leképezést/bizonyítékot nem a szerzői szerkesztés zárolásával kell kezelni.

[Ellenőrzött forrás, döntés és elfogadási feladatok](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/publication-renditions-2026-11-04/).




## Outbound védelem és elfogadási checkpoint — 2026-11-02

Az ADR-012/014/016/017 a kétszintű outbound védelemmel és kompatibilitási korlátaival pontosul; ADR-019 külön kezeli az issue, forrásteszt, operátori és exact-candidate receipt állapotát. Az alternatívák, következmények és felülvizsgálati feltételek a kapcsolt checkpointban és a Studio ADR-031-ben szerepelnek. Új privátcím-kivételt vagy Stable ígéretet nem hagyunk jóvá.

**Aktuális bizonyítékforrás:** [biztonsági és elfogadási checkpoint](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/security-acceptance-2026-11-02/). Ez felülírja az alábbi korábbi állításokat, amelyek #765/#774 nyitott állapotát vagy a connection-time pinning implementációjának hiányát írják. A régi megállapítások történetiek; lezárt issue nem pótolja a hiányzó RC-receiptet.

> Történeti checkpoint: **2026-11-01**. Az eltérő régi checkpointok történeti bejegyzések. A javítás merge/CI-t igényel; valós elfogadás külön szükséges.

## Session, integráció és kiadási evidence egységesítése — 2026-11-01

Ellenőrizhető javítások: [Studio #813](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/813) · [Studio #814](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/814) · [Studio #815](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/815) · [Studio #816](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/816) · [Studio #817](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/817). Közben a [Studio #812](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/812) bevezette az E02 collectort. A #817 ezt a meglévő latest-attempt/azonos-SHA/job/archive gate-et használja, az OMI-SPEC-320 conformance-szal együtt; candidate-only buildet, tényleges publikációs byte-hash-t és kézi receipt-bekötést ad hozzá. Nem vezet be párhuzamos workflow-leltárt.

Részletek: [Studio ADR-030](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-030-session-integration-and-release-boundaries.md). A kapcsolódó javítás merge/CI előtt javasolt.

| ADR / kérdés | Döntés | Alternatíva / indok | Következmény / felülvizsgálat |
|---|---|---|---|
| 014/016/017 — Office authority? | Opaque iframe + HTTP CSP sandbox, nincs API-self; null origin/pontos ablak/channel | API-origin same-origin jog elutasítva; külön cookieless host lehetséges, infrastruktúrája nem szükséges | Páros rollout és valós elfogadás; provider storage igénynél újraértékelendő, izoláció nem gyengíthető |
| 004/005/006/007 — session owner? | Application manager, aktív-store projekció, pending/selection recovery; ID szerinti native hely | React manuscriptlista/globális fájl elutasítva; nincs store-rewrite | Checkpoint marad; focus/undo és scoped-handle recovery külön szerződés, nincs portable sessionadat |
| 014/015/020 — registry version? | Additív v1 és közös legacy router/service/repository; declaration nem grant | Payloadverzió önmagában nem HTTP-verzió; nincs executable runtime | Owner/parity teszt; DTO/lifecycle bővüléskor explicit verziódöntés |
| 007/018 — historical preview? | Pontos snapshotmegőrzés, current-document profil és közös golden | Csendes v1-algoritmusváltás/history rewrite elutasítva | Nagyobb history kvótákkal; későbbi normalizálás külön verziózott evidence-preserving konverzió |
| 016/017 — production PDF fallback? | Kötelező socket, worker helyi executor | API-user process fallback elutasítva | Hiány csak PDF-et tilt; valós systemd/ACL/network/resource gate; topology változásnál újraértékelendő |
| 019 — RC engedély? | Prior build SHA/fájlhash + trusted workflow + teljes kézi receipt + strict issue gate | Zöld marker/lezárt issue/újragyártott eltérő byte nem elég | Hiányzó evidence nem promótálható; attestation nem független tanúsítás; scope/gate/workflow váltáskor felülvizsgálat |

Nincs séma/container-generáció, DB migráció vagy általános szerkesztési korlát. A korábbi pending-vesztés állítás a fülváltásra nem bizonyított: az már checkpointolt. A globális útvonalhiba és historical v1 digestváltozás konkrét regresszióval igazolt.


> Aktuális egyeztetés: **2026-10-31**, alább. A felülírt checkpoint történeti adat; javasolt javításhoz merge/CI kell, helyi evidence nem telepítési elfogadás.

## Draft fordítási, exchange- és jogosultsági checkpoint — 2026-10-31

Pontosítás a Studio [f41dadf](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f41dadf07f566ea782e9eaf3193271ff9def8e12) után, a meglévő függőségi iránnyal. Merge-ig javasolt javítás. Konkrét határok: [Studio ADR-029](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-029-translation-export-and-application-boundaries.md).

| ADR / kérdés | Döntés | Alternatíva / indok | Következmény / felülvizsgálat |
|---|---|---|---|
| 011/017/023: reviewed fordítás kiadhat privát note-ot? | Nem. Public-note szűrés output/readiness előtt, mindkét HTML-ben, aktuális láthatósággal. Privát manuscript/history/ledger megmarad. | Minden reviewed alignment dumpja vagy sourcejegyzet törlése privacy/adatvesztés miatt elutasítva. | Kötelező negatív exportgate; private nem blokkol public proofot. Új audience esetén review; anonim review külön szerverprojekció. |
| 004/005/007: fordítási command/horgony tulajdonosa? | Sessionportos application, Zustand/auth facade, meglévő checkpoint. Profil/path kísérleti. | Új store/history vagy editorútvonal szemantikus befagyasztása szükségtelen/hibás. | Plain-session/store/reopen/revert teszt, future opaque. Canonical170/ContentCodec/verziózott locator esetén review. |
| 008/009: exchange riportfolyamat? | Application `ExportExchangeSession`: warning/inspect/delivery/fail; UI összeállítja a meglévő renderert/deliveryt. | React mint riportauthority vagy renderer-újraírás elutasítva. | Teljes registry/streaming/maradék hívók nyitottak. Új formátum/audience/validator esetén review. |
| 007/011/012/017: kollaboráció authority? | Aktuális elfogadott DB-membership + ACTIVE account; üzenetenként/15 s idle, 5 s deadline; downgrade read-only; expiry/revoke/unavailable bontás. | Portable szerzőség/admincímke/clientboolean nem grant. | Single-node egész kézirat, nincs editorial/segment implicit jog; reconnect nem bypass. Föderáció/topológia/translator scope/revocation SLA esetén review. |
| 001/008/019: új riport = konformancia? | Validation/exchange/self-assessment/core-review/publication-build külön; hiányos/nem jóváhagyott suite indeterminate. | Envelope/másolt validator/helyi zöld suite nem független/Stable bizonyíték. | Pontos verzió/subject/freshness/exclusion, RC-gate marad; core Draft nem írja át producert. Jóváhagyott profil/független evidence esetén review. |

Nincs schema/container/API-v1-átnevezés vagy DB-migráció. Minden kéziratrész, importált tartalom is szerkeszthető és törölhető marad.

## Biztonsági határok egyeztetése — 2026-10-30

ADR-012/015/016/017/019 pontosítása, a kevésbé konkrét történeti checkpointok helyett. Ellenőrzött Studio: [`540f67a`](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/540f67a018b200d21c5c74d98c3fe80ada8260c6). Az összehangolt javítás merge-ig dokumentáció-/tesztjavaslat; nem állít telepített hostvédelmet.

| ADR / kérdés | Döntés | Alternatíva és indok | Következmény / felülvizsgálat |
|---|---|---|---|
| ADR-012: admin-bootstrap authority? | ACTIVE allow-listes account + egyező, boolean-igazolt OIDC/SAML-email; explicit központi operatorjelölt is ACTIVE és igazolt. Régi grant privát review; külön scholarly/review authority. | Csak email, bármely SSO vagy username nem bizonyít címhez tartozást. Identity-újraírás nem kell. | Megbízható IdP-újrahitelesítés, második owner/recovery és audit; claim nem hamisítható. Új issuer/claim/email-szabály vagy tervezett break-glass esetén review. |
| ADR-015: legacy/v1 cookie írás? | Globális pontos Origin, strukturált 403/no-store; rate/session az érintett nagy parserek előtt. Additív v1 megmarad. | CORS önmagában, teljes integration-kivétel vagy régi kliens kedvéért gyengítés elutasítva. | Script/native szerződésfrissítés, mindkét mount teszt; nincs tömeges átnevezés. Új cookie-kliens/form/v1-mount esetén review. |
| ADR-016: natív marker jelentése? | Marker + nem üres bearer csak Origin-kivétel; valódi bearerellenőrzés, invalid esetén cookie-fallback nélkül. Runtime platformadapterben. | Marker nem hitelesítés, Tauri Origin nem implicit bizalom. | HTTP pozitív/negatív regresszió; SecureStorage/origin-cache munka nyitott. Transport/auth-handoff változáskor review. |
| ADR-017: PKP/PDF határ? | Pontos POST review-launch kivételek session/HMAC/nonce/lejárat/scope mellett. PDF user/processz aktív 1/2, megőrzött 12/100; 429/503/retry. Env allowlist nem OS-sandbox. | Általános connector-kivétel, korlátlan job, teljes env és processzlokális kvóta globálisnak nevezése elutasítva. | Meglévő kód megtartása; worker/filesystem/resource/network és kapcsolódáskori egress elfogadás (#774/#765); többpéldány előtt elosztott kvóta. Topológia/renderer/protokoll változáskor review. |
| ADR-019: milyen gate blokkol? | Gyors security unit + server HTTP/bootstrap contract suite; valódi deployment/IdP/PKP/native és exact-candidate aggregáció továbbra is kötelező. Preview nem kivétel. | Helper/statikus teszt önmagában, mockolt DB mint integráció vagy envteszt mint sandboxbizonyíték elutasítva. | S01–S05, kontrollált rollout/recovery. Capability-promóció/új subprocess/aggregáció esetén review. |

[Security rollout és recovery](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/server/security-contract-rollout.md): pontos hibák/kivételek/korlátok. Nincs OMI/container-verzióváltás vagy DB-migráció. Minden kéziratrész szerkeszthető marad; service-admission/publikációs jogosultság nem szerkesztési korlát.


**Dátum:** 2026-09-19  
**Értelmezés:** ezek javasolt döntések. A `Proposed → Accepted` átmenet a Phase A architecture freeze része; csapatdöntés nélkül egyik sem tekintendő utólagosan jóváhagyottnak.

## Státuszösszesítő

| ADR | Cím | Javasolt státusz a freeze-nél |
|---|---|---|
| ADR-001 | OMI file-format source of truth | Accepted |
| ADR-002 | Schema és verziómezők | Accepted |
| ADR-003 | Kompatibilitási és migrációs politika | Accepted |
| ADR-004 | Tiptap ↔ OMI content boundary | Accepted, AST profile freeze feltétellel |
| ADR-005 | Application-state ownership | Accepted |
| ADR-006 | Persistence authority és document session | Accepted |
| ADR-007 | Revision/history modell | Accepted |
| ADR-008 | Importer/exporter contract | Accepted |
| ADR-009 | Publication pipeline | Accepted |
| ADR-010 | Publishing System Connector API | Accepted |
| ADR-011 | Peer-review domain és anonimitás | Accepted |
| ADR-012 | Identity boundary-k | Accepted |
| ADR-013 | Storage abstraction | Accepted |
| ADR-014 | Integration capability/permission | Accepted |
| ADR-015 | Backend API versioning | Accepted |
| ADR-016 | Cross-platform adapter boundary | Accepted |
| ADR-017 | Security trust boundaries | Accepted |
| ADR-018 | OMI container, provenance és signature | Accepted, SPEC-330 fixture feltétellel |
| ADR-019 | Stable/preview capability policy | Accepted |
| ADR-020 | Általános executable plugin runtime | Deferred |
| ADR-021 | Webes publikációs minősítés és szerkesztői authority | Accepted; delivery contract Preview |
| ADR-032 | Szerkeszthető publikációs változat és forráskövetés | Javasolt pontosítás; forráskötés és tartalomhűség implementációja még nyitott |
| ADR-034 | Privacy API és részleges fiókáttekintés | Javasolt javítás; merge/CI és éles elfogadás szükséges |

---

| ADR-026 | Federated server discovery authority | Proposed repair / Preview |

## ADR-001 — OMI file-format source of truth

**Kérdés.** A TypeScript interface-ek, a JSON Schema és a specifikáció közül melyik a wire format normatív forrása?

**Döntés.** A released OMI JSON Schema az interoperabilitási wire contract normatív, géppel végrehajtható forrása az `omi` repositoryban. A prose specifikáció a szemantikát és a Schema által nem kifejezhető invariantokat definiálja. A Studio immutable release-ből, checksum szerint vendorolja a sémát, abból wire típusokat/codecet generál, és külön domain típusokat tarthat fenn.

**Alternatívák.** (1) TypeScript-first schema generation; (2) kézzel párhuzamos TS + schema; (3) Studio repository legyen authority.

**Döntés oka.** Az interoperabilitás több nyelvet és a PKP pluginokat érinti; a TS nem nyelvfüggetlen. A jelenlegi kézi párhuzam már driftet okozott: OMI 0.2.0 schema létezik, a Studio 0.1-et ír, a vendorizált 0.2 fájl üres.

**Következmények.** Schema release és checksum szükséges; a generált fájlokat nem kézzel szerkesztjük; a domain invariant validator külön marad. Egy schema változás explicit compatibility reviewt indít.

**Felülvizsgálati feltétel.** Ha a JSON Schema nem képes a wire-alak stabil leírására vagy a támogatott nyelvek mind ugyanabból a másik IDL-ből generálnak bizonyíthatóan azonos sémát.

---

## ADR-002 — Schema és verziómezők

**Kérdés.** Kell-e új `schemaVersion` mező a meglévő top-level `schema` és `omi.version` mellé?

**Döntés.** Nem. `omi.version` az OMI file-format verzió; `schema` a konkrét schema URI. A reader ellenőrzi a kettő konzisztenciáját. A container, alkalmazás/generator és manuscript revision külön verziómezőt használ saját rétegében.

**Alternatívák.** (1) Új `schemaVersion`; (2) csak schema URI; (3) csak `omi.version`.

**Döntés oka.** A harmadik mező redundáns és driftforrás. Az URI exact schema identityt, az `omi.version` könnyen tárgyalható szemantikus formátumverziót ad.

**Következmények.** Mismatch fatal diagnostic. A kódban erősen típusos `FileFormatVersion`, `ContainerFormatVersion`, `AppVersion` és `RevisionId` használatos; stringek nem cserélhetők fel.

**Felülvizsgálati feltétel.** Ha a schema URI-k nem immutable-ek vagy egyetlen format version több, incompatibilis normatív sémát engedne.

---

## ADR-003 — Kompatibilitási és migrációs politika

**Kérdés.** Milyen backward/forward compatibilityt ígérjen a Studio, és kell-e általános migration framework a korai beta formátumokra?

**Döntés.** A kompatibilitási kötelezettség az első fagyasztott stabil OMI generációval kezdődik. Pre-stable fájlokra csak explicit best-effort importer vagy elutasítás készül. Minden későbbi breaking séma-változás pontos `from → to` migrációt, fixture-t, loss reportot és új célfájlba mentést kap. Újabb major karantén/read-only; újabb minor csak explicit forward-policy mellett szerkeszthető.

**Alternatívák.** (1) minden kísérleti formátum örök migrációja; (2) silent best-effort open/save; (3) mindig csak legfrissebb verzió támogatása.

**Döntés oka.** Nem volt production dokumentum a pre-stable generációkon, ezért egy nagy framework költsége nem indokolt. A silent downgrade viszont adatvesztési kockázat.

**Következmények.** A UI megkülönbözteti az importot, migrációt, read-only recoveryt és normál open-t. Migration nem fut mentéskor implicit módon. Stabil verziót a support policy szerint tartani kell.

**Felülvizsgálati feltétel.** Ha bizonyíték jelenik meg jelentős, éles pre-stable dokumentumállományról, vagy a stabil verziók száma dedikált migrációs gráfot igényel.

---

## ADR-004 — Tiptap ↔ OMI content boundary

**Kérdés.** Lehet-e a Tiptap/ProseMirror JSON az OMI portable content modellje?

**Döntés.** Nem. Az OMI portable content AST-t a SPEC-100 és a file schema definiálja. Tiptap marad editor runtime; verziózott, loss-reporting `ContentCodec` alakít OMI AST és ProseMirror document között. Átmenetileg a codec olvassa a jelenlegi stringelt Tiptap JSON-t.

**Alternatívák.** (1) PM JSON standardizálása OMI-ként; (2) editorcsere saját AST-editorra; (3) minden exporter továbbra is közvetlenül parse-ol.

**Döntés oka.** A PM schema editor-plugin konfigurációfüggő, és jelenleg sok consumerhez szivárog. Ugyanakkor a Tiptap implementáció működik és jól tesztelhető, ezért cseréje indokolatlan.

**Következmények.** Minden rich-text consumer codec API-t használ; unknown node/mark diagnosztikát és round-trip fixture-t kap. Editor undo/selection nem portable.

**Felülvizsgálati feltétel.** Ha a ProseMirror ökoszisztéma hosszú távú kompatibilis, nyelvfüggetlen wire standardot publikál, amely az OMI minden szemantikáját losslessly hordozza.

---

## ADR-005 — Application-state ownership

**Kérdés.** Ki birtokolja a manuscript state-et és valósítja meg a use-case-eket: Zustand action, React komponens vagy application service?

**Döntés.** A platformfüggetlen application core hajtja végre a commandokat/use-case-eket és birtokolja a document sessiont. Zustand UI/session projection és compatibility facade; React csak intentet küld és view-modelt olvas. Editor runtime külön session owner.

**Alternatívák.** (1) jelenlegi nagy Zustand store megtartása authorityként; (2) másik state libraryre teljes átírás; (3) komponens-local state.

**Döntés oka.** A probléma nem a Zustand technológia, hanem a kevert élettartam és felelősség. State library csere önmagában nem oldaná meg.

**Következmények.** Parancsok optimistic revision preconditiont kapnak; UI mutációk fokozatosan delegálnak. Pure model functionök megmaradnak.

**Felülvizsgálati feltétel.** Ha a UI projection költsége vagy concurrency modellje bizonyítottan más state runtime-ot igényel.

---

## ADR-006 — Persistence authority és document session

**Kérdés.** Mi authoritative a native file, recovery cache, server snapshot, cloud copy és nyitott UI state közül?

**Döntés.** Egy `DocumentSession` explicit source/location és last-saved revision/digest alapján kezeli az authorityt. A portable OMI file/container a felhasználó által mentett dokumentum artifact; IndexedDB recovery cache, a cloud byte-store, a server workflow snapshot pedig külön megnevezett replica/snapshot. Native location opaque handle, nem domain path.

**Alternatívák.** (1) last-write-wins minden store között; (2) mindig server authority; (3) Zustand state implicit authority.

**Döntés oka.** A Studio offline/native és external workflow használatot is támogat; nincs egyetlen univerzális store. Az implicit authority adatvesztést és konfliktust rejt el.

**Következmények.** Save precondition, conflict receipt, atomic replace/recovery journal kell. Cloud provider nem módosít manuscript semanticsot.

**Felülvizsgálati feltétel.** Ha egy jövőbeli collaboration service explicit multi-writer authorityt és CRDT/transaction modellt vezet be.

---

## ADR-007 — Revision/history modell

**Kérdés.** Mi a kapcsolat az editor undo, working changes és tartós revision history között, és hogyan tároljuk a történetet?

**Döntés.** Editor undo session-local. Working changes application-level semantic commandok. Revision immutable, lineáris commit; revert új commit. A jelenlegi szemantika megmarad, de `RevisionRepository` port mögé kerül. Az első adapter maradhat full snapshot; content-addressed snapshot/delta csak benchmark alapján.

**Alternatívák.** (1) PM undo log mint history; (2) azonnali CRDT/event sourcing; (3) revision teljes eltávolítása és file backup.

**Döntés oka.** A jelenlegi revision model erős és tesztelt. A gond a tárolási skálázás és ownership, nem a szemantika.

**Következmények.** History storage algoritmusa belső; export profile külön dönti el, mennyi history portable. Branching/collaboration nincs az 1.0 stable contractban.

**Felülvizsgálati feltétel.** Ha multi-user concurrent editing vagy benchmark alapján a full snapshot elfogadhatatlan és delta szükséges.

---

## ADR-008 — Importer/exporter contract

**Kérdés.** Hogyan kapjon közös architektúrát az eltérő formátumok importja és exportja?

**Döntés.** Registry-alapú `Importer` és `Renderer` contract, közös descriptor/capability, diagnostics, fidelity/loss, provenance, progress/abort és streaming source/artifact modellel. A platform-specific delivery külön `ArtifactDeliveryPort`.

**Alternatívák.** (1) formátumonként önálló UI/service; (2) egy óriás switch; (3) minden renderer CLI process.

**Döntés oka.** A meglévő importerek/exporterek megtarthatók adapterként, de a közös diagnosztika és delivery hiánya miatt a UI és store túl szorosan kapcsolódik hozzájuk.

**Következmények.** Formátum capability stable/preview státusza runtime lekérdezhető. A renderer nem hív file pickert. Large-file igény deklarált.

**Felülvizsgálati feltétel.** Ha a streaming/process isolation igény két külön contract-családot tesz szükségessé; ekkor a közös result/evidence továbbra is megmarad.

---

## ADR-009 — Publication pipeline

**Kérdés.** Mi legyen a reprodukálható publikációs build végleges sorrendje és contractja?

**Döntés.** Validált committed OMI revision → immutable rendering context → versioned publication profile/resources → pinned renderer → target validators → artifact set → build manifest/hash/signature → delivery/transfer. Pre- és post-validation kötelező.

**Alternatívák.** (1) exporter közvetlenül a live store-ból; (2) profile/CSS beágyazása a manuscript domainbe; (3) validáció csak upload után.

**Döntés oka.** A jelenlegi build manifest és artifact hashing jó alap; a live state/raw Tiptap/profile augmentation viszont reprodukálhatósági rést okoz.

**Következmények.** Semantic és byte reproducibility külön claim. Renderer/font/validator verzió a manifestben. Hibás artifact nem továbbítható stable connectoron.

**Felülvizsgálati feltétel.** Ha interactive/live publication artifact nem írható le deterministic buildként; annak külön artifact class/ADR kell.

---

## ADR-010 — Publishing System Connector API

**Kérdés.** OJS és OMP külön integráció maradjon-e, vagy legyen közös connector contract?

**Döntés.** Közös Publishing System Connector API kezeli a capability discoveryt, signed launchot, submission/metadata/contributor/file olvasást, review assignment/form/recommendationt, revision/attachment/artifact uploadot és workflow returnt. OJS/OMP profile adapter és vendor extension marad. A külső rendszer authoritative a saját workflow-state-jében.

**Alternatívák.** (1) két teljesen külön kliens; (2) legkisebb közös nevező, extension nélkül; (3) OJS modell ráerőltetése OMP-re.

**Döntés oka.** A két plugin már közös `omi-integration/1` fogalmakat valósít meg. A közös contract csökkenti a driftet, miközben a journal/monograph különbségek valódiak.

**Következmények.** Shared schema/fixture suite kell. Writeback idempotens outbox saga. Új journal/press/repository rendszer ugyanazt a portot implementálhatja.

**Felülvizsgálati feltétel.** Ha legalább két új rendszer bizonyítja, hogy a contract túl PKP-specifikus vagy hibás common abstraction.

---

## ADR-011 — Peer-review domain és anonimitás

**Kérdés.** A peer review a publishing connector része vagy önálló domain, és hol érvényesül a double-blind szabály?

**Döntés.** Önálló, publishing-system-neutral review domain: assignment, round, projection, workspace, attachment, form, recommendation, visibility és writeback. Az anonymous projection szerveroldali security boundary, committed source revisionből; soha nem UI-szűrés.

**Alternatívák.** (1) OJS/OMP DTO közvetlen használata; (2) teljes manuscript letöltése és mezők elrejtése a kliensen; (3) kézi anonymized copy.

**Döntés oka.** A jelenlegi server-side allowlist jó alap, és a reviewer scope PKP oldalon is enforce-olt. Az anonimitás sérülése magas következményű, ezért explicit domain és leak corpus kell.

**Következmények.** Asset metadata, filename, EXIF/SVG/provenance is projection tárgya. Assignment-scoped ID-k és no-store cache. AI/integration confidential access csak server grantből.

**Felülvizsgálati feltétel.** Ha új review model (open review/post-publication review) más visibility policyt igényel; a projection boundary akkor is megmarad.

---

## ADR-012 — Identity boundary-k

**Kérdés.** Hogyan viszonyul account, auth provider, scholarly agent, institution, contribution és publication evidence?

**Döntés.** Hat külön entitás/kapcsolat. Az identity DB authoritative account/auth/membership/admin adatra. A main DB `StudioPrincipal` projection workflow FK-khoz. A scholarly agent és contribution az OMI manuscript része. Account–agent link explicit verified evidence; email/ORCID egyezés nem automatikus merge. Authorization külön policy.

**Alternatívák.** (1) egyetlen User modell mindenre; (2) ORCID mint primary user ID; (3) két független authoritative user DB.

**Döntés oka.** A publikációs attribution hordozható és történeti, az account pedig revokálható operatív identitás. A jelenlegi két Prisma schema duplikációja authority-driftet okozhat.

**Következmények.** Principal projection reconcile/outbox kell. Signatures/evidence külön store. Provider link/revoke nem írja át automatikusan a manuscript author listáját.

**Felülvizsgálati feltétel.** Ha közös transactional database-re konszolidálás bizonyíthatóan egyszerűbb és nem mossa össze a domain fogalmakat.

---

## ADR-013 — Storage abstraction

**Kérdés.** Hogyan legyen egységes a native file, browser file, Android SAF, Apple Files, sync folder és cloud storage?

**Döntés.** Két portcsalád: `DocumentStorage`/`DocumentLocation` a felhasználó által kezelt dokumentumhoz, `RemoteObjectStore` backup/sync byte objectekhez. Platformadapter kezeli a pickert/permission/bookmarkot; a provider nem értelmez manuscript semanticsot.

**Alternatívák.** (1) minden provider saját save use-case; (2) mindenből server upload; (3) path string univerzális identifierként.

**Döntés oka.** A platform permission modellek eltérnek, de az open/read/writeAtomic/conflict fogalom közös. A path nem reprezentál browser/SAF/security-scoped handle-t.

**Következmények.** Opaque handle csak session/persistence rétegben. ETag/digest conflict kötelező. Letöltött cloud copy ugyanazon validatoron megy át.

**Felülvizsgálati feltétel.** Ha valódi multi-device synchronization merge semanticsot igényel; az új Sync Service külön domain, nem storage provider bővítés.

---

## ADR-014 — Integration capability és permission modell

**Kérdés.** Milyen manuscript adatot kaphat Zotero, Mendeley, DeepL, AI, storage, OJS/OMP, ORCID vagy OIDC connector?

**Döntés.** Default-deny, server-issued `ExecutionGrant`: actor, provider/connection, document+revision, purpose, data-access scope, capability, confidential scope, expiry, single-use/idempotency. A payloadot a szerver minimalizálja. AI/translation output default suggestion, nem közvetlen mutáció.

**Alternatívák.** (1) user consent után teljes manuscript; (2) provider manifest által kért scope automatikus elfogadása; (3) kliensoldali allow flag.

**Döntés oka.** A manuscript és peer-review adat érzékeny; a jelenlegi kliens-supplied confidential mező nem authority. A különböző providernek eltérő minimális adatra van szüksége.

**Következmények.** Scope taxonomy és audit retention kell. Credential külön encrypted repository. Review-confidential grant assignmentből származik.

**Felülvizsgálati feltétel.** Ha on-device, adatot el nem hagyó providerhez egyszerűbb local grant profile indokolt; audit és scope akkor is marad.

---

## ADR-015 — Backend API versioning

**Kérdés.** Át kell-e nevezni minden jelenlegi route-ot `/api/v1` alá, és mi legyen a stabil contract?

**Döntés.** Additív `/api/v1` first-party API közös Zod/OpenAPI schema, error envelope, idempotency, optimistic concurrency és correlation policyval. A régi route compatibility facade ugyanazt az application handlert hívja, deprecation telemetryvel. Nincs egyszeri tömeges rename.

**Alternatívák.** (1) in-place route rename; (2) URL-verzió nélkül header-only; (3) a jelenlegi route-ok örök befagyasztása.

**Döntés oka.** A jelenlegi kliensek működnek; azonnali rename kockázatos. A v1 namespace egyértelmű support és contract diff lehetőséget ad.

**Következmények.** Két route felület ideiglenesen együtt él. Business logika route-ból application service-be kerül. External PKP protocol saját profile/versiont tarthat.

**Felülvizsgálati feltétel.** Ha a Studio kizárólag egy atomikusan frissülő kliens-szerver deployment lesz; az external connectorok miatt verziózott DTO akkor is kell.

---

## ADR-016 — Cross-platform adapter boundary

**Kérdés.** Hogyan használhat ugyanaz a core webet, Windows/Linux/macOS desktopot, Androidot és iOS/iPadOS-t?

**Döntés.** Application portok: file picker/storage, secure storage, auth handoff, updater/installer, system fonts/resources, capability detection, share/open-with és notifications. Konkrét web/Tauri/Android/Apple adapter csak composition rootban választódik.

**Alternatívák.** (1) platform checkek minden service-ben; (2) külön fork/platform; (3) minden funkció a legkisebb web közös nevezőn.

**Döntés oka.** A jelenlegi Tauri/mobile kód használható, de közvetlen importok és user-agent detection szivárognak. Porttal a core egységes, a platform capability őszinte marad.

**Következmények.** Contract test suite minden adapterre. A stable/preview besorolás artifactonként deklarált. iOS lehet preview anélkül, hogy core fork keletkezne.

**Felülvizsgálati feltétel.** Ha egy platform életciklusa olyan use-case szemantikát igényel, amely porttal nem fejezhető ki; előbb application policy bővítés, nem domain fork.

---

## ADR-017 — Security trust boundaries

**Kérdés.** Hol kell untrusted adatot kezelni és mely kontrollok blokkolják a domainbe jutást?

**Döntés.** Explicit boundary minden imported JSON/container/DOCX/PDF/HTML/XML/asset, OAuth/OIDC credential, connector, review confidential adat, AI provider, plugin és publication artifact előtt. Minden boundary quota + safe parse + validation + authorization + content-free audit kombinációt kap a saját kockázata szerint.

**Alternatívák.** (1) validáció csak UI-ban; (2) „trusted file” feltételezés lokális opennél; (3) általános sanitizer minden formátumra.

**Döntés oka.** A tényleges kód már sok jó, de széttartó kontrollt tartalmaz (ZIP limits, LIBXML_NONET, SSRF helper, signed launch). Ezeket threat-boundaryként kell egységesíteni, nem lecserélni.

**Következmények.** Hostile synthetic corpus, fuzz és negative auth matrix release gate. Diagnosztika/log nem tartalmaz manuscript contentet/pathot. Security fix kompatibilitási ígéretet felülírhat dokumentált módon.

**Felülvizsgálati feltétel.** Új input/protocol/provider vagy trust assumption változásakor kötelező threat-model review.

---

## ADR-018 — OMI container, provenance és signature

**Kérdés.** A container csak ZIP transport, vagy a manuscript, history, assets, profile, output és signature authorityja is?

**Döntés.** A container külön verziózott packaging layer, manifesttel, canonical paths-szal, checksummal és opcionális profile/history/output/evidence entrykkel. A manuscript JSON marad portable semantic core. Signature a manifest és exact artifact digestet fedi; nem ad hoc top-level manuscript mező és nem localStorage state.

**Alternatívák.** (1) egyetlen nagy JSON base64 assetekkel; (2) container és schema egy verzió; (3) aláírás a manuscript objektumba injektálva.

**Döntés oka.** A jelenlegi container parser biztonságos és az implementáció már a szükséges részek nagy részét tudja. A külön réteg lehetővé teszi a JSON interoperabilitást és a nagy asset/history externalizálását.

**Következmények.** SPEC-330 manifest schema és cross-repo golden fixture kell. Container validáció kétlépcsős. Signature/evidence kulcs lifecycle külön.

**Felülvizsgálati feltétel.** Ha streaming/remote content-addressed csomagolás a ZIP korlátait meghaladja; új container major lehet, OMI JSON változása nélkül.

---

## ADR-019 — Stable/preview capability policy

**Kérdés.** Minden meglévő funkciót 1.0 stable-ként kell-e garantálni?

**Döntés.** Nem. Stable/preview/experimental/deferred capability manifest határozza meg platformonként és formátumonként a supportot. A kód megléte vagy smoke teszt nem egyenlő stable ígérettel. Preview funkció hibája nem blokkol általánosan, de privacy/data-loss/security hiba igen.

**Alternatívák.** (1) minden UI-ban látható funkció stable; (2) preview funkciók törlése; (3) egyetlen globális platform státusz.

**Döntés oka.** JATS/HTML/DOCX és egyes platformok evidence szintje eltér az EPUB/DTP/iOS állapotától. A működő kódot nem kell kidobni, de a kompatibilitási ígéret legyen bizonyíték-alapú.

**Következmények.** Runtime UI, dokumentáció és release metadata ugyanabból a manifestből készül. Promotion külön gate-et igényel; demotion stable 1.x-ben csak súlyos okkal.

**Felülvizsgálati feltétel.** Minden release planningkor és amikor egy capability promotion corpusát teljesíti.

**PKP-kör pontosítása (2026-11-07).** A kifejezetten előírt OJS/OMP -4/-5/-6 E02-regressziós feladatok/archívumok Preview OMP esetén is kötelezőek. Az OJS -6 külön kézi kaput kap, így a v1 receipt 14 kapus. Ez a kivétel nem emeli az OMP besorolását, és nem engedi el a biztonsági, adatvédelmi vagy adatvesztési kapukat.

---

## ADR-020 — Általános executable plugin runtime

**Kérdés.** Része legyen-e az 1.0-nak egy harmadik fél kódját futtató általános plugin rendszer?

**Döntés.** Deferred. Az 1.0 built-in, review-olt connector adaptereket és deklaratív manifest/capability registryt támogat. Tetszőleges plugin code execution, sandbox, signing marketplace és permission UX külön post-1.0 program.

**Alternatívák.** (1) in-process JavaScript plugin; (2) remote HTTP plugin teljes manuscript hozzáféréssel; (3) minden integráció hardcoded marad örökre.

**Döntés oka.** A jelenlegi registry nem execution sandbox. Egy biztonságos plugin runtime új threat boundary és termék, nem stabilizálási részfeladat.

**Következmények.** Az 1.0 kommunikáció nem ígér arbitrary plugin futtatást. Új integráció adapterként és scoped granttel vehető fel. A registryben nem aktiválható executable payload.

**Felülvizsgálati feltétel.** Ha van legalább három külső plugin use-case, threat model, sandbox technológia, signing/distribution policy és dedikált maintenance owner.

---

## ADR-021 — Webes publikációs minősítés és szerkesztői authority

**Kérdés.** Hogyan jelölheti egy webes artefaktum, hogy szaklektorált, ha a folyóirat vagy kiadó nem használ OJS-t vagy OMP-t, anélkül hogy a webconnector vagy egy kliensoldali kapcsoló válna authority-vé?

**Döntés.** A publikációs cél és a lektorálási minősítés külön fogalom. Minden Studio webes artefaktum látható, akadálymentes és géppel olvasható `not-peer-reviewed` vagy `peer-reviewed` jelölést kap. A körpecsét nyelvfüggetlen, rögzített felirata `OMI · PEER REVIEW · VERIFIED` vagy `OMI · PEER REVIEW · NOT VERIFIED`; a mellette álló magyarázat lokalizált marad. A `VERIFIED` a Studio által rögzített workflow-bizonyítékra vonatkozik, nem az OMI tartalmi vagy tudományos minőségi jóváhagyására. A lektorált értékhez teljes Studio-natív tudományos lektori forduló, valamint külön, szerveroldali szerkesztői elfogadó döntés szükséges, amely a pontos commitolt revízióhoz és manuscript-state digesthez kötődik. A lektori feladat lezárása önmagában nem elfogadás. Ha OJS/OMP birtokolja a workflow-t, az marad authoritative; külső assignment nem hozhat létre Studio-natív döntést. A WordPress/webhely adapter kizárólag `ArtifactDeliveryPort`. A jelölés a hash kiszámítása előtt az artefaktum bájtjainak része, a szerver által kiadott execution grant pedig a kiválasztott célkonfiguráció pontos verziójához kötődik, és kézbesítés előtt újra ellenőrzi a bizonyítékot. A deklarált WordPress transport projection kivonhatja az article elemet és áthelyezheti a beágyazott médiát, de a ténylegesen elküldött tartalom digestje külön receiptbe kerül a jóváhagyott önálló artefaktum digestje mellett. A nyilvános bizonyíték csak decision ID-t, digestet, fordulót és időpontot tartalmaz; lektori identitást, bizalmas megjegyzést vagy javaslatot nem. A pecsét workflow-bizonyítékot jelez, nem a közlés igazságát.

OJS/OMP nélküli folyóirat vagy kiadó publikációs autoritása emellett egyszer használatos, a venue domainje alatt elhelyezett DNS TXT kihívással hitelesíthető. A DNS TXT rekord természeténél fogva nyilvános: az értéke **nem titkos hitelesítő adat és nem azonosít szerkesztőt**. A bizonyíték abból származik, hogy egy bejelentkezett Studio-fiók egy friss, szerver által kiadott kihívást a megadott DNS-név alatt, lejárat előtt képes közzétenni. A kihívás szerveroldalon ehhez a fiókhoz kötött és csak egyszer használható fel; a nyilvános TXT érték kiolvasása más fióknak nem ad jogosultságot. A DNS feletti rendelkezés ezért **szervezeti autoritás-bizonyíték, nem peer-review bizonyíték**. A sikeres DNS-hitelesítés a kezdeményezőnek `DOMAIN_ADMIN` szerepet ad. Egy aktív domain-admin további `DOMAIN_ADMIN`, `EDITOR` vagy `EDITOR_IN_CHIEF` tagságot delegálhat már létező Studio-fiókoknak új DNS TXT rekord nélkül. A delegált adminisztrátorok ugyanazt a venue-adminisztrációs jogot kapják; a szerver az utolsó aktív domain-admin visszavonását tiltja. Publisher-verified elfogadást csak szerkesztői szerep, a kézirat-workspace szerkesztői jogosultsága és lezárt Studio-natív tudományos lektori forduló együtt tehet lehetővé. A döntés az assurance-rétegtől független publication-content digesthez is kötődik, és változtathatatlan snapshotban őrzi a venue, domain, DNS-hitelesítés azonosítóját/idejét és a szerkesztői szerepkört. A későbbi DNS-ellenőrzés a domain folyamatos nyilvános állítását ellenőrzi, nem egy titok birtoklását; későbbi DNS- vagy tagságváltozás nem írja át a történeti provenance-t.

**Alternatívák.** (1) felhasználó által kapcsolható „lektorált” boolean; (2) automatikus következtetés lezárt assignmentből; (3) minden lektorált közléshez kötelező OJS/OMP; (4) a WordPress vagy fogadó webhely állítsa be a státuszt; (5) lektornevek vagy vélemények beágyazása.

**Döntés oka.** Független folyóiratoknak és kiadóknak PKP-rendszer nélkül is szükségük lehet Studio-lektorálásra és webes kézbesítésre. A default-deny minősítési boundary ezt úgy teszi lehetővé, hogy nem gyengíti az anonimitást, a külső workflow authority-t, a provenance-t, illetve a lektori javaslat és a szerkesztői elfogadás különbségét.

**Következmények.** Egy új szerkesztés új revíziót hoz létre, ezért a korábbi döntés nem használható az új artefaktum lektorált jelöléséhez. Nem lektorált tudományos vagy közérdekű közlés továbbra is megengedett, de nem lehet kétértelmű. Az idempotency identity tartalmazza a minősítési bizonyítékot és a célkonfiguráció verzióját. A webes kézbesítés Preview marad az outbox recovery, tamper, accessibility, receiver-contract és privacy tesztekig. Hamis lektorált pecsét, hiányzó nem lektorált jelölés, nem deklarált vagy receipt nélküli transport transformation, illetve lektori identitásszivárgás Preview státusz mellett is release blocker.

**Felülvizsgálati feltétel.** Ha review-taxonomy vagy külső evidence szabványt választunk, nem PKP connector ad authoritative szerkesztői döntést, vagy post-publication/open review új nyilvános minősítési állapotot igényel.

## Nyitott, freeze előtt számszerűsítendő paraméterek

Ezek nem új ADR-k, hanem az elfogadott döntések konkrét értékei:

| Paraméter | Döntési input | Határidő |
|---|---|---|
| Első stabil OMI file-format verziószám | SPEC-100/150/160/320 readiness | A fázis vége |
| Forward-minor policy | unknown core field round-trip bizonyíték | A05 |
| Container size/entry/depth limitek | jelenlegi parser + platform memory benchmark | A07/E01 |
| History snapshot/delta küszöb | 120k/500k word benchmark | B07/D06 |
| Stable exporter lista | fixture/fidelity/validator evidence | C14 |
| Webes assurance és receiver contract | tamper, transport-digest, recovery, privacy és accessibility evidence | C15 |
| Supported OJS/OMP exact verziók | Docker E2E matrix | C07/C08 |
| Token/session TTL és credential rotation | security review | B10/C12 |
| Performance és bundle budget | current baseline + representative devices | D06 |
| RC soak hossza és blocker SLA | release ownership | E05 előtt |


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


## ADR-024 — Hagyományos DOCX callback-authority és helyreállítás

**Állapot:** Javasolt; javítás merge és elfogadás előtt.

**Kérdés:** Hogyan védhető ki a késői felülírás az ismételt részmentések megtörése nélkül?

**Döntés:** A kanonikus head a Studio tulajdona. A session induló revisionhöz kötött. A status-6 és az ütköző status-2 változtathatatlan, owner-only letölthető helyreállítási pillanatkép; csak végleges status-2 frissíthet sorzár/CAS mellett. A korábbi head backupja és a nyugta egy tranzakció. A deduplikáció dokumentum/editor key/status/callback URL digest alapján történik; a forrás-URL nem tárolódik. Tárolás előtt streamkvóta és ZIP/OPC/XML-integritás szükséges. Additív v1 és közös service/repository határ.

**Alternatívák:** utolsó beérkező ír; minden részmentés után sessionletiltás; nem dokumentált provider-sorszám feltételezése; ütköző mentés eldobása.

**Indok:** a részmentés normális. A beérkezési sorrend nem bizonyítja a szerkesztési sorrendet, a provider serverVersion szoftververzió, nem mentési sorszám.

**Következmények:** új tárolás és recovery-letöltés; külön retention/kvótapolitika szükséges, e javítás nem töröl csendben mentést. A végleges lezárás authoritative; crash-részmentés letöltéssel állítható helyre. Telepítéskor sessiondrain és a régi sessionök lejáratása szükséges. PostgreSQL és valódi provider lifecycle teszt kell promóció előtt.

**Felülvizsgálat:** igazolt monoton mentési sorszám vagy tartós provider-sessioncontract; a retention és tárhelykvóta külön döntésben.

## ADR-025 — Kreditfogyasztó felismerési intent és grant

**Állapot:** Javasolt; javítás merge és elfogadás előtt.

**Kérdés:** Hogyan engedélyezhető és egyeztethető a bizonytalan hálózati kimenetelű fizetős beküldés?

**Döntés:** Lejáró szervergrant ellenőrzése után, az egyszeri fizetős POST előtt account/workspace/request key szerint egyedi intent készül kapcsolat-, provider-origin-, képdigest-, modell-, cél- és uploaded-image scope-kötéssel. ACCEPTED megőrzi a process ID-t; UNKNOWN/SUBMITTING nem enged új beküldést ugyanazzal a kulccsal. Elfogadott ismétlés meglévő jobot olvas, eltérő payload ütközés. A status account/workspace szerint izolált. A kliens küldés előtt menti a kulcsot. Kép, credential és felismert szöveg nem kerül a naplóba. Bizalmas kézirat/lektoradat automatikus exportjára nincs engedély.

**Alternatívák:** puszta consent checkbox; minden timeout újraküldése; csak böngészőmemóriában tartott intent; külső exactly-once számlázás ígérete.

**Indok:** a timeout nem bizonyít elutasítást. Az adatbázis-egyediség helyi párhuzamos beküldést véd, nem hoz létre elosztott tranzakciót a providerrel.

**Következmények:** additív perzisztencia és v1-statuscontract, megőrzött ismeretlen kimenetelek és explicit provider-oldali egyeztetés. Generikus retry nem fogyaszthat újra kreditet. A job-handle accountkötött; a ledger nem OMI-history vagy publikációsidentitás-bizonyíték.

**Felülvizsgálat:** igazolt provider-idempotencia/egyeztetési API vagy bizalmas kutatási export igénye esetén, a képesség engedélyezése előtt.


## 2026-10-21 — Federált szerverjegyzék javítása (ADR-026)

A szerverjegyzék külön discovery-authority: nem account-, kézirat-, lektorálási vagy publikációs jogosultságforrás. A DNS a domain feletti rendelkezést igazolja. Az „online” kizárólag friss hitelesített heartbeatet jelent; nem szolgáltatás-egészség, kompatibilitás, kapacitás vagy megbízhatóság igazolása. A böngésző a kiválasztott originre lép; a natív kliens megtartja az origin/token határt. Nincs kézirat- vagy fióktovábbítás és automatikus terheléselosztás.

Új contract: `/api/v1/server-registry`; a régi útvonal azonos handlerre és rate limitre mutató facád. A route → application service → repository, illetve GitHub audit adapter felelősségek különválnak. A nyilvános DNS-érték mellett külön titkos kérelmezői capability szükséges, 24 órás lejárattal. Atomikus PENDING → VERIFYING → ACTIVE állapotátmenet véd; bizonytalan audit esetén nincs automatikus újraküldés. Az aktív regisztrációk megmaradnak, a korábbi függőket újra kell indítani. A tokenrotáció, visszavonás és heartbeat az aktuális állapotot és tokenhash-t is összehasonlítja.

Ez javítási javaslat, nem lezárt 1.0 garancia. Kötelező a negatív és két útvonalas teszt, a tényleges PostgreSQL-migráció és konkurens lifecycle-teszt, valamint kontrollált DNS/GitHub elfogadási és helyreállítási próba. Telepítési sorrend: migráció → API → kliensek/CLI/honlap. Addig Preview. A natív SecureStorage és originhez kötött account/cache ownership külön nyitott feladat.

### ADR-026 — Federált szerverfelderítés authority-határa

**Állapot:** javasolt javítás; Preview, amíg a CI és üzemeltetői elfogadás nem teljesül.

**Kérdés:** hogyan hirdethetik független Studio-példányok az elérhetőségüket account-, szerkesztői és kézirat-authority megszerzése nélkül?

**Döntés:** opt-in metadata-jegyzék, alkalmazási forgalom továbbítása nélkül. A registry adatbázisa authoritative a regisztráció, token és heartbeat tekintetében; a GitHub issue auditnyom, nem aktuális tagsági adatbázis. Külön privát, lejáró kérelmezői capability és nyilvános DNS-bizonyíték, atomikus aktiválás, hash-elt titkok és feltételes rotáció/visszavonás szükséges. Bizonytalan audit elkülönített állapotban marad, egyeztetésig. v1 contract és közös legacy facád; route/service/repository/adapter szétválasztás.

**Alternatívák:** csak DNS (nem hitelesíti a token címzettjét); GitHub mint élő adatbázis (felesleges kapcsolás); bizonytalan issue POST automatikus ismétlése (duplikáció); proxy/terheléselosztó (más feladat).

**Indok:** nyilvános bizonyíték újrajátszásának és tokenversenynek a kivédése a decentralizált működés megőrzésével.

**Következmények:** additív migráció, kizárólag a régi függő regisztrációk érvénytelenítésével. Az üzemeltető titokban őrzi a verification capability-t. Elveszett aktiválási válasz és bizonytalan audit kontrollált egyeztetést és új regisztrációt igényel. A heartbeat nem egészség- vagy kompatibilitásigazolás. Valódi adatbázis-versenytesztek és külső elfogadás szükséges.

**Felülvizsgálat feltétele:** külön registry-host, moderáció, DNS-újraellenőrzési szabály, tartós audit-outbox vagy egyeztető eszközök, kompatibilitástanúsítás, automatikus fiók-/kéziratmozgatás.


## 2026-10-22 — Dokumentumszintű importeredet pontosítása (ADR-023)

Ez a pontosítás felülírja a teljes kézirat sajátmű-nyilatkozatának tartalomhoz horgonyzását. Az OMI-SPEC-225@0.2.0 megengedi saját mű importját bibliográfiai forrásmegjelölés nélkül. A szerző kifejezett sajátmű-választása DOCX/ODT/PDF importnál a `https://openmanuscript.org/extensions/manuscript-import-origin/1` dokumentumkiterjesztésben marad meg: `version: 1`, `sourceFormat`, `importedAt`, `assertion: author-declared:self-authored-outside-omi`. Ez önnyilatkozat, nem hivatkozás vagy igazolt szerzőség. Fájlnév, elérési út, URL, accountazonosító, szakasz-, blokk- és horgonyazonosító nem kerül bele. Más importutak objektumonkénti szabályai megmaradnak.

A dokumentum minden része szabadon szerkeszthető, cserélhető, mozgatható és törölhető. A rekord dokumentummetaadat, nem tartalomkapcsolat; az összes importált tartalom cseréje sem hoz létre hibás horgonyt. Történeti importnyilatkozatot rögzít, nem a későbbi módosítások szerzőségét. A munkafájl, a revision snapshot és a history nélküli core-snapshot megőrzi a meglévő névteres kiterjesztésben, sémaverzió-emelés nélkül. A nyilvános publikációs projekció kihagyja a rekordot az eredeti módosítása nélkül; az anonim szerveroldali review-projekció továbbra is allow-list alapján készül, és nem tartalmazza.

Ellenőrzés: saját DOCX/ODT/PDF import, tartalom és címsor törlése/cseréje, mentés–újranyitás, history nélküli core-snapshot round-trip, revision snapshot, nyilvános export és anonim review-szűrés. A meglévő szerkesztő, importparser és history engine megtartandó. Adatbázis-migráció és régi jelölések konverziója nem szükséges. A javítás a Studio PR merge-je és CI-ellenőrzése előtt tervezett állapotú.

## 2026-10-25 — Kiadói profilimport javítása (ADR-009)

A fájl-, URL- és katalógusimport közös, mélyebb contractvalidátoron haladjon át aktiválás előtt: kötelező szabálycsoportok, enumok, véges és korlátos méretek, hivatkozásstílusok, védelmi mezők, csatolt stílus szerkezete és JSON-komplexitás; prototípuskulcsok elutasítandók. Hibás adat nem menthető és nem aktiválható. Mindhárom útvonal a ténylegesen fogadott bájtok SHA-256 értékét rögzíti. Katalógusimportnál ez egyezzen a katalógus digestjével is. A hash tartalomazonosító, nem kiadói személyazonosság-igazolás. Az importált védelmi metaadat nem jogosultsági bizonyíték.

A generikus és bölcsészeti profilok új bibliográfiai/jegyzetalapértékei 0.2.0 verziót kapnak. Az explicit 0.1.0 definíciók megmaradnak; hiányzó verzió nem helyettesíthető csendben újabbal. A meglévő publication-build manifest továbbra is a feloldott profil digestjét őrzi. A renderelési alapértékek változása új profilverziót igényel. Ehhez a javításhoz alkalmazásverzió-emelés és OMI-sémamigráció nem szükséges.

Ellenőrzés: hibás beágyazott bemenetek, checksumeltérés, hibás UTF-8, determinisztikus bájthash, régi/új profilfeloldás, meglévő publication-build és renderer tesztek. Ez az alpha profilmodell alkalmazási contractja, nem új befagyasztott OMI-séma. A streamelt hálózati méretkorlátok és a független kiadói aláírás további stabilizálási feladatok. A checkpoint a Studio PR merge-je és CI-je előtt tervezett állapotú.

## 2026-11-08 — Automatikus napi szerverjegyzék (ADR-026 frissítése)

A nyilvános, éles Studio API-k induláskor és naponta automatikusan jelzik a már meglévő saját HTTPS-címüket. A központ friss kihívással ellenőrzi a cím rögzített nyilvános azonosító végpontját; a kapcsolódáskor ellenőrzött és rögzített nyilvános DNS-címek, az átirányítás tiltása, a méret- és időkorlát védi a lekérést. A nyilvános metaadatokat a szerver saját válaszából menti. Nem szükséges külön DNS-bejegyzés, token vagy regisztrációs parancs. A központ saját bejegyzését közvetlenül kezeli, HTTP-önhívás nélkül. A visszavonások és bizonytalan kézi auditok továbbra sem írhatók felül. A korábban leírt DNS/privát bizonyíték eljárás a kézi kompatibilitási út marad.

A honlap külön napi végpontot olvas, és a nyitva hagyott oldalt is automatikusan frissíti, honlapszerkesztés, új build vagy deploy nélkül. A 48 óránál régebbi jelzésű bejegyzések a következő napi listából kimaradnak; az utolsó jelzés és a lista ideje látható. Ez discovery-adat, nem fiókjogosultság vagy valós idejű üzemállapot-garancia. Lásd az [automatikus szerverjegyzéket](/docs/studio/server-directory) és a Studio üzemeltetői útmutatóját.
