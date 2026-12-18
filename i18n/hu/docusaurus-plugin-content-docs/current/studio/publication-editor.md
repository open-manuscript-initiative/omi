---
title: "Kiadványszerkesztő: kötetek, folyóiratszámok és sablonok"
sidebar_label: "Kiadványszerkesztő: kötetek, folyóiratszámok és sablonok"
description: "Folyóiratszám tördelése, offline nyomtatás, közösen szerkesztett PDF ellenőrzése és a fájlok átadása az OJS-nek."
---

# Kiadványszerkesztő: kötetek, folyóiratszámok és sablonok

A tördelés helye: **Szerkesztő → Munkaterület-váltó → Kiadványszerkesztés**. A szerzői munkatérben a címadatok, közreműködők és a kézirat szerkezete maradnak. A publikálási eszközök öt feladatcsoportban érhetők el: profilok és kiadó, stílusok és sablonok, ellenőrzések, fájlok és export, beküldés és publikálás. A csoportváltás megőrzi a megkezdett űrlapokat.

Asztali nézetben a szerkesztő munkaterület-váltójából nyisd meg a kiadványszerkesztést. Válassz folyóirat- vagy könyvsablont, szerkeszd a borítót, a címnegyedet vagy az élőfejeket, majd nézd meg az előnézetet a megnyitott kiadvány adataival. A beépített sablonból saját másolatot menthetsz, a saját sablonodat frissítheted. A mentett sablont ezután alkalmazhatod a lapszámra vagy kötetre.

## Nyomtatás internet nélkül a böngésző újraindítása után {/* #offline-print */}

1. Amíg van internetkapcsolatod, a webes Stúdióban válaszd a **Nyomtatási előnézet → Offline nyomtatás → Bekapcsolás** lehetőséget. Várd meg a visszajelzést. A böngésző a nyomtatóprogramot tárolja. A kéziratot a képekkel és a tördelési beállításokkal együtt külön mentsd el teljes `.omi` fájlként.
2. Újraindítás után ugyanabban a böngészőprofilban nyisd meg a Stúdió kezdőlapját. Internetkapcsolat nélkül az **OMI-fájl megnyitása** gombbal válaszd ki a mentett példányt.
3. Kattints **Az összes oldal előkészítése nyomtatásra**, majd a **Nyomtatás / Mentés PDF-ként** gombra. Ez az olvasási nézet a böngésző nyomtatási ablakát használja. PDF/X készítéséhez térj vissza a nyomdai előkészítéshez, és ellenőrizd a végleges fájlt.

Ha másik gépre bíznád a feldolgozást, válaszd ki a párosított munkaállomást vagy a Stúdió szerverét. Küldés előtt ellenőrizd, hogy a célgép fogadja-e a feladatot. A validátor sikeres próbaeredménye csak a mintafájlra vonatkozik.

## Közösen szerkesztett változat mentése

A bemutatónézetben válaszd a **Nyomtatási PDF mentése** lehetőséget, majd mentsd mellé a hozzá tartozó ellenőrző JSON-fájlt is. Ha egy szerkesztőtársad a letöltés előtt megváltoztatja a szöveget, kattints a **Bemutató frissítése** gombra, és indíts új exportot. Mindig az azonos változathoz tartozó két fájlt őrizd meg együtt.

## Kiadvány létrehozása és azonosítói

Az **Új kötet / folyóiratszám** űrlapon válassz típust és igény szerint hozzá illő sablont. ISBN, eISBN, nyomtatott ISSN, eISSN, DOI és egyéb azonosítók mindkét típusnál együtt is megadhatók. A folyóiratszámnál az ISSN-ek kerülnek előre. Ugyanezek a mezők később a címadatoknál módosíthatók; az impresszumsablon a kitöltött azonosítókat használja.

## Kiadványformátum újrafelhasználása

A **Kiadványszerkesztő → Kiadványsablonok** részen meglévő kiadványra alkalmazhatsz sablont, vagy új sablonként mentheted az aktuális formátumot. Beépített kezdősablon a könyvsorozat A5-ös (148 × 210 mm) és a folyóirat 150 × 240 mm-es formátuma. Saját sablon frissíthető, törölhető, illetve ellenőrzött borítóképeivel együtt `.omi-template.json` fájlként átvihető más eszközre.

