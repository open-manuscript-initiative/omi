---
id: citation-model
title: OMI-SPEC-210 — Hivatkozási modell
sidebar_label: Hivatkozási modell
sidebar_position: 14
---

# OMI-SPEC-210 — Hivatkozási modell

**0.3.0 Draft — 2026. november 29.**

Tájékoztató magyar összefoglaló; a [teljes angol specifikáció](https://openmanuscript.org/docs/specifications/citation-model/) az irányadó.

A modell elkülöníti a bibliográfiai rekordot, az egyes hivatkozási előfordulásokat, a forráshelyet és a formázott kimenetet. Egy művet többször is lehet idézni külön oldalszámmal, fólióval vagy levéltári jelzettel, ugyanarra a bibliográfiai rekordra mutatva. Az „uo.” vagy „ibid.” megjelenítési forma, nem önálló forrásazonosító. A hivatkozásstílus módosítása nem változtathatja meg az eredeti szemantikus adatokat.

A [gépi séma](https://openmanuscript.org/schemas/omi-citation-snapshot-0.1.schema.json) és [helyi validátor](https://openmanuscript.org/tools/citation-snapshot-review-0.1.mjs) az Anchor Modelre épülve vizsgálja a hivatkozások és célrekordok integritását, a hivatkozási csoportok sorrendjét, a forráshelyek szerkezetét és az explicit numerikus tartományokat. A fóliók, római számok és levéltári jelzetek eredeti alakja megmarad. A feloldatlan bibliográfiai cél külön készültségi jelzést kap, nem törli a hivatkozást.

A DOI/ISBN-feloldás, teljes bibliográfiai rekordok, CSL/JATS/BibTeX konverzió, megjelenítés, Studio-migráció és független interoperabilitás nem része ennek a korlátozott profilnak. A státusz Draft marad.

A [közös adatcserepróba](./reference-library-registry.md#citation-library-comparison) két kéziratállapot között ellenőrzi a forráshelyeket, az előfordulások célját és a hivatkozási csoportok sorrendjét. A fólió előlapjának és hátlapjának felcserélését akkor is jelzi, ha mindkét hivatkozás önmagában érvényes.
