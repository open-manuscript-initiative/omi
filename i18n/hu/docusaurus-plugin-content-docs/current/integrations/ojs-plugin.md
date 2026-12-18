---
title: A Stúdió összekapcsolása az OJS-sel
sidebar_label: OJS-bővítmény
slug: /integrations/ojs-plugin
description: Az OJS 3.5 bővítményének telepítése, tervezett lapszámok és képeket tartalmazó JATS-cikkek átadása.
---

# A Stúdió összekapcsolása az OJS-sel

A **Studio Integration** segítségével a szerzők, szerkesztők és bírálók az OJS-ből nyithatják meg a munkájukhoz tartozó kéziratot. Az OJS kezeli a jogosultságokat, a bírálati feladatokat és a közzétételt.

## Letöltés és telepítés

Az ellenőrzött kiadás **v1.16.0** (PKP `1.16.0.0`). Az integrációs tesztek az OJS 3.5.0-4, 3.5.0-5, 3.5.0-6 és 3.5.0-7 változataira terjednek ki. Az [aktuális állapotoldalon](/status) a Stúdió és az önálló OMP-bővítmény verzióját is ellenőrizheted.

A cikk JATS-fájljával együtt a Stúdió statikus SVG-ábrákat is átadhat, ha a fogadó rendszer jelzi az `omi-svg-static/1` profil támogatását. Ha csak raszteres képeket fogad, ellenőrizd a PNG-változatot és az egyes képekről kapott visszaigazolást.

- [OJS 3.5 bővítmény, TAR.GZ](https://github.com/open-manuscript-initiative/omi-ojs-plugin/releases/download/v1.16.0/studioIntegration-ojs-3.5-v1.16.0.tar.gz)
- [OJS 3.5 bővítmény, ZIP](https://github.com/open-manuscript-initiative/omi-ojs-plugin/releases/download/v1.16.0/studioIntegration-ojs-3.5-v1.16.0.zip)
- [SHA-256 ellenőrzőösszegek](https://github.com/open-manuscript-initiative/omi-ojs-plugin/releases/download/v1.16.0/SHA256SUMS.txt)

1. Ellenőrizd a letöltött csomagot. Ha az OJS engedélyezi, használd a bővítményfeltöltést. Kézi telepítésnél a `version.xml` közvetlenül a `plugins/generic/studioIntegration/` könyvtárba kerüljön. Ügyelj rá, hogy ne keletkezzen két egymásba ágyazott `studioIntegration` mappa.
2. Engedélyezd a bővítményt. Állítsd be a Stúdió HTTPS-címét, a telepítés azonosítóját, a közös integrációs titkot és az indítási token élettartamát. A Stúdiónak nincs szüksége az OJS adatbázisának jelszavára.
3. Egy még közzé nem tett lapszámmal próbáld ki az indítást, a kézirat megnyitását és a jogosultságokat. A bővítmény verzióját az OJS felületén is ellenőrizd.

## Cikk vagy teljes lapszám átadása

A [kiadványszerkesztőben](/docs/studio/publication-editor) ellenőrizd a folyóiratot, a célnyelvet és a célként kiválasztott cikket vagy lapszámot.

- **Cikk esetén** a szerkesztő a még nem publikált cikkhez küldheti a jóváhagyott HTML- vagy PDF-változatot. A JATS XML-lel együtt a bővítmény az 1.15.0-s verziótól a képeket is fogadhatja, ha a kapcsolat jelzi ezt a lehetőséget. Ellenőrizd a visszaigazolásban minden kép ellenőrzőösszegét. Csere után a korábbi képhivatkozások érvényüket veszthetik.
- **Tervezett lapszám esetén** az 1.14.0-s verziótól a teljes szám PDF-ként vagy HTML-ként is átadható. A PDF legfeljebb 32 MiB lehet. Az EPUB külön tölthető le.

Az előnézet ellenőrzése után erősítsd meg a fájlokat és a célt. Megszakadt kapcsolat esetén előbb nézd meg az OJS-ben, mi érkezett meg. Csak a hiányzó fájlokat készítsd elő újra. A cikket vagy a lapszámot külön kell közzétenni az OJS-ben.

## Üzemeltetési tudnivalók

Az OJS és a Stúdió telepítése külön frissíthető. A használható funkciókat a két végpont közös képességei és az adott felhasználó jogosultságai határozzák meg. A tesztelt verziók és a PKP hivatalos bővítménykatalógusába való felvétel külön ellenőrzést igényelnek.

[Forráskód és telepítési leírás](https://github.com/open-manuscript-initiative/omi-ojs-plugin/tree/v1.16.0) · [Kiadások](https://github.com/open-manuscript-initiative/omi-ojs-plugin/releases) · [Támogatási feltételek](/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07)
