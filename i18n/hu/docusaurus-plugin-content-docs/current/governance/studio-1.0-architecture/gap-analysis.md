---
title: Open Manuscript Studio — Jelenlegi állapot → 1.0 eltéréselemzés
sidebar_label: Jelenlegi állapot → 1.0 eltéréselemzés
description: A jelenlegi Open Manuscript Studio implementáció és az 1.0 célarchitektúra közötti eltérések tételes elemzése.
---

# Current → 1.0 Gap Analysis

A [stabil 1.0.1 kiadás](https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/tag/v1.0.1) a [4e5c8b7 kódváltozatból](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/4e5c8b76fc08cb9ebc9d06218574094c49c10833) készült. A kézi jóváhagyás előtt sikerült a [szigorú kiadási ellenőrzés](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52817062851/job/163498276730) és az [E02 vizsgálat](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52901985219). Lásd az [aktuális ütemtervet](../../roadmap-to-omi-1.0/). A dátumozott szakaszok a korábbi vizsgálatok eredményeit őrzik.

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

Fennmaradó hiányosságok: **HARDEN** identitásmigráció, valódi webes/natív OAuth és útvonalak közti visszajátszás tiltása; **PARTIAL** valódi izoláció, távoli bizalom és munkamenet takarítása; **HARDEN** adatközlési jóváhagyás és pontos pillanatkép/cél kötése. A főági elérhetőség önmagában nem jelent Stable státuszt.

## LaTeX-jegyzetek kompatibilitása, exportellenőrzés és kiadási bizonyíték — 2026. december 27.

