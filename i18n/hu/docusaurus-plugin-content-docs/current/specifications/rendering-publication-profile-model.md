---
id: rendering-publication-profile-model
title: OMI-SPEC-240 — Renderelési és publikációs profilmodell
sidebar_label: Renderelés és publikációs profilok
sidebar_position: 17
---

# OMI-SPEC-240 — Renderelési és publikációs profilmodell

**0.2.0 Draft — 2026. november 29.**

Tájékoztató magyar összefoglaló; a [teljes angol specifikáció](https://openmanuscript.org/docs/specifications/rendering-publication-profile-model/) az irányadó.

A kiadói profil, az újrafelhasználható stílus, a célformátum és a kanonikus kézirat különálló. Az öröklés és a felülírás sorrendje determinisztikus; az explicit törlés, a nulla és a hiányzó érték különböző. A tipográfia, oldalpárok, tükrözött margók, kezdőoldal-paritás, élőfej, oldalszám és lábjegyzet-folytatás prezentációs szabályok, nem kéziratmódosítások.

A [gépi séma](https://openmanuscript.org/schemas/omi-rendering-profile-0.1.schema.json) és [helyi referencia-ellenőrző](https://openmanuscript.org/tools/rendering-profile-review-0.1.mjs) vizsgálja a stílusöröklést, a célfüggő szabályokat, a betűforrások hivatkozásait, a vágott méretet, kifutót, margókat, ICC-profilokat, direkt színeket, nyomdai jeleket, raszterezési és rácsozási szándékot. A nyomdai képességek független deklarációja nélkül nincs igazolt készültség. A PDF/X és PDF/A megnevezés csak igényelt szabványprofil; a tényleges PDF ellenőrzése külön feladat.

Az ellenőrző nem renderel PDF-et, nem végzi el a tördelést vagy színkonverziót, nem hitelesíti az ICC- és fontállományok bájtjait, és nem garantál nyomdai megfelelést. A teljes tulajdonságszótár, oldalszakaszok, komplex táblázatok, tipográfiai motor, Studio-integráció és független interoperabilitás további fejlesztést igényel. Draft státusz változatlan.
