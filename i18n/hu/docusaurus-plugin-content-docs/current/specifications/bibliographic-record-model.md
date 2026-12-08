---
id: bibliographic-record-model
title: OMI-SPEC-220 — Bibliográfiai rekordmodell
sidebar_label: Bibliográfiai rekordmodell
sidebar_position: 13
---

# OMI-SPEC-220 — Bibliográfiai rekordmodell

**0.2.0 Draft — 2026. november 29.**

Tájékoztató magyar összefoglaló; a [teljes angol specifikáció](https://openmanuscript.org/docs/specifications/bibliographic-record-model/) az irányadó.

A bibliográfiai rekord önálló identitással rendelkezik, függetlenül a formázott hivatkozástól. Elkülöníthető a mű, annak nyelvi vagy verzióbeli kifejeződése, a kiadási megtestesülés és az egyedi példány. A többnyelvű címváltozatok, közreműködők, kiadási dátumok, levéltári jelzetek és metaadatállítások eredete megőrzendő. Egy új kiadás vagy fordítás nem azonos automatikusan az eredeti kiadással.

A [gépi séma](https://openmanuscript.org/schemas/omi-bibliographic-snapshot-0.1.schema.json) és a [helyi ellenőrző](https://openmanuscript.org/tools/bibliographic-snapshot-review-0.1.mjs) a DOI korlátozott ASCII alakját, ISBN-10/13 és ISSN ellenőrzőszámot, azonosítóütközéseket, címváltozatokat, dátumokat, közreműködői és hierarchikus kapcsolatokat vizsgálja. Az ISBN-10 és az abból képzett ISBN-13 összehasonlítható; a folyóirat ISSN-je nem egyedi cikkazonosító. Az azonosítóütközés nem okoz automatikus összevonást. A levéltári jelzet az intézményi és gyűjteményi kontextussal együtt értelmezendő.

A szintaktikai és ellenőrzőszám-validálás nem igazolja a tényleges regisztrációt. A teljes DOI és ISSN-L támogatás, külső feloldás, történeti naptárak, gazdag bibliográfiai adatok, CSL/JATS/BibTeX/RIS konverzió, Studio-migráció és független interoperabilitás még hátravan. Draft státusz változatlan.

A [közös adatcserepróba](./reference-library-registry.md#citation-library-comparison) összeveti a két állapot helyi rekordjait, közreműködőit és rekordkapcsolatait. Külön látható, ha a rekord címe vagy eredete változott, illetve ha az idézethez tartozó forráshely módosult.
