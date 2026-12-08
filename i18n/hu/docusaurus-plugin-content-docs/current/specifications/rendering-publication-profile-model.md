---
id: rendering-publication-profile-model
title: OMI-SPEC-240 — Renderelési és publikációs profilmodell
sidebar_label: Renderelés és publikációs profilok
sidebar_position: 17
---

# OMI-SPEC-240 — Renderelési és publikációs profilmodell

**0.3.0 Draft — 2026. december 8.**

Tájékoztató magyar összefoglaló; a [teljes angol specifikáció](https://openmanuscript.org/docs/specifications/rendering-publication-profile-model/) az irányadó.

A kiadói profil, az újrafelhasználható stílus, a célformátum és a kanonikus kézirat különálló. Az öröklés és a felülírás sorrendje determinisztikus; az explicit törlés, a nulla és a hiányzó érték különböző. A tipográfia, oldalpárok, tükrözött margók, kezdőoldal-paritás, élőfej, oldalszám és lábjegyzet-folytatás prezentációs szabályok, nem kéziratmódosítások.

A [gépi séma](https://openmanuscript.org/schemas/omi-rendering-profile-0.1.schema.json) és [helyi referencia-ellenőrző](https://openmanuscript.org/tools/rendering-profile-review-0.1.mjs) vizsgálja a stílusöröklést, a célfüggő szabályokat, a betűforrások hivatkozásait, a vágott méretet, kifutót, margókat, ICC-profilokat, direkt színeket, nyomdai jeleket, raszterezési és rácsozási szándékot. A nyomdai képességek független deklarációja nélkül nincs igazolt készültség. A PDF/X és PDF/A megnevezés csak igényelt szabványprofil; a tényleges PDF ellenőrzése külön feladat.

Az ellenőrző nem renderel PDF-et, nem végzi el a tördelést vagy színkonverziót, nem hitelesíti az ICC- és fontállományok bájtjait, és nem garantál nyomdai megfelelést. A teljes tulajdonságszótár, oldalszakaszok, komplex táblázatok, tipográfiai motor, Studio-integráció és független interoperabilitás további fejlesztést igényel. Draft státusz változatlan.

## A kész nyomdai PDF ellenőrzése

A referenciaellenőrző a nyomdai profil és a kész PDF alapján minden oldalon megméri a vágott szélességet és magasságot, a négyoldali kifutót és a kifutón túli helyet. Figyelembe veszi az oldal elforgatását és a PDF koordinátaegységét. Az eltérést az oldalszámmal, az elvárt és a mért értékkel adja meg. A tűrés méretenként 0,05 mm.

A [kétoldalas A5-ös próbanyomat](https://openmanuscript.org/examples/omi-spec-240/page-box-review/a5-proof.pdf) a [hozzá tartozó profillal](https://openmanuscript.org/examples/omi-spec-240/page-box-review/a5-profile.json) ellenőrizhető. Mindkét oldal vágott mérete 148 × 210 mm, minden élen 3 mm a kifutó és további 5 mm a papír széléig mért távolság. A jelentés mindkét fájl SHA-256-ellenőrzőösszegét tartalmazza. Hiányzó oldalhatárnál az eredmény bizonytalan. A nyomtatott jelek, a szövegtükör és a PDF/X-megfelelőség külön vizsgálatot igényelnek.
