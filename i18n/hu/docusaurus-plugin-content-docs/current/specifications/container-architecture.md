---
id: container-architecture
title: OMI-SPEC-330 — Konténerarchitektúra
sidebar_label: Konténerarchitektúra
sidebar_position: 21
---

# OMI-SPEC-330 — Konténerarchitektúra

**0.2.0 Draft — 2026. november 29.**

Tájékoztató magyar összefoglaló; a [teljes angol specifikáció](https://openmanuscript.org/docs/specifications/container-architecture/) az irányadó.

A konténerverzió, a kéziratformátum és a szerializációs profil különálló. A referencia-ellenőrző egy szűk, tömörítetlen ZIP32 részhalmaz tényleges bájtjait vizsgálja kicsomagolás nélkül. Ellenőrzi az útvonalakat, ütközéseket, fejléceket, CRC32 és SHA-256 lenyomatokat, manifest-lefedettséget, kéziratverziót és médiaazonosítókat. Az ismeretlen profil nem válhat automatikusan szerkeszthetővé.

A meglévő Studio-csomagprofil, a történeti lenyomatok és a logikai sémák változatlanok. A referencia-profil nem teljes ZIP-olvasó, nem teljes szemantikus validátor, nem végez tényleges kicsomagolást, és nem igazolja a tartalom biztonságát vagy hitelességét. Tömörítés, Unicode-útvonalak, aláírások, külső részek összeállítása és független interoperabilitás még hátravan.