A sablon lapméretet, margókat, tipográfiát, bekezdésstílusokat, kiadói szabályokat, borítót és címnegyedet tárol. Alkalmazása lecseréli a célkiadvány formátumát és borítótervét, de megőrzi a kézirat szövegét és saját metaadatait. A visszatérő kiadói és periodikaadatok csak üres mezőket töltenek ki; az ISBN, DOI és év nem válik a következő kiadvány alapértékévé. A `{{title}}`, `{{publicationYear}}`, `{{isbn}}` és hasonló helyőrzők alkalmazáskor a célkiadvány adatait kapják.

A saját sablon az adott eszközön tárolódik; az export/import viszi át másik eszközre. Az alkalmazott formátum külön pillanatképként bekerül a kiadvány `.omi` fájljába. Az eredeti sablon későbbi módosítása nem változtatja meg a korábbi kiadványokat. A HTML/PDF és IDML kiadványexport a mentett formátumot használja. A sablon nem másolja át a kézirat szövegét és egyedi tartalmi kerettörténeteit.

## A teljes borítóív szerkesztése

A **Borítók és címnegyed** részben a borító külső és belső oldala, valamint külön a szennycím, sorozati oldal, címoldal és impresszum szerkeszthető. A borító egyetlen fizikai ív: kívül hátlap/gerinc/előlap, belül belső előlap/kötési terület/belső hátlap. Szélessége két vágott lapszélesség és a gerinc összege. A keretek közös koordinátákat és rétegsorrendet használnak, átnyúlhatnak a hajtásvonalakon. A segédvonalak nem kerülnek az exportba.

Szöveg- és képkeret helyezhető el, mozgatható, méretezhető és forgatható; alakja, kitöltése, körvonala és rétege külön állítható. A keretben lévő kép kivágása, eltolása, mérete és forgatása független a kerettől. Feltöltés, beillesztés és fájlrátétel is használható. A mértékegység mm, pica vagy DTP-pont lehet; váltása megőrzi a fizikai méretet, a betűméret továbbra is pontban szerepel.

A **Gerinc és papír** számítása: `felfelé kerekített(belívoldalak / 2) × papírvastagság + kötési ráhagyás`. Az oldalszám származhat az élő tördelésből és a bekapcsolt címnegyedből, vagy megadható kézzel. A borítóoldalak nem számítanak bele. Gyártói papírbeállítások, egyedi papíradatok és kézi gerincszélesség is választható. A becsült értéket a nyomdával egyeztetni kell; kifutó, fülek és ívkilövés nem része ennek a munkafolyamatnak.

A bekapcsolt borítóoldalak teljes ívként kerülnek a HTML/PDF-be, a címnegyed a vágott lapméretet használja. Nyomtatás előtt ellenőrizd a létrejött PDF-et és a betűkészleteket.

## Dinamikus adatmezők (shortcode-ok) a címnegyedben

Nyisd meg a **Szerkesztő → Munkaterület-váltó → Kiadványszerkesztés → Borítók és címnegyed** panelt. Válassz oldalt vagy szövegkeretet, helyezd el a kurzort, majd válaszd az **Adatmező beszúrása** menüt. A kódot kézzel is beírhatod. Egy kódon belül ne válts formázást. Az **Adatmezők előnézete** a behelyettesített adatokat mutatja. Kikapcsolásával a kódok szerkeszthetők.

