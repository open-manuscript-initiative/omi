---
id: rendering-publication-profile-model
title: OMI-SPEC-240 — Renderelési és publikációs profilmodell
sidebar_label: Renderelés és publikációs profilok
sidebar_position: 17
---

# OMI-SPEC-240 — Renderelési és publikációs profilmodell

**0.4.0 Draft — 2026. december 14.**

Tájékoztató magyar összefoglaló; a [teljes angol specifikáció](https://openmanuscript.org/docs/specifications/rendering-publication-profile-model/) az irányadó.

A kiadói profil, az újrafelhasználható stílus, a célformátum és a kanonikus kézirat különálló. Az öröklés és a felülírás sorrendje determinisztikus; az explicit törlés, a nulla és a hiányzó érték különböző. A tipográfia, oldalpárok, tükrözött margók, kezdőoldal-paritás, élőfej, oldalszám és lábjegyzet-folytatás prezentációs szabályok, nem kéziratmódosítások.

A [gépi séma](https://openmanuscript.org/schemas/omi-rendering-profile-0.1.schema.json) és [helyi referencia-ellenőrző](https://openmanuscript.org/tools/rendering-profile-review-0.1.mjs) vizsgálja a stílusöröklést, a célfüggő szabályokat, a betűforrások hivatkozásait, a vágott méretet, kifutót, margókat, ICC-profilokat, direkt színeket, nyomdai jeleket, raszterezési és rácsozási szándékot. A nyomdai képességek független deklarációja nélkül nincs igazolt készültség. A PDF/X és PDF/A megnevezés csak igényelt szabványprofil; a tényleges PDF ellenőrzése külön feladat.

Az ellenőrző nem renderel PDF-et, nem végzi el a tördelést vagy színkonverziót, nem hitelesíti az ICC- és fontállományok bájtjait, és nem garantál nyomdai megfelelést. A teljes tulajdonságszótár, oldalszakaszok, komplex táblázatok, tipográfiai motor, Studio-integráció és független interoperabilitás további fejlesztést igényel. Draft státusz változatlan.

## A kész nyomdai PDF ellenőrzése

A referenciaellenőrző a nyomdai profil és a kész PDF alapján minden oldalon megméri a vágott szélességet és magasságot, a négyoldali kifutót és a kifutón túli helyet. Figyelembe veszi az oldal elforgatását és a PDF koordinátaegységét. Az eltérést az oldalszámmal, az elvárt és a mért értékkel adja meg. A tűrés méretenként 0,05 mm.

A [kétoldalas A5-ös próbanyomat](https://openmanuscript.org/examples/omi-spec-240/page-box-review/a5-proof.pdf) a [hozzá tartozó profillal](https://openmanuscript.org/examples/omi-spec-240/page-box-review/a5-profile.json) ellenőrizhető. Mindkét oldal vágott mérete 148 × 210 mm, minden élen 3 mm a kifutó és további 5 mm a papír széléig mért távolság. A jelentés mindkét fájl SHA-256-ellenőrzőösszegét tartalmazza. Hiányzó oldalhatárnál az eredmény bizonytalan. A nyomtatott jelek, a szövegtükör és a PDF/X-megfelelőség külön vizsgálatot igényelnek.

## Látható vágójelek a próbanyomaton

A vágójel-ellenőrző minden saroknál két vonalat keres. Ellenőrzi, hogy a vágott él folytatásában állnak-e, a kifutón kívül kezdődnek-e, és a beállított hosszon láthatók-e. A jelentés oldalszám, sarok és irány szerint megnevezi a hibás vonalat. Ha egy sötét folt eltakarja a jelet, a mérés eredménye bizonytalan.

A [kétoldalas A5-ös mintát](https://openmanuscript.org/examples/omi-spec-240/crop-mark-review/a5-crop-proof.pdf) a Stúdió RC8 nyomdai előkészítője állította elő. A 3 mm-es kifutótól 1,1 mm távolságra kezdődnek a 4,2 mm hosszú vágójelek. A [mérési profil](https://openmanuscript.org/examples/omi-spec-240/crop-mark-review/a5-crop-profile.json) és a PDF együtt ellenőrizhető. A parancs utolsó két argumentuma a hézag és a vonalhossz mikrométerben.

```sh
node scripts/review-pdf-crop-marks.mjs \
  static/examples/omi-spec-240/crop-mark-review/a5-crop-profile.json \
  static/examples/omi-spec-240/crop-mark-review/a5-crop-proof.pdf 1100 4200
```

A méréshez a Poppler `pdftoppm` programja szükséges. A jelentés mindkét bemenet ellenőrzőösszegét és a raszterizáló verzióját is rögzíti. A mintán mind a 16 vonal egyezett. A színkivonatok és a PDF/X-megfelelőség vizsgálata külön feladat.

## Illesztőjelek a próbanyomat négy oldalélén

Az ellenőrző oldalanként négy illesztőjelet keres, a vágott élek felezővonalában, a kifutón kívül. Minden jelnél megvizsgálja a 6 mm átmérőjű kört és a két egymásra merőleges átmérőt. A jelentés oldalszám és él szerint azonosítja az eltérést. Ha tömör festékfolt takarja a vizsgált területet, az eredmény bizonytalan. A mérés az összetett nyomatképre vonatkozik. Az egyes színkivonatok festékfedettsége külön vizsgálatot igényel.

A Stúdió RC8-cal készült [kétoldalas A5-ös mintán](https://openmanuscript.org/examples/omi-spec-240/registration-mark-review/a5-registration-proof.pdf) a kör széle 1,1 mm-re van a kifutótól. A [mérési profil](https://openmanuscript.org/examples/omi-spec-240/registration-mark-review/a5-registration-profile.json) mindkét oldalra illesztőjeleket ír elő. Az utolsó argumentum a hézag mikrométerben.

```sh
node scripts/review-pdf-registration-marks.mjs \
  static/examples/omi-spec-240/registration-mark-review/a5-registration-profile.json \
  static/examples/omi-spec-240/registration-mark-review/a5-registration-proof.pdf 1100
```

## Az oldalpárok tükrözött margóinak mérése

A próbanyomaton vékony keret jelöli a szövegtükör határát. Az ellenőrző megméri a keret külső széle és a négy vágott él közötti távolságot. Figyelembe veszi a kötés irányát és a kezdőoldal paritását. A jelentés oldalszám és él szerint megadja az előírt és a mért margót. A tűrés 0,20 mm.

A [szerkeszthető Writer-minta](https://openmanuscript.org/examples/omi-spec-240/facing-margin-review/a5-facing-proof.fodt) három A5-ös oldalán a bal margó 26, 16, majd ismét 26 mm. A [próbanyomat PDF-je](https://openmanuscript.org/examples/omi-spec-240/facing-margin-review/a5-facing-proof.pdf) és a [nyomdai profil](https://openmanuscript.org/examples/omi-spec-240/facing-margin-review/a5-facing-profile.json) együtt ellenőrizhető. A profil bal kötést és páratlan kezdőoldalt ír elő. A belső margó 26 mm, a külső 16 mm, a felső 20 mm, az alsó 24 mm.

```sh
node scripts/review-pdf-facing-margins.mjs \
  static/examples/omi-spec-240/facing-margin-review/a5-facing-profile.json \
  static/examples/omi-spec-240/facing-margin-review/a5-facing-proof.pdf
```

A méréshez legalább két oldal kell, a belső és a külső margó különbségének pedig meg kell haladnia a 0,40 mm-t. Üres oldalon vagy megszakadt keretnél az adott oldal eredménye bizonytalan. A módszer a keretezett próbanyomat ellenőrzésére szolgál. Egy tetszőleges folyóiratoldal szövegsoraiból önmagukban nem határozhatók meg a beállított margók.

## A látható DOI és a PDF-link ellenőrzése (tájékoztató)

A [PDF DOI-ellenőrző](https://openmanuscript.org/docs/specifications/rendering-publication-profile-model/#pdf-doi-review) külön hasonlítja a kinyerhető DOI-sort és az adott oldalon szereplő HTTPS-linket a várt értékhez. A tervben a PDF-néző egytől számozott oldala szerepel, nem a nyomtatott oldalszám. Próbáljunk legalább két különböző DOI-jú cikket, egy DOI nélküli nyitóoldalt, valamint lapszám- és kivágott cikk-PDF-et is. A mérés nem olvassa a szkennelt szöveget, nem ellenőrzi a DOI feloldását vagy a link és a felirat helyének egyezését, és nem igazol nyomdai megfelelőséget.

A [szolgáltatói környezeti nyugta](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/pdf-environment.md) ettől független bizonyíték. A megadott betűkészlet nem igazolja a konkrét betűjelek használatát, a tördelési azonosságot vagy a PDF/X-szabvány szerinti megfelelést.

A 0.4.0-s Draft új követelményei: `REQ-RPP-251` (a látható azonosító és linkje egy forrásból származzon, és ne öröklődjön másik cikkre) és `REQ-RPP-252` (a felirat és a link külön ellenőrzése a pontos kimenethez és PDF-oldalhoz kötve). A normatív szöveg az angol változatban található.
