---
id: validation-model
title: OMI-SPEC-180 — Validálási modell
sidebar_label: Validálási modell
---

# OMI-SPEC-180 — Validálási modell

**0.2.0 Draft — 2026. november 29.**

Tájékoztató magyar összefoglaló; a [teljes angol specifikáció](https://openmanuscript.org/docs/specifications/validation-model/) az irányadó.

Az egységes jelentés külön kezeli a dokumentum hibáit, az ellenőrző eljárás hibáit, a kihagyott ellenőrzéseket és az ellenőrzés teljességét. Ismert dokumentumhiba esetén az eredmény érvénytelen, hiányos vizsgálat esetén is. Ha nincs ismert hiba, de a vizsgálat hiányos, az eredmény meghatározatlan. A jelentés szerkezeti érvényessége és a vizsgált dokumentum érvényessége külön fogalom.

A [gépi séma](https://openmanuscript.org/schemas/omi-validation-report-0.1.schema.json) és [referencia-ellenőrző](https://openmanuscript.org/tools/validation-report-review-0.1.mjs) ellenőrzi a kötelező ellenőrzések verzióit, a diagnosztikai hivatkozásokat, összesítéseket, forráskötést és frissességet. Az Anchor, Annotation, Identity és Versioning korlátozott felülvizsgálati profiljainak eredményei egységes adapterrel leképezhetők. A tényleges ellenőrzéseket a hívó futtatja; a jelentés nem bizonyít teljes szabványmegfelelést.

Függetlenül megbízható profil szükséges; a jelentés saját állítása nem elég. A PDF/X, JATS, hitelesítés, jogosultság és kiadói engedélyezés külön ellenőrzési határ marad. A teljes Studio-integráció, hash-ellenőrzés, aláírás, és független interoperabilitás további fejlesztést igényel. Draft státusz változatlan.
