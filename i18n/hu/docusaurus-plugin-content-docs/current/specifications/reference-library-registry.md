---
id: reference-library-registry
title: OMI-SPEC-221 — Referencia-könyvtári és nyilvántartási architektúra
sidebar_label: Referencia-könyvtár
sidebar_position: 15
---

# OMI-SPEC-221 — Referencia-könyvtári és nyilvántartási architektúra

**0.2.0 Draft — 2026. november 29.**

Tájékoztató magyar összefoglaló; a [teljes angol specifikáció](https://openmanuscript.org/docs/specifications/reference-library-registry/) az irányadó.

A kézirat saját, hordozható bibliográfiai rekordokat őriz. A személyes és intézményi könyvtár eredetjelölése nem hozzáférési jog. A hivatkozott mű nem zárható ki a bibliográfiából; a nem hivatkozott művek külön kiválaszthatók. A külső szolgáltató kiesése nem akadályozhatja a helyi hivatkozások értelmezését.

A [gépi séma](https://openmanuscript.org/schemas/omi-reference-library-0.1.schema.json) és [helyi ellenőrző](https://openmanuscript.org/tools/reference-library-review-0.1.mjs) összekapcsolja a Citation és Bibliographic Record modelleket, vizsgálja a rekordrevíziókat, a bibliográfia kiválasztását, a szolgáltatói válaszállapotokat és a frissítési javaslatokat. Helyi javítás védhető; elavult javaslat nem alkalmazható. Az ellenőrző nem módosít rekordot, nem végez automatikus összevonást vagy hálózati lekérdezést, és nem engedélyez publikálást.

A teljes Crossref/DataCite/OpenAlex adapterek, jogosultságkezelés, tranzakciós frissítés, rekordösszevonás, export és független interoperabilitás még hátravan. Draft státusz változatlan.

## A hivatkozások és a bibliográfia közös adatcserepróbája {/* #citation-library-comparison */}

A próba ugyanannak a kéziratverziónak az adatcsere előtti és utáni állapotát veti össze. A [kiinduló példában](https://openmanuscript.org/examples/omi-spec-221/manuscript.json) két mű közös jegyzetben szerepel, egy harmadik pedig szerkesztői döntéssel került az irodalomjegyzékbe. A [visszakapott mintában](https://openmanuscript.org/examples/omi-spec-221/changed-folio.json) a `12r` fólióból `12v` lett. Mindkét fájl önmagában érvényes. Az alábbi parancs az OMI-tárban, az `npm ci` futtatása után mutatja ki az eltérést.

```sh
node scripts/compare-citation-libraries.mjs static/examples/omi-spec-221/manuscript.json static/examples/omi-spec-221/changed-folio.json
```

A minta eredménye `mismatched`, az eltérés helye `occurrences` (hivatkozási előfordulások). A vizsgálat kiterjed a szöveghelyekre, a hivatkozások céljára, a csoporton belüli sorrendre, a forráshelyekre, a rekordok adataira és eredetére, a közreműködőkre, a rekordkapcsolatokra és az irodalomjegyzékbe való felvételre. A rekordok helyi azonosítója alapján hasonlítja össze a két állapotot. Az összevetésen kívül esnek a külső keresések, a frissítési javaslatok, az irodalomjegyzék megjelenítési sorrendje és az idézés tipográfiája.

A jelentés a bemeneti fájlok SHA-256-ellenőrzőösszegét és külön a szerkesztési készültséget is rögzíti. A program kilépési kódja egyezéskor 0, mért eltérésnél 1, bizonytalan eredménynél 2. Bizonytalan az eredmény például hibás hivatkozás vagy különböző kéziratverziók esetén. Fájlonként legfeljebb 2 MiB méretű UTF-8 JSON vizsgálható. Egy exportálóprogram értékeléséhez annak ténylegesen visszaolvasott kimenetét kell összevetni a forrással.
