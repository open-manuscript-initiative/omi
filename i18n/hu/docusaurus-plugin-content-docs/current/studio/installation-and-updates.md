---
title: A Stúdió telepítése és frissítése
sidebar_label: Telepítés és frissítés
description: A megfelelő telepítő kiválasztása, a felület nyelvének beállítása és váltás EXE-ről MSI-re a Windows-profil megőrzésével.
---

# A Stúdió telepítése és frissítése

## A Stúdió 1.0.1 újdonságai {/* #studio-update */}

Frissítés előtt **minden megnyitott kéziratot ments külön `.omi` fájlba**. Készíts biztonsági másolatot a profilodról, a projektekről, a szkennelt képekről és a helyben tanított kézírás-felismerő modellekről. Frissítés után ugyanazzal a fiókkal jelentkezz be, nyisd meg a mentett fájlokat, és ellenőrizd a jegyzeteket, a képeket és a hivatkozásokat. Ha hiányzik egy kézirat, őrizd meg az alkalmazás és a böngésző adatait, majd kövesd a [helyreállítási útmutatót](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/4e5c8b76fc08cb9ebc9d06218574094c49c10833/docs/office-recovery-validation.md#upgrading-from-studio-10).

- Lapbezáráskor és kijelentkezéskor mentheted vagy elvetheted a módosításokat, illetve megszakíthatod a műveletet. Ha a mentés sikertelen, újra próbálkozhatsz.
- A Stúdió fiókonként elkülöníti a helyreállítási másolatokat. A hiányzó képeket ugyanannak a kéziratnak egy ellenőrzött példányából állíthatod vissza. A későbbi szövegjavítások megmaradnak.
- A nagy Word-fájlok beolvasásakor a Stúdió a kibontott tartalom méretét veszi figyelembe. Ha egy bekezdést alfejezetbe helyezel, a szavak száma változatlan marad.
- A JATS-export az alfejezetek képeit is ellenőrzi. Ha egy OJS-megjegyzés több szövegrészhez is tartozhat, te választhatod ki a megfelelő helyet.

## A megfelelő telepítő kiválasztása

Válaszd ki a rendszeredet a [letöltési oldalon](/studio), és ellenőrizd a [verziószámot](/status). Az [1.0.0 kiadás](https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/tag/v1.0.0) hét csomagja GitHub-fiók nélkül letölthető. Telepítés előtt hasonlítsd össze a fájl SHA-256 összegét a [közzétett értékkel](https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/download/v1.0.0/SHA256SUMS.txt). A közvetlenül letölthető Windows EXE és MSI nem tartalmaz beágyazott Authenticode-aláírást.

A Windows 11 x64 és az Android 10 vagy újabb rendszer támogatása stabil. Az Ubuntu 22.04/24.04 x64 és a macOS támogatása előzetes.

A Windows 11 x64 rendszerhez a Microsoft Store **1.0.16.0** verziószámú MSIX-csomagja tartalmazza a Stúdió **1.0.1** változatát. A közvetlenül letölthető MSI verziószáma továbbra is **1.0.15.0** (Stúdió 1.0.0).

Ha a [Microsoft Store-ból](https://apps.microsoft.com/detail/9n3m18z50vm5) telepítetted a Stúdiót, az áruházban frissítsd. Az alábbi EXE- és MSI-lépések a közvetlen letöltésekre vonatkoznak. Linuxon az x64-es AppImage és DEB közül választhatsz, macOS-en az Apple Silicon vagy az Intel processzorhoz tartozó DMG-t töltsd le. Az [iPhone és az iPad tesztjeit](/docs/foundations/ios-ipados-studio) külön ismertetjük.

## A kezelőfelület nyelvei Windows alatt

1. Az EXE telepítőben név vagy nyelvkód alapján kereshetsz. Kattintással vagy a szóközbillentyűvel jelöld ki a kívánt nyelveket. A keresés törlése után az összes kijelölést látod.
2. A kijelölt nyelvek közül válaszd ki, melyiken induljon a Stúdió. A beállítás a kezelőfelületre vonatkozik. A kézirat nyelve változatlan marad.
3. Indítsd el a Stúdiót. Csendes telepítéskor és frissítéskor a telepítő kihagyja a nyelvválasztást. MSI vagy Microsoft Store esetén az első bejelentkezés előtt választhatsz, ha még nincs mentett beállításod. A készüléken korábban elmentett választás elsőbbséget élvez.

## Váltás EXE-ről MSI-re

1. Mentsd fájlba a megnyitott kéziratokat, jegyezd meg a helyüket, majd zárd be a Stúdiót.
2. Távolítsd el az adott felhasználóhoz telepített EXE-változatot. A profil megőrzéséhez hagyd üresen az alkalmazásadatok törlésére szolgáló jelölőnégyzetet (**Delete the application data**).
3. Telepítsd az MSI-t a gép összes felhasználója számára. Az eredeti Windows-fiókkal indítsd el a Stúdiót, ellenőrizd az indulási nyelvet, és nyiss meg egy mentett kéziratot.

Ha a nyelvi csomagok telepítése sikertelen, ellenőrizd a szabad tárhelyet, majd próbáld újra ugyanazokkal a kijelölésekkel. A Stúdió akkor menti az új listát, ha minden kiválasztott csomag a helyére került.

## Androidos frissítések

A [Google Playen](https://play.google.com/store/apps/details?id=org.openmanuscript.studio) már az **1.0.1** érhető el. Ha onnan telepítetted a Stúdiót, ott frissítsd. A GitHubról külön letölthető univerzális APK az **1.0.0** kiadáshoz tartozik (7500).

A fájlválasztót a [GraphML-import útmutatója](/docs/studio/research-projects#android-graphml) alapján próbálhatod ki. A böngésző internet nélküli használatához lásd az [offline nyomtatás lépéseit](/docs/studio/publication-editor#offline-print).
