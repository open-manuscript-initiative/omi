# SPEC-360 · Offline graph comparison

Download the `SPEC-360-visual-review` artifact from a successful [Core model review evidence](https://github.com/open-manuscript-initiative/omi/actions/workflows/core-model-review.yml) graph job. Extract the archive and open `OMI-SPEC-360-osszevezetes.html` in a current Chromium browser. The single Hungarian HTML file works offline. It opens a fictional correspondence with three conflicts and two independent edits.

## Használat

1. A **Fájlok megnyitása** ablakban válaszd ki a közös kiindulópontot, a saját változatodat, majd a másik szerkesztő változatát. A mintát ugyanitt töltheted vissza. A soronkénti összevezetést csak akkor kapcsold be, ha a forrásmezőkben minden sor külön hivatkozás.
2. Válassz ütközést a listából. A három kártyán összehasonlíthatod az értékeket. A színes kiemelés az első és utolsó eltérés közötti részt jelöli. Az áthúzás törlést jelez. A sorszámok a közös alapra vonatkoznak.
3. Válaszd a saját vagy a másik értéket. Ellenőrizd az eredményt az előnézetben. A még nyitott kérdéseknél a másik változat csak ideiglenes. Az előnézet a teljes érintett mezőt mutatja, az automatikus módosításokkal együtt.
4. A **Döntés törlése** újranyitja az adott kérdést. Az **Alaphelyzet** az összes döntést törli. Mindkét művelet visszavonható a Ctrl+Z billentyűkkel, majd megismételhető a Ctrl+Y vagy a Ctrl+Shift+Z használatával. Macen a Command billentyű is használható. Új döntéskor a korábban visszavont lépések már nem ismételhetők meg.
5. Ellenőrizd a **Teljes JSON** nézetet. Ha minden kérdést eldöntöttél, és az eredmény érvényes, a **Másolat letöltése** külön fájlt készít. A visszavonás a már letöltött másolatot nem módosítja. Az oldal újratöltése, bezárása vagy új összevetés megnyitása törli az előzményeket.

## Input and trust boundaries

Use three UTF-8 research project JSON envelopes (0.1.0, up to 8 MiB each) with one inline genealogy graph each. The same project and resource IDs must be present in all three. The [item review rules](../README.md#item-level-decisions) apply. Preserve the bytes outside the selected inline payload and UTC update timestamp, including formatting. Graph metadata and the relative order of retained records must remain stable.

The user supplies the common ancestor. Its digest and the other file's digest bind decisions to this local comparison only. They do not authenticate ancestry or establish a remote revision. No storage adapter, import execution, persistent history, server write or live Studio session is involved. Keep the original inputs. Failed loads leave the previous session intact. Invalid combinations clear the proposal and disable download. The full JSON shows the actual candidate text. Download uses the reviewer's original bytes, including any BOM.

## Reproduce

From the repository root, use Node 24, a current Chrome or Chromium and the Studio checkout specified in [studio.json](../studio.json).

```sh
npm ci --ignore-scripts
npm ci --ignore-scripts --prefix tests/project-graph/visual
node tests/project-graph/visual/build.mjs ../open-manuscript-studio OMI-SPEC-360-osszevezetes.html
CHROME_BIN="$(command -v google-chrome)" node tests/project-graph/visual/test.mjs ../open-manuscript-studio OMI-SPEC-360-osszevezetes.html
```

The build verifies the pinned Studio files, precompiles the existing envelope schema and bundles the item reviewer with small browser adapters. The offline browser tests use synthetic files, compare downloads against the Node reviewer and reopen the bytes using the Studio reader. These UI checks are separate from the dated SPEC-350 assessment. They do not change the conformance status of SPEC-360.