**ADR-001/004/005/006/008 — mentett Preview mezők.** [Studio #1644](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9a130aec4c4c619aa8949dc21c180ce33b7bedd9), [#1645](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f890ed5653182b758ed1749610701e8f534280e3), [#1650](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/de3a741b62b933740797c6422c70428bd13e9725) explicit és beágyazott lábjegyzetszámozást, jegyzetbeli képlet- és hivatkozáskötéseket, bibliográfiai forrástulajdonlást és csoportos hivatkozásokat vezet be. A bájtra változatlan 1. profil mellett külön kísérleti [2. kompatibilitási profil](https://openmanuscript.org/schemas/studio-latex-authoring-2.schema.json) jelenik meg. A Draft 0.3 annotáció nemnegatív, literális `noteExplicitNumber` értéket fogad el (maximum 2147483647), az egyedi jellel kölcsönösen kizáró módon. Az ismert mezők ellenőrzése a jelenlegi és megőrzött állapotokra, a formázott jegyzettartalomra is kiterjed; a hiányzó és elavult kötéseket kézi javításra meg kell őrizni. A beágyazott jegyzet a befogadó annotációhoz tartozik. A forrásszándék leíró adat, nem identitásigazolás vagy új kanonikus AST. A szerző teljes szerkesztési lehetősége megmarad.

**ADR-006/008/009 — export előtti ellenőrzés.** Az alkalmazás exportmunkamenete felel a LaTeX-lefedettség ellenőrzéséért és a pontosan rögzített forrásállapotra vonatkozó elfogadásért. Ismert célformátumnál a rá vonatkozó figyelmeztetések érvényesek; meg nem adott célnál minden érintett figyelmeztetés megjelenik. A felület bemutatja az eredményt és döntést kér; megváltozott forrás vagy elutasítás megszakítja az előkészítést. Az általános exportjelentés figyelmeztetési kódokat és eredményt tárol privát fájlnevek vagy TeX-részletek nélkül. Nincs automatikus fordítás, publikációs jogosultságátadás vagy új kiadási kapu.

**ADR-019/043 — bizonyíték.** [RC15](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d4ede032105c1d35ba26713f304e474b64576296) normál kiadási bizonyítéka rendelkezésre áll, azonban a [Readiness futás](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52001377870) szigorú átvételi lépése kimaradt. A pontos jelölt teljes E02 átvétele és kézi Go/No-Go döntése nem igazolt; a terjesztési csatornák elérhetősége és az opcionális valódi Docker-próba külön bizonyíték. A hét kötelező munkafolyamat és 15 kézi kapu változatlan. Későbbi főági futás nem rendelhető az RC15-höz. Nincs core/container verzióemelés, adatbázis-migráció, API-v1 vagy PKP connector változás.

## Kapcsolt LaTeX-szerkesztés és a privát archívum határa — 2026. december 26.

**ADR-001/004/005/006/008 — Preview szerkesztés, nem új dokumentumhatóság.** [Studio #1638](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0aef9cbc1fae93fd70dcb9f488f0069f495dc5db), [#1639](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f25a5d6d422236996760287cb8be0c6fe99e0824), [#1642](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0be24cff6e83b342656db00f180a791edd20b57c) kapcsolt LaTeX-blokkszerkesztést, statikus makróértelmezést, natív lábjegyzeteket, többfájlos forrásokat, ellenőrzött visszaírást és bináris mellékleteket (PDF-ábrákat is) ad hozzá. Az átmeneti szerkesztői kódolás a forrást kiadásból kizárt kódblokkokban, az `omiLatexMap` (1-es és 2-es változat) és `omiLatexAssets` (eredeti/csere bájtok, hash) JSON-szövegekben, valamint az `omiInlineMath` jelölésben őrzi. Külön kísérleti 1-es kompatibilitási profil ([séma](https://openmanuscript.org/schemas/studio-latex-authoring-1.schema.json), [szintetikus példa](https://openmanuscript.org/examples/studio-latex-authoring/1.json)) írja le az ismert dekódolt mezőket; ez nem a kanonikus OMI AST. Alak- és méretellenőrzés az aktuális és megőrzött revíziókon. Az elavult vagy hiányzó kapcsolat nem érvényteleníti a szerkeszthető kéziratot; automatikus visszaírás csak az aktuális forráson ellenőrzött újrajátszással történhet. Az ismeretlen jövőbeli térképverzió méretkorláton belül átlátszatlanul megőrzendő. Útvonal-, méret-, hash-, ütközés- és hivatkozásellenőrzés a visszaolvasás/export előtt. A szerző továbbra is szabadon szerkesztheti a kéziratot és a forrást; a sikertelen regenerálás diagnosztika, nem szerkesztési zárolás. Nyitott marad a veszteségjelentés, a kanonikus ContentCodec, az interoperábilis melléklettárolás és a független körútbizonyíték. Nincs OMI-SPEC-320-, core/container-verzióváltás vagy adatbázismigráció.

**ADR-006/008/009/017/042 — privát átadás.** A külön kérhető `% OMI-ARCHIVE/1` `.omi.tex` burkoló a látható forrás mögé ágyazza a teljes, titkosítatlan OMI ZIP-et, külön SHA-256 kötésekkel és bájthosszal. Privát helyreállítási állomány; nem publikációs formátum, új hatósági container vagy fordítóbemenet. Változatlan archívum helyreállítása ellenőrzött natív importtal; külső szerkesztés csak megfelelő aktuális alap mellett, felülvizsgálva. A teljes mentés és az eredeti/frissített kapcsolt forrás exportja `PRIVATE-` fájlnévvel és kifejezett figyelmeztetéssel történik; a privát metaadat és a nem publikálandó melléklet akkor sem kerül nyilvános vetületbe, ha a kódblokkot láthatóvá teszik. A privát burkoló tartalmát/jelölését és a `.omi.tex` kiterjesztést a generikus forrásátadás és helyi fordító/LSP utasítsa vissza, átnevezés esetén is. A szokásos `.omi` mentés GitHub-átadása továbbra is csak privát tárba engedélyezett. A szokásos LaTeX-forrás és a látható ábrák csomagja külön kezelendő; publikálás előtt hűségvizsgálat szükséges.

**ADR-016/017/019/043 — helyi adapter bővítése.** [Studio #1634](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43ec723089beb009dffff6bf5c9f317bfdfcab1) / [#1636](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ecd35173323641c33ee6c10f1e7412bc5fb6ef0a) kifejezett importkérés-követést ad hozzá 19 módban. A párosított képfájl külön indítható pdfLaTeX, XeLaTeX és LuaLaTeX fordítást és kiválasztott makrómegfigyelést kínál. Változatlan a képfájl-azonosító, az origin- és munkamenetkulcs-ellenőrzés, a friss nem root, hálózat nélküli container, a kvóták és a hostcsatolás tilalma. A LuaLaTeX a vendégben Lua-kódot is futtathat, a shell-escape tiltása önmagában nem sandbox. Csak rögzített motorok. Megmarad a 6 MiB kérés, 256 fájl, 256 KiB/forrás, 4 MiB összes forrás, 30 s futtatás/megfigyelés és 45 s elemzés/fordítás; csak a `latex` művelet válaszkerete 9 MiB, benne legfeljebb 6 MiB PDF és 10 000 forráspozíció, valamint legfeljebb 32 kijelölt melléklet / 3 MiB. Más válaszok 512 KiB-osak. A mérések tanácsadó pillanatképek, felülvizsgálatot igényelnek; a fordítás kifejezett művelet. A helyi PDF előnézet, nem hitelesített kiadási build, PDF/X-bizonyíték vagy PKP-átadási jog. Nincs API-v1-, identitás/lektorálási vagy connectorváltozás.

Állapot: Preview megvalósítva; a szerződés rögzítése és negatív adatvédelmi/tárolási tesztek javasoltak. A független formátumhűség, natív/WebView párosítás és tényleges Docker-izoláció még nyitott; nincs Stable előléptetés.

## Párosított helyi eszközkészlet, futtatókörnyezet-azonosítás és kiadási bizonyíték — 2026. december 25.

**Helyi kód és adapter – RÉSZLEGES.** [Studio #1628](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5aa718e9b30855df33336cf99ffb681bceceffaa) · [Studio #1629](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c30bca50e0084eb46a016b443e1d52cb66a991f8) · [Studio #1630](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b5a4b49bb262f9a9aca0b12c5b9029d82e0fb087) · [Studio #1631](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/310be95ac8685da2f08a7a293d647b551be30abd) · [Studio #1632](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/59c7f6714328f6bef56911bf5d6dc451ba64aeac) kibővíti az ADR-043 korábbi böngészős/helyi határát 13 mód párosított Docker-futtatásával, mind a 19 futtatható mód kijelöltforrás-elemzésével, kifejezett mérésével és ellenőrzött projektmódosításaival. A fennmaradó fő kockázatok a változtatható futtatókörnyezet-azonosság, a helyi daemon/kernel bizalma, a platform párosítása/loopback-hozzáférése, a kijelölt piszkozatok átadása és a hiányos nyelvi elemzés. A módosítható helyi címke nem azonosítja a mentett tudományos eredmény futtatókörnyezetét. [Studio #1633](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1633) ([javasolt commit](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/3baf232c63e7a0766e226e94de7e851f8ee1f39e)) első használatkor feloldja a rögzített címkét a helyi Docker-konfiguráció image-azonosítójára, a híd munkamenetére ezt rögzíti, és letöltés vagy címkére visszaesés nélkül ezzel indítja a konténert. Csak a forrás nélküli képességpróba állapíthatja meg a párosított azonosítót; a kliens ehhez ellenőrzi a későbbi válaszokat. A kapcsolt vizuális eredmények a hostból származó azonosítót a meglévő korlátos `runtime` mezőben őrzik, profil- vagy sémaváltás nélkül. A régi, csak címkét tartalmazó rekordok olvashatók és szerkeszthetők, de elavultak; az image-azonosító helyi azonosítás, nem aláírás, registry-digest, bizalmi bizonyíték vagy reprodukálható build tanúsítása. Újraépítés után újra kell indítani a hidat és párosítani. Ellenőrizni kell a régi/eltérő hidak, elavult vagy nem kijelölt szerkesztések elutasítását, illetve a helyi eredmények és típusmérések határát.

**ADR-019 – bizonyíték.** A kötelező összesítő `Build` továbbra is a `Compile and test Studio` és a hét meglévő további feladattól függ; [Studio #1630](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b5a4b49bb262f9a9aca0b12c5b9029d82e0fb087) a fordítási feladatba Java 17/.NET 10 előkészítést és projekt-LSP stdio teszteket tett. Ezek a Build részeként kötelezők; a 13 mód valódi konténerét és a hét típusmérést vizsgáló külön Docker smoke továbbra is üzemeltetői/fejlesztői bizonyíték. A stdio/mock eredménye nem helyettesíti a céleszköz Docker- és böngésző/webview-izolációját; sikertelen/hiányzó kötelező futás nem minősíthető tájékoztatóvá. A pontos kiadásjelölt CI-ja, a valódi Docker és a natív/böngészős párosítás elfogadása elkülönül. Nincs OMI core/container verzióváltás, adatbázis-migráció, API-v1-, identitás-/ellenőrzési jogosultság- vagy PKP connector-módosítás.

## Privát ellenőrzési forrás cseréje és független publikációs diagnosztika – 2026. december 24.

**Privát forrásexport — RÉSZLEGES.** [Studio #1621](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e41acaa468a739c4f8835bbe1af8d3a658113622) / [Studio #1626](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/bfc24f70d58cdedc834431e46c689dd80436f7cb) külön teljes forrás- és kompaktlenyomat-exportot ad, kifejezett figyelmeztetéssel, a kötött forrás újjáépítésével és az aktuális revízió mentésig tartó ellenőrzésével. A fennmaradó fő kockázat a titkosítatlan teljes forrás vagy az összekapcsolható lenyomat felhasználói közzététele; ellenőrizendő a megszakítás, célhelyválasztás alatti változás, kihagyott privát érték, kanonikus bájtok és hibás, túlméretes vagy elavult bemenet elutasítása. Egyik fájl sem publikációs engedély.

**Független felülvizsgálat — RÉSZLEGES.** [OMI #431](https://github.com/open-manuscript-initiative/omi/commit/dda455ac4b458da4d972cd87f81e1d40eab3ec9d), [OMI #432](https://github.com/open-manuscript-initiative/omi/commit/f3ff265f1bb2b0b19d99a3376944e1c71d2fd65b), [OMI #433](https://github.com/open-manuscript-initiative/omi/commit/25156081c2d2fd2ee85f19b76637d0a3b82a457d), [OMI #434](https://github.com/open-manuscript-initiative/omi/commit/740ce88335ac8112f773bab5b6bc93cb14d5099d) és [Studio #1620](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6548b089f33e8c806d523d24c43de899c6c0934f) aktuálisforrás-, lenyomat- és forrás-only ellenőrzést, pontos egyezéskor új szerkeszthető kiválasztást ad. [Studio #1624](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/83c04321c6578cf9cdb121b08c056bdc8e86bd0c) / [OMI #435](https://github.com/open-manuscript-initiative/omi/commit/acb524b3f5eba7b0182c09f364a7f0290e494726), [Studio #1625](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5612cca0bab75bd4ff564954d28fc269b2b84a46) / [OMI #436](https://github.com/open-manuscript-initiative/omi/commit/8f0c7c93096c6fb3723291213bf37cd03abe0a1f), [Studio #1627](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/92eeef8ddafd6ec5cff397026ddac510c88e465b) / [OMI #439](https://github.com/open-manuscript-initiative/omi/commit/6abb472bf2be7408a66bdd999103fca43bbe4b49) gráf/metaadat/mátrix hatásdiagnosztikát ad (külön a kiválasztott sorok puszta átrendezése). Tesztelendő a kihagyott adatok bájteltérése, a gráfcímke-engedély újra megadása, a jóváhagyás átörökítésének tiltása, a pontos token/típus és soregyüttes egyezése, a privát érték nélküli diagnosztika és az érintetlen bemenet. A diagnosztika nem igazolja az élő aktualitást és nem ad jogosultságot.

**ADR-019/021 — korlátozott hatókörű bizonyíték.** A [Studio main keresztellenőrzése](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/51470316868/job/159057648439) 63 szintetikus ellenőrzése sikerült az OMI `c2f4d5c8263b6922d1434e56307a0b4050176b90` revíziójával; a külön row-order-v1 próba kimaradt, mert abban a referenciában még nem szerepelt a tesztfájl. Az [OMI viszontellenőrzése](https://github.com/open-manuscript-initiative/omi/actions/runs/51510046102/job/159189011956) sikeresen futtatta a producer/pár/olvasó próbákat az újabb OMI revízióval, de még nem futtatta a Studio sorátrendezési keresztellenőrzését. Az OMI viszontellenőrző workflow immár bájtra összeveti a `row-order-v1.json` fájlt és a szomszédos OMI checkouttal kifejezetten `OMI_COMPARE_ROW_ORDER=1` beállítással futtatja a Studio publikációs tesztcsomagját. Azonos rögzített revíziópáron tényleges siker kell; kimaradt/hiányzó bizonyíték nem siker. A 63 próbás riport és a külön row-order-v1 megfigyelés elkülönül; ez korlátozott, szintetikus SPEC-350/360 bizonyíték, nem éles vagy független szolgáltatói átvétel, nyilvános tárhelyre jogosítás, Stable-minősítés vagy az E02 kötelező kapujának változása.

Nem változik az OMI mag/konténer vagy kutatási projektboríték verziója, a Tiptap-határ, az alkalmazásállapot tulajdonjoga, az API-v1, az identitási/felülvizsgálati jogosultság, az adatbázis, a PKP-connector szerződése vagy az E02 kötelező kiadási kapuja. A nyilvános vetület kísérleti marad; a nyilvános tárhely, hozzáférés-vezérlés, visszavonás, független szolgáltatói és fizikai platformátvétel nyitott.

## Nyilvános eredménydiagnosztika, mentőmásolat és platform/compute bizonyíték – 2026. december 23.

**Publikációs profil — RÉSZLEGES / JAVÍTÁS JAVASOLVA.** [Studio #1605](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/54a77b1c7549d5937ae2bd68a6f98365bf42189e), [Studio #1606](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e44ae26ac8594aebcfb427daed8d7e5809f56924), [OMI #425](https://github.com/open-manuscript-initiative/omi/commit/030252b4198ea630ca09c0a2314e133d591c88eb) kódfuttatási és tárolt kézirateredmény-diagramokat ad a kísérleti 0.1.0 vetülethez. [Studio #1609](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ca487e410b45b36c90a69cbe13f0212570950d7) / [OMI #426](https://github.com/open-manuscript-initiative/omi/commit/58cd738fff9bb282182ee517b89958560b71da4b) eltér a közös kulcsok átrendezése, a pontos numerikus token és a diagramtípus-kompatibilitás kezelésében. [Studio #1617](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1617) és a CLI-javítás azonos szintetikus eseteket használ; mindkét tesztcsomag szükséges, ellenőrizendő az elavult kiválasztás/jóváhagyás, privát cella kiszivárgása és natív dialógus alatti változás elutasítása. A régi olvasó elutasíthatja az új típust; tárhely, keresőindex, visszavonás, publikálási jogosultság nyitott.

**Mentőmásolat és platformbizonyíték — RÉSZLEGES.** [Studio #1613](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/138a5e103be1d095f6cb87744b72f79a0eea819e) / [Studio #1615](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/68a67fcc9760fdd3bb0de1f240dbf58e7ab3e537) pontos bájtú, kanonikus böngészős és asztali natív újfájl-mentést ad; a fájligazolás nem frissességi/tartóssági bizonyíték. A fizikai natív fájlválasztó, nem támogatott fájlrendszer felülírás nélküli hibája, független szolgáltatói CAS/mobil és visszaolvasás átvétele külön szükséges. [Studio #1614](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0c62b6b276891d1bc95753cabd7f529b0e621162) PR/main bizonyítékát WebKit-emulációra helyezi; IPA előtt pontos commit natív szimulátorbuildje, külön ütemezett/kézi build marad. Ellenőrizni kell, szerepel-e a régi check a branch protectionben; natív és fizikai eszközátvétel nyitott.

**Compute — RÉSZLEGES.** [Studio #1616](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/dd173b01d66d6cfe39ae6f422850abfd2a00ec16) szigorítja a kötött munkaállomás-kéréseket és távoli skalárrekordokat a REQ-OCI-032–033 szerint. A kérés- és válaszolvasó külön hatókör; teljes Draft 0.1.0 megfelelés előtt pontos profil, független szolgáltatók, indítók, jogosultság, hat korlát, izoláció és takarítás ellenőrzendő.

E checkpoint nem változtatja meg az OMI mag/konténer vagy kutatási projektboríték verzióját, a Tiptap-határt, az alkalmazásállapot tulajdonjogát, az API-v1-et, az adatbázist, a PKP-connector szerződését és az E02 kötelező kapuit; Stable-minősítést sem jelent.

## Kapcsolt kutatási gráfok és publikációs vetületek – 2026. december 22.

**Gráfösszevezetés és helyreállítás — RÉSZLEGES / SZIGORÍTANDÓ.** [Studio graph review](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/32a30d18417408a3cac2c57ccf9b9ddb329cbd90), [checkpoint](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/184e2fabcd19e827056f54133e0b6e4225ae5de5), [autosave](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7e19e75b50d5bcc076a148707b4409e2f16fd052) és [readback](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f87112317400b19bef849db7e5939ff01214552f) már támogatja a felülvizsgált döntést, a 0.1.0 privát checkpointot, a helyi helyreállítást és a kiválasztott fájl bájtpontos igazolását. A korábbi konfliktus- és igazolási hiány egy része ezzel zárult, csak az OS-fájladapter korlátozott körében. A kockázat az elavult/hibás bemenet, a véletlen régi formátummigráció, az ismétlődő kulcsok és nem biztonságos számok elvesztése, a helyi állapot hatóköre és lejárata, illetve a nem atomi szolgáltatói írás. A [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) a kapcsolt fájl szigorú ellenőrzését és veszteségmentes leválasztását javasolja; a kézi import megmarad. Érvénytelen fájl, eltérő hatókör, elavult döntés, megszakadt írás, helyreállítás és keresztolvasás tesztelendő. Az archívum, pontos eredeti numerikus reprezentáció és szolgáltatói tartósság külön hiány.

**Nyilvános vetület — RÉSZLEGES / ELLENŐRIZENDŐ.** [Studio #1601](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1729138333566a06146d439180ebd09cf0796353) a [OMI #421](https://github.com/open-manuscript-initiative/omi/commit/996ffffa4cfd13101a9afa6a508d2f2f12ae63d0) és [OMI #422](https://github.com/open-manuscript-initiative/omi/commit/ff4a8cd2c453963557ce81a54cdeb7e7d1fcff8f) kísérleti profiljaival helyi, kifejezett metaadat-, gráf- és eredménytábla-vetületet ad. A nyilvános artefaktum és a privát bizonyíték elkülönül a projektmentéstől és a kézirat-hozzájárulástól. A [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) a referenciaprofil azonosítókorlátját összehangolja. Változáskor új jóváhagyás kell; a gráf topológiája vagy kiválasztott szöveg azonosítható adat maradhat. Független forrás/döntés/kimenet ellenőrzés, negatív adatvédelmi és natív mentési teszt szükséges. Külső publikálási jogosultság, keresőindex, tárhely, ellenőrzött frissítés és visszavonás továbbra is nyitott. Nincs Stable-minősítés vagy E02-változás.

## Mechanikai kompatibilitás, projektműveletek és Open Compute – 2026. december 21.

**Mechanika — javítandó.** A #1588 öt új vizsgálattípust vezetett be v1 alatt; a korábbi olvasó emiatt vegyes projektet sem tudott megnyitni. A [#1590 javaslat](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c10baa761c27b2e071c4d84434080a1c42ae47e4) külön v2 profilt, ismert v1 migrációt, eredeti helyi bájtmentést, átlátszatlan erőforrások megőrzését és nyers helyreállítási exportot ad. A projekt és az erőforrás típusát, identitását, médiatípusát és verzióját is ellenőrzi a SPEC-360 REQ-PRJ-025–027 szerint. A többverziós böngészős/eszközös és független átvétel még szükséges.

**Open Compute — pontosítás.** A [SPEC-311 Draft 0.1.0](https://github.com/open-manuscript-initiative/omi/commit/33f5855637a1f5e546b092d088298b3538dabd2d) aktiválódott, de nem Stable. A 187 szintetikus kiegészítő eset és a [helyi HTTPS/Unix-socket mérés](https://github.com/open-manuscript-initiative/omi/actions/runs/50692343308) nem igazolja minden olvasó szigorú kérésfeldolgozását (032–033), a tartós terhelést, független interoperabilitást, fizikai törlést, üzemi izolációt vagy többintézményes jogosultságot.

**Tárolás és bizonyíték — részleges.** A [SPEC-350/360 Draft 0.3.0](https://github.com/open-manuscript-initiative/omi/commit/4a648541679354b0a5a2eee377b8dc7cd20a1f44) szerinti hatókör, identitás és megőrzés ellenőrzendő. Az [izolált Nextcloud újraindítás](https://github.com/open-manuscript-initiative/omi/commit/26a6bbacb571f26ba1e986640bd6bb9d1dc37f62) nyolc sikeres adaptervizsgálata és a további tíz offline vizsgálat nem teljes Studio-projektfelhőszinkron. A referenciaarchívum-vizsgálatok nem igazolják a Studio archívumtámogatását.

## V3 képprofil, helyi HTR és kiadási átadás — 2026-12-17

**Képhordozhatóság — FORRÁSKÓDBAN ÖSSZHANGBAN / ELLENŐRIZENDŐ.** A [v3](/schemas/studio-image-authoring-3.schema.json) séma és a Studio pontos sémarögzítése bekerült ([OMI #385](https://github.com/open-manuscript-initiative/omi/commit/399018ab2f7d42d2aa43c12c9d6e666aac6021c8) · [Studio #1542](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9e88a201160cf39eabe673211421e367dec2e485)). A v1/v2 bájtjai változatlanok. Régebbi szerkesztő utasítsa el a nem támogatott aktuális vagy történeti v3 profilt adatvesztés nélkül. Ellenőrizni kell mindhárom verziót, az érvénytelen tónusparamétereket, a vektor/tónus kizárását, az eredeti azonosságát, a semleges visszaállítást és a renderelési útvonalakat. A sémaellenőrzés nem igazol színhűséget.

**Paleográfia és HTR — MEGERŐSÍTENDŐ.** [Studio #1543](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c23be9207b9af202dd8cbaa6884df9e542240e27) · [#1545](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7de7b092cc170255bf73cdd649052f38a1dbd32b) · [#1556](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/464f8007f944fe37a076adc7d7db7789d042cd0a). A v7 helyi JSON-formátum sávokat és részleteket hordoz; a modellek külön, választható IndexedDB-tárban és külön biztonsági másolatban élnek. Ez az ADR-036 kanonikus projekt-erőforrás céljától eltérő, helyi eszközhatár. Ellenőrizni kell a verziókompatibilitást, a fiók/munkatér elkülönítést, a párhuzamos mentés és törlés kezelését; a forrástörlés nem törli a tanult súlyokat vagy exportált fájlokat. A független tesztlapra vonatkozó figyelmeztetés és kézi ellenőrzés marad; nincs Stable HTR-állítás.

**Kiadás — MEGTARTANDÓ/MEGERŐSÍTENDŐ.** [Studio #1559](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/06506176da2120b10dd2ac807df8740ff5d3b9a9): az új proxy job szükséges az adott jelölt SHA-ján, a régi demóeredmény nem helyettesíti. A tényleges üzemi migráció és együttműködés külön ellenőrzendő. [Studio #1554](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f339663210fa441539e39c16c2de29011d3ebdb1): az Android-feltöltés, az ellenőrzésre küldés és elérhetőség külön igazolandó; alapértelmezett a Play Console-kézi beküldés. Az együttműködési job cseréjén kívül a kötelező E02-leltár változatlan.

## Szkennelési képprofil v2 és nyomdai kiadási bizonyíték — 2026-12-16

**Képhordozhatóság — megerősítés.** Az [IMG-04](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ffd5523dd737fe8d4cc0f4da81a085319383da3) eltárolható v2 profilt vezetett be; a nyilvántartás most a v1 mellé a pontos v2 sémát is tartalmazza. A Studio mindkettőt rögzítse és fordítsa. Vizsgálandó a vegyes v1/v2 aktuális és történeti állapot, az ismeretlen verzió bemenetmódosítás nélküli elutasítása, az eredeti bájtok megőrzése, a konvex és forráshoz kötött geometria, az archívum és JSON visszaolvasása, valamint a kizárólag származékot tartalmazó nyilvános kimenet. A v2 nem értelmezhető v1-ként; régebbi szerkesztő nem írhatja észrevétlenül át. A profil közzététele még nem független megfelelőségi igazolás és nem fájlmigráció.

**Kiadási bizonyíték — megtartás és megerősítés.** A szokásos nyomdai workflow [december 7. óta](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a88824bec947fb8b962ecff2030921cbf88a25ca) kötelező. A szigorú vektorhűségi diagnosztika külön workflow-azonosítót kapjon, hogy hibás futása ne helyettesíthesse a legutóbbi kötelező nyomdai próbát. A hiányzó vagy hibás kötelező nyomdai bizonyíték továbbra is blokkolja az E02-t. A konkrét renderelés objektum- és látványvizsgálata, valamint a végleges PDF/X független ellenőrzése külön marad.

## Szerkeszthető képek, JATS-átadás és PDF-bizonyítékok — 2026-12-15

A v1 séma nem bizonyítja a fájlazonosságot, az XML biztonságát és az előzmények visszaállíthatóságát. Ezeket a hordozható fájloknál kell vizsgálni (ADR-040). Az azonos SVG-minta nem igazolja a célhelyet: mindkét adapterben ellenőrizni kell az elavult vagy felcserélt nyugtákat (ADR-041). Zöld E02 mellett is igazolatlan a vektorhűség: a december 14-i mintában a fényességmaszk raszterizálódott, egyes nyomdai színátmenetek ellaposodtak. Megőrzési állítás előtt új, renderelőnkénti szigorú mérés szükséges.

## Külső PDF-feldolgozás és publikációs bizonyítékok — 2026-12-14

[ADR-039](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/47f30412f50c2707b8fb4ec91c49f04b6ae64004/docs/architecture/adr-039-open-compute.md) (javaslat; kísérleti szolgáltatók) · OMI-SPEC-311: Reserved / Exploratory · OMI-SPEC-230 `0.4.0` Draft · OMI-SPEC-240 `0.4.0` Draft

A Studio javítási javaslata kizárja más tag jóváhagyásának használatát és az implicit személyes hozzáférést. A bevezetéshez konfiguráció és újraindítás kell. A kiadás letiltása nem érvényteleníti a már kiadott engedélyeket. A memóriában vezetett napló újraindítás után nem garantál egyszeri végrehajtást. A független együttműködési és eszközpróbák, valamint a megbízáshoz kötött jogosultság igazolása még hiányzik; bizalmas anyag kizárva.

Az azonos fájlnév nem azonosítja a cikk mellékletét. A nyugta nélküli eredmény megerősítetlen; a nyilvános begyűjthetőséghez dokumentált hozzáférési körű olvasás kell. A helyes PDF-hivatkozás nem igazolja a látható DOI-t. Egyik megfigyelés sem igazolja a DOI feloldását.

## Feldolgozási engedélyek, olvasói export és Windows-telepítés — 2026-12-13

**Feldolgozás és validálás — átállás és megerősítés.** Az RC13 a verziózott és a korábbi útvonalakat is kezeli. Telepítésenként ellenőrizni kell, hogy a [Studio #1478](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1478) szerinti v1 és a korábbi útvonalak azonos szabályokat érvényesítenek, beleértve a tiltott kérés elutasítását a törzs feldolgozása előtt. Vizsgálandó a sikertelen lekérdezés, a munkamenet- és célváltás, valamint az automatikus próbaismétlés kizárása. A telepített, licencelt validátort független pozitív és negatív mintákkal kell minősíteni. Sem a sikeres kapcsolat, sem a mintafájl eredménye nem helyettesíti a végleges fájl előírt ellenőrzését.

**Olvasói export — megerősítés.** Vizsgálandó az offline újraindítás a gyorsítótár ürítése vagy sérülése után, valamint az oldaltörés az eszköz betűkészleteivel. A program 8 MiB-os korlátja különbözik az `.omi` 64 MiB-os és az `.omi.json` 16 MiB-os határától. A szerzőtárs módosításakor a függőben lévő átadást meg kell szakítani. A PDF és a kísérő JSON együtt ellenőrzendő. A két Chromium-munkamenettel és PostgreSQL-visszaállítással végzett szintetikus próba nem fizikai eszközös átvétel és nem új E02-kapu.

**Windows — ellenőrzés.** A meglévő Windows-feladat már megköveteli a rögzített `v0.3.0-beta.13` verzióról történő frissítést az EXE és az MSI között mindkét irányban, a telepített WebView2 ellenőrzését, a beállítások, a munkamenet és a kéziratok bájtpontos megőrzését, valamint az alapértelmezett MSI-telepítés jogosultságvizsgálatát. Az eltávolító folyamat natív azonosítása a teszt megbízhatóságát javítja, az adatmegőrzési követelmény változatlan. Az egyedi könyvtárakhoz külön igazolás kell.

[Studio #1470](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/29169d5792839bd8ef0658a862f9c7c4f2e7049d) · [Studio #1476](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/937de69f0c34e4b748ee221ed97babec7d7648e1) · [Studio #1460](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/8ef4963c9762ab40f7139e9f9a19aa772cc8454a) · [Studio #1475](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5fecb6d297747f8da34b2cd6040bd52a77a7e38b) · [Studio #1469](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f8378fc5ead6dc0dbdc69f010c10d1e89b25aebd) · [Studio #1474](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/777af33ca31c9c7692c1b0c7f43dff0d22a0360e) · [Studio #1477](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ac0866ea5071b09f70a1f268e3435f39110ce4dd)

## Helyi kiadványfeldolgozás és OJS-átadás — 2026-12-12

**Helyi feldolgozás — megerősítés.** A desktop adapter üzemeltetői konfigurációt és önállóan ellenőrzött aláírt csomagot támogat. A saját folyamat és a privát munkakönyvtár kezelése elkészült. A folyamatok, a hálózati hozzáférés és a helyreállítás határait platformonként kell igazolni. Az éles bizalmi kulcs, a jóváhagyott csomag és a fizikai eszközön végzett átvétel külön bizonyíték.

**Eredetigazolás és OJS — megerősítés.** Maradjanak a pontos bájtegyezést, a régi állapotok vetítését, a kapacitás felszabadulását és az elavult befejezést vizsgáló tesztek. A keret laponként az ellenőrzés bemeneteit számolja, nem a teljes böngészőmemóriát. Natív OJS-ben vizsgálandó a részleges cikk- és lapszámátadás, a képkivonat eltérése, a csere, a régi kép-URL és a nem nyilvános tartalom hozzáférése. Az XML kivonata önmagában nem fedi le a képek bájtjait.

[Munkaállomás](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e2bdf6f9461887c14fced8f7a843313a0fee6445) · [Munkakönyvtár](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/73a5e0ee9edac0a83a01dd4b8574b0dd0d301) · [Kanonikus bájtok](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/639e4135b102a41ac932773a02ec199e1a72a4cf) · [Lapszámgalley](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/da1569013f323dd6af451df11adf8f129409f0f8) · [JATS-képek](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/99b93f8bd92ee5d2ef5c7ce55fdcf5a0a78bd0b7)

## Fordítás és PKP PDF-próbafájl — 2026-12-10

**Fordítás — megtartás és megerősítés.** A 0.2 író újranyitáskor megőrzi a célazonosítókat, a sorrendet és a felülvizsgálat előzményeit. A kötés nélküli régi jóváhagyás nem igazolja az új csoportot; a 0.1-es fájlok továbbra is olvashatók. A szerkesztőfüggetlen horgonyok, a Studio-profil és a SPEC-170 pillanatkép közötti veszteségmentes adatcsere, valamint a független interoperabilitás még ellenőrizendő.

**PKP próbafájl — megerősítés.** A natív 3.5.0-6 tesztek mindkét PDF-módot vizsgálják, és elkülönítik az újrafelhasználás bejelentését az egyező natív azonosítók megfigyelésétől. A teszt közvetlenül a fogadót hívja; a telepített Studio–PKP útvonalat, a tartós műveleti naplót és helyreállítást, a renderelési hűséget és a közzétételt nem bizonyítja. Az E02-mátrix és a nyugták változatlanul kötelezők.

[Studio #1380](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/77298e83a400eb2ecc95e4f9e9b3ec9cb18d08b5) · [OMI #367](https://github.com/open-manuscript-initiative/omi/commit/7b3ab3cd274b63c057b873ec9324eaee324df2ab) · [OMI #370](https://github.com/open-manuscript-initiative/omi/commit/05a65bafdbf97133964402500fb76671f1f70b4b) · [OMP #39](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/e9f7133861fb5a20f0e099d68ba852c16e9355b5)

A régi jóváhagyások és a próbafájl-nyugták ellenőrzését a [Studio #1384](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1384) javítja. A javítás a beolvasztás után lesz a főág része; ez a dokumentáció nem igazolja az éles működést.

## RC8 architekturális állapot — 2026. december 8.

Az RC8-ban a közös tördelés menthető, és a forráscsomag exportálható. A verziózott útvonal egyezése, az export közbeni visszavonás és az alaprevízió-váltás utáni helyreállítás külön elfogadási eset. A szerkeszthető ábra választható Studio-mezőben hordozhatja a teljes gráfot, jegyzeteket és eredeti importfájlokat; az alapértelmezett SVG ezeket a munkatérben hagyja. A megosztás hatókörét külön jóvá kell hagyni, a más olvasók általi megőrzést pedig vizsgálni kell. A SPEC-360 0.2.0 és a SPEC-240 0.3.0 tervezetekhez profilonkénti bizonyíték szükséges.

## RC7 architektúra-állapot — 2026-12-02

Nyitott hiányok: meglévő fájl atomi cseréje, teljes ACL-megőrzés, fizikai eszközök és fájlszolgáltatók viselkedése, valamint reprezentatív kéziratok csúcsmemóriája. A több munkamenetes Office-helyreállítást és a sérült adatok elvetését forrástesztek fedik; a böngészőfolyamat leállítása nem igazol natív vagy áramkimaradás utáni tartósságot.

Az OMI-SPEC-340 Draft 0.8.0 új csere-, független validálási és megfelelőségi felülvizsgálati szerződéseket ad. A Studio-lefedettséget és a független bizonyítékot profilonként kell követni. A Draft nem Stable képesség és nem új RC-kapu. Az RC7 dokumentumformátuma továbbra is OMI-SPEC-320@0.3.0.

[#1148](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/24b1dfd1c537343e8479b30b0edc5a9781b0ee04), [#1141](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/89a57c2a443e865ed955193cd51dab3f4fd981e9), [#1144](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9ed1fa7cc03372954cc9c06baca7938d308df19a), [#1146](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a50dd82d0a22a25b23312b235b0b6ad5e312270c), [OMI #344](https://github.com/open-manuscript-initiative/omi/commit/14501118cbba4e4dd12bc85f26944037b58fc686).

## Élő kiadványszerkesztő → OJS — 2026-11-18

A folyamatos tudományos szerkesztő élő stílusnézete és az artifact-átadás közötti hiányzó kapcsolat készül el. Nyitott elfogadás: valós OJS Production jogosultság/elavult állapot, PDF-betűk és oldalak, részleges második fájl, HTML-olvasó és végső natív közzététel. Teljes kerettörténet-leképezés, OMP-paritás vagy külső lektorálási tanúsítás nem következik belőle.

HTML és/vagy egy PDF-változat választható, előnézettel és külön megerősítéssel. Natív Production-célellenőrzés és meglévő workflow-token kötelező. A helyi kézirat/stílus/szerver változása érvényteleníti az elkészített csoportot. A natív átadás fájlonként atomi; a korábbi sikeres fájl későbbi hiba esetén megmarad. Újrapróbálás előtt új ellenőrzés szükséges; automatikus újraküldés és közzététel nincs. A schema/container/build/connector verziók és az adatbázis-migrációk változatlanok.

Fenntartó által jóváhagyott irány; javasolt implementáció, companion merge/CI és külön éles elfogadás után érvényes. [Studio ADR-038](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/426247b82fd5f3f25167aa020f4b655f155dae6a/docs/architecture/adr-038-live-publication-ojs-handoff.md). [Studio PR #933](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/933).


## Szerkesztőségi gyártás és connector-egyeztetés — 2026-11-18

A natív kézirat-előkészítési és korrektúrafolyamat megmarad, az OJS saját folyamatának authority-je továbbra is az OJS. A production- és connector-API-k kanonikus útvonala additív `/api/v1`; a régi útvonalak ugyanazon kezelők kompatibilitási facade-jai, deprecation-hivatkozással. A Zod kérés/válasz DTO-kból ellenőrzött OpenAPI és kliens-típusok származnak. A szemantikus production repository port mögötti adapter kezeli a zárolást, CAS-t, változatlan fájlokat, forráselfogadást és a kézbesítés/outbox meglévő atomi igénylését.

A natív READY pontos forráshoz és artifacthoz kötött kézbesítési kapu; nem tudományos elfogadás és nem szerkesztési zárolás. A szerző minden dokumentumrészt szerkeszthet; a módosult proof új jóváhagyást igényel. Az OJS workflow/metaadat verziózott profilkiterjesztés, közös `omi-publishing-editorial/1` képességleírás és natív jogosultság-ellenőrzés mögött. Az OMP az új műveleteket kifejezetten nem támogatottként jelzi, korábbi funkciói megmaradnak. Ez nem teljes connector-freeze, külső lektorálási tanúsítvány, automatikus metaadat-újrapróbálás vagy elosztott tranzakció.

Állapot: javasolt összehangolt javítás, merge/CI után érvényes. A meglévő, felülvizsgált production-táblamigráció megmarad; ez a javítás nem ad új migrációt. Az élesítés és valós munkafolyamat-elfogadás külön bizonyíték. Az új tesztek erősítik a kapukat. Az OJS meglévő exact-candidate kézi kapuinak az új folyamatokat és a pontos plugin/csomag azonosságát is igazolniuk kell; mind a hat PKP E02 feladat és a jelenlegi receipt-követelmények kötelezőek. Az OJS 1.8.3 csomag/native-install ellenőrzése önmagában nem igazol éles szerkesztőségi működést.

A [Studio ADR-037](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/7e79e002d1d06c46fef60e40c1dd09017d946d82/docs/architecture/adr-037-editorial-production-and-connector-contract.md) rögzíti a szerződést, alternatívákat, visszaállítást és felülvizsgálati feltételeket. Pontosítja az ADR-005/006/009/010/014/015/017/019/021/032/033 döntéseket. A javítás: [Studio PR #932](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/932).

Nyitott rés: teljes közös connector-freeze, OMP editorial adapter, valós szerző/szerkesztő/feladat-elfogadás, natív OJS task-writeback és külső editorial-assurance receipt. E javítás alapján ezek nem zárhatók le.


## Kutatásiprojekt-szerződés egyeztetése — 2026-11-15

A prototípus org.omi.research-project/1 íróját a központi omi-research-project/0.1.0 sémával kell egyeztetni. Követelmény az eredeti forrás megőrzése, ismeretlen erőforrások megtartása, a megnyitás/hozzáadás azonossági különbsége, a projektcache visszanyitása/visszavonása és a hibás írás utáni kötésbiztonság. A közvetlen felhőátvitel, providerintegritás és konfliktuskezelés, archívumfeloldás és nyilvános projekció továbbra is nyitott.

Állapot: javasolt összehangolt javítás, a kapcsolódó merge/CI még szükséges; a telepítési és providerelfogadás külön lépés. Nem változtatja a kézirat/konténer generációját, és nem igényel adatbázis-migrációt.

[Szerződés, kompatibilitás és jelenlegi megvalósítás (angol)](https://openmanuscript.org/docs/specifications/research-project-model/#20-implementation-status).


## Szövegdobozok és kutatási forráskövetés — 2026-11-13

A Studio saját sémaeltérését és verziózatlan szövegdoboz-tartalmát központi Draft definíció, független sémából generált profilvalidátor, rögzített forrás és közös minta rendezi. A diagramok forráskövetési hiányát pontos előnézet/jóváhagyás, forrás/bibliográfia/származási kapcsolat és belső sajátmunkanyilatkozat kezeli. A teljes ContentCodec, exporthűség és valós kiadási elfogadás ettől még nem kész.

Állapot: javasolt összehangolt javítás; a merge/CI és a telepítési elfogadás külön lépés. Nem jár adatbázis-migrációval, új konténergenerációval vagy lektorálási jogosultsággal.

[Profil, döntés és elfogadási követelmények (angol)](https://openmanuscript.org/docs/governance/studio-1.0-architecture/text-box-and-research-provenance-2026-11-13/).


## Privacy/API határjavítás — 2026-11-08

A Studio `a829afba6eb6e9a68da34a9bc21d0315101c7536` új, verzió nélküli privacy/fiókmásolat API-t és közvetlen application→Prisma kapcsolatot vezetett be; az OMI `2491bc0f54b0a02cea6bcf5d1dcb98b969d7ac18` ezeket dokumentálta. Célzott javítás szükséges.

| Határ | Javasolt javítás | Kötelező bizonyíték |
|---|---|---|
| API | Additív v1, közös legacy handler/kvóta, Zod/OpenAPI/hibacontract | Két mount, izoláció, hibák, kvóta megkerülésének tiltása, sémaegyezés |
| Identity | Injektált repository port, szűk mezőválasztás, opcionális szereposzlop fallback | Titokkizárás, korlátozás, hiányzó fiók/DB-hiba, loginregresszió |
| Authority/export | Üzemeltetői tájékoztató elkülönítése; kifejezetten részleges másolat | Anonim notice, privát letöltés, natív szerverválasztás, éles elfogadás |

A `npm run test:privacy` a meglévő kötelező CI/release gate része. A mockolt persistence nem PostgreSQL-, éles vagy jogi elfogadás. Merge és ellenőrzés előtt ez javasolt javítás; az egyéb 1.0 blokkolók megmaradnak.

[Studio ADR-034](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/2f65195633542fe194c9dc37760fd47ecfb95a46/docs/architecture/adr-034-privacy-api-and-account-overview.md); [Studio PR #886](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/886).


## PKP-támogatás és kiadási bizonyíték — 2026-12-10

Az OJS 3.5.0-4 és 3.5.0-7 közötti négy verzió Stable besorolású. Az OMP ugyanezen négy verziója Preview besorolású. Az E02 rendszer- és verziópáronként külön teszteredményt és archívumot ír elő, összesen nyolcat. A 15 kézi átvételi ellenőrzés közé bekerült az `ojs-3.5.0-7`.

A kiadási szabályok eltérését egyeztetjük; az aktuális jelölt CI-je és a tényleges kézi elfogadás továbbra is szükséges, korábbi zöld futásból nem következik. [Aktuális támogatási döntés](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/).


## Publikációs változat határa — 2026-11-04

A korábbi kerettördelési drift minősítése pontosítandó: az önállóan szerkeszthető publikációs szöveg nem önmagában kettős forrás-authority. A tényleges hiány a kiinduló revízió/publikációs változat kötése, az import szövegesítése és ismételt hozzáfűzése, valamint a hiányos gazdagtartalom-export. A meglévő history, túlcsordulási őr és kiterjesztés-round-trip nem zárja le ezeket. A látható név/ORCID nem azonosít dokumentumrevíziót.

[Ellenőrzött forrás, döntés és elfogadási feladatok](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/publication-renditions-2026-11-04/).




## Outbound védelem és elfogadási checkpoint — 2026-11-02

A connection-time outbound transport már megvalósított HARDEN alap: WebDAV, PKP, konfigurált publikálás/AI, OIDC/ORCID/JWKS és Office callback útvonalak használják. A hostszűrés részleges, és nem bizonyítja az összes outbound helper lefedettségét. Marad a további útvonalak leltára, a kontrollált negatív hostteszt és a bizonyítékok egységesítése.

**Aktuális bizonyítékforrás:** [biztonsági és elfogadási checkpoint](https://openmanuscript.org/hu/docs/governance/studio-1.0-architecture/security-acceptance-2026-11-02/). Ez felülírja az alábbi korábbi állításokat, amelyek #765/#774 nyitott állapotát vagy a connection-time pinning implementációjának hiányát írják. A régi megállapítások történetiek; lezárt issue nem pótolja a hiányzó RC-receiptet.

> Történeti checkpoint: **2026-11-01**. Az eltérő régi checkpointok történeti bejegyzések. A javítás merge/CI-t igényel; valós elfogadás külön szükséges.

## Session, integráció és kiadási evidence egységesítése — 2026-11-01

Ellenőrizhető javítások: [Studio #813](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/813) · [Studio #814](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/814) · [Studio #815](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/815) · [Studio #816](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/816) · [Studio #817](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/817). Közben a [Studio #812](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/812) bevezette az E02 collectort. A #817 ezt a meglévő latest-attempt/azonos-SHA/job/archive gate-et használja, az OMI-SPEC-320 conformance-szal együtt; candidate-only buildet, tényleges publikációs byte-hash-t és kézi receipt-bekötést ad hozzá. Nem vezet be párhuzamos workflow-leltárt.

| Komponens | Státusz | Ellenőrzött probléma → javítás | Maradó kockázat / bizonyíték |
|---|---|---|---|
| EuroOffice iframe/embed host | HARDEN | API-origin külső kód same-origin joggal → opaque sandbox és HTTP CSP, pontos ablak/channel, nincs API-self kapcsolat | Magas a páros API/native rollout és valós provider/device elfogadás előtt; böngészős negatív parent/storage/API teszt |
| App/store/recovery | REFACTOR | Reactben tárolt manuscriptlista → application session manager és aktív-store adapter | Közepes; fülváltás eddig is checkpointolt. Két pending dokumentum, batched open, selection/history/recovery teszt |
| Native manuscript fájl | HARDEN | Globális last-file útvonal más dokumentumot írhat felül → ID szerinti futásidejű társítás | Magas adatvesztési hiba javítva; tényleges IO-adapter mockkal A/B mentés. Scoped-handle újraengedélyezés külön munka |
| Extension route | SPLIT | Verziózott payload unversioned URL-en és közvetlen SQL → közös additív v1/router/service/repository | Közepes; HTTP 401, strict manifest, owner izoláció és legacy parity; valós PostgreSQL elfogadás külön |
| Container history | HARDEN | Beágyazott történeti preview-törlés megváltoztathatja a v1 digest subjectet → pontos snapshot megőrzés és explicit profil | Magas; tényleges reader + független ZIP/CRC/hash golden. Történet nagyobb lehet; nincs csendes v1-átértelmezés |
| PDF process config | HARDEN | Production helyi fallback → kötelező socket és külön worker-executor | Magas valós host/systemd/ACL/egress bizonyítékig; csak PDF elérhetőségét korlátozza |
| Release guard | HARDEN | Issue/local marker nem elég → pontos prior build, tényleges fájlhash, azonos SHA workflow és teljes kézi receipt | Magas promóciós kockázat; idegen/hiányzó subject/gate/hash negatív tesztek; CI nem pótol eszközt/hostot |

A kapcsolódó PR merge/CI előtt javasolt állapot. Normatív OMI séma és OJS/OMP protokoll változatlan. ADR-004/005/006/007/014/015/016/017/018/019 és Studio ADR-030 frissítendő.


> Aktuális egyeztetés: **2026-10-31**, alább. A felülírt checkpoint történeti adat; javasolt javításhoz merge/CI kell, helyi evidence nem telepítési elfogadás.

## Draft fordítási, exchange- és jogosultsági checkpoint — 2026-10-31

Auditált Studio: [f41dadf](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f41dadf07f566ea782e9eaf3193271ff9def8e12). A javítási bizonyíték nem merge-/telepítési elfogadás.

| Komponens | Státusz | Igazolt rés | Cél / átállás / kockázat |
|---|---|---|---|
| `translationExport.ts` → translation planner | HARDEN | Reviewed rejtett/editor-only jegyzet mindkét HTML-ben megjelenhetett. | Meglévő public-note predikátum az output/readiness előtt; privát állapot megtartása, release-security negatív fixture. Magas adatvédelmi kockázat merge-ig. |
| `translationActions.ts` | REFACTOR | Use-case közvetlenül Zustandot és auth-store-t kezel. | `translationCommands.ts` atomikus sessionporttal, régi action facade megmarad; plain-session/store/reopen/history/revert teszt. Közepes coupling; nincs history-újraírás. |
| `translation.ts` profil/path | KEEP + HARDEN | Hasznos átmeneti fingerprint/path, de nem stabil editorfüggetlen horgony. | Kísérleti profil/művelet; unknown megőrzése; későbbi locatorváltás explicit verziózva. Közepes kompatibilitási kockázat. |
| Exportpanel riportfolyamata | REFACTOR | Reactben futott bájt/riport/cancel/fail vezérlés. | `ExportExchangeSession` application service; renderer/sidecar/delivery megtartása. Registry/streaming/még nem instrumentált utak nyitottak. Közepes evidence-kockázat. |
| Kollaboráció policy/ticket/live | KEEP + HARDEN | Új per-message/15 s idle recheck, 5 s deadline nem szerepelt a baseline-ban. | DB-authority, read-only downgrade, bontás/reconnect, single-node whole-manuscript határ rögzítése. Denial és tesztek megmaradnak. Közepes availability/authority kockázat. |
| 180/340/350/core-review és CI | KEEP + HARDEN | Többféle riport összetéveszthető tanúsítással vagy RC-elfogadással. | Pontos verzió/subject/freshness/scope és incomplete/indeterminate. Másolt validator nem független bizonyíték; artifact gate-ek maradnak. Közepes governance-kockázat. |

Nincs OJS/OMP-protokollváltás vagy DB-migráció. Szerkesztés nem korlátozott. [Studio ADR-029](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-029-translation-export-and-application-boundaries.md). Az új core Draft review-cél, nem a writer verziódeklarációjának csendes átírása.

## Biztonsági határok egyeztetése — 2026-10-30

Auditált Studio: [`540f67a`](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/540f67a018b200d21c5c74d98c3fe80ada8260c6). E checkpoint pontosításai mellett a korábbi sorok történeti állapotot jelölnek.

| Jelenlegi komponens | Státusz | Probléma / megmaradó rés | 1.0 cél és következő lépés | Kockázat |
|---|---|---|---|---|
| `verifiedFederatedIdentity.ts`, central/institutionAccess service | KEEP + HARDEN | ACTIVE allow-listes bootstrap már egyező, igazolt OIDC/SAML-emailt kér; régi grant nem ellenőrződik visszamenőleg. Az adminútmutató még bármely SSO-kapcsolást elegendőnek írta. | Útmutató-javítás, privát grantreview, megbízható IdP-újrahitelesítés, tesztelt második owner/helyreállítás, service negatív tesztek. Bizonyíték nem hamisítható, utolsó owner nem vonható vissza. ADR-012/017. | Közepes: bootstrapelutasítás / történeti grant |
| `cookieOriginGuard.ts`, `requireSession.ts`, `app.ts` | KEEP + HARDEN | Szigorú Origin implementált, régi scriptek elhagyhatják. Korábbi tesztek főként helper/statikus mountellenőrzések. | Pontos natív/PKP kivételek és downstream hitelesítés megtartása; valódi HTTP invalid-bearer/session/parser regresszió; kliensátállás dokumentálása. ADR-015/017. | Közepes: 403 / túl tág kivétel |
| `pdfImportAdmission.ts`, `pdfImportRoutes.ts` | KEEP + HARDEN | Aktív/megőrzött limit, 429/503 és retry fejléc megvan; nincs uploadfoglalás vagy elosztott kvóta; restart elveszti az állapotot. | Aktív 1/2, megőrzött 12/100 user/processz és 30 perces lusta lejárat dokumentálása. Többpéldányos támogatás előtt koordinált admission. ADR-017. | Közepes: összesített memória/terhelés és recovery |
| `pdfWorkerEnvironment.ts`, Poppler/Vivliostyle hívás | KEEP + HARDEN | API-titkok öröklése kizárt, de azonos OS-user, HOME/fájlelérés és hálózat megmarad. | Meglévő szűrés/teszt megtartása; külön worker/fájlrendszer/erőforrás izoláció (#774), kapcsolódáskori egress (#765). Sandbox nem tekinthető késznek. ADR-016/017. | Magas, amíg nincs telepítési bizonyíték |
| `ci.yml`, `1.0-readiness.yml`, security tesztek | HARDEN | Bővült unit gate; nem bizonyít valódi IdP-t, adatbázis-versenyt vagy hostizolációt. | HTTP/bootstrap contract suite backend-előkészítés után; E02 azonos commit/digest host/PKP/natív bizonyítékokkal. ADR-019. | Magas, ha ezek nélkül történik RC-promóció |

Célzott dokumentáció- és tesztjavítás, nem schema/API tömeges migráció. Új DB-migráció nincs. [Átállás és recovery](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/server/security-contract-rollout.md). Az OMI/PKP pluginokban ehhez nem kell protokollváltás.


**Baseline:** Studio `eca2cf45762116e1c00a89b3397840ed89109511`; OMI `e2f421707f1154c0ed30cb7750e0689a837e9b0a`; OJS plugin `6c0842fc1ce6c4a1ea75f7b27660af8011be303b`; OMP plugin `4f7a2c0a2f29f68e3ad05ac73ca7652bc6410ac7`  
**Dátum:** 2026-09-19

## 1. Értékelési kulcs

| Státusz | Jelentés ebben a dokumentumban |
|---|---|
| KEEP | A felelősség és a megoldás alapvetően helyes; legfeljebb normál karbantartás kell. |
| HARDEN | Jó 1.0 alap, de conformance, hibakezelés, security, performance vagy fixture-bővítés szükséges. |
| REFACTOR | A működés megtartandó, de a modulhatár vagy dependency direction módosítandó. |
| SPLIT | Egy jelenlegi egység több tulajdonost/élettartamot/felelősséget kever. |
| MERGE | Ugyanaz a fogalom vagy contract indokolatlanul több párhuzamos implementációban él. |
| REPLACE | A jelenlegi megoldás ezen a szűk ponton nem alkalmas 1.0 contractnak; nem az egész alrendszer újraírását jelenti. |
| REMOVE | Üres, használaton kívüli vagy félrevezető kód, amelynek nincs 1.0 szerepe. |
| DEFER | A kód megtartható kísérletként, de nem része az 1.0 stable ígéretnek. |

## 2. Összesített megállapítás

Az értékelés nem formális LOC-mérés, hanem fájl-, call-path-, teszt- és contract-alapú becslés:

- a jelenlegi működő viselkedés és implementáció **kb. 75–85%-a megtartható**;
- **kb. 45–55%** lényegi szerkezeti módosítás nélkül KEEP/HARDEN kategória;
- **kb. 25–35%** wrapperrel, áthelyezéssel vagy ownership-szétválasztással megtartható;
- valódi REPLACE/REMOVE igény **kb. 5–10%**, és ez főként az üres sémafájlra, a validálatlan open pathra, a natív token tárolására, üres/árva modulokra és néhány kísérleti állapotra korlátozódik.

A számsávok nem sprintbecslések. A refaktorálási költség magasabb lehet a lecserélendő kód arányánál, mert sok hívóhely közvetlenül ismeri a Tiptap-contentet vagy a Zustand store-t.

## 3. OMI format és domain

| Jelenlegi komponens | Státusz | Probléma / bizonyíték | 1.0 célállapot | Átállási lépés | Kockázat |
|---|---|---|---|---|---|
| OMI `static/schemas/omi-manuscript-0.2.schema.json` | HARDEN | 632 soros végrehajtható schema és 8 fixture létezik, de a website CI/build nem futtatja automatikusan a file-format suite-ot. | Normatív, release-elt, immutable schema artifact checksum-mal. | Schema release job + CI conformance gate + changelog. | medium |
| Studio `src/schemas/omi-manuscript-0.2.json` | REPLACE | A fájl 1 byte/üres; hamis benyomást kelt arról, hogy a Studio validál 0.2 ellen. | Az OMI release-ből vendorizált exact schema, rögzített SHA-256-tal. | Automatikus sync/check script; eltéréskor CI fail. | high |
| `src/types/omi.ts` envelope (`schema`, `omi.version`) | REFACTOR | A Studio 0.1 URI/versiont hoz létre és exportál, miközben a normatív draft 0.2.0. | Generált wire type + explicit envelope/version codec. | Új codec shadow validationnel, majd create/open/save átállítása. | high |
| `src/types/omi.ts` teljes aggregate | SPLIT | Egy fájlban structure, identity, notes, citations, assets, history és app-state típusok; részben model↔types ciklus. | Kis `core/omi/*` modulok, aciklikus publikus barrel. | Típusonként move/re-export; import-boundary lint. | medium |
| `src/model/content.ts` | REMOVE | Üres placeholder; közben a tényleges content contract az `OmiBlock.content` string. | Valódi content AST/codec entry point vagy nincs fájl. | SPEC-100 döntés után új modul; addig az üres fájl törlése. | low |
| `src/model/manuscript.ts`, `annotations.ts`, `contributors.ts` | REMOVE | Üres, félrevezető domain entry pointok. | Canonical modul vagy explicit re-export; üres fájl nincs. | Usage check, re-export shim, majd törlés. | low |
| `OmiBlock.content: string` | REFACTOR | Tiptap JSON string vagy legacy text portable domain mezőként; exporterek közvetlenül parse-olják. | Verziózott OMI content AST; Tiptap adapter mögött. | Előbb `ContentCodec` facade, callsite-migráció, utána wire változás. | high |
| `src/model/inlineSemantics.ts` | HARDEN | Jó szemantikai mapping alap; Tiptap node/mark fogalmakhoz részben kötött. | OMI szemantika core-ban, PM mapping adapterben. | Pure types/functionök kivonása, codec round-trip teszt. | medium |
| `src/model/sectionStructure.ts`, `studyMetadata.ts`, `frontMatter.ts` | KEEP | Pure, jól tesztelt struktúra/metadata helpers. | OMI manuscript subdomain. | Áthelyezés re-exporttal; viselkedés változatlan. | low |
| `src/model/identity.ts`, `contributorName.ts` | HARDEN | Scholarly-agent szemantika használható; accounttal való link és evidence boundary nem mindenütt explicit. | Accountfüggetlen agent/contribution domain, külön evidence link. | Invariant/fixture bővítés; transport mapping. | medium |
| `src/model/metadata.ts`, `scholarlyMetadata.ts`, `localizedText.ts`, `keywords.ts` | KEEP | Pure és tesztelt domain logika. | Core metadata modul. | Mechanikus move késői PR-ban. | low |
| `src/model/citations.ts`, `citationClusters.ts` | HARDEN | Működő citation model és tesztek; content parsing több helyen Tiptaphoz kötött. | Core reference/citation identity és editor-neutral anchors. | Citation domain megtartása; content lookup adapterre állítása. | medium |
| `src/model/cslRendering.ts` | REFACTOR | Rendering policy ugyanabban a model rétegben, mint a citation domain. | Renderer/application service. | Pure CSL normalization marad; output formatting adapterbe. | low |
| `src/model/notes.ts`, `noteCitations.ts`, `noteRichText.ts` | HARDEN | Jó funkcionális lefedettség; note body/rich text ugyanazt a codec-problémát örökli. | Core notes + portable rich-text content. | ContentCodec mögé terelés, referential-integrity tests. | medium |
| `src/model/namedAnchors.ts`, `crossReferences.ts` | HARDEN | Stabil ID-k és hierarchikus xref tesztek léteznek; PM position nem lehet authority. | OMI stable anchor ID + semantic target; editor projection külön. | Anchor invariant + deletion/tombstone behavior fixture. | medium |
| `src/model/assets.ts` | HARDEN | Asset metadata elkülöníthető, de data URL/path/storage concern felbukkan importokban. | Asset identity/role/digest a core-ban; byte store külön port. | AssetRef contract, importer externalization, MIME/hash gate. | medium |
| `src/model/tombstone.ts` | KEEP | Domain deletion/history segéd jó alap. | History/anchor integrity része. | Property-based references-after-delete teszt. | low |
| `src/model/proofing.ts` | REFACTOR | Teljes before/after string és UTF-16 offset sérülékeny strukturális editnél. | Stable anchor + semantic operation alapú tracked change/proofing. | Adapterrel olvasni a régit; új operation model, round-trip fixture. | high |
| Publication correction reprezentáció | REFACTOR | Proofing/history/publication build között implicit, nincs egyértelmű published-artifact kapcsolat. | Külön correction event source artifact/revision hivatkozással. | Domain type + build manifest link; UI később migrál. | medium |
| Unknown extension handling | REPLACE | Nincs igazolt lossless policy; object spread nem jelent future-version kompatibilitást. | Namespaced raw extension bag + explicit forward policy/quarantine. | Extension codec és golden round-trip; future fixtures. | high |

## 4. Editor engine és application core

| Jelenlegi komponens | Státusz | Probléma / bizonyíték | 1.0 célállapot | Átállási lépés | Kockázat |
|---|---|---|---|---|---|
| `src/components/BlockEditor.tsx` | SPLIT | Több száz sorban editor config, JSON serialization, change dispatch és React UI. | Tiptap session/codec külön; vékony React host. | Extract `EditorSessionFactory` és `ContentCodec`; snapshot UI tesztek. | high |
| `src/editor/extensions/Omi*` | HARDEN | Gazdag semantic extension készlet; portable és PM elnevezések nincsenek formalizálva. | Editor-adapter extensionök, dokumentált mapping table-lel. | Node/mark contract fixtures és unknown-node diagnostics. | medium |
| `src/editor/continuousManuscriptDocument.ts` | HARDEN | Jó study projection és stabil ID használat; közvetlen current block content alakhoz kötött. | OMI↔PM study projection a ContentCodecen át. | Codec injection, round-trip és corrupted content tests. | medium |
| `src/editor/progressiveStudyMounting.ts` | KEEP | Explicit küszöbök és tesztelt progressive mounting; helyes nagy-dokumentum stratégia. | Editor runtime service. | Teljesítménybudget és telemetry hozzáadása. | low |
| `src/editor/blockFocusRegistry.ts` | KEEP | Runtime-only focus ownership világos. | Editor session szolgáltatás. | Move/re-export; lifecycle cleanup test. | low |
| `src/editor/manuscriptDomSelection.ts`, selection extensionök | HARDEN | Használható cross-section kiválasztás; DOM/PM állapot kezelése érzékeny remountra. | Runtime selection service stable OMI anchor projectionnel. | Remount/mobile/IME/browser matrix teszt. | medium |
| `src/editor/clipboardPaste.ts`, `manuscriptClipboard.ts` | HARDEN | Hasznos sanitizer/structured copy útvonal; content contracthoz kötött. | Importer-like clipboard adapter diagnostics/loss reporttal. | Közös import diagnostics; hostile HTML fixture. | medium |
| `src/app/useStudioStore.ts` | SPLIT | Portable domain, revision, selection, UI panelek, timer és use-case mutáció egy 1244 soros store-ban. | Zustand csak UI/session projection; application core birtokolja a use-case-eket. | Facade bevezetés, actionönként delegálás, selector compatibility. | high |
| `src/app/*Actions.ts` | REFACTOR | Sok action közvetlen Zustand `set/get`-tel dolgozik; néhol operation uniont `as never` kerüli meg. | Platformfüggetlen command handler + UI adapter. | Use-case slice-onként kivonás; characterization tests. | high |
| Több 2,5 s checkpoint timer | MERGE | Több útvonal saját timeoutot ütemezhet; lifecycle/race nehezen bizonyítható. | Egy `CheckpointScheduler` document sessionönként. | Timer injection és fake-clock teszt; régi timer eltávolítás. | medium |
| `src/store/workspaceStore.ts`, `src/model/workspace.ts` | REMOVE | Nagy localStorage alpha workspace/collaboration állapot, aktív hívóhely nem igazolt. | 1.0 core-ban nincs; külön experiment, ha szükséges. | Import/reference audit, feature flag/export, majd törlés. | medium |
| `src/document/createBlankManuscript.ts` | REFACTOR | Hasznos factory, de 0.1 envelope-ot gyárt. | Application create use-case a canonical codec/factoryval. | Paraméterezett current stable version, fixture update. | high |
| `src/document/migrateIdentityModel.ts`, `migrateVersioningModel.ts` | DEFER | Pre-stable kompatibilitási maradványok; nincs production kötelezettség. | Egyszeri explicit legacy importer, nem általános migration framework. | Fixture-rel dokumentálni vagy eltávolítani freeze előtt. | low |

## 5. History és persistence

| Jelenlegi komponens | Státusz | Probléma / bizonyíték | 1.0 célállapot | Átállási lépés | Kockázat |
|---|---|---|---|---|---|
| `src/model/versioning.ts` | HARDEN | Erős immutable lineáris revision/change/revert szemantika és tesztek; tárolási feltételezések beleszövődnek. | Core history semantics + repository port. | Előbb adapter a jelenlegi snapshotokra, utána optimalizáció. | medium |
| `src/model/workingState.ts` | KEEP | Jó különbségtétel working change és revision között. | Application history session. | Public contract tisztítása, behavior változatlan. | low |
| `src/model/revisionIntegrity.ts`, `stateDigest.ts` | HARDEN | Digest/integrity jó alap; canonical serialization és schema version pinning szükséges. | Canonical digest input és algorithm/version metadata. | Cross-runtime golden hash fixture. | medium |
| Full snapshot per revision | REFACTOR | Nagy dokumentumnál O(revision × size), és a history több tárolóban duplikálódik. | `RevisionRepository`, content-addressed checkpoint/delta lehetőséggel. | Benchmark + repository wrapper; formatváltás csak utána. | high |
| `src/app/lastSessionPersistence.ts` | REFACTOR | IndexedDB-ben manuscript/history/UI/session keveredik; restore validáció nem ugyanaz a canonical gate. | Recovery cache külön authorityvel és validationnel. | Cache schema/version, recovery receipt, corruption tests. | high |
| `src/services/nativeManuscriptFile.ts` | REPLACE | Modulglobális current path; `JSON.parse` cast schema/version validation nélkül; közvetlen felülírás kockázata. | Session-owned opaque location + validated open + atomic save. | Új port/adapter párhuzamosan, feature flag, fault-injection tests. | high |
| `src/services/exportOmi.ts` | REFACTOR | Object spread + JSON stringify; validáció nélkül; localStorage signature beemelése a rootba. | Canonical serializer, validation gate, külön evidence bundle. | Serializer shadow output diff; signature externalization. | high |
| `src/services/assetRepository.ts` | HARDEN | IndexedDB/memory adapter jó seed. | `AssetByteStore` implementáció quota/integrity/lifecycle policyval. | Port bevezetés; hash/MIME/eviction tests. | medium |
| `src/services/omiContainerImport.ts` | KEEP | Erős ZIP biztonság: méret/entry/CRC/SHA/path/symlink/encryption/ambiguity védelem. | Biztonságos container transport parser. | Kód megtartása; semantic codec leválasztása és fuzz. | low |
| `src/services/omiContainer.ts` | REFACTOR | Valós manifest/assets/history/profile/output csomag; 0.1/pre-stable contract és domain/presentation keverés. | SPEC-330 szerinti versioned container writer. | A jelenlegi manifestből normatív schema; dual-read, új-write. | high |
| Publication signature localStorage | REPLACE | Nem credential/evidence store, nem hordozható és könnyen összekeveredik a manuscript semantics-szal. | Secure evidence repository; manifest/artifact digesthez kötve. | Read-only migration/export, majd localStorage út eltávolítás. | high |

## 6. Import/export és publication

| Jelenlegi komponens | Státusz | Probléma / bizonyíték | 1.0 célállapot | Átállási lépés | Kockázat |
|---|---|---|---|---|---|
| Import actionök összessége | MERGE | DOCX, PDF, OMI, office, music és reference import eltérő return/error/progress modellt használ, részben közvetlenül store-ba ír. | Közös `Importer` + registry + diagnostics/fidelity/provenance. | Contract elsőként; adapterenként wrap, behavior fixture. | high |
| `docxImportStrategy.ts`, `docxManuscriptImport.ts`, monograph modulok | HARDEN | Érdemi struktúra/fidelity/preflight/limit logika és sok teszt. | DOCX importer adapter. | Wrapper; synthetic corpus, cancel/memory/loss golden. | medium |
| `docxImportActions.ts` | REFACTOR | 0.1 OMI-t épít és közvetlen store state-et ír. | Import application use-case draft/commit lépéssel. | Adapter output → draft, UI review, command commit. | high |
| Server PDF import | HARDEN | Strukturális/typográfiai elemzés létezik, de természeténél fogva lossy és API-specifikus. | Best-effort importer explicit fidelity reporttal. | Diagnostics normalization, job timeout/abort, public fixtures. | medium |
| `officeImport.ts` HTML/table/image | HARDEN | Detached parsing és sanitizer jó alap; data URL és közös quota policy további kontrollt igényel. | Import adapters asset externalizationnel. | Közös source/diagnostics, hostile corpus. | medium |
| `musicImport.ts` + file routing | REFACTOR | MusicXML működik; `.mid/.midi` parserre a külső `musicxml?|xml` feltétel miatt nem jut el a vezérlés. | Capability-alapú music importer probe. | Kis routing fix külön PR-ban + MIDI fixture, majd common wrapper. | low |
| `referenceInterchange.ts` | HARDEN | RIS/BibTeX/CSL-JSON támogatás és teszt jó alap. | Reference importer/exporter normalized provenance-nal. | Duplicate/conflict/encoding corpus. | low |
| Zotero/Mendeley reference manager | HARDEN | Működő provider service, de credential/sync/audit contract egységesítendő. | `ReferenceManagerConnector`, scoped credential és sync receipt. | Existing client wrap, incremental token migration. | medium |
| Export service-ek összessége | MERGE | Sok önálló `export*.ts`, eltérő delivery és diagnostics; egyesek közvetlenül Tiptap contentet parse-olnak. | Renderer registry + egységes result; delivery külön. | Interface + wrappers, callsite migráció formátumonként. | high |
| `exportFileDelivery.ts` | KEEP | Jól elkülöníthető browser/native delivery seed. | `ArtifactDeliveryPort` adapter. | Interface implementálása, renderer importok tiltása. | low |
| `exportJats.ts`, JATS validators | HARDEN | Erős schema/JATS4R/release tests; content és profile mapping formalizálandó. | Stable JATS renderer + pinned validator receipts. | RenderingContext adapter, golden/canonical XML tests. | medium |
| `exportHtml.ts`, HTML artifact/package | HARDEN | Jó output és tesztek; aktív tartalom/remote resource policy legyen explicit. | Stable standalone/package renderer CSP/security profile-lal. | Security corpus + a11y gate + deterministic manifest. | medium |
| `webPublicationArtifact.ts`, `NewsletterPublishingPanel.tsx` | REFACTOR | A committed-build hash, a látható lektorált/nem lektorált pecsét és a gépi metadata erős alap; a checkpoint/evidence/build orchestration még React/Zustandból indul. | `PrepareWebPublication` application use-case immutable minősített artefaktummal. | A renderer és UI megtartása; orchestration application facade mögé, characterization tesztekkel. | medium |
| `webPublication.ts`, v1 route-ok, grant és delivery outbox | HARDEN | Server validation, SSRF, scoped grant, idempotency és content-clearing receipt erős; recovery worker, receiver contract, retention operation és failure E2E hiányos. | Preview `ArtifactDeliveryPort` explicit retry/reconciliation evidence-szel. | Fault-injection és receiver-contract teszt minden Stable promotion előtt. | high |
| `exportDocx.ts` | HARDEN | Jelentős export logika és index tests; közös renderer contract hiányzik. | DOCX renderer fidelity reporttal. | Wrap, golden unzip/XML structural tests. | medium |
| `exportPdf.ts`, `vivliostylePdfRenderer.ts` | HARDEN | Pinned renderer teszt/build létezik; font/environment és byte determinism nem teljesen rögzített. | Print PDF renderer versioned resource manifesttel. | Font bundle/fallback receipt, visual regression, timeout sandbox. | high |
| `exportEpub.ts`, `exportLatex.ts` | DEFER | Működő export code, de stable fidelity evidence korlátozott. | Preview renderer ugyanazon contracton. | Wrap és fixture corpus; stable csak külön gate után. | low |
| `exportIdml.ts`, `exportXtg.ts`, `exportMif.ts`, `exportSla.ts` | DEFER | Implementáció és smoke/shape tesztek vannak, de célalkalmazásos acceptance kevés. | Preview DTP rendererek; nem blokkolják az alap 1.0-t. | Common wrapper; synthetic acceptance corpus, későbbi promotion. | low |
| `src/model/publicationProfile.ts` module augmentation | REFACTOR | Presentation policy az OMI manuscript típusát bővíti. | Külön versioned publication profile/build input. | Mapping adapter és referenciamező; régi embedded profile dual-read. | high |
| Paragraph/publisher styles | HARDEN | Gazdag működő rendszer. | Renderer-neutral style intent + target mapping. | Existing functions wrap; unsupported mapping loss report. | medium |
| `src/model/publicationBuild.ts`, build manifest/artifact/hash | KEEP | Committed-head, manifest, provenance és hashing jó 1.0 seed. | Publication pipeline orchestrator/evidence. | Contract név/mező freeze, deterministic tests. | low |
| `publicationSignatureVerification.ts`, server crypto | HARDEN | Verifikáció létezik; evidence placement/key lifecycle tisztázandó. | Exact artifact+manifest signature és rotálható evidence. | Key ID/version, revocation és cross-runtime fixtures. | medium |

## 7. OJS/OMP és review

| Jelenlegi komponens | Státusz | Probléma / bizonyíték | 1.0 célállapot | Átállási lépés | Kockázat |
|---|---|---|---|---|---|
| Studio OJS és OMP client/route párok | MERGE | Nagyrészt közös launch/submission/review/file/writeback capability, párhuzamos DTO és branching. | Common Publishing System Connector API + profile adapterek. | Capability/schema package, registry; OJS/OMP wrapper külön PR. | high |
| `server/src/integrations/ojs/*` | HARDEN | Signed launch, scope, context, review form/recommendation/writeback jelentős implementáció. | OJS connector adapter. | Közös contract mapping + idempotency receipts. | medium |
| `server/src/integrations/omp/*` | HARDEN | Native context/writeback és fejezet confinement jó; közös contract nincs. | OMP connector adapter, monograph extensions. | Közös suite + OMP profile extensions. | medium |
| OJS plugin `omi-integration/1` implementation | HARDEN | Széles capability és szerveroldali PKP object auth; verzió/profile contract fixture hiányzik közösen. | Támogatott OJS verziókra contract-tested adapter. | Shared fixture package + Docker E2E exact matrix. | medium |
| OMP plugin `omi-integration/1` implementation | HARDEN | Reviewer csak assigned chaptert lát; native reviewer/author workflow erős. | OMP profile adapter ugyanazon common contracton. | Shared fixture package + round/stage mapping tests. | medium |
| Direct submission local + external update | REFACTOR | A két rendszer nem atomikus; branchelt handler és retry/receipt authority nem egységes. | Transactional outbox + idempotent connector saga. | Outbox table/worker; dual-write shadow; failure UI. | high |
| `server/src/services/peerReviewService.ts` | SPLIT | Domain transition, persistence és serializer/visibility részben együtt. | Review domain policy + repository + projection serializers. | Characterization/role-matrix tests, majd kivonás. | medium |
| `editorialDecisionService.ts`, `EditorialDecision` | HARDEN | Helyesen különíti el a lezárt review evidence-t a szerkesztői döntéstől, és revision/state digesthez köti az elfogadást; a reviewer workspace source provenance és döntési audit erősítendő. | Studio-natív szerkesztői authority a neutral review contracton. | Assignment source-revision digest, immutable decision/audit fixture és negatív external-assignment teszt. | high |
| `reviewManuscriptService.ts` | HARDEN | Jó szerveroldali allowlist/size/sanitization projection, de ad hoc article snapshot és SVG/data URI kérdés. | Versioned anonymous OMI projection service. | Projection report, metadata/asset stripping, leak corpus. | high |
| Reviewer workspace/revision | HARDEN | Assignment scoped snapshot és visibility működik. | Review domain workspace, immutable source revision link. | Source digest/version és lifecycle invariant. | medium |
| Recommendation mapping | HARDEN | OJS és OMP értékek részben külön modellek. | Core controlled recommendation + connector mapping. | Mapping exhaustiveness/unknown tests. | low |
| Review-confidential integration flag | REPLACE | Kliens által küldött allow/confidential jel nem lehet security authority. | Server-derived `ExecutionGrant` assignmentből és policyból. | Route schema szűkítése; deny tests; audit. | high |

## 8. Identity, backend és API

| Jelenlegi komponens | Státusz | Probléma / bizonyíték | 1.0 célállapot | Átállási lépés | Kockázat |
|---|---|---|---|---|---|
| `server/prisma/identity/schema.prisma` | HARDEN | Teljes account/auth/provider/institution/admin modell, működő migrációkkal. | Egyetlen identity authority. | Policy/documentation alignment, backup/migration/recovery tests. | medium |
| `server/prisma/schema.prisma` duplikált User/Session/Identity | SPLIT | Ugyanazok a fogalmak két DB-ben; bridge azonos UUID-t tükröz FK-k miatt. | Main DB csak `StudioPrincipal` projection és workflow FK. | Logikai rename/API előbb; dual-read reconcile; későbbi DB migration. | high |
| `studioPrincipalBridge.ts` | HARDEN | Hasznos compatibility bridge, de az authority/reconciliation nincs teljesen formalizálva. | Idempotens principal projection service outbox/reconcile jobbal. | Metrics, drift repair, failure tests. | medium |
| Local account password auth | HARDEN | Kód scryptet használ, dokumentáció részben Argon2id/future állapotot állít. | Verziózott password-hash policy és rehash-on-login. | Dokumentáció igazítása; paraméter/version mező; security test. | medium |
| ORCID/Google/Microsoft/institutional OIDC | HARDEN | Provider flows rendelkezésre állnak; identity linking és redirect policy egységesítendő. | Provider identity adapterek közös auth policyval. | Shared state/nonce/PKCE/redirect contract, negative tests. | medium |
| Institution/central admin | HARDEN | Külön route/service és audit modellek léteznek. | Policy service identity DB authorityval és `/api/v1` contracttal. | Route adapter + authorization matrix. | medium |
| Author signature | REFACTOR | Portable manuscript és account/evidence/storage fogalmak összecsúsznak. | Publication identity evidence külön store/manifestben. | Evidence DTO + artifact binding; old read compatibility. | high |
| Personal OJS/OMP credential mezők + `UserIntegration` | MERGE | Provider secret két helyen/modelben is élhet. | Egy `CredentialRepository`, provider-specific profile metadata. | Inventory/migrate/dual-read, checksum, majd régi mezők eltávolítása. | high |
| Native bearer token localStorage | REPLACE | XSS és desktop webview kompromittálódás esetén kinyerhető. | Platform secure storage; browser HttpOnly session. | SecureStorage port/plugin, token migration/logout fallback. | high |
| `server/src/routes/*` vegyes `/api` és `/integrations` | REFACTOR | Nincs egységes stabil verzió/error/idempotency contract; csak institution admin részben v1. | Additív `/api/v1`, közös schema és handler. | V1 facade route-onként; deprecation telemetry. | high |
| Route → Prisma közvetlen felelősségek | SPLIT | Több route/service határ eltérő; transaction/audit nem konzisztens. | Route→application→repository. | Kritikus review/credential/submission use-case-ekkel kezdeni. | medium |
| Zod request schemas | HARDEN | Sok route-on van validation, de nincs egyetlen OpenAPI/DTO source. | Shared Zod/OpenAPI transport contract. | Error envelope + schema registry; contract tests. | medium |
| `server.ts` shutdown | HARDEN | Main Prisma disconnect látható, identity kliens lifecycle nem egyértelmű. | Mindkét DB, worker és renderer rendezett shutdown. | Lifecycle manager/integration test. | low |

## 9. Integration, storage és platform

| Jelenlegi komponens | Státusz | Probléma / bizonyíték | 1.0 célállapot | Átállási lépés | Kockázat |
|---|---|---|---|---|---|
| `src/integrations/contracts.ts`, `registry.ts` | HARDEN | Jó provider/capability vocabulary seed; kliens–szerver capability nevek közt eltérés (`document.suggest`/`suggest`). | Egy megosztott capability schema. | Generate/import common constants; exhaustive negotiation test. | medium |
| `server/src/integrations/integrationExecution.ts` | REFACTOR | Timeout/limits/audit/hashed payload jó, de data scope és confidential authority részben requestből jön. | Server-issued scoped ExecutionGrant, minimal payload builder. | Új grant endpoint/policy; régi request mezők figyelmen kívül/deny. | high |
| DeepL/AI integration | HARDEN | Provider execution létezik; retention/purpose/suggestion boundary egységesítendő. | Scoped connector, explicit consent és audit. | Built-in adapter wrapper; no-direct-write default. | medium |
| Extension registry | DEFER | Manifest/endpoint registry van, executable sandbox nincs. | 1.0-ban built-in connector registry; arbitrary plugin runtime később. | Stable claim szűkítése; remote endpoint allowlist. | low |
| `server/src/cloud/CloudStorageProvider.ts` | KEEP | Jó provider abstraction. | Remote object storage port. | Név/capability alignment; semantic logic tiltása. | low |
| WebDAV/Nextcloud provider | HARDEN | Encryption/ownership/checksum és trusted URL védelem jó alap. | Hardened remote byte store. | Redirect SSRF tests, ETag conflicts, recovery corpus. | medium |
| Google Drive/OneDrive/Dropbox OAuth providers | HARDEN | Közös OAuth provider működik; scope/token lifecycle/retry bővítendő. | Provider adapterek common storage receipt contracttal. | Scope inventory, refresh/revoke tests, resumable upload ahol kell. | medium |
| SharePoint | DEFER | Nincs explicit külön adapter; Graph/OneDrive profilból később levezethető. | Külön capability profile csak tesztelt implementáció után. | Nem blocker az alap 1.0-ra. | low |
| `localCloudFolder.ts` | KEEP | Helyesen lokális szinkronizált mappaként kezeli a storage-ot. | `SyncFolderAdapter`. | Atomic/conflict behavior teszt. | low |
| `src/services/deviceStorageMode.ts`, platform detection | HARDEN | User-agent/Tauri alapú döntés; capability és platform fogalom összekeveredhet. | Capability detection + injected platform adapter. | Composition root és contract tests. | medium |
| Tauri capabilities/config | KEEP | Szűk allowlist, updater és desktop build workflow használható. | Desktop platform adapter. | Secure storage/share/open-with portok hozzáadása. | low |
| Android SAF/updater/distribution | HARDEN | Tesztek és release workflow vannak; dokumentum-location lifecycle/recovery szükséges. | Android adapter stable matrixszal. | Persisted URI permission + process death/update tests. | medium |
| iOS/iPadOS | DEFER | Workflow/simulator nyomok vannak, release scope experimental/preview. | Ugyanaz a core, Apple Files/Keychain/auth adapter; stable csak evidence után. | Build/simulator gate nonblocking, privacy/data-loss blocking. | medium |
| System fonts | REFACTOR | Platform font discovery közvetlen publishing függésbe kerülhet. | Platform font resolver → versioned resource manifest. | Font receipt/fallback; renderer nem kérdez platformot közvetlenül. | medium |

## 10. CI, teszt és dokumentáció

| Jelenlegi komponens | Státusz | Probléma / bizonyíték | 1.0 célállapot | Átállási lépés | Kockázat |
|---|---|---|---|---|---|
| Studio unit/pretest suite | KEEP | 441/441 sikeres; széles model/import/export/UI-source coverage. | Gyors PR gate, characterization védőháló. | Megtartani; új boundary tests hozzáadása. | low |
| Frontend lint/build | HARDEN | Sikeres; kb. 3,76 MB main JS chunk és ineffective dynamic import warning. | Bundle/perf budget és valódi code splitting. | Baseline budget; route/renderer lazy load. | medium |
| Server typecheck/build | KEEP | Prisma generationnel sikeres. | Kötelező PR gate. | Mindkét schema migration check hozzáadása. | low |
| Publication release suites | KEEP | JATS/JATS4R/Vivliostyle/build/submission/artifact jelentős tesztek. | Publication gate része. | Exact versions/artifact evidence manifest. | low |
| Playwright E2E | HARDEN | Kevés kritikus flow; néhány teszt source-regex jellegű, nem runtime bizonyíték. | Core user journey + recovery/a11y E2E. | Regex testeket runtime behaviorrel kiegészíteni. | medium |
| PKP integration workflow | HARDEN | Valós Docker flow értékes, de path-filter miatt nem fut minden RC commiton. | OJS/OMP exact matrix + RC aggregator. | Reusable workflow; RC-n filter nélkül. | medium |
| Desktop/Android workflows | HARDEN | Exact audited commiton zöld build; install/save/update runtime matrix külön bizonyítandó. | Artifact install/smoke/evidence gate. | Signed artifact smoke VM/device farmon. | medium |
| iOS workflows | DEFER | Nem futott az audited exact commiton; scope experimental. | Preview evidence; stable későbbi promotion. | RC aggregate nonblocking, security blocker marad. | low |
| `.github/workflows/1.0-readiness.yml` | HARDEN | Jó SBOM/benchmark/readiness kezdet, de path-filteres. | Egyetlen exact-RC aggregate, minden kötelező gate-tel. | `workflow_call` + release-candidate dispatch/tag policy. | high |
| OMI website CI | REFACTOR | `npm run build` nem tartalmazza a `test:file-format` suite-ot. | Schema conformance minden schema/spec változásnál és release-nél. | Külön job vagy build dependency. | high |
| Parser/security testing | HARDEN | Sok konkrét ellenőrzés van, de közös fuzz/hostile corpus nincs minden inputhoz. | Biztonsági fixture corpus és fuzz budget. | Synthetic malicious ZIP/XML/HTML/JSON/assets. | medium |
| Accessibility | REFACTOR | Nincs látható teljes release-blocking a11y suite. | WCAG 2.2 AA automated + manual smoke kritikus flowkra. | Axe Playwright, keyboard/focus, screen-reader checklist. | medium |
| Recovery testing | REFACTOR | Session restore tesztek vannak, de kill-during-save/atomic rollback kevés. | Fault-injected save/recovery/update/outbox gate. | Adapter fault harness és corrupt fixtures. | high |
| OMI governance/status dokumentumok | REPLACE | Több státusz lemaradt a működő container/review/citation implementációtól. | Generated/evidence-linked status matrix. | Code owner review + release evidence linkek. | low |
| Real manuscript fixture policy | KEEP | A release/privacy irány helyes: privát kézirat nem kerül Git/CI-be. | Csak synthetic/public/tesztcélú corpus, content-free log. | CI secret/content/path scanner és contributor guide. | low |

## 11. Kiemelt dokumentált eltérések

1. **SPEC-320 0.2 vs Studio 0.1:** jelenleg a specifikáció tükrözi a kívánt interoperabilitási irányt; a Studio a tényleges működést. A kettő egyikét sem szabad önmagában „helyesnek” tekinteni: a 0.2 schema hiányzó Studio-integrációja 1.0 blocker.
2. **Container státusz:** a specifikáció/governance egyes részei kezdetlegesnek írják, miközben a Studio fejlett ZIP/manifest/checksum implementációval rendelkezik. Itt a működő implementációból kell a normatív contractot visszaírni, nem új konténert tervezni.
3. **Identity dokumentáció:** egyes security leírások az intézményi/central identityt jövőként és Argon2idként írják; a kód már két-DB-s identity rendszert és scryptet használ. A jelenlegi működés a technikai valóság, de az authority és hash policy formalizálása kötelező.
4. **Review státusz:** a kód szerveroldali anonim projectiont, visibility serializer-t és OJS/OMP writebackot tartalmaz, ami több dokumentált státusznál előrébb van. A hiány itt nem a teljes alrendszer, hanem a közös domain contract és security corpus.
5. **Zöld CI jelentése:** a jelenlegi commit CI-je jó egészségi jel, de path filterek és az OMI conformance job hiánya miatt nem azonos a teljes 1.0 release bizonyítékkal.

## 12. Amit kifejezetten nem szabad újraírni

- Tiptap editor és a jelenlegi OMI extensionök: adapterhatár kell, nem editorcsere.
- A lineáris immutable revision szemantika: repository kell, nem új history termék.
- `omiContainerImport.ts` biztonsági parser: normatív contract és fuzz kell, nem új ZIP parser.
- A DOCX/JATS/HTML feldolgozók: közös interface és fixture kell, nem nulláról új implementáció.
- Publication build manifest/hash alap: evidence contractként kell stabilizálni.
- Cloud storage provider és SSRF segédek: porthoz kell igazítani.
- Tauri/Android shell és release workflow: hiányzó platform portokat kell hozzáadni.
- OJS/OMP plugin authorization és object-scope ellenőrzés: közös contract suite alá kell helyezni.

## 13. Freeze előtti P0/P1 gap-ek

| Prioritás | Gap | Freeze feltétel |
|---|---|---|
| P0 | Üres Studio schema + 0.1/0.2 eltérés | Canonical schema pinned, open/save validation és quarantine működik |
| P0 | Tiptap JSON a portable content contractban | SPEC-100 content grammar és adapter migration terv/fixture elfogadva |
| P0 | Container contract nincs összhangban SPEC-330-cal | Manifest/path/security/version profile fagyasztva |
| P0 | Double-blind/AI scope authority részben kliensvezérelt | Server-issued grant és leak/negative tesztek |
| P0 | Native token localStorage | Secure storage migráció kész a stable native platformokon |
| P1 | Zustand/app ownership keveredés | Application facade és első create/open/save use-case-ek aktívak |
| P1 | Két identity authority látszata | Identity DB authority + StudioPrincipal projection döntés és reconcile kész |
| P1 | OJS/OMP párhuzamos contract/writeback | Common connector DTO + outbox/idempotency terv implementálva |
| P1 | Path-filteres release bizonyíték | Exact-RC aggregate workflow elérhető |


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


## Külső integrációk javítási ellenőrzőpontja — 2026-10-18

| Komponens | Besorolás | Cél és teendő | Bizonyíték / kockázat |
|---|---|---|---|
| EuroOffice callback | HARDEN / SPLIT | Revision-CAS, callback-nyugta, service/repository, változtathatatlan helyreállítási mentések | Ismételt/késői/párhuzamos callback; PostgreSQL és valódi provider elfogadása szükséges |
| DOCX letöltés | HARDEN | Tényleges streamkvóta és ZIP/OPC/XML-integritás a tárolás előtt | Sérült csomag, CRC, hamis méret és kibontási korlát; nem teljes OOXML-konformancia |
| API/platform | REFACTOR | Additív v1, legacy adapterek, közös transport | Natív originváltáskor a korábbi token nem vihető át; SecureStorage továbbra is külön feladat |
| Kreditfogyasztó felismerés | HARDEN | Lejáró grant és képdigesthez kötött tartós intent | Elfogadott ismétlés, payloadütközés, UNKNOWN kimenetel; a külső számlázás exactly-once garanciája nem állítható |

A külön DOCX-tárolás szándékos, nem OMI-sémaváltozás. A korábbi egyszerű szerkesztési mód eltávolítása felülírja a történeti munkatérmód-leírást; editorMode nem kerül vissza a hordozható modellbe. A javítások merge és migrációs/CI-bizonyíték előtt tervezett állapotúak.


## 2026-10-21 — Federált szerverjegyzék javítása (ADR-026)

A szerverjegyzék külön discovery-authority: nem account-, kézirat-, lektorálási vagy publikációs jogosultságforrás. A DNS a domain feletti rendelkezést igazolja. Az „online” kizárólag friss hitelesített heartbeatet jelent; nem szolgáltatás-egészség, kompatibilitás, kapacitás vagy megbízhatóság igazolása. A böngésző a kiválasztott originre lép; a natív kliens megtartja az origin/token határt. Nincs kézirat- vagy fióktovábbítás és automatikus terheléselosztás.

Új contract: `/api/v1/server-registry`; a régi útvonal azonos handlerre és rate limitre mutató facád. A route → application service → repository, illetve GitHub audit adapter felelősségek különválnak. A nyilvános DNS-érték mellett külön titkos kérelmezői capability szükséges, 24 órás lejárattal. Atomikus PENDING → VERIFYING → ACTIVE állapotátmenet véd; bizonytalan audit esetén nincs automatikus újraküldés. Az aktív regisztrációk megmaradnak, a korábbi függőket újra kell indítani. A tokenrotáció, visszavonás és heartbeat az aktuális állapotot és tokenhash-t is összehasonlítja.

Ez javítási javaslat, nem lezárt 1.0 garancia. Kötelező a negatív és két útvonalas teszt, a tényleges PostgreSQL-migráció és konkurens lifecycle-teszt, valamint kontrollált DNS/GitHub elfogadási és helyreállítási próba. Telepítési sorrend: migráció → API → kliensek/CLI/honlap. Addig Preview. A natív SecureStorage és originhez kötött account/cache ownership külön nyitott feladat.

| Component | Status | Gap / target | Next step | Risk |
|---|---|---|---|---|
| Registry routes / service / repository | SPLIT / HARDEN | Private proof, v1 and CAS replace route-owned verification | Merge repair, migration and dual-mount tests | high |
| Registry audit and operational recovery | HARDEN | Quarantine unknown side effects; no blind replay | Operator DNS/GitHub/recovery acceptance; future durable audit tooling | medium |


## 2026-10-22 — Dokumentumszintű importeredet pontosítása (ADR-023)

Ez a pontosítás felülírja a teljes kézirat sajátmű-nyilatkozatának tartalomhoz horgonyzását. Az OMI-SPEC-225@0.2.0 megengedi saját mű importját bibliográfiai forrásmegjelölés nélkül. A szerző kifejezett sajátmű-választása DOCX/ODT/PDF importnál a `https://openmanuscript.org/extensions/manuscript-import-origin/1` dokumentumkiterjesztésben marad meg: `version: 1`, `sourceFormat`, `importedAt`, `assertion: author-declared:self-authored-outside-omi`. Ez önnyilatkozat, nem hivatkozás vagy igazolt szerzőség. Fájlnév, elérési út, URL, accountazonosító, szakasz-, blokk- és horgonyazonosító nem kerül bele. Más importutak objektumonkénti szabályai megmaradnak.

A dokumentum minden része szabadon szerkeszthető, cserélhető, mozgatható és törölhető. A rekord dokumentummetaadat, nem tartalomkapcsolat; az összes importált tartalom cseréje sem hoz létre hibás horgonyt. Történeti importnyilatkozatot rögzít, nem a későbbi módosítások szerzőségét. A munkafájl, a revision snapshot és a history nélküli core-snapshot megőrzi a meglévő névteres kiterjesztésben, sémaverzió-emelés nélkül. A nyilvános publikációs projekció kihagyja a rekordot az eredeti módosítása nélkül; az anonim szerveroldali review-projekció továbbra is allow-list alapján készül, és nem tartalmazza.

Ellenőrzés: saját DOCX/ODT/PDF import, tartalom és címsor törlése/cseréje, mentés–újranyitás, history nélküli core-snapshot round-trip, revision snapshot, nyilvános export és anonim review-szűrés. A meglévő szerkesztő, importparser és history engine megtartandó. Adatbázis-migráció és régi jelölések konverziója nem szükséges. A javítás a Studio PR merge-je és CI-ellenőrzése előtt tervezett állapotú.

## 2026-10-25 — Kiadói profilimport javítása (ADR-009)

A fájl-, URL- és katalógusimport közös, mélyebb contractvalidátoron haladjon át aktiválás előtt: kötelező szabálycsoportok, enumok, véges és korlátos méretek, hivatkozásstílusok, védelmi mezők, csatolt stílus szerkezete és JSON-komplexitás; prototípuskulcsok elutasítandók. Hibás adat nem menthető és nem aktiválható. Mindhárom útvonal a ténylegesen fogadott bájtok SHA-256 értékét rögzíti. Katalógusimportnál ez egyezzen a katalógus digestjével is. A hash tartalomazonosító, nem kiadói személyazonosság-igazolás. Az importált védelmi metaadat nem jogosultsági bizonyíték.

A generikus és bölcsészeti profilok új bibliográfiai/jegyzetalapértékei 0.2.0 verziót kapnak. Az explicit 0.1.0 definíciók megmaradnak; hiányzó verzió nem helyettesíthető csendben újabbal. A meglévő publication-build manifest továbbra is a feloldott profil digestjét őrzi. A renderelési alapértékek változása új profilverziót igényel. Ehhez a javításhoz alkalmazásverzió-emelés és OMI-sémamigráció nem szükséges.

Ellenőrzés: hibás beágyazott bemenetek, checksumeltérés, hibás UTF-8, determinisztikus bájthash, régi/új profilfeloldás, meglévő publication-build és renderer tesztek. Ez az alpha profilmodell alkalmazási contractja, nem új befagyasztott OMI-séma. A streamelt hálózati méretkorlátok és a független kiadói aláírás további stabilizálási feladatok. A checkpoint a Studio PR merge-je és CI-je előtt tervezett állapotú.
