---
title: A Stúdió összekapcsolása az OMP-vel
sidebar_label: OMP-bővítmény
slug: /integrations/omp-plugin
description: Az OMP 3.5 bővítményének telepítése és a tanulmányok, fejezetek JATS-korrektúrájának átadása SVG-ábrákkal.
---

# A Stúdió összekapcsolása az OMP-vel

A **Studio Integration** segítségével a szerzők, szerkesztők és bírálók az Open Monograph Press felületéről nyithatják meg a rájuk bízott kéziratot. Az OMP kezeli a kiadói munkafolyamatot, a fájlokat, a bírálati fordulókat és a hozzáférési jogokat.

## Letöltés és telepítés

Az OMP-bővítmény kiadása **v1.9.0** (PKP `1.9.0.0`). A Stúdióval való együttműködés besorolása **Preview**. Az automatizált ellenőrzés az OMP 3.5.0-4, 3.5.0-5, 3.5.0-6 és 3.5.0-7 változataira terjed ki.

- [OMP 3.5 bővítmény, TAR.GZ](https://github.com/open-manuscript-initiative/omi-omp-plugin/releases/download/v1.9.0/studioIntegration-omp-3.5-v1.9.0.tar.gz)
- [OMP 3.5 bővítmény, ZIP](https://github.com/open-manuscript-initiative/omi-omp-plugin/releases/download/v1.9.0/studioIntegration-omp-3.5-v1.9.0.zip)
- [SHA-256 ellenőrzőösszegek](https://github.com/open-manuscript-initiative/omi-omp-plugin/releases/download/v1.9.0/SHA256SUMS.txt)

1. Ellenőrizd a csomag ellenőrzőösszegét. A telepítés után a `version.xml` közvetlenül a `plugins/generic/studioIntegration/` könyvtárban legyen.
2. Engedélyezd a bővítményt, és a [telepítési útmutató](https://github.com/open-manuscript-initiative/omi-omp-plugin/blob/v1.9.0/INSTALL.md) alapján állítsd be a kapcsolatot.
3. Próbáld ki egy még kiadatlan kötettel. Ellenőrizd, hogy a bíráló csak a hozzá rendelt tanulmányt és az engedélyezett fájlokat látja.

## JATS-korrektúra és vektorábrák

A [kiadványszerkesztőben](/docs/studio/publication-editor) válaszd ki az önálló tanulmányt vagy a kötet megfelelő fejezetét. Ellenőrizd a kiadványváltozatot és a célként kijelölt fejezetet. Teljes kötet átadásához PDF-et vagy EPUB-ot használj.

Ha a fogadó rendszer jelzi az `omi-svg-static/1` profil támogatását, a jóváhagyott statikus SVG-ábrák vektorosan maradhatnak a JATS-korrektúrában. Ha csak raszteres képeket fogad, ellenőrizd a PNG-változatot. A helyi képek átviteléhez a fogadó bővítménynek támogatnia kell a JATS-képek fogadását.

Átadás után ellenőrizd a fájlokat és a képek visszaigazolását. Az OMP a képekhez való hozzáférést a korrektúrafájl jogosultságaihoz köti. A közzétételről külön kell dönteni az OMP-ben.

[Aktuális kiadások](/status) · [Forráskód](https://github.com/open-manuscript-initiative/omi-omp-plugin/tree/v1.9.0) · [Támogatási feltételek](/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07)
