---
title: Open Manuscript Studio 1.0 — Vezetői összefoglaló
sidebar_label: Vezetői összefoglaló
description: Az Open Manuscript Studio 1.0 célarchitektúrájának, fő kockázatainak és stabilizációs útjának vezetői összefoglalója.
---

# Open Manuscript Studio 1.0 — Executive Summary

A [stabil 1.0.1 kiadás](https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/tag/v1.0.1) a [4e5c8b7 kódváltozatból](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/4e5c8b76fc08cb9ebc9d06218574094c49c10833) készült. A kézi jóváhagyás előtt sikerült a [szigorú kiadási ellenőrzés](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52817062851/job/163498276730) és az [E02 vizsgálat](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52901985219). Lásd az [aktuális ütemtervet](../../roadmap-to-omi-1.0/). A dátumozott szakaszok a korábbi vizsgálatok eredményeit őrzik.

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

Üzemeltetési hatás: egy már beolvasztott Identity-séma migráció; maga a javítás nem ad új migrációt. Az API előbb telepítendő, mint a kliensek, a stabil 1.0.0 kiadási bizonyítéka nem használható fel az új képességekhez.

## LaTeX-jegyzetek kompatibilitása, exportellenőrzés és kiadási bizonyíték — 2026. december 27.

**ADR-001/004/005/006/008 — mentett Preview mezők.** [Studio #1644](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9a130aec4c4c619aa8949dc21c180ce33b7bedd9), [#1645](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f890ed5653182b758ed1749610701e8f534280e3), [#1650](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/de3a741b62b933740797c6422c70428bd13e9725) explicit és beágyazott lábjegyzetszámozást, jegyzetbeli képlet- és hivatkozáskötéseket, bibliográfiai forrástulajdonlást és csoportos hivatkozásokat vezet be. A bájtra változatlan 1. profil mellett külön kísérleti [2. kompatibilitási profil](https://openmanuscript.org/schemas/studio-latex-authoring-2.schema.json) jelenik meg. A Draft 0.3 annotáció nemnegatív, literális `noteExplicitNumber` értéket fogad el (maximum 2147483647), az egyedi jellel kölcsönösen kizáró módon. Az ismert mezők ellenőrzése a jelenlegi és megőrzött állapotokra, a formázott jegyzettartalomra is kiterjed; a hiányzó és elavult kötéseket kézi javításra meg kell őrizni. A beágyazott jegyzet a befogadó annotációhoz tartozik. A forrásszándék leíró adat, nem identitásigazolás vagy új kanonikus AST. A szerző teljes szerkesztési lehetősége megmarad.

**ADR-006/008/009 — export előtti ellenőrzés.** Az alkalmazás exportmunkamenete felel a LaTeX-lefedettség ellenőrzéséért és a pontosan rögzített forrásállapotra vonatkozó elfogadásért. Ismert célformátumnál a rá vonatkozó figyelmeztetések érvényesek; meg nem adott célnál minden érintett figyelmeztetés megjelenik. A felület bemutatja az eredményt és döntést kér; megváltozott forrás vagy elutasítás megszakítja az előkészítést. Az általános exportjelentés figyelmeztetési kódokat és eredményt tárol privát fájlnevek vagy TeX-részletek nélkül. Nincs automatikus fordítás, publikációs jogosultságátadás vagy új kiadási kapu.

**ADR-019/043 — bizonyíték.** [RC15](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d4ede032105c1d35ba26713f304e474b64576296) normál kiadási bizonyítéka rendelkezésre áll, azonban a [Readiness futás](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52001377870) szigorú átvételi lépése kimaradt. A pontos jelölt teljes E02 átvétele és kézi Go/No-Go döntése nem igazolt; a terjesztési csatornák elérhetősége és az opcionális valódi Docker-próba külön bizonyíték. A hét kötelező munkafolyamat és 15 kézi kapu változatlan. Későbbi főági futás nem rendelhető az RC15-höz. Nincs core/container verzióemelés, adatbázis-migráció, API-v1 vagy PKP connector változás.

## Kapcsolt LaTeX-szerkesztés és a privát archívum határa — 2026. december 26.

**ADR-001/004/005/006/008 — Preview szerkesztés, nem új dokumentumhatóság.** [Studio #1638](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0aef9cbc1fae93fd70dcb9f488f0069f495dc5db), [#1639](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f25a5d6d422236996760287cb8be0c6fe99e0824), [#1642](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0be24cff6e83b342656db00f180a791edd20b57c) kapcsolt LaTeX-blokkszerkesztést, statikus makróértelmezést, natív lábjegyzeteket, többfájlos forrásokat, ellenőrzött visszaírást és bináris mellékleteket (PDF-ábrákat is) ad hozzá. Az átmeneti szerkesztői kódolás a forrást kiadásból kizárt kódblokkokban, az `omiLatexMap` (1-es és 2-es változat) és `omiLatexAssets` (eredeti/csere bájtok, hash) JSON-szövegekben, valamint az `omiInlineMath` jelölésben őrzi. Külön kísérleti 1-es kompatibilitási profil ([séma](https://openmanuscript.org/schemas/studio-latex-authoring-1.schema.json), [szintetikus példa](https://openmanuscript.org/examples/studio-latex-authoring/1.json)) írja le az ismert dekódolt mezőket; ez nem a kanonikus OMI AST. Alak- és méretellenőrzés az aktuális és megőrzött revíziókon. Az elavult vagy hiányzó kapcsolat nem érvényteleníti a szerkeszthető kéziratot; automatikus visszaírás csak az aktuális forráson ellenőrzött újrajátszással történhet. Az ismeretlen jövőbeli térképverzió méretkorláton belül átlátszatlanul megőrzendő. Útvonal-, méret-, hash-, ütközés- és hivatkozásellenőrzés a visszaolvasás/export előtt. A szerző továbbra is szabadon szerkesztheti a kéziratot és a forrást; a sikertelen regenerálás diagnosztika, nem szerkesztési zárolás. Nyitott marad a veszteségjelentés, a kanonikus ContentCodec, az interoperábilis melléklettárolás és a független körútbizonyíték. Nincs OMI-SPEC-320-, core/container-verzióváltás vagy adatbázismigráció.

**ADR-006/008/009/017/042 — privát átadás.** A külön kérhető `% OMI-ARCHIVE/1` `.omi.tex` burkoló a látható forrás mögé ágyazza a teljes, titkosítatlan OMI ZIP-et, külön SHA-256 kötésekkel és bájthosszal. Privát helyreállítási állomány; nem publikációs formátum, új hatósági container vagy fordítóbemenet. Változatlan archívum helyreállítása ellenőrzött natív importtal; külső szerkesztés csak megfelelő aktuális alap mellett, felülvizsgálva. A teljes mentés és az eredeti/frissített kapcsolt forrás exportja `PRIVATE-` fájlnévvel és kifejezett figyelmeztetéssel történik; a privát metaadat és a nem publikálandó melléklet akkor sem kerül nyilvános vetületbe, ha a kódblokkot láthatóvá teszik. A privát burkoló tartalmát/jelölését és a `.omi.tex` kiterjesztést a generikus forrásátadás és helyi fordító/LSP utasítsa vissza, átnevezés esetén is. A szokásos `.omi` mentés GitHub-átadása továbbra is csak privát tárba engedélyezett. A szokásos LaTeX-forrás és a látható ábrák csomagja külön kezelendő; publikálás előtt hűségvizsgálat szükséges.

**ADR-016/017/019/043 — helyi adapter bővítése.** [Studio #1634](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43ec723089beb009dffff6bf5c9f317bfdfcab1) / [#1636](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ecd35173323641c33ee6c10f1e7412bc5fb6ef0a) kifejezett importkérés-követést ad hozzá 19 módban. A párosított képfájl külön indítható pdfLaTeX, XeLaTeX és LuaLaTeX fordítást és kiválasztott makrómegfigyelést kínál. Változatlan a képfájl-azonosító, az origin- és munkamenetkulcs-ellenőrzés, a friss nem root, hálózat nélküli container, a kvóták és a hostcsatolás tilalma. A LuaLaTeX a vendégben Lua-kódot is futtathat, a shell-escape tiltása önmagában nem sandbox. Csak rögzített motorok. Megmarad a 6 MiB kérés, 256 fájl, 256 KiB/forrás, 4 MiB összes forrás, 30 s futtatás/megfigyelés és 45 s elemzés/fordítás; csak a `latex` művelet válaszkerete 9 MiB, benne legfeljebb 6 MiB PDF és 10 000 forráspozíció, valamint legfeljebb 32 kijelölt melléklet / 3 MiB. Más válaszok 512 KiB-osak. A mérések tanácsadó pillanatképek, felülvizsgálatot igényelnek; a fordítás kifejezett művelet. A helyi PDF előnézet, nem hitelesített kiadási build, PDF/X-bizonyíték vagy PKP-átadási jog. Nincs API-v1-, identitás/lektorálási vagy connectorváltozás.

A bővített szerkesztői funkció Preview marad. A profil és adatvédelmi határok összehangolása szükséges; a független műtermékhűség és valós sandbox/eszközelfogadás továbbra is feltétel.

## Párosított helyi eszközkészlet, futtatókörnyezet-azonosítás és kiadási bizonyíték — 2026. december 25.

[Studio #1628](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5aa718e9b30855df33336cf99ffb681bceceffaa) · [Studio #1629](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c30bca50e0084eb46a016b443e1d52cb66a991f8) · [Studio #1630](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b5a4b49bb262f9a9aca0b12c5b9029d82e0fb087) · [Studio #1631](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/310be95ac8685da2f08a7a293d647b551be30abd) · [Studio #1632](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/59c7f6714328f6bef56911bf5d6dc451ba64aeac) a választható helyi kódszerkesztést 19 futtatható módra (hat böngészős, 13 párosított Docker), kijelöltforrás-elemzésre, kifejezett típusmérésre és ellenőrzött módosításokra terjeszti ki. Nincs kézirat/core verzióváltás vagy szerveroldali kódfuttatás. A korábbi módosítható Docker-címke nem azonosította a tényleges futtatókörnyezetet; [Studio #1633](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1633) ([javasolt commit](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/3baf232c63e7a0766e226e94de7e851f8ee1f39e)) a híd munkamenetéhez rögzítést és a meglévő futási rekordokban helyi image-azonosítást javasol. A korábbi rekordok szerkeszthetők. Ez nem igazolja a bizalmat vagy reprodukálhatóságot. A kötelező Build tartalmazza a Java/.NET stdio elemzési teszteket; a valódi Docker és a platform átvétele külön Preview bizonyíték. Az új GitHub-előzményolvasás nem ad kéziratjogosultságot.

## Privát ellenőrzési forrás cseréje és független publikációs diagnosztika – 2026. december 24.

[Studio #1621](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e41acaa468a739c4f8835bbe1af8d3a658113622) és [Studio #1626](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/bfc24f70d58cdedc834431e46c689dd80436f7cb) külön privát exportként adja a teljes aktuális ellenőrzési forrást és a kompakt 0.1.0 lenyomatot. Jóváhagyás előtt menthetők, bizalmasan kezelendők: a forrás titkosítatlan és kihagyott adatot is tartalmaz, a lenyomat azonos példányokat kapcsolhat össze. [OMI #431](https://github.com/open-manuscript-initiative/omi/commit/dda455ac4b458da4d972cd87f81e1d40eab3ec9d), [OMI #432](https://github.com/open-manuscript-initiative/omi/commit/f3ff265f1bb2b0b19d99a3376944e1c71d2fd65b), [OMI #433](https://github.com/open-manuscript-initiative/omi/commit/25156081c2d2fd2ee85f19b76637d0a3b82a457d), [OMI #434](https://github.com/open-manuscript-initiative/omi/commit/740ce88335ac8112f773bab5b6bc93cb14d5099d) külön helyi ellenőrzést ad a korábbi párra, aktuális forrásra, párra/lenyomatra és önálló forrásra. Az egyezés megfigyelés, nem identitás-, aktualitás- vagy jóváhagyási állítás. [Studio #1620](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6548b089f33e8c806d523d24c43de899c6c0934f) csak szerkeszthető kiválasztást nyit meg. [Studio #1624](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/83c04321c6578cf9cdb121b08c056bdc8e86bd0c) / [OMI #435](https://github.com/open-manuscript-initiative/omi/commit/acb524b3f5eba7b0182c09f364a7f0290e494726), [Studio #1625](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5612cca0bab75bd4ff564954d28fc269b2b84a46) / [OMI #436](https://github.com/open-manuscript-initiative/omi/commit/8f0c7c93096c6fb3723291213bf37cd03abe0a1f), [Studio #1627](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/92eeef8ddafd6ec5cff397026ddac510c88e465b) / [OMI #439](https://github.com/open-manuscript-initiative/omi/commit/6abb472bf2be7408a66bdd999103fca43bbe4b49) gráf-, metaadat- és mátrix/diagramváltozást, a sorok sorrendjét is diagnosztizálja. Forrásváltozás után nem öröklődik korábbi döntés, változatlan kiválasztott kimenet esetén sem.

**ADR-019/021 — korlátozott hatókörű bizonyíték.** A [Studio main keresztellenőrzése](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/51470316868/job/159057648439) 63 szintetikus ellenőrzése sikerült az OMI `c2f4d5c8263b6922d1434e56307a0b4050176b90` revíziójával; a külön row-order-v1 próba kimaradt, mert abban a referenciában még nem szerepelt a tesztfájl. Az [OMI viszontellenőrzése](https://github.com/open-manuscript-initiative/omi/actions/runs/51510046102/job/159189011956) sikeresen futtatta a producer/pár/olvasó próbákat az újabb OMI revízióval, de még nem futtatta a Studio sorátrendezési keresztellenőrzését. Az OMI viszontellenőrző workflow immár bájtra összeveti a `row-order-v1.json` fájlt és a szomszédos OMI checkouttal kifejezetten `OMI_COMPARE_ROW_ORDER=1` beállítással futtatja a Studio publikációs tesztcsomagját. Azonos rögzített revíziópáron tényleges siker kell; kimaradt/hiányzó bizonyíték nem siker. A 63 próbás riport és a külön row-order-v1 megfigyelés elkülönül; ez korlátozott, szintetikus SPEC-350/360 bizonyíték, nem éles vagy független szolgáltatói átvétel, nyilvános tárhelyre jogosítás, Stable-minősítés vagy az E02 kötelező kapujának változása.

Nem változik az OMI mag/konténer vagy kutatási projektboríték verziója, a Tiptap-határ, az alkalmazásállapot tulajdonjoga, az API-v1, az identitási/felülvizsgálati jogosultság, az adatbázis, a PKP-connector szerződése vagy az E02 kötelező kiadási kapuja. A nyilvános vetület kísérleti marad; a nyilvános tárhely, hozzáférés-vezérlés, visszavonás, független szolgáltatói és fizikai platformátvétel nyitott.

## Nyilvános eredménydiagnosztika, mentőmásolat és platform/compute bizonyíték – 2026. december 23.

A kísérleti nyilvános projektvetület immár kiválasztott kódfuttatási és tárolt eredménydiagramokat is kezel ([Studio #1605](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/54a77b1c7549d5937ae2bd68a6f98365bf42189e), [Studio #1606](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e44ae26ac8594aebcfb427daed8d7e5809f56924), [OMI #425](https://github.com/open-manuscript-initiative/omi/commit/030252b4198ea630ca09c0a2314e133d591c88eb)). A Studio és a független ellenőrző diagnosztikája eltért ([Studio #1609](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ca487e410b45b36c90a69cbe13f0212570950d7) / [OMI #426](https://github.com/open-manuscript-initiative/omi/commit/58cd738fff9bb282182ee517b89958560b71da4b)); [Studio #1617](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1617) és a független javítás közös szintetikus esetekkel rögzíti a relatív sorrendet, pontos numerikus tokeneket és kompatibilis diagramtípust. Korábbi jóváhagyás új felülvizsgálat nélkül nem használható; nincs publikálási jogosultság, tárhely/index vagy Stable státusz.

Külön pontos bájtú, kanonikus mentőmásolat érhető el böngészőben és natív asztali kiadásban ([Studio #1613](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/138a5e103be1d095f6cb87744b72f79a0eea819e) / [Studio #1615](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/68a67fcc9760fdd3bb0de1f240dbf58e7ab3e537)); a kifejezett új fájl nem módosítja a kapcsolt projektet és nem igazol távoli tartósságot. Mobil mentés nyitott. [Studio #1614](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0c62b6b276891d1bc95753cabd7f529b0e621162) a PR/main iOS-bizonyítékot WebKit-emulációra cseréli, az aláírt IPA előtti natív szimulátorbuild és külön ütemezett/kézi build megmarad; a tényleges branch protection ellenőrzendő, natív eszközátvétel nyitott.

[Studio #1616](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/dd173b01d66d6cfe39ae6f422850abfd2a00ec16) a dokumentált hatókörben szigorítja az Open Compute kérés/igazolás határát; teljes független SPEC-311 megfelelés továbbra is nyitott. E checkpoint nem változtatja meg az OMI mag/konténer vagy kutatási projektboríték verzióját, a Tiptap-határt, az alkalmazásállapot tulajdonjogát, az API-v1-et, az adatbázist, a PKP-connector szerződését és az E02 kötelező kapuit; Stable-minősítést sem jelent.

## Kapcsolt kutatási gráfok és publikációs vetületek – 2026. december 22.

[Studio graph review](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/32a30d18417408a3cac2c57ccf9b9ddb329cbd90), [checkpoint](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/184e2fabcd19e827056f54133e0b6e4225ae5de5), [autosave](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7e19e75b50d5bcc076a148707b4409e2f16fd052) és [readback](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f87112317400b19bef849db7e5939ff01214552f) az ADR-036 korlátozott kapcsolt fájlos konfliktuskezelését és helyreállítását valósítja meg. A privát döntési checkpoint és a hét napig megőrzött helyi automentés nem projekttulajdonos; a kifejezett összevezetés és a bájtellenőrzés elválasztja a fájl és a helyi gyorsítótár igazolását. Az atomi, tartós szolgáltatói mentés még nem igazolt. A [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) az egyértelmű, kanonikus kapcsolt fájlok használatát és a helyi szerkesztés, kézi import, helyreállítás megőrzését javasolja.

[Studio #1601](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1729138333566a06146d439180ebd09cf0796353) a [OMI #421](https://github.com/open-manuscript-initiative/omi/commit/996ffffa4cfd13101a9afa6a508d2f2f12ae63d0) és [OMI #422](https://github.com/open-manuscript-initiative/omi/commit/ff4a8cd2c453963557ce81a54cdeb7e7d1fcff8f) kísérleti, felülvizsgált nyilvános JSON-profilját vezeti be kiválasztott metaadatokhoz, gráfrészletekhez és eredménytáblákhoz. A pontos forrás/kimenet jóváhagyása és a külön privát bizonyíték előrelépés; nem közzétételi jogosultság, anonimitás, kereshető webes publikáció vagy tudományos helyesség igazolása. A tárhely, index, hozzáférés, frissítés, visszavonás és külön átvételi bizonyítékok nyitottak. A mag-, konténer-, projektboríték-, API-v1-, adatbázis- és PKP-szerződés, valamint a kötelező release gate-ek változatlanok.

## Mechanikai kompatibilitás, projektműveletek és Open Compute – 2026. december 21.

A [Studio #1590](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c10baa761c27b2e071c4d84434080a1c42ae47e4) a mechanikai modul klasszikus v1 esetfájljait megőrzi, az új szilárdságtani eseteket v2-re választja szét. A korábbi téves mentés felismerhető és átvezethető, az eredeti helyi adatok, projektidentitás és egyéb erőforrások megmaradnak. A [SPEC-350/360 Draft 0.3.0](https://github.com/open-manuscript-initiative/omi/commit/4a648541679354b0a5a2eee377b8dc7cd20a1f44) az elkülönített modulbizonyítékot és a célazonosításhoz kötött szerkesztést írja elő. A 0.1.0 projektboríték és a szerző szerkesztési szabadsága változatlan.

A [SPEC-311 Draft 0.1.0](https://github.com/open-manuscript-initiative/omi/commit/33f5855637a1f5e546b092d088298b3538dabd2d) aktiválása nem Stable minősítés; a PDF-profilok kísérletiek, bizalmas adat, automatikus visszalépés és új publikálási jogosultság nélkül. Az [izolált Nextcloud-teszt](https://github.com/open-manuscript-initiative/omi/commit/26a6bbacb571f26ba1e986640bd6bb9d1dc37f62) és a referenciafeldolgozói mérések részleges bizonyítékok. Szigorú wire-ellenőrzés, független szolgáltatói/eszközös átvétel és pontos kiadásjelölt CI még szükséges. Nincs alap- vagy konténerséma-, API-v1-, adatbázis- vagy kötelező E02-kapuváltozás.

## V3 képprofil, helyi HTR és kiadási átadás — 2026-12-17

Az opcionális [v3](/schemas/studio-image-authoring-3.schema.json) képprofil fejlett raszteres tónuskorrekciót ad a v1/v2, az eredeti forrás és a változatlan történet megőrzésével ([OMI #385](https://github.com/open-manuscript-initiative/omi/commit/399018ab2f7d42d2aa43c12c9d6e666aac6021c8) · [Studio #1542](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9e88a201160cf39eabe673211421e367dec2e485)). A régebbi szerkesztő az ismeretlen profilt szerkesztéskor elutasítja; nyilvános kimenetbe csak a rendíció kerül.

A paleográfiai projekt helyi formátuma v7; a HTR-modellek külön exportálhatók és választhatóan megőrizhetők ([Studio #1543](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c23be9207b9af202dd8cbaa6884df9e542240e27) · [#1545](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7de7b092cc170255bf73cdd649052f38a1dbd32b) · [#1556](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/464f8007f944fe37a076adc7d7db7789d042cd0a)). A modellek a kézirattól és projektexporttól független magánjellegű eszközök; a forrás törlése nem távolítja el a tanult információt. Külön mentés és modelltörlés szükséges; a kanonikus projekt-erőforrás integráció és a független HTR-pontosságmérés még nyitott.

[Studio #1559](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/06506176da2120b10dd2ac807df8740ff5d3b9a9): a demó helyét a kötelező proxy ellenőrzés veszi át, a hét pontos jelölti osztály és a többi kapu megmarad. A régi Plesk-telepítéseket külön ellenőrizni kell. [Studio #1554](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f339663210fa441539e39c16c2de29011d3ebdb1): a Google Play beküldés és tényleges elérhetőség elkülönül a sikeres feltöltéstől; a sávot és verziót külön igazolni kell. Egyik változás sem enyhíti az E02-t vagy engedélyezi a Stable kiadást.

## Szkennelési képprofil v2 és nyomdai kiadási bizonyíték — 2026-12-16

Az opcionális v2 képszerkesztési profil a perspektívakorrekciót az eredeti felvétel bájtjainak és a történeti állapotnak a megőrzésével tárolja; a v1 változatlan. A régebbi kliens nem minősítheti észrevétlenül v1-nek az ismeretlen szerkesztési profilt. Nyilvános kimenetbe csak a származtatott ábra kerül. A konténer, az alapformátum és a kiadói jogosultság nem változik.

A meglévő kötelező nyomdai E02-kapu megmarad. A tényleges SVG/PDF-vektorhűség külön kézi workflow-val és bizonyítékarchívummal vizsgálható; ez nem állapítja meg vagy változtatja meg az 1.0 kiadási jóváhagyását. Hűségi és PDF/X-állításokhoz továbbra is szükséges a konkrét kimenet független ellenőrzése.

## Szerkeszthető képek, JATS-átadás és PDF-bizonyítékok — 2026-12-15

A szerkeszthető eredeti a kézirathoz tartozik, a kiadó csak a kiválasztott kimenetet kapja. A javasolt képszerkesztési és JATS-profilok (ADR-040/041) megtartják a meglévő fájlokat és a raszteres átadást. Sem a feltöltési nyugta, sem a sikeres E02 nem igazol közzétételt, vektorhűséget vagy PDF/X-megfelelést.

## Külső PDF-feldolgozás és publikációs bizonyítékok — 2026-12-14

[ADR-039](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/47f30412f50c2707b8fb4ec91c49f04b6ae64004/docs/architecture/adr-039-open-compute.md) (javaslat; kísérleti szolgáltatók) · OMI-SPEC-311: Reserved / Exploratory · OMI-SPEC-230 `0.4.0` Draft · OMI-SPEC-240 `0.4.0` Draft

A külső PDF-export választható, kizárólag nem bizalmas anyaghoz. A személyes fiók jogosultsága és az intézményi feladat engedélyezése külön döntés. A lefoglalt interfésznek nincs normatív verziója. Új vizsgálatnál a korábbi hivatkozásokat a fenti tervezetek váltják fel: az ábrás JATS átadását kimenetenként, a DOI-feliratokat a PDF-hivatkozásoktól külön ellenőrizzük. Ez kiegészíti az E02-t, nem változtat a Studio 1.0 kiadási feltételein és nem ad stabil besorolást.

## Feldolgozási engedélyek, olvasói export és Windows-telepítés — 2026-12-13

Az intézmény a közös szerkesztés fenntartása mellett letilthatja az önálló szerveres dokumentumfeldolgozást. A Studio feltöltés előtt ellenőrzi az engedélyt. A működő validátorkapcsolat vagy a sikeres mintavizsgálat nem igazolja a végleges nyomdai PDF megfelelőségét. Az RC13-ban elérhető [verziózott API-t](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1478) az új kliens előtt telepítsd. A [célarchitektúra](./target-architecture.md) részletezi a korábbi kiszolgálók kezelését.

A böngésző újraindítása után a felhasználó offline nyomtatásra megnyithat egy helyi fájlt. A közös kézirat olvasójából egy adott helyi revízió exportálható ellenőrzőfájllal. Egyik művelet sem ad szerkesztési vagy közzétételi jogot. A Windows-tesztek már a telepített alkalmazás frissítését és az adatok megőrzését is ellenőrzik. A platformok besorolása nem változik, a [hátralévő átvételi feladatok](./gap-analysis.md) továbbra is szükségesek.

## Helyi kiadványfeldolgozás és OJS-átadás — 2026-12-12

A Studio helyi előnézettel és külön választható munkaállomással bővült a szerveres feldolgozás mellett. A desktop csomagellenőrzés és a kiegészítők terjesztési útja működő kód; az éles csomag jóváhagyását, az operációs rendszer izolációját és a platformelfogadást külön kell igazolni. A nagy export helyben elutasítható, miközben a kiadvány build-szerződése változatlan.

Az OJS átvehet teljes tervezett lapszámot PDF/HTML galleyként, illetve natív cikk-JATS-ot külön ellenőrzött képekkel. Ezek átadási műveletek; a közzététel külön szerkesztőségi döntés. Az 1.0 kötelező kiadási feltételei és támogatási szintjei ettől nem változnak.

[Munkaállomás](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e2bdf6f9461887c14fced8f7a843313a0fee6445) · [Munkakönyvtár](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/73a5e0ee9edac0a83a01dd4b8574b0dd0d301) · [Kanonikus bájtok](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/639e4135b102a41ac932773a02ec199e1a72a4cf) · [Lapszámgalley](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/da1569013f323dd6af451df11adf8f129409f0f8) · [JATS-képek](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/99b93f8bd92ee5d2ef5c7ce55fdcf5a0a78bd0b7)

## Fordítás és PKP PDF-próbafájl — 2026-12-10

A Studio a kísérleti 0.2 profiljában sorrendezett fordítási bekezdéseket ment és tesz felülvizsgálhatóvá. A régi jóváhagyás látható marad az előzményekben, de nem igazolja az új bekezdéscsoportot. A SPEC-170 tervezet pillanatképe és a Studio kéziratbővítménye eltérő formátum.

A SPEC-230 tervezet ellenőrzője és a natív OJS/OMP 3.5.0-6 tesztek elkülönítik a bizonytalan átvételt, a jelzett újrafelhasználást és az azonos próbafájl megfigyelését. Az OMP-átadás Preview marad, közzétételi engedélyt nem ad. A kéziratformátum és a kötelező kiadási kapuk változatlanok.

[Studio #1380](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/77298e83a400eb2ecc95e4f9e9b3ec9cb18d08b5) · [OMI #367](https://github.com/open-manuscript-initiative/omi/commit/7b3ab3cd274b63c057b873ec9324eaee324df2ab) · [OMI #370](https://github.com/open-manuscript-initiative/omi/commit/05a65bafdbf97133964402500fb76671f1f70b4b) · [OMP #39](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/e9f7133861fb5a20f0e099d68ba852c16e9355b5)

A régi jóváhagyások és a próbafájl-nyugták ellenőrzését a [Studio #1384](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1384) javítja. A javítás a beolvasztás után lesz a főág része; ez a dokumentáció nem igazolja az éles működést.

## RC8 architekturális állapot — 2026. december 8.

Az RC8-ban a közös tördelés exportja rögzített forrásrevízióhoz kötődik, az OJS cikkenkénti EPUB-átadás Preview. A szerkeszthető kutatási ábra külön megosztási döntés az SVG-hez képest, mert jegyzeteket és nyers forrásokat is tartalmazhat. Az új specifikációs tervezetek további bizonyítékokat kérnek; ettől nem változik a Stable besorolás vagy az OMI-SPEC-320 konténer alapja.

## RC7 architektúra-állapot — 2026-12-02

Az RC7 megerősíti a natív mentést és az Office-helyreállítást a kéziratformátum módosítása nélkül. A biztonságos asztali új példány garanciája fájlrendszerfüggő. A fizikai eszközök és fájlszolgáltatók elfogadása, valamint a pontos kiadásjelölt bizonyítékai külön állnak a repozitorium tesztjeitől.

Az OMI-SPEC-340 Draft 0.8.0 új csere-, független validálási és megfelelőségi felülvizsgálati szerződéseket ad. A Studio-lefedettséget és a független bizonyítékot profilonként kell követni. A Draft nem Stable képesség és nem új RC-kapu. Az RC7 dokumentumformátuma továbbra is OMI-SPEC-320@0.3.0.

[#1148](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/24b1dfd1c537343e8479b30b0edc5a9781b0ee04), [#1141](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/89a57c2a443e865ed955193cd51dab3f4fd981e9), [#1144](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9ed1fa7cc03372954cc9c06baca7938d308df19a), [#1146](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a50dd82d0a22a25b23312b235b0b6ad5e312270c), [OMI #344](https://github.com/open-manuscript-initiative/omi/commit/14501118cbba4e4dd12bc85f26944037b58fc686).

## Élő kiadványszerkesztő → OJS — 2026-11-18

A kiválasztott HTML/PDF a Stúdióban tördelhető és nem publikált OJS Production cikkhez átadható, külső asztali tördelőprogram nélkül. A szerző szabadon szerkeszthet. Módosult tartalom/stílus új elkészítést kíván; a végső közzétételi döntés az OJS-é. Ez megvalósított munkafolyamat-javaslat, nem igazolt szolgáltatói elfogadás vagy 1.0-érettségi állítás.

HTML és/vagy egy PDF-változat választható, előnézettel és külön megerősítéssel. Natív Production-célellenőrzés és meglévő workflow-token kötelező. A helyi kézirat/stílus/szerver változása érvényteleníti az elkészített csoportot. A natív átadás fájlonként atomi; a korábbi sikeres fájl későbbi hiba esetén megmarad. Újrapróbálás előtt új ellenőrzés szükséges; automatikus újraküldés és közzététel nincs. A schema/container/build/connector verziók és az adatbázis-migrációk változatlanok.

Fenntartó által jóváhagyott irány; javasolt implementáció, companion merge/CI és külön éles elfogadás után érvényes. [Studio ADR-038](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/426247b82fd5f3f25167aa020f4b655f155dae6a/docs/architecture/adr-038-live-publication-ojs-handoff.md). [Studio PR #933](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/933).


## Szerkesztőségi gyártás és connector-egyeztetés — 2026-11-18

A natív kézirat-előkészítési és korrektúrafolyamat megmarad, az OJS saját folyamatának authority-je továbbra is az OJS. A production- és connector-API-k kanonikus útvonala additív `/api/v1`; a régi útvonalak ugyanazon kezelők kompatibilitási facade-jai, deprecation-hivatkozással. A Zod kérés/válasz DTO-kból ellenőrzött OpenAPI és kliens-típusok származnak. A szemantikus production repository port mögötti adapter kezeli a zárolást, CAS-t, változatlan fájlokat, forráselfogadást és a kézbesítés/outbox meglévő atomi igénylését.

A natív READY pontos forráshoz és artifacthoz kötött kézbesítési kapu; nem tudományos elfogadás és nem szerkesztési zárolás. A szerző minden dokumentumrészt szerkeszthet; a módosult proof új jóváhagyást igényel. Az OJS workflow/metaadat verziózott profilkiterjesztés, közös `omi-publishing-editorial/1` képességleírás és natív jogosultság-ellenőrzés mögött. Az OMP az új műveleteket kifejezetten nem támogatottként jelzi, korábbi funkciói megmaradnak. Ez nem teljes connector-freeze, külső lektorálási tanúsítvány, automatikus metaadat-újrapróbálás vagy elosztott tranzakció.

Állapot: javasolt összehangolt javítás, merge/CI után érvényes. A meglévő, felülvizsgált production-táblamigráció megmarad; ez a javítás nem ad új migrációt. Az élesítés és valós munkafolyamat-elfogadás külön bizonyíték. Az új tesztek erősítik a kapukat. Az OJS meglévő exact-candidate kézi kapuinak az új folyamatokat és a pontos plugin/csomag azonosságát is igazolniuk kell; mind a hat PKP E02 feladat és a jelenlegi receipt-követelmények kötelezőek. Az OJS 1.8.3 csomag/native-install ellenőrzése önmagában nem igazol éles szerkesztőségi működést.

A [Studio ADR-037](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/7e79e002d1d06c46fef60e40c1dd09017d946d82/docs/architecture/adr-037-editorial-production-and-connector-contract.md) rögzíti a szerződést, alternatívákat, visszaállítást és felülvizsgálati feltételeket. Pontosítja az ADR-005/006/009/010/014/015/017/019/021/032/033 döntéseket. A javítás: [Studio PR #932](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/932).

Az új folyamatok hasznosak; a javítás az API/persistence/contract tulajdonlását és a bizonyítékok összerendelését rendezi. Az erősebb tesztek megmaradnak. Ez nem bizonyítja az 1.0-érettséget vagy az élesítés elfogadását.


## Kutatásiprojekt-szerződés egyeztetése — 2026-11-15

A kutatásiprojekt-formátum eltérését egyetlen központi Draft envelope, kompatibilitási migráció és közös séma/minta teszt rendezi. A projektazonosító és az ismeretlen adatok megmaradnak szerkesztéskor, helyi visszanyitáskor és visszavonáskor. Ez az ADR-036 helyi/kézi átviteli részmegvalósítása; a közvetlen felhőszinkronizáció, konfliktusigazolás és kereshető publikálás továbbra is terv.

Állapot: javasolt összehangolt javítás, a kapcsolódó merge/CI még szükséges; a telepítési és providerelfogadás külön lépés. Nem változtatja a kézirat/konténer generációját, és nem igényel adatbázis-migrációt.

[Szerződés, kompatibilitás és jelenlegi megvalósítás (angol)](https://openmanuscript.org/docs/specifications/research-project-model/#20-implementation-status).


## Szövegdobozok és kutatási forráskövetés — 2026-11-13

A grafikus szövegdoboz és a kutatási diagram összehangolt szerződésjavítást igényel. A központi Draft sémák és a külön kísérleti szövegdobozprofil megtartja a szerkeszthetőséget és visszaállíthatóságot; a jóváhagyott gráfpillanatkép látható/strukturált külső forrást vagy belső szerzői sajátmunkanyilatkozatot hordoz. Ez nem stabil formátumpromóció, lektorálási tanúsítás vagy teljes kiadási elfogadás.

Állapot: javasolt összehangolt javítás; a merge/CI és a telepítési elfogadás külön lépés. Nem jár adatbázis-migrációval, új konténergenerációval vagy lektorálási jogosultsággal.

[Profil, döntés és elfogadási követelmények (angol)](https://openmanuscript.org/docs/governance/studio-1.0-architecture/text-box-and-research-provenance-2026-11-13/).


## Privacy/API határjavítás — 2026-11-08

A javasolt javítás megtartja az üzemeltetői tájékoztatót és a részleges fiókmásolatot, de az új klienscontract az `/api/v1/privacy` és `/api/v1/account/data` címre kerül. A régi útvonalak azonos handlert és közös kvótát használnak. A szigorú Zod-séma adja az ellenőrzött OpenAPI-t és a kliens típusait; az alkalmazásszolgáltatás a repository porton át olvas identity-adatot. A másolat nem teljes érintetti válasz vagy kéziratmentés.

Az adatkezelő tényeit a kiválasztott szerver üzemeltetője adja meg; ez nem identity-, szerkesztői vagy lektorálási jogosultság. A meglévő identity/API/privacy és pontos RC-commithoz kötött release gate-ek érvényben maradnak. Előbb API, utána kliens; nincs új OMI-mező, migráció vagy szerkesztési korlát. A javítás merge és CI előtt javaslat; az éles és jogi elfogadás külön lépés.

[Studio ADR-034](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/2f65195633542fe194c9dc37760fd47ecfb95a46/docs/architecture/adr-034-privacy-api-and-account-overview.md); [Studio PR #886](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/886).


## PKP-támogatás és kiadási bizonyíték — 2026-12-10

Az OJS 3.5.0-4 és 3.5.0-7 közötti négy verzió Stable besorolású. Az OMP ugyanezen négy verziója Preview besorolású. Az E02 rendszer- és verziópáronként külön teszteredményt és archívumot ír elő, összesen nyolcat. A 15 kézi átvételi ellenőrzés közé bekerült az `ojs-3.5.0-7`.

Az új kompatibilitási kör engedélyezése nem emeli az OMP-t Stable-re, és nem jelent RC-jóváhagyást vagy éles frissítést. [Aktuális támogatási döntés](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/).


## Publikációs változat határa — 2026-11-04

A publikációs tördelés önállóan szerkeszthető további változat, nem forrásfeldolgozás. A külön keretszöveg megengedett; a korábbi kategorikus driftmegállapítás a hiányzó forráskötésre és nem bizonyított tartalomhűségre/lektoráltsági lefedettségre szűkül. A szerző minden részt szerkeszthet. Látható jelölésként elég a név és ORCID; a belső forrásrevízió/digest és publikációazonosító hordozza az eredetet, technikai azonosítók nyomtatása nélkül. Az RC- és lektoráltsági kapuk változatlanok.

[Ellenőrzött forrás, döntés és elfogadási feladatok](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/publication-renditions-2026-11-04/).




## Outbound védelem és elfogadási checkpoint — 2026-11-02

A működő biztonsági implementáció megtartandó. Most a kompatibilitás és a kiadási bizonyítékok követhetősége javítandó: a lezárt biztonsági issue-k lezártként szerepelnek, a valós hostelfogadás és az exact-candidate receipt külön értékelendő. Ez nem schema/API freeze, kiadási promóció, adatbázis-migráció vagy szerkesztési korlátozás.

**Aktuális bizonyítékforrás:** [biztonsági és elfogadási checkpoint](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/security-acceptance-2026-11-02/). Ez felülírja az alábbi korábbi állításokat, amelyek #765/#774 nyitott állapotát vagy a connection-time pinning implementációjának hiányát írják. A régi megállapítások történetiek; lezárt issue nem pótolja a hiányzó RC-receiptet.

> Történeti checkpoint: **2026-11-01**. Az eltérő régi checkpointok történeti bejegyzések. A javítás merge/CI-t igényel; valós elfogadás külön szükséges.

## Session, integráció és kiadási evidence egységesítése — 2026-11-01

Ellenőrizhető javítások: [Studio #813](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/813) · [Studio #814](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/814) · [Studio #815](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/815) · [Studio #816](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/816) · [Studio #817](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/817). Közben a [Studio #812](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/812) bevezette az E02 collectort. A #817 ezt a meglévő latest-attempt/azonos-SHA/job/archive gate-et használja, az OMI-SPEC-320 conformance-szal együtt; candidate-only buildet, tényleges publikációs byte-hash-t és kézi receipt-bekötést ad hozzá. Nem vezet be párhuzamos workflow-leltárt.

A meglévő editor, immutable history, container parser és rendererek megtartandók. A javítás célzott; a kapcsolódó PR merge/CI előtt javasolt, és nem jelent 1.0 készültséget.

A legfontosabb igazolt hibák az API-origin Office sandboxjoga és a globális native munkafájl-útvonal. Opaque-origin sandbox és manuscript ID szerinti fájltársítás javítja ezeket. Application session manager őrzi a pending batch-et, selectiont és recoveryt több open között. A fülváltás már checkpointolt, ezért az erre állított automatikus pending-vesztést pontosítjuk.

A közös szintetikus konténer-fixture finomabb integritási hibát is feltárt: a beágyazott történeti preview-k törlése megváltoztathatja a régi v1 digestet. Pontos historymegőrzés, explicit current-document profil és mindkét repóban ellenőrzött golden szükséges; csendes digest-átértelmezés és nagy migrációs framework nem indokolt.

Az extension registry additív `/api/v1` felületet és közös router/service/repository határt kap, manuscript grant nélkül. Production PDF-hez izolált worker kell; hiánya csak a PDF-műveletet tiltja. Az 1.0 kiadás előtt az elfogadást a tényleges prior native artifacthoz/hashhez, azonos SHA CI/CodeQL/PKP/readiness eredményhez és valós kézi host/device evidence-hez kötjük. Hiányzó bizonyíték a tagelést blokkolja, a szerkesztést nem.

Nincs app-verzióemelés, DB migráció, új OMI séma vagy OJS/OMP protokollváltás. ContentCodec/portable AST, secure native storage, valós provider/host/device elfogadás és független interoperabilitás nyitott. ADR-004/005/006/007/014/015/016/017/018/019/020 és R01–R07 hordozza a döntéseket. Az eredeti 54 elemű roadmap megmarad; ez a javítás nem helyettesíti a teljes beta→RC munkát.


> Aktuális egyeztetés: **2026-10-31**, alább. A felülírt checkpoint történeti adat; javasolt javításhoz merge/CI kell, helyi evidence nem telepítési elfogadás.

## Draft fordítási, exchange- és jogosultsági checkpoint — 2026-10-31

Az új Draft-implementációk megtartandók, célzott privacy-javítással és kis felelősségkiszervezéssel. Editor/store/kollaboráció/history-újraírás nem indokolt.

A sürgős hiba: privát annotáció megjelenhetett mindkét fordítási HTML-ben. A javítás a meglévő public-note predikátummal szűri az outputot és readiness-t, minden privát munkadatot megőrizve. Fordításreview nem közzétételi vagy szakmai peer-review authority. Privát jegyzet nem szerkesztési zárolás vagy idegen publikus-exportfeltétel.

Fordításcommand szinkron application sessionport mögé kerül; Zustand/auth compatibility adapter. Extension/historyoperation/Tiptap-path kísérleti, amíg nincs elfogadott, verziózott editorfüggetlen mapping. Standard exportriport-életciklus application service-be kerül; renderer/sidecar marad. Teljes registry/streaming/célszemantika további feladat.

Rögzítendő a single-node kollaboráció: aktuális membership/ACTIVE account, per-message/15 s idle recheck, 5 s deadline, read-only downgrade és fail-closed bontás/reconnect. Validation/exchange/self-assessment/core-review nem publikációs bizonyíték vagy exact-candidate RC-elfogadás. Új core Draft és közös korlátos validator nem producerverzióváltás vagy független konformancia.

T01–T04 azonnali javítás, T05/T06 további freeze/acceptance feladat. Az ADR-regiszter 001/004/005/007/008/009/011/012/017/019/023 térképe irányadó. Nincs schema/container/DB-migráció vagy szerkesztési korlát. Merge/sikeres CI előtt a javítás nem main-garancia.

## Biztonsági határok egyeztetése — 2026-10-30

A Studio [`540f67a`](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/540f67a018b200d21c5c74d98c3fe80ada8260c6) állapotáig bejutott védelmek erősítik a célarchitektúrát, megtartandók. A drift a baseline/átállási contract hiánya; nem indokol identity-, connector- vagy PDF-engine-újraírást.

- Admin-bootstrap: ACTIVE allow-listes account és kifejezetten igazolt egyező OIDC/SAML-email. Régi grant privát review, második owner és megbízható IdP-recovery tesztelendő; hiányzó claim nem vezethet bypasshoz.
- Módosító cookie-kérés: engedélyezett Origin. Natív bearer/pontos aláírt PKP-launch kivétel mellett downstream hitelesítés marad; invalid bearer nem válthat cookie-ra. Régi kliens 403-átállása dokumentálandó.
- PDF: processzlokális kvóta (user/processz: aktív 1/2, megőrzött 12/100), retryolható 429/503, elillanó jobállapot; worker env allowlist. Ez nem clusterkvóta, tartós recovery vagy OS-/hálózati izoláció.
- Operátori útmutató-javítás és HTTP/provisioning regresszió CI/readiness bekötéssel. Nincs schema/container/DB-migráció vagy kéziratszerkesztési korlátozás.

A legnagyobb megmaradó kockázat üzemeltetési: worker filesystem/resource izoláció (#774), kapcsolódáskori egress (#765), azonos candidate telepítési elfogadás. Ezek RC-blokkolók; unit teszt nem zárja le őket. Freeze előtt ADR-012/015/016/017/019 pontos authority/Origin/PDF contract; RC előtt azonos commit/digesthez telepített izoláció, browser/native/PKP, recovery és a többi gate kell. Lásd a PR-terv S01–S05 egységeit és az [átállási runbookot](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/server/security-contract-rollout.md).


**Audit baseline:** 2026-09-19; Studio `main` @ `eca2cf45762116e1c00a89b3397840ed89109511`, OMI @ `e2f421707f1154c0ed30cb7750e0689a837e9b0a`, OJS plugin @ `6c0842fc1ce6c4a1ea75f7b27660af8011be303b`, OMP plugin @ `4f7a2c0a2f29f68e3ad05ac73ca7652bc6410ac7`.

## Rövid állásfoglalás

Az Open Manuscript Studio jelenlegi kódbázisa alkalmas az 1.0 alapjának. Nem indokolt teljes újraírás. A rendszerben már létezik egy jelentős, működő termék: gazdag Tiptap editor, tanulmányalapú progressive mounting, immutable revision modell, több formátumú import/export, publikációs build és artifact provenance, OJS/OMP review/writeback, account és intézményi identity, cloud storage, Tauri/Android réteg, valamint széles teszt- és CI-infrastruktúra.

Az 1.0 fő problémája nem a funkcióhiány, hanem az, hogy néhány kritikus contract még nincs összhangban a működő implementációval. A legnagyobb példa az OMI formátum: az OMI repositoryban már 0.2.0-s SPEC-320 schema és fixture-ek vannak, miközben a Studio 0.1-es envelope-ot ír, a vendorizált 0.2 schema fájlja pedig üres. Ezt schema freeze előtt kötelező kijavítani, mert csendes adatvesztéshez vagy hamis kompatibilitási ígérethez vezethet.

Az ajánlott stratégia controlled refactoring: contractot és adaptert építeni a működő kód elé, characterization/conformance tesztekkel lezárni a jelenlegi viselkedést, majd hívóhelyenként migrálni. Csak ezután távolítható el a régi út.

## 1. A jelenlegi kód mekkora része tartható meg?

Az auditált fájlok, adatfolyamok és tesztek alapján:

- a jelenlegi implementáció és működő viselkedés **kb. 75–85%-a megtartható**;
- **kb. 45–55%** lényegi átalakítás nélkül KEEP/HARDEN kategória;
- **kb. 25–35%** wrapperrel, ownership-szétválasztással vagy moduláthelyezéssel marad meg;
- valódi lecserélés/eltávolítás várhatóan **kb. 5–10%**.

Ez architekturális, nem formális LOC-becslés. A refaktor munka nagyobb lehet a lecserélendő kód arányánál, mert sok consumer közvetlenül parse-olja az `OmiBlock.content` mezőbe stringelt Tiptap JSON-t, illetve közvetlenül a Zustand store-on keresztül végez use-case mutációt.

Kifejezetten megtartandó:

- a Tiptap editor, a semantic extensionök és a tanulmányonkénti progressive mounting;
- a lineáris, immutable revision/revert szemantika;
- az OMI container import erős ZIP-biztonsági ellenőrzései;
- a DOCX import, valamint a JATS/HTML/DOCX/PDF és DTP exporter implementációk mint renderer-adapterek;
- a publication build manifest, hashing és provenance alapja;
- a committed-build webes renderer, az explicit lektorált/nem lektorált pecsét,
  a szerver-issued delivery grant és durable delivery receipt/outbox alapja;
- a cloud-storage provider réteg és SSRF-védelmek;
- a Tauri shell, Android updater/distribution és a platform build workflow-k;
- az OJS/OMP pluginok signed launch, scope és PKP-object authorization logikája;
- a review szerveroldali allowlist projection és visibility serializer alapja.

Szűken cserélendő vagy eltávolítandó:

- az üres Studio schema artifact;
- a schema/version validation nélküli native JSON open/save út;
- a native bearer token `localStorage`-os tárolása;
- a localStorage-ból manuscript rootba injektált publication signature;
- a kliens által állítható review-confidential integration authority;
- üres domain placeholder fájlok és a bizonyítottan árva alpha workspace store;
- a MIDI import routing konkrét hibája.

## 2. Hol vannak a legnagyobb 1.0-s architekturális kockázatok?

### 1. Formátum- és adatvesztési kockázat

A SPEC-320 0.2 és a Studio 0.1 közötti eltérés jelenleg a legfontosabb blocker. A Studio open/save útjai nem használnak egységes exact schema + semantic invariant validációt; egy újabb, nem támogatott dokumentum csendes megnyitása és felülírása veszélyes. Az unknown extension adatok lossless megőrzése sincs conformance suite-tal igazolva.

### 2. Tiptap JSON mint portable domain

Az `OmiBlock.content` egyszerre lehet stringelt Tiptap JSON vagy legacy text. A citations, notes, cross-references, search, proofing, clipboard és exporterek több helyen közvetlenül ismerik ezt. Ez az editor runtime-ot file-format függőséggé teszi. A megoldás nem editorcsere, hanem SPEC-100 portable content AST és egyetlen Tiptap↔OMI codec.

### 3. State és use-case ownership

A `useStudioStore.ts` egyszerre tart portable manuscript state-et, historyt, selection/focust, UI panelállapotot, persistenciát és timereket. Emiatt a core use-case-ek React/Zustand nélkül nehezen tesztelhetők, és ugyanaz a dokumentumlogika platformonként könnyen eltérhet. Application facade és fokozatos store-delegálás szükséges.

### 4. Identity, credential és review security

Két Prisma schema részben duplikál User/Session/Identity fogalmakat. A tényleges identity DB-t authorityként, a main DB rekordját StudioPrincipal projectionként kell formalizálni. A natív tokent secure storage-ba kell költöztetni. A double-blind projection szerveroldali security boundary maradjon, de ki kell terjednie asset metadata/EXIF/SVG/provenance szivárgásra is. Confidential AI/integration hozzáférést kizárólag szerver-issued grant engedhet.

### 5. Külső writeback és release evidence

OJS/OMP authoritative a saját workflow-jában; a lokális DB és a külső rendszer nem frissíthető egyetlen ACID tranzakcióban. Durable outbox, idempotency key és writeback receipt kell. Ezzel párhuzamosan a jelenlegi zöld CI nem teljes 1.0 bizonyíték: több workflow path-filteres, és az OMI website build nem futtatja automatikusan a file-format conformance teszteket.

Független folyóirat és kiadó OJS/OMP nélkül is használhassa a Studio review
workflow-ját. Ez akkor nem visszalépés, ha az authority explicit: a lezárt
Studio-natív lektori forduló evidence, külön editor decision fogad el egy exact
revíziót, és csak ezután jelenhet meg a látható és géppel olvasható lektorált
pecsét. Enélkül kötelező a `not-peer-reviewed` jelölés. A fogadó webhely csak
delivery target. Ez a capability addig Preview, amíg az anonimitási, tamper,
outbox recovery, accessibility és receiver-contract gate-ek nem teljesülnek.

## 3. Mit kell mindenképpen elvégezni schema/API freeze előtt?

1. **Fagyasztani a portable content contractot.** A SPEC-100-nak pontosan meg kell mondania a block/inline AST-t, stable ID/anchor szemantikát és extension pointokat. A Tiptap mappinget golden round-trip fixture-rel kell igazolni.
2. **Összhangba hozni SPEC-320-at és a Studiot.** Released canonical schema, checksum pin, generált wire types/codec, open/save/export validation, future-version quarantine és unknown-extension round-trip szükséges. Új `schemaVersion` mező nem javasolt: a `schema` URI és az `omi.version` együtt legyen authority.
3. **Fagyasztani a SPEC-330 container contractot.** A jelenlegi biztonságos ZIP implementációból kell normatív manifest/path/checksum/security profile-t és cross-repo golden fixture-t készíteni. A container verziója külön marad az OMI JSON verziójától.
4. **Rögzíteni a history és identity wire boundaryt.** A revision storage algoritmus belső lehet, de a portable/exportált rész, valamint az agent/contribution/evidence mezők jelentése nem maradhat implicit.
5. **Létrehozni az additív `/api/v1` alapot.** Közös Zod/OpenAPI DTO, error envelope, idempotency és optimistic concurrency; a régi route-ok compatibility facade-ként maradnak. Nem szabad egyszerre átnevezni mindent.
6. **Rögzíteni a közös Publishing System Connector contractot.** OJS/OMP közös capability, launch, submission, file, review, writeback és receipt schema; a journal/monograph különbségek profile extensionök.
7. **Elfogadni a review és integration security döntéseket.** Server-side anonymous projection, assignment-scoped ID-k és szerver-issued ExecutionGrant nélkül nincs biztonságos freeze.
8. **Fagyasztani a webes assurance szemantikát.** A publication intent független a lektorálási státusztól; a Studio-natív editor acceptance revision/digesthez kötött, a külső workflow megtartja authority-jét, a webadapter csak exact approved artifactot kézbesít.
9. **Enforce-olni a dependency directiont.** A core nem importálhat Reactet, Tiptapot, Zustandot, Tauri API-t, Prisma klienst vagy provider DTO-t.

## 4. Mit nem szabad most fölöslegesen átírni?

Nem szabad Tiptapot más editorra cserélni. A problémát a portable boundary hiánya okozza, nem az editor minősége. Nem kell új history terméket vagy CRDT-t bevezetni: a jelenlegi immutable revision szemantika megfelelő, repository porttal skálázható. Nem kell új ZIP parsert írni; a jelenlegi container import security kontrolljai erősek. Nem kell a DOCX/JATS/HTML/PDF/DTP feldolgozókat újraimplementálni; egységes renderer/importer contract és fidelity teszt kell köréjük. Nem kell az OJS/OMP pluginokat egy általános plugin runtime kedvéért újraírni; adapterként kell őket közös contract alá helyezni. Nem kell a teljes backend route-fát egyszerre `/api/v1` alá mozgatni.

Az arbitrary executable plugin platform, CRDT/branching collaboration, SharePoint külön provider, iOS stable promotion és minden DTP formátum stable fidelity ígérete elhalasztható. A meglévő kód megmaradhat previewként, de ne növelje az alap 1.0 release gate-et.

## 5. Ajánlott út a beta állapottól az `1.0.0-rc.1`-ig

### Phase A — Architecture freeze

Fogadjuk el az ADR-ket, a stable/preview mátrixot és a compatibility policyt. Tegyük kötelezővé az OMI conformance CI-t, vendoroljuk a sémát a Studioba, vezessük be shadow validationnel az envelope classificatort, majd a future-schema quarantine-t. Fagyasszuk a content AST, container és `/api/v1`/connector candidate contractokat. Ez a fázis nem írja át a működő UI-t.

### Phase B — Core refactoring

Vezessük be az application facade-ot, és migráljuk rá először a create/open/save use-case-eket. A Zustand marad compatibility facade, miközben UI/session projectionre szűkül. Minden content consumer előbb a codec mögé kerül; csak utána vált a stable writer portable AST-re. A revision semantics repository portot kap, a save atomic/recoverable lesz. Formalizáljuk az identity authorityt és költöztessük a native tokent secure storage-ba.

### Phase C — Interoperability hardening

Egységes importer/renderer contractba csomagoljuk a meglévő modulokat, bevezetjük a diagnostics/fidelity/provenance reportot, és leválasztjuk a deliveryt. A publication profile külön build input lesz, a renderer/font/validator verzió rögzül. OJS és OMP közös connector suite-ot teljesít, a writeback outboxon fut. Ugyanezen committed-artifact pipeline-on hardeneljük a Studio-natív editor decisiont és a reviewed/unreviewed webes pecsétet; a WordPress/generic webhely nem kap workflow-authority-t. A review projection és integration grant security corpus release gate lesz.

### Phase D — Platform hardening

Minden platform a file/secure-storage/auth/updater/font/share portokat implementálja. A stable mátrix jelenlegi Route A alapja lehet: web, Windows 11, Ubuntu 22/24, Android 10+ és kijelölt OJS verziók; macOS/OMP/iOS státuszát az aktuális acceptance evidence dönti el. 10k/120k/500k szavas synthetic performance, bundle budget és WCAG journey-k kerülnek a gate-be.

### Phase E — Release Candidate

Egyetlen path-filter nélküli RC aggregator ugyanazon exact commiton futtatja a schema, data integrity, import, publication, review, connector, identity/API, platform, security, accessibility, performance és recovery gate-eket. `1.0.0-rc.1` csak ezek után készül. A private real-document acceptance lokálisan történik; Git/CI-be kizárólag content-free pass/fail és mérőszám kerül.

### Phase F — 1.0

A bizonyított RC commit funkcionális változtatás nélkül promotálható `1.0.0`-ra. Bármilyen kódmódosítás új RC-t igényel. Az 1.0 után a file-format/API/connector compatibility csak a publikált policy szerint törhető; 1.0.x kizárólag kompatibilis hardening.

## Végső ajánlás

Az 1.0 sikere azon múlik, hogy a csapat kevesebb új feature-t, de több explicit contractot és bizonyítékot vállal-e. A kódbázis értékes részei már megvannak. A helyes beruházás a format/content boundary, application ownership, security authority és exact-RC release evidence lezárása. Ha ezek a schema/API freeze előtt megtörténnek, a beta → RC út kontrollált, visszagörgethető és reálisan végrehajtható teljes újraírás nélkül.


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


## Külső integrációk stabilizálása — 2026-10-18

Megmarad a működő EuroOffice-beágyazás, Transkribus-kliens, modellválasztó, forrásmodell és OMI-szerkesztő. A javítás határa: biztonságos callback-perzisztencia, streamelt és validált DOCX-fogadás, v1-adapterek/közös transport, tartós fizetős végrehajtási intent. A hagyományos DOCX külön adatmodell marad; OMI-újraírás nem szükséges.

A részmentés nem érvénytelenítheti az első mentés után a sessiont. Helyreállítási pillanatkép lesz, a végleges headet csak lezáráskori revision-ellenőrzött mentés frissíti, korábbi head-backuppal. A tulajdonos a mentéseket letöltheti az aktuális dokumentum automatikus felülírása nélkül.

A felismerési intent a képdigestet, modellt, kapcsolatot és grantet beküldés előtt rögzíti. Az elfogadott ismétlés a meglévő jobot adja vissza; bizonytalan kimenetelt nem küld újra automatikusan. Ez csökkenti a dupla kreditfogyasztást, de a provider exactly-once számlázását nem garantálja. Bizalmas lektori exportot az uploaded-image scope nem engedélyez.

Telepítés előtt aktív EuroOffice-sessionök lezárása, adatbázismentés és additív migráció szükséges; a régi sessionök újranyitandók. Merge-feltétel a szintetikus regresszió és a PostgreSQL-migráció/párhuzamosság bizonyítéka. Stable-promócióhoz valódi szolgáltatói és natív eszközös elfogadás kell. ADR-024/025 rögzíti a határokat. Ez még nem kész release freeze.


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