| Shortcode | Tartalom |
| --- | --- |
| `[omi:imprint]` | Impresszum: kolofon vagy kiadó/cím/kapcsolattartó, copyright és elérhető azonosítók |
| `[omi:editorial-board]` | Nyilvános natív szerkesztőbizottság, szerepkörönként |
| `[omi:authors]` | A kiadvány szerzői |
| `[omi:contents]` | Tartalomjegyzék: tanulmányok szerzői és címei |
| `[omi:journal]` | Folyóirat vagy sorozat neve |
| `[omi:publisher]` | Kiadó |
| `[omi:address]` | Postacím vagy kiadási hely |
| `[omi:contact]` | Kapcsolattartó neve |
| `[omi:title]` | Kiadvány címe |
| `[omi:volume]` | Évfolyam vagy kötet |
| `[omi:number]` | Lapszám |
| `[omi:year]` | Kiadás éve |
| `[omi:issn]` | Nyomtatott ISSN |
| `[omi:eissn]` | Elektronikus ISSN |
| `[omi:isbn]` | ISBN |
| `[omi:doi]` | DOI |

```text
IMPRESSZUM
[omi:imprint]

Szerkesztőbizottság
[omi:editorial-board]

[omi:journal] [omi:volume]/[omi:number] ([omi:year])
```

Mentsd a formátumot kiadványsablonként. A korábbi, alkalmazáskor feloldódó dupla kapcsos helyőrzőkkel ellentétben a shortcode-ok a mentett szövegben maradnak, és az aktuális dokumentum adataira oldódnak fel az előnézetben és a HTML/PDF-kimenetben. Az impresszum és a natív szerkesztőbizottság importált OJS-pillanatképből származik. Már importált lapszámot nyisson meg újra az OJS-ből, és válassza az **Impresszum és szerkesztőbizottság frissítése** műveletet: a kézirat szövege és tördelése változatlan marad. Egyedi impresszum- vagy szerkesztőbizottsági pluginhoz külön illesztés kellhet. A személyes fiókok privát e-mail-címei nem jelennek meg.

Hiányzó vagy ismeretlen adatnál a kód látható marad, és exportálási hibajelzés keletkezik. A tartalomjegyzék szerzőket és címeket tartalmaz, oldalszámokat még nem. Ellenőrizd a végleges PDF-et, különösen a szövegkeretek túlcsordulását. Az IDML, DOCX és ODT shortcode-feloldása még nem igazolt. A teljes lista a Stúdió Súgójában és a címnegyedszerkesztő helyi súgójában is elérhető.

### Többnyelvű címnegyed

Az adatmező nyelve a kezelőfelület nyelvétől függetlenül választható. Ugyanazon az oldalon használható a `[omi:journal:hu]`, `[omi:journal:en]`, `[omi:editorial-board:hu]` és `[omi:editorial-board:en]`. A nyelvi utótag elsőbbséget élvez a szövegkeret nyelvével szemben, ennek hiányában a dokumentum nyelve érvényes. A `hu_HU` és `en_US` OJS-jelölések is felismerhetők. A hiányzó nyelvi mezőket a rendszer nem fordítja le automatikusan és nem helyettesíti más nyelvű adattal; töltse ki az OJS-ben, majd frissítse az importált pillanatképet. Az azonosítók és a szerzők rögzített nevei közösek; a szerkesztőségi nyilvános névváltozatok használhatók, ha rendelkezésre állnak. Ellenőrizze az OJS-adatokat és a végleges PDF-et.

## Tördelt fájlok átadása az OJS-nek

Meglévő, még nem publikált, **OJS Production** szakaszban lévő beküldéshez személyes szerkesztői hozzáférés és az [OJS-bővítmény](/docs/integrations/ojs-plugin) szükséges. Ellenőrizd a célt, válassz HTML-t és/vagy egy PDF-változatot, készítsd elő a kiválasztott kimeneteket és nézd át őket. Ezután erősítsd meg a pontos fájlokat és célt.

Teljes tervezett lapszám átadásakor külön válaszd ki a lapszámot és a nyelvet. A Studio Integration 1.14.0-tól PDF-et (legfeljebb 32 MiB) vagy HTML-t fogad. Az 1.15.0-s verzióval a cikk JATS-fájljával együtt a képek is átadhatók, ha a fogadó rendszer jelzi a képtámogatást. Ellenőrizd minden kép visszaigazolását. A közzétételt külön indítsd el az OJS-ben.

