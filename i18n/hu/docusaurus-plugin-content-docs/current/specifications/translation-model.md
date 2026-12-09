---
id: translation-model
title: OMI-SPEC-170 — Fordítási modell
sidebar_label: Fordítási modell
---

# OMI-SPEC-170 — Fordítási modell

**0.3.0 Draft — 2026. december 9.**

Tájékoztató magyar összefoglaló; a [teljes angol specifikáció](https://openmanuscript.org/docs/specifications/translation-model/) az irányadó.

A modell elkülöníti a forrásnyelvet, célnyelvet, nyelvi változatokat, fordítási egységeket, forrásrevíziókat, emberi vagy gépi eredetet, megfeleltetési döntéseket és a felülvizsgálat állapotát. A forrás szerkesztése nem törölheti a korábbi fordítást. A célszöveg vagy a fordítási döntés megváltozása esetén a korábbi jóváhagyás aktualitását újra kell vizsgálni.

A [gépi séma](https://openmanuscript.org/schemas/omi-translation-snapshot-0.1.schema.json) és a [helyi ellenőrző](https://openmanuscript.org/tools/translation-snapshot-review-0.1.mjs) a forrás- és célszöveg pontos UTF-8 SHA-256 lenyomatát vizsgálja. A folyóirat-jellegű felülvizsgálati profilban a cím, absztrakt és kulcsszavak kötelezőek; a teljes szöveg akkor kötelező, ha ezt a külön megadott publikációs politika előírja. Ez nem minden OMI-kiadványra érvényes univerzális szabály. A hiányos forrásleltár nem igazolhat teljes fordítást.

A [0.2-es séma](https://openmanuscript.org/schemas/omi-translation-snapshot-0.2.schema.json) minden célbekezdéshez külön azonosítót rendel. Egy magyar bekezdés angol fordítása így két bekezdésként is menthető és újranyitható. A lektori jóváhagyás a teljes bekezdéscsoporthoz tartozik. Ha a második angol bekezdés szövege vagy sorrendje megváltozik, a jóváhagyás megmarad az előzményekben, és az angol fordítás új ellenőrzést igényel. A német fordítás jóváhagyása ekkor továbbra is érvényes. A közös magyar forrásszöveg módosítása mindkét fordítást érinti.

Az azonos célnyelvű változatok külön értékelendők. A nyelvpár vagy közreműködői szerep önmagában nem jogosultság. A referencia-ellenőrző nem hitelesíti a lektort, nem ítéli meg a fordítás nyelvi minőségét és nem engedélyezi a publikálást.

A formázott szöveg, a több-több megfeleltetés, a teljes BCP 47 nyilvántartási ellenőrzés, a külső fordítószolgáltatások, jogosultságok, Studio-migráció és független interoperabilitás további munka. Draft státusz változatlan.
