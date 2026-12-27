---
title: A Stúdió telepítése és frissítése
sidebar_label: Telepítés és frissítés
description: A megfelelő telepítő kiválasztása, a felület nyelvének beállítása és váltás EXE-ről MSI-re a Windows-profil megőrzésével.
---

# A Stúdió telepítése és frissítése

A [letöltési oldalon](/studio) ellenőrizd a [platformodhoz tartozó verziót](/status). Az **Asztali tesztcsomagok a GitHubon** részen válaszd ki az operációs rendszeredet. A letöltéshez jelentkezz be a GitHubra a csomag lejárata előtt. A tartósan elérhető telepítőket külön szakaszban találod. Frissítés előtt mentsd el a kéziratokat, a kutatási projekteket, az eredeti képeket és a helyben tanított kézírás-felismerő modelleket.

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

A Playből telepített alkalmazást a megfelelő Google-fiókkal frissítsd az áruházban. A belső tesztverzióhoz meghívás szükséges. A GitHubról külön letölthető aláírt APK csak a megadott időpontig érhető el. Két telepítés összehasonlításakor a verziókódot is ellenőrizd az állapotoldalon.

A fájlválasztót a [GraphML-import útmutatója](/docs/studio/research-projects#android-graphml) alapján próbálhatod ki. A böngésző internet nélküli használatához lásd az [offline nyomtatás lépéseit](/docs/studio/publication-editor#offline-print).