Körülvágáskor és az SVG-görbék, rétegek, maszkok vagy színátmenetek szerkesztésekor őrizd meg a szerkeszthető eredetit. Az OJS 1.16.0-s és az [OMP 1.9.0-s bővítményével](/docs/integrations/omp-plugin) ellenőrizd az `omi-svg-static/1` profil támogatását. Ha a cél csak raszteres képet fogad, nézd át a PNG-másolatot. Az OMP-ben a JATS-korrektúra önálló tanulmányhoz vagy fejezethez tartozik. Teljes kötethez használj PDF-et vagy EPUB-ot.

A szöveg, stílus vagy kiválasztott szerver módosítása érvényteleníti az előkészítést. Az OJS saját jogosultságait és munkafolyamat-állapotát ellenőrzi. Minden fájl külön visszaigazolást kap: részleges siker esetén ellenőrizd az OJS-t, és csak a hiányzó fájlt készítsd elő újra. Az átadás nem publikálja a cikket. A munkafolyamat irányítása az OJS-nél marad; ez a funkció nem jelent azonos OMP-támogatást.

A Stúdió saját, hitelesített kiadványainál a szöveggondozás, tördelés, korrektúra és végső jóváhagyás külön szakasz. A jóváhagyás a pontos változathoz és fájlhoz kötött; csere esetén érvényét veszti. Ez a munkafolyamat Preview, telepítési és elfogadási feltételekkel.

Részletek: [borítószerkesztés](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/publication-covers-title-pages.md), [sablonok](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/publication-templates.md), [OJS-átadás](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/ojs-live-publication.md).

Kapcsolódó útmutatók: [jegyzetek és formázás](/docs/studio/notes-and-formatting), [kutatási projektek](/docs/studio/research-projects).

## November 25-i interoperabilitási fejlesztés

A támogatott Word-képgeometria és képkivágás, a natív OMML-képletek, szemantikus REF mezők és lektorálási annotációk regressziós ellenőrzése bővült. Import és export után ellenőrizze a tördelést és a lektorálási adatokat; teljes Word-azonosságot nem állítunk. A kiadványszerkesztő a szerzői munkatérrel közös adaptív szövegprojekciós gyorsítótárat használ.

[Adaptív memóriakezelés](/docs/studio/performance-and-memory).

### Tanulmány- és oldalfüggő élőfejek

Az **Oldalstílusok és szakaszfejlécek** mezőiben használható a `[omi:article-doi]` (tanulmány DOI-ja), `[omi:article-title]` (címe), `[omi:short-article-title]` (rövid címe), `[omi:article-authors]` (szerzői) és `[omi:page-number]` (nyomtatott oldalszám). A mezők a tanulmányhoz és a belív aktuális oldalszámához kötődnek, nem a lapszám DOI-jához vagy az importált régi oldaltartományhoz. Egyértelmű élőfejhez kezdje a tanulmányokat új oldalon. A folyamatos HTML-ben nincs fizikai élőfej. A végleges PDF ellenőrzendő; ezek nem borítómezők és nem új láblécszerkesztő-funkciók.

## Monitor-ICC-próbanézet (opcionális szerverfunkció)

Nyisd meg az ellenőrzött nyomdai PDF előnézetét, majd a **Monitor-ICC-próbanézet** panelt. Importálj monitorosztályú ICC/ICM-profilt; a szerkezeti ellenőrzés nem igazolja a fizikai kalibrációt. A profil opcionálisan megjegyezhető az eszközön. Válaszd ki az oldalt, indítsd el kifejezetten a monitoros próbanézet készítését, válassz relatív vagy abszolút kolorimetrikus módot, és használd a profilbeágyazásos PNG letöltési hivatkozását. Az automatikus készítéshez rendszergazdai engedélyezés kell az API-ban és az izolált workerben, valamint egyező telepített segédprogram. Hiba esetén a normál PDF-nézet és a helyi próbaimport elérhető marad. December 3-án az üzemeltető Android Chrome-ban igazolta a relatív próbanézetet; a teljes színhelyesség és a független PDF/X-tanúsítás külön feladat.

[Stúdió — monitor-ICC-próbanézet éles környezetben](/docs/studio/updates/2026-12-03) · [Print production](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/print-production.md)
