---
id: core-principles
title: OMI-SPEC-000 — Alapelvek
sidebar_label: Alapelvek
---

# OMI-SPEC-000 — Alapelvek

Ez az **OMI-SPEC-000 0.3.0 Draft** tájékoztató magyar összefoglalója. Az angol specifikáció az irányadó; ez az oldal nem teljes normatív fordítás.

Az alapmodellek felülvizsgálata számozott, követhető követelményeket vezet be. A kézirat szemantikus tartalma, az objektumok azonosítói, a szerkezet és a metaadatok elkülönülnek a megjelenítéstől és a helyi jogosultságoktól. A forrásmegjelölés és az ellenőrzés nem teheti törölhetetlenné a szerző rendes tartalmát.

## Mikor alkalmazható egy gépi javaslat?

A 2026. december 8-i tervezet megőrzi a korábbi 14 követelményt, és kettővel egészíti ki őket.

- **REQ-PRI-015.** A szerkesztői döntésből megállapítható legyen, melyik javaslatról, milyen eredetű módosításról, melyik kéziratról és érintett objektumokról született. A döntéshez az alapállapot és a javasolt eredmény is hozzátartozik.
- **REQ-PRI-016.** A módosítás véglegesítésekor ellenőrizni kell, hogy a döntés még érvényes-e az aktuális alapállapotra és eredményre. Az elutasított, elhalasztott, hiányzó vagy elavult döntés alapján a javaslat nem alkalmazható. Megváltozott szöveg vagy javaslat esetén ismét értékelni kell a módosítást az illetékes szerkesztői szabályzat szerint.

### Kipróbálható példa

A [kiinduló kéziratban](https://openmanuscript.org/examples/omi-spec-000/editorial-decision/current.json) a 12. fólió szerepel. A [gép által javasolt pontosítás](https://openmanuscript.org/examples/omi-spec-000/editorial-decision/proposed.json) ennek előlapját nevezi meg. A [javaslat](https://openmanuscript.org/examples/omi-spec-000/editorial-decision/proposal.json) a két állapothoz kötődik, a [szerkesztő döntése](https://openmanuscript.org/examples/omi-spec-000/editorial-decision/decision.json) pedig ehhez a javaslathoz. Ha a szerző közben [13-ra javította a fóliószámot](https://openmanuscript.org/examples/omi-spec-000/editorial-decision/edited-current.json), a régi elfogadással nem írható felül a javítása.

Az OMI-tár gyökérkönyvtárából mindkét eset kipróbálható.

```sh
d=static/examples/omi-spec-000/editorial-decision
node scripts/review-editorial-decision.mjs "$d/current.json" "$d/proposed.json" "$d/proposal.json" "$d/decision.json"
node scripts/review-editorial-decision.mjs "$d/edited-current.json" "$d/proposed.json" "$d/proposal.json" "$d/decision.json"
```

Az első eredmény `matched` és `accept`, a második `BASE_CHANGED`. Az egyezés elutasító és halasztó döntésnél is vizsgálható. A személy jogosultságát és a véglegesítés pillanatában érvényes kéziratverziót a szerkesztőrendszernek kell ellenőriznie.

A 0.2.0-hoz készült közös tesztcsomag továbbra is az akkori alapelveket vizsgálja. A két új követelményhez külön részleges bizonyíték tartozik. A régebbi kéziratok megnyithatók. Egy korábbi, pusztán „elfogadva” jelölést tartalmazó rekord nem igazol egy újabb módosítást.

[Angol normatív forrás](https://openmanuscript.org/docs/foundations/core-principles/) · [Vizsgálati profil](https://openmanuscript.org/hu/docs/specifications/core-snapshot-review-profile/) · [Készültség és sorrend](https://openmanuscript.org/hu/docs/governance/core-model-readiness/)
