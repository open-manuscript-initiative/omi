---
id: versioning-change-model
title: OMI-SPEC-160 — Verziózás és változásmodell
sidebar_label: Verziózás és változásmodell
---

# OMI-SPEC-160 — Verziózás és változásmodell

**0.2.0 Draft — 2026. november 29.**

Tájékoztató magyar összefoglaló. A [teljes angol specifikáció](https://openmanuscript.org/docs/specifications/versioning-change-model/) az irányadó.

A modell a módosítható munkapéldányt, a változtathatatlan revíziókat, a szemantikus változásokat, az elágazásokat, összevonásokat és visszaállításokat külön kezeli. A revízió időbélyege nem oksági bizonyíték. A visszaállítás új revíziót hoz létre, nem törli a múltat. A hiányos előzmények határait, a törölt objektumok nyomait és a konfliktusfeloldás bizonyítékait rögzíteni kell.

Az új [gépi séma](https://openmanuscript.org/schemas/omi-revision-graph-0.1.schema.json) és [helyi validátor](https://openmanuscript.org/tools/revision-graph-review-0.1.mjs) a revíziógráf ciklusait, a hiányzó szülőket, változáscsomagok tulajdonlását, összevonási bázisokat, konfliktusokat, visszaállítási hivatkozásokat, ágakat és törlési nyomokat ellenőrzi. A validálás nem esemény-visszajátszás, nem tranzakciós garancia, nem digitális aláírás- vagy hash-ellenőrzés és nem jogosultsági döntés.

A teljes előzménytárolás, szerkesztési események alkalmazása, rekonstruálható pillanatképek, bizalmas auditnaplók, Studio-integráció és független interoperabilitás még további munkát igényel. Draft státusz változatlan.
