---
id: plugin-architecture
title: OMI-SPEC-300 — Bővítményarchitektúra
sidebar_label: Bővítményarchitektúra
sidebar_position: 17
---

# OMI-SPEC-300 — Bővítményarchitektúra

**0.2.0 Draft — 2026. november 29.**

Tájékoztató magyar összefoglaló; a [teljes angol specifikáció](https://openmanuscript.org/docs/specifications/plugin-architecture/) az irányadó.

A bővítményeknek önálló azonosítóval, verzióval, csomaglenyomattal, kompatibilitási adatokkal, függőségekkel, kiterjesztési pontokkal és explicit jogosultságigényekkel kell rendelkezniük. A telepítés nem jelent aktiválást. A képességdeklaráció nem jogosultság, és a függőségek engedélyei nem örökölhetők. Az engedélyezésnek az adott csomaghoz, manifesthez, művelethez és hatókörhöz kell kötődnie.

A [gépi séma](https://openmanuscript.org/schemas/omi-plugin-activation-0.1.schema.json) és [helyi referencia-értékelő](https://openmanuscript.org/tools/plugin-activation-review-0.1.mjs) ellenőrzi a pontos Core/API-verziókat, a függőségi ciklusokat, az életciklusállapotot, a manifest SHA-256 kötését, a külön megbízható hostbizonyítékot és a hatókörhöz kötött engedélyeket. Csak a kért bővítmény és függőségei kerülhetnek a függőségi sorrendbe; hiányos vagy hibás bizonyíték esetén nincs aktiválási javaslat.

A referencia-értékelő nem telepít vagy futtat bővítményt, nem hitelesíti a csomag bájtjait, és nem biztosít tényleges izolációt. Az éles jogosultságérvényesítés, csomagaláírás, eseménykezelés, visszavonás, migráció, OJS/OMP-integráció és független interoperabilitás külön fejlesztést igényel. Draft státusz változatlan.
