---
title: "Családfák, kapcsolati hálók és hordozható kutatási projektek"
sidebar_label: "Családfák, kapcsolati hálók és hordozható kutatási projektek"
description: "GraphML-hálózat importálása Androidon · GEDCOM, GEXF, GraphML, SVG"
---

# Családfák, kapcsolati hálók és hordozható kutatási projektek

A kutatási modulok beállításainál kapcsold be a **Családfa** és/vagy **Kapcsolati hálók** modult. Közös kiválasztott projektet használnak: személyek, intézmények, helyek, események, kapcsolatok, források és jegyzetek szerkeszthetők. A generációs és hálózati ábrákon mozgatás, nagyítás, fókuszálás, SVG- és kapcsolati CSV-export érhető el.

## Import és forrásmegőrzés

A GEDCOM 5.5, 5.5.1 és 7 alaprekordjai importálhatók, előnézettel és külön hozzáadás/csere lehetőséggel. Megmarad a történeti dátummegfogalmazás, az örökbefogadó/nevelő kapcsolat és a vitatott állítás megkülönböztetése. A nem támogatott média és egyedi szerkezet az eredeti forrásban marad meg; GEDCOM-export nincs. A forrásprogramból Unicode-kódolású export ajánlott.

A hálózatokhoz GEXF 1.2/1.3 és GraphML is importálható. Nézd át az előnézetet és a nem támogatott mezők jelzéseit; egy másik hálózatelemző minden tulajdonságának megőrzése nem feltételezhető.

## GraphML-hálózat importálása Androidon {/* #android-graphml */}

1. Mentsd a [mintahálózatot](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/caa790b39a5e3edeaca70264e9ad0abcab340590/tests/fixtures/gephi-917-mixed.graphml) a Letöltések mappába. Nyisd meg a **Kapcsolati hálók** modult egy üres projektben.
2. A **GEDCOM / JSON importálása** részen érintsd meg a fájlmezőt. Az Android fájlválasztójában jelöld ki a `.graphml` fájlt.
3. Nézd át a figyelmeztetéseket és az előnézetet. A mintában **3 csomópont és 4 kapcsolat** van. Válaszd a **Hozzáadás a projekthez** lehetőséget, majd keresd meg **Sárospatakot**. A projekt cseréje felülírja a korábbi hálózatot.

## Hordozható projekt és szinkronizálás

A hordozható kutatási projektfájl mentésével és megnyitásával az egész szerkeszthető adathalmaz átvihető. A fájl az **OMI-SPEC-360 0.3.0** tervezetben leírt **0.1.0** projektformátumot használja. A projektazonosság és a projekthez tartozó helyi adatok elkülönülnek a kézirattól. A régi gráf-JSON előnézet után importálható.

A helyi ellenőrzéshez az exportpanelen válassza az **Aktuális ellenőrzési forrás mentése** műveletet. A titkosítatlan `PRIVATE-current-source.json` a kihagyott adatokat is tartalmazza. A nyilvános fájloktól elkülönítve tárolja. Mentése nem ad közzétételi engedélyt.

**Csak a sorrend változott?** Ugyanannak a futtatásnak a táblázatánál vagy diagramjánál válassza a **Mentett export ellenőrzése** lehetőséget. Adja meg az eredeti nyilvános fájlt és a privát ellenőrzési bizonyítékot. A forráslenyomat egyezését hagyja kikapcsolva, majd kattintson az **Összevetés az aktuális projekttel** gombra. Ha minden kijelölt sor ugyanannyiszor szerepel, mint korábban, a Stúdió külön jelzi az átrendezést. A részleteket lenyitva láthatja az érintett cellákat. Közlés előtt nézze át újra az ábrát, mert például a pontok sorrendje megváltoztathatja a vonaldiagram alakját.

A **Projekt felhőfájlja** szinkronizált mappában vagy az operációs rendszer fájlszolgáltatójánál lévő projektfájlt kapcsol össze. Mindegyik eszközön ugyanazt a fájlt nyisd meg. A megnyitott modul rövid késleltetéssel ment, és rendszeresen ellenőrzi a külső változásokat; a szolgáltató továbbítása késhet. Ha mindkét példány módosult, az automatikus írás megáll, és választani kell a megtartandó változatról. Az egyidejű szerkesztést kerüld, mert ez a fájlkapcsolat nem végez atomi szolgáltatói verzióellenőrzést. Ez külön működik az OAuth-alapú kéziratmentéstől és a közös szerveradatbázistól.

Az **Ábra beszúrása a kéziratba** megmutatja a pontos SVG-képet és a szerkeszthető forrásjavaslatot. Beszúrás előtt erősítsd meg a forrást, vagy jelöld saját kutatási adatnak. Alapesetben a kéziratba egy SVG-kép kerül a jóváhagyott forrásmegjelöléssel. Ha szerkeszthető hálózatot ágyazol be, az `.omi` fájlba bekerül a teljes hálózat, a jegyzetek, az eredeti importfájlok és a nézetben elrejtett adatok is. Jóváhagyás előtt nézd át ezeket. Ha a címzettnek csak az ábrára van szüksége, maradj az SVG-képnél.

További részletek: [kutatási modulok](/docs/studio/research-modules), [forrásútmutató](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/genealogy-networks.md), [kutatásiprojekt-modell](/docs/specifications/research-project-model).
