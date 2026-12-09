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

Az integrációs teszt elkülönített OJS és OMP 3.5.0-6 telepítésen ismétli meg ugyanannak a nyomdai PDF-nek az átadását az első nyugta elvesztése után. Az OMP-teszt a nyugták összevetése után közvetlenül a monográfia adatait is lekérdezi. Egyetlen digitális kiadványformátumot és hozzá egyetlen, a teljes kötethez tartozó próbafájlt vár, a nyugtában szereplő azonosítókkal. A formátum jóváhagyásra vár, és sem a formátum, sem a próbafájl nem érhető el az olvasóknak.

A referencia-ellenőrző nem renderel, nem publikál, nem végez tényleges DOI-regisztrációt vagy állománybyte-ellenőrzést. A teljes validálási jelentések ellenőrzése, az éles OJS/OMP-integráció, a tranzakciós közzététel és a független interoperabilitás további fejlesztést igényel. Draft státusz változatlan.
