# SPEC-360 · Offline graph comparison

Download the `SPEC-360-visual-review` artifact from a successful [Core model review evidence](https://github.com/open-manuscript-initiative/omi/actions/workflows/core-model-review.yml) graph job. Extract the archive and open `OMI-SPEC-360-osszevezetes.html` in a current Chromium browser. The single Hungarian HTML file works offline. It opens a fictional correspondence with three conflicts and two independent edits.

## Mentési igazolás ellenőrzése

1. A Stúdióban a Családfa vagy a Kapcsolati háló nézetben nyisd le az **Ellenőrzött fájlmentés** részt. A **Mentési igazolás letöltése** gombbal mentsd külön az `OMI-project-receipt.json` fájlt.
2. Itt válaszd a **Mentés ellenőrzése** gombot. Add meg a mentéskor használt projektfájlt és az igazolást. A pontosan megőrzött projektfájlra van szükség. Egy másképp formázott JSON-fájl eltérést jelezhet.
3. Ha a mentéskor független másolatot is megőriztél, válaszd ki harmadik fájlként. Így az is kiderül, ha a fájl és az igazolás összetartozik, de másik változatra vonatkozik.
4. Kattints az **Ellenőrzés** gombra. A program megmutatja a bájtok számát, a lenyomatot és az eredményt. A művelet a nyitott összevetést és a helyi döntéseket érintetlenül hagyja.

Ha csak a külön megőrzött eredeti egyezik az igazolással, tedd félre azt a példányt. A program ilyenkor is hibát jelez a vizsgált projektfájlra. A kijelzett méret és lenyomat mindig ehhez a projektfájlhoz tartozik. Eltérést későbbi szerkesztés is okozhat. Az ellenőrzés egyik példányt sem írja felül.

A Stúdióban a **Mentési igazolás ellenőrzése** résznél közvetlenül a kapcsolt fájlt is újraolvashatod. A kapcsolat nélkül kiválasztott fájlokat a Stúdió nem importálja.

Az [igazolás](../linked-readback.md) az adott fájl visszaolvasásáról szól. A felhőszolgáltató távoli példányának meglétét külön kell ellenőrizni.

## Használat

1. A **Fájlok megnyitása** ablakban válaszd ki a közös kiindulópontot, a saját változatodat, majd a másik szerkesztő változatát. A mintát ugyanitt töltheted vissza. A soronkénti összevezetést csak akkor kapcsold be, ha a forrásmezőkben minden sor külön hivatkozás.
2. Válassz ütközést a listából. A három kártyán összehasonlíthatod az értékeket. A színes kiemelés az első és utolsó eltérés közötti részt jelöli. Az áthúzás törlést jelez. A sorszámok a közös alapra vonatkoznak.
3. Válaszd a saját vagy a másik értéket. Ellenőrizd az eredményt az előnézetben. A még nyitott kérdéseknél a másik változat csak ideiglenes. Az előnézet a teljes érintett mezőt mutatja, az automatikus módosításokkal együtt.
4. A **Döntés törlése** újranyitja az adott kérdést. Az **Alaphelyzet** az összes döntést törli. Mindkét művelet visszavonható a Ctrl+Z billentyűkkel, majd megismételhető a Ctrl+Y vagy a Ctrl+Shift+Z használatával. Macen a Command billentyű is használható. Új döntéskor a korábban visszavont lépések már nem ismételhetők meg.
5. Ellenőrizd a **Teljes JSON** nézetet. Ha minden kérdést eldöntöttél, és az eredmény érvényes, a **Másolat letöltése** külön fájlt készít. A visszavonás a már letöltött másolatot nem módosítja.

### Automatikus helyi mentés és helyreállítás

Az első döntéstől kezdve a program a böngésző helyi tárába menti a válaszokat, a kijelölt kérdést és az előzményeket. Figyeld a mentés állapotát. Váratlan bezárás után az utolsó befejezett mentés állítható helyre. Ugyanabban a böngészőprofilban nyisd meg ezt a HTML-fájlt, majd ugyanazt a három fájlt azonos sorrendben és forráskezeléssel. A mintaprojekt azonnal elérhető.

A **Helyi mentés áttekintése** gombbal ellenőrizd a döntéseket. A **Folytatás** az előzményeket is visszaállítja. A **Döntések összevetése** ablakban egyenként választhatsz. A korábbi mentés átvételéig vagy törléséig az automatikus mentés szünetel. A **Helyi mentés törlése** után a következő szerkesztés új mentést indít.

A mentés az utolsó írástól számított hét napig használható. A lejárt példányokat a program a következő összevetés megnyitásakor törli. A böngésző tárhelyének ürítése, a privát mód vagy a helyi HTML-fájlokra vonatkozó korlátozások miatt a mentés korábban is elveszhet. Megosztott gépen a böngészőprofilhoz hozzáférők a mentéshez is hozzáférhetnek.

### Külön döntésfájl megőrzése és betöltése

1. Bezárás, újratöltés vagy másik összevetés megnyitása előtt válaszd a **Döntések mentése** gombot. Az `OMI-dontesek.json` fájl az éppen kijelölt kérdést, a döntéseket és legfeljebb 1024 lépést őriz meg.
2. Őrizd meg a három eredeti fájlt is. A folytatáshoz nyisd meg őket változatlanul, ugyanabban a sorrendben és a forrássorok eredeti beállításával. A mintaprojekthez mentett döntéseket az oldal újranyitásakor rögtön betöltheted.
3. Válaszd a **Döntések betöltése** gombot, majd a mentett döntésfájlt. Ellenőrizd az összesítést. A **Folytatás** lecseréli az aktuális döntéseket és előzményeket. Ha ezeket is megőriznéd, előbb mentsd el őket külön. Megszakításkor vagy hibás fájl esetén minden marad a régiben.
4. Nézd át az előnézetet és a nyitott kérdéseket. Hibás kapcsolatokat eredményező döntéseket is elmenthetsz későbbi javításra. Az összevezetett projektet csak a hibák kijavítása után töltheted le.

A döntésfájlt kezeld bizalmasan. A fájl a visszavont döntéseket és az összevetés azonosítására alkalmas lenyomatokat is tartalmazhatja. Az ellenőrzőösszeg segít észlelni a sérülést, de a készítő személyét nem igazolja.

### Két szerkesztő döntéseinek összevetése

1. Nyisd meg az első mentést a **Folytatás** gombbal, vagy maradj az aktuális összevetésben.
2. A **Döntések betöltése** gombbal válaszd ki a második döntésfájlt. Kattints a **Döntések összevetése** gombra. A két szerkesztőnek azonos sorrendben kell használnia ugyanazt a három változatot.
3. Az eltérő döntéseknél ellenőrizd a konkrét értékeket. A **Csak a nyitottak kijelölése** minden oldalon az eddig megválaszolatlan kérdésekre kapott válaszokat jelöli ki. Ezután egyenként jelölheted meg, melyik korábbi döntésedet szeretnéd lecserélni.
4. Ellenőrizd a nyitva maradó kérdések számát és a gráf érvényességét. A **Kijelöltek átvétele** egyszerre legfeljebb 1024 döntést vesz át. Mindegyik külön visszavonható. A másik szerkesztő visszavont lépései kimaradnak.
5. A közös eredményt a **Döntések mentése** gombbal külön is elmentheted. Az eredeti projektfájlok változatlanok maradnak.

### Több döntésfájl összevetése

1. A **Döntések betöltése** ablakban jelölj ki egyszerre 2–8 döntésfájlt. Az összes fájlnak ugyanahhoz az összevetéshez kell tartoznia. Ha bármelyik hibás vagy nem olvasható, a döntéseid és az előzmények változatlanok maradnak.
2. A fájlnevek melletti sorszám alapján láthatod, melyik fájlban milyen válasz szerepel. Az **Egyhangú válaszok kijelölése** minden oldalon azokra a nyitott kérdésekre cseréli a kijelölést, amelyekre az összes fájl ugyanazt a választ adta.
3. Ha valamelyik válasz hiányzik, eltér a többitől vagy felülírná egy korábbi döntésedet, egyenként választhatsz. A többség önmagában nem dönt. A kijelölt értékre újra kattintva megszüntetheted a kijelölést.
4. Ellenőrizd az eredményt, majd válaszd a **Kijelöltek átvétele** gombot. Minden átvétel külön visszavonható. A közös mentés a fájlneveket és a többi fájl előzményeit nem tartalmazza.

### Frissítés, ha a másik változat újra módosult

1. Ha megőriznéd az előzményeket, előbb mentsd el a döntéseket. Az **Összevetés frissítése** ablakban csak a másik fél újabb projektfájlját válaszd ki. A közös alap, a saját változat és a forrássorok beállítása megmarad.
2. Ellenőrizd az átvehető és a kieső válaszok számát. A **Mégse** gombbal visszatérhetsz az eredeti összevetéshez. A **Frissítés** új összevetést nyit, minden kérdés nyitott lesz.
3. A **Korábbi válaszok áttekintése** gomb akkor jelenik meg, ha maradt változatlan kérdés korábbi válasszal. Ellenőrizd az értékeket, jelöld ki az átvenni kívánt válaszokat, majd válaszd a **Kijelöltek átvétele** gombot. Minden átvétel külön visszavonható.
4. Az új és a megváltozott kérdéseket külön döntsd el. A folytatáshoz ments új döntésfájlt. A régi mentéshez továbbra is az eredeti három változat szükséges.

### Korábbi döntések helyreállítása újranyitás után

1. Bezárás előtt mentsd el a döntéseket. Ha a másik változatot később felülírhatják, a **Másik változat mentése** gombbal ments külön példányt is. Az `OMI-remote.json` a teljes projektet, a bizalmas jegyzeteket és az importált adatokat is tartalmazhatja. Biztonságos helyen őrizd meg.
2. Újranyitáskor töltsd be az eredeti közös alapot, az eredeti saját változatot és a másik változat friss példányát. A forrássorokat ugyanúgy kezeld, mint korábban.
3. A **Korábbi döntések helyreállítása** ablakban válaszd ki a másik változat korábbi példányát és az ahhoz tartozó 1–8 döntésfájlt. A **Fájlok ellenőrzése** gombbal ellenőrizheted az összetartozásukat. Egyetlen hibás fájl esetén a teljes betöltés leáll.
4. A számláló minden kérdést egyszer vesz figyelembe. Válaszd ki az átvenni kívánt válaszokat. Az eltérő vagy hiányzó válaszokat egyenként ellenőrizd. Az átvétel visszavonható, az eredeti előzményeket nem tölti be. A további munkához ments új döntésfájlt.

See the [selective decision exchange profile](../reconciliation.md) for the decision table and validation rules.

## Input and trust boundaries

Use three UTF-8 research project JSON envelopes (0.1.0, up to 8 MiB each) with one inline genealogy graph each. The same project and resource IDs must be present in all three. The [item review rules](../README.md#item-level-decisions) apply. Preserve the bytes outside the selected inline payload and UTC update timestamp, including formatting. Graph metadata and the relative order of retained records must remain stable.

The user supplies the common ancestor. The digests bind decisions to this local comparison only. They do not authenticate ancestry or establish a remote revision. Only the decision checkpoint and local storage metadata persist in IndexedDB. No project upload, import execution, server write or live Studio session is involved. Keep the original inputs. Failed loads leave the previous session intact. Invalid combinations clear the proposal and disable project download. The full JSON shows the actual candidate text. Project download uses the reviewer's original bytes, including any BOM.

## Experimental decision file 0.1.0

The [schema](../../../static/schemas/graph-review-checkpoint-0.1.schema.json) and [replay checks](../../../scripts/graph-review-checkpoint.mjs) define a local consumer experiment under SPEC-360 Draft 0.3.0. It leaves project envelopes and the existing item review protocol unchanged. The file carries no project records, field values, file names or credentials. Fingerprints are linkable. Anyone can recompute the checksum, so review restored choices before exporting.

1. Recompute the item review from the three original byte sequences and the same resource selection. The offline adapter uses the SHA-256 digest of the other file for the revision. Require matching `reviewId` and `sourceLines`. Derive the context independently of the checkpoint.
2. Read at most 512 KiB of UTF-8 JSON with unique member names. Validate against the schema. For all hashes below, use lowercase hexadecimal SHA-256 over UTF-8 bytes of ECMAScript `JSON.stringify` on the indicated array without indentation. Check `checksum` over `[format, version, reviewId, sourceLines, slots, actions, position, cursor]`.
3. Each slot holds `[fingerprint, initialChoice]`. Hash `[reviewId, group, id, fields, reason]` for every conflict. Require a one-to-one match for the full set of 1–4096 conflicts. Resolve zero-based slot references by fingerprint even if the display order changes.
4. Starting from the initial choices, replay every `[slot, choice]` in order. A choice of `local` or `remote` selects that side, `null` reopens a question and `reset` clears all choices in one step. The slot on reset records the focus. Reject invalid references and steps with no effect, including in the redo suffix.
5. Apply only the first `position` actions to the restored view. Keep the rest available for redo and focus `cursor`. A new edit discards redo. Retain at most 1024 actions, folding older decisions into the initial choices. Validate the preview and ask for confirmation before replacing any live decisions. Recompute the merged project from the originals and resolved choices.

## Reproduce

From the repository root, use Node 24, a current Chrome or Chromium and the Studio checkout specified in [studio.json](../studio.json). For the shared device store, use a second checkout in `../exchange-studio` at the [decision exchange revision](../reconciliation.md#reproduction).

```sh
npm ci --ignore-scripts
node tests/project-graph/checkpoint.mjs ../open-manuscript-studio > checkpoint-review.json
cmp static/evidence/graph-review-checkpoint-2026-12-21.json checkpoint-review.json
npm ci --ignore-scripts --prefix tests/project-graph/visual
node tests/project-graph/visual/build.mjs ../open-manuscript-studio OMI-SPEC-360-osszevezetes.html ../exchange-studio
CHROME_BIN="$(command -v google-chrome)" node tests/project-graph/visual/test.mjs ../open-manuscript-studio OMI-SPEC-360-osszevezetes.html
```

The build verifies the pinned Studio files, precompiles the envelope, checkpoint and linked-file receipt schemas and bundles the item reviewer with small browser adapters. The offline browser tests use synthetic files, compare downloads against the Node reviewer and reopen project bytes using the Studio reader. These UI checks are separate from the [31-case SPEC-350 assessment](../../../static/evidence/graph-review-checkpoint-2026-12-21.json). They do not change the conformance status of SPEC-360.
