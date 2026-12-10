---
id: publishing-model
title: OMI-SPEC-230 — Publikációs modell
sidebar_label: Publikációs modell
sidebar_position: 16
---

# OMI-SPEC-230 — Publikációs modell

**0.3.0 Draft — 2026. december 9.**

Tájékoztató magyar összefoglaló; a [teljes angol specifikáció](https://openmanuscript.org/docs/specifications/publishing-model/) az irányadó.

A publikációs modell külön kezeli a kéziratot, a jóváhagyott forrásrevíziót, a folyóiratszám vagy monográfia rendezett komponenseit, a publikációs profilt, a renderelőt, a létrehozott állományokat, az ellenőrzést, a kiadói jóváhagyást, a közzétételt és a metaadat-depozitot. Az elfogadás nem azonos a publikálási engedéllyel; a PDF-generálás nem igazolja a PDF/X megfelelést. Az OJS/OMP átadás sikerének állítása nem igazolja a nyilvános elérhetőséget, a DOI-depozit sikerének állítása pedig nem bizonyítja a regisztrációt.

A [gépi séma](https://openmanuscript.org/schemas/omi-publication-release-0.1.schema.json) és [helyi referencia-ellenőrző](https://openmanuscript.org/tools/publication-release-review-0.1.mjs) a komponensek sorrendjét, a forrás-, profil-, renderelő- és állománykötéseket, a külön megbízható politikában előírt validálásokat, valamint a jóváhagyási és átadási bizonyítékokat ellenőrzi. A hiányzó vagy elévült ellenőrzés blokkolja a készültségi eredményt. A tervezett lapszám lehet kiadásra kész anélkül, hogy megjelent volna.

A [PDF-átadási séma](https://openmanuscript.org/schemas/omi-pkp-pdf-delivery-review-0.1.schema.json) az eredeti fájl SHA-256 lenyomatát és a beküldés előtt rögzített céladatokat veti össze a fogadó rendszer nyugtájával. Elveszett válasznál az átadás kimenetele függőben marad. Ha az ismételt kérésre az OJS vagy az OMP meglévő próbafájl használatát jelzi, ezt külön lehet rögzíteni. Két nyugta összevetésekor az OJS-ben a galéria és a fájl, az OMP-ben a kiadványformátum és a fájl azonosítójának is egyeznie kell. Eltérés esetén a szerkesztőnek ellenőriznie kell a célrendszert. A próba átvétele és a nyilvános közzététel külön szerkesztőségi lépés.

A teszt ugyanazt a PDF-fájlt azonos néven, nyomdai és interaktív változatként küldi el ugyanahhoz az OJS-cikkhez, illetve OMP-monográfiához. Mindkét első nyugta elvesztése után megismétli a két átadást. Ellenőrzi, hogy mindkét változat a saját korábbi fájlazonosítóját kapja vissza, és az egyik változat nyugtájának felhasználása a másikhoz ütközést jelez. Az OMP 3.5.0-6 tesztje a tárolt adatokat is ellenőrzi. A két digitális kiadványformátumhoz egy-egy külön próbafájl tartozik, és az olvasók számára egyik sem érhető el.

A PDF-átadási ellenőrző újraszámítja a megadott PDF bájtjainak kivonatát, de nem vizsgálja a PDF renderelési hűségét vagy a fogadó teljes adatbázisát. A natív 3.5.0-6 teszt kiegészítő bizonyíték. Nem igazol éles Studio–OJS/OMP átadást, tartós műveleti naplót, szerkesztői jóváhagyást, közzétételt vagy DOI-regisztrációt. A tervezet státusza és a Studio kötelező kiadási kapui változatlanok.
