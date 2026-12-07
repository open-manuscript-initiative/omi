---
title: Aktuális információk és archívum
sidebar_label: Aktuális információk és archívum
---

# Aktuális információk és archívum

Az [aktuális állapot](/status) az ellenőrzött elérhetőséget mutatja, a [Stúdió oldala](/studio) a terjesztési csatornákat kínálja. Az [archívumban](/archive) a dátumhoz kötött bejelentések, kiadási jegyzetek és felváltott állapotképek találhatók. A használati útmutatók, a specifikációk és az aktív támogatási szabályok az aktuális dokumentációban maradnak.

## Az aktuális információk frissítése

A csatornák azonosítóit és az ellenőrzés dátumát a `src/content/studio-status.json` tárolja. Külön kell kezelni a forrást, az éles webes buildet, az aláírt Android-buildet, az állandó asztali kiadást és az áruházi terjesztést. Egy verziószám vagy sikeres build önmagában nem igazolja a telepítést, az áruházi közzétételt vagy a kiadási elfogadást. Az ismert korlátok és az 1.0 feladatai közös angol, magyar és német szövegből jelennek meg; más nyelveken angol tartalék szöveg használható.

Az elérhetőség módosítása előtt ellenőrizni kell az éles webes alkalmazáscsomagot, a pontos buildfutást és a letöltési csomag lejáratát. Új bővítmény kiadásakor az integrációs útmutató letöltési címei is frissítendők. A dátumozott kiadási bejelentések ne kerüljenek a főoldalra vagy az aktuális használati útmutatókba.

## Archív bejegyzés felvétele

Maradjon meg az eredeti dokumentumútvonal és az esetleges külön megadott slug. A fejlécbe kerüljön `archived: true` és idézőjeles `archived_date: YYYY-MM-DD`, a meglévő fordításokban is. A dokumentumsablon figyelmeztetést és az aktuális információkra vezető hivatkozást jelenít meg.

A dokumentumot fel kell venni a `src/content/site-archive.json` jegyzékbe és a `sidebars.js` `archiveSidebar` menüjébe; az aktuális menüből el kell távolítani. A jegyzék az eredeti dátumot, a fordított címeket és a fejléc utáni szöveg SHA-256 lenyomatát tárolja. A történeti szöveg maradjon meg; a későbbi helyesbítés legyen kifejezett, ne alakítsa át észrevétlenül a régi bejelentést aktuális állítássá.

Aktuális állapotoldal cseréje előtt a korábbi teljes tartalomról archív másolat készül. Az aktuális oldal címe maradjon meg; a másolat relatív hivatkozásait az eredeti célokra kell igazítani.

Ellenőrzés: `npm run test:release-metadata`, majd a teljes webhely buildje. Az ellenőrzések jelzik az ellentmondó csatornaadatokat, a hiányzó archív figyelmeztetéseket, az aktuális menübe keveredett történeti bejegyzéseket és az archív szövegek változását.
