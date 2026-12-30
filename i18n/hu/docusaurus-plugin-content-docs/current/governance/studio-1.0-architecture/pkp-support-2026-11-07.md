---
title: OJS/OMP 3.5 support — 2026-12-10
sidebar_label: OJS/OMP support and acceptance
---

# OJS/OMP-támogatás és kiadási bizonyíték — 2026-12-10

## Támogatási döntés

| Publikációs rendszer | Verziók | Studio-besorolás | Kötelező elfogadás |
| --- | --- | --- | --- |
| OJS | 3.5.0-4, 3.5.0-5, 3.5.0-6, 3.5.0-7 | Stable elfogadási kör | Négy verzióhoz kötött E02-feladat/archívum és négy kézi kapu. |
| OMP | 3.5.0-4, 3.5.0-5, 3.5.0-6, 3.5.0-7 | Preview | Mind a négy E02-regressziós feladat/archívum kötelező; ez nem jelent Stable OMP-funkcióígéretet. |

Ez az ADR-010 és ADR-019 kifejezett pontosítása. A Preview-funkció hibája általában nem kiadásblokkoló, de a nyolc célverzióból álló PKP-regressziós mátrix kötelező kiadási szerződés. Bármely előírt cél hiányzó, hibás, kihagyott, megszakított, elavult vagy idegen SHA-hoz tartozó bizonyítéka blokkolja az E02-t. Az adatvédelmi, biztonsági és adatvesztési hibák minden besorolásnál blokkolnak. A meglévő ellenőrzések megmaradnak, `continue-on-error` nélkül.

A connector képességfelderítést és a meglévő aláírt alkalmazásprotokollokat használja. A végrehajtható funkciókat a telepített bővítmény verziója, a szerver által közölt képesség és a felhasználói/megbízási jogosultság határozza meg; a támogatott verzió önmagában nem ad hozzáférést. Az OJS/OMP marad a saját munkafolyamata, döntései, lektoráláslezárása és privát fájljai authority-je. Nem változik az OMI schema/container, az API-v1, a credential- vagy adatbázis-szerződés.

## Kézi elfogadás

Az aktuális v1 receipt pontosan **15** kézi kaput követel, köztük az `ojs-3.5.0-4`, `ojs-3.5.0-5`, `ojs-3.5.0-6` és `ojs-3.5.0-7` azonosítót. Mind függő állapotból indul. Minden OJS-elfogadáshoz a kiválasztott forrás-SHA, valós megfigyelési időpont és kitakart érzékeny adatokkal közölt HTTPS-bizonyítékhivatkozás szükséges; a külső bővítmény SHA-ját és a vizsgált scope-okat a hivatkozott bizonyítékban kell rögzíteni. A zöld automatizált teszt nem helyettesíti a felelős nyilatkozatát.

A korábbi, 13 vagy 14 kapus receipt megőrzi eredeti bájtjait, tárgyát, időpontjait és hash-eit. A korábbi kör történeti bizonyítéka marad, a kibővített mátrixot nem hagyhatja jóvá. Új tervezetet kell készíteni a tényleges jelölthöz és fájlokhoz; jóváhagyást átmásolni vagy PASS-t kitalálni tilos. Ez az egyeztetés nem RC-jóváhagyás és nem éles PKP-frissítés.

## Forrás- és CI-bizonyíték

Importáláskor és fejezet hozzáfűzésekor a Stúdió az OMP-ben megadott fejezetenkénti szerzői sorrendet veszi át. Ez az OMP #10570 javításához kapcsolódik. Mindkét bővítmény telepítését és frissítését PHP 8.3-mal és 8.4-gyel is ellenőrizzük a 3.5.0-7-es verzión. A Stúdió mindkét rendszerhez a PKP hivatalos 3.5.0-7-es konténerképét használja a tesztekben.

Kiadási jegyzetek: [OJS 3.5.0-7](https://github.com/pkp/ojs/blob/3_5_0-7/docs/release-notes/README-3.5.0) · [OMP 3.5.0-7](https://github.com/pkp/omp/blob/3_5_0-7/docs/release-notes/README-3.5.0)

Teszteredmények: [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/48530483929) · [OJS](https://github.com/open-manuscript-initiative/omi-ojs-plugin/actions/runs/48528931241) · [OMP](https://github.com/open-manuscript-initiative/omi-omp-plugin/actions/runs/48528946849)

A -6 kompatibilitást a Studio #877, OJS-plugin #34, OMP-plugin #26 és OMI #190 vezette be. A 2026-11-07-én megfigyelt [hatcélos Studio-workflow](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/42344206487), [OJS-bővítmény telepítési mátrix](https://github.com/open-manuscript-initiative/omi-ojs-plugin/actions/runs/42344311652) és [OMP-bővítmény telepítési mátrix](https://github.com/open-manuscript-initiative/omi-omp-plugin/actions/runs/42344357858) saját commitján sikeres. Ezek történeti bemenetek, nem egy későbbi javítócommit, éles szerver vagy kiadott bővítményarchívum bizonyítékai.

Az OJS -6 a hivatalos image-et használja. Amíg nincs -6 OMP Docker-tag, az OMP -6 alkalmazás pontos hivatalos forrásból (`9e2a7fd0054ca73e5f5a04c40fdcf9da2545dc6c`), rekurzív submodule-okkal és zárolt Composer-függőségekkel készül, a hivatalos -5 PHP/Apache futtatókörnyezeten. A CI ellenőrzi a tényleges alkalmazásverziót; ez nem hivatalos OMP -6 image-ként kerül bemutatásra. A letölthető bővítmények verziója nem változik; a kompatibilitási CI nem hoz létre új kiadási archívumot.

## Architektúraegyeztetés

A [Studio ADR-033](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-033-pkp-support-and-release-evidence.md) rögzíti az alternatívákat, következményeket és felülvizsgálati feltételeket. A Target Architecture, Gap Analysis, Refactoring and PR Plan, ADR Register és Executive Summary ezt a támogatási és bizonyítékpolitikát követi. A C06–C09 és D08 connector-/capability-feladatai megmaradnak; az E02–E05 promóció előtt a teljes automatizált mátrixot és új, 15 kapus receiptet követeli. Az eredeti 54 tervezett egységet nem számozzuk át és nem nyilvánítjuk késznek. Verzió-, besorolás- vagy elfogadási/terjesztési követelmény változásakor új felülvizsgálat kell.

[Studio implementation PR #878](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/878).

## Gallery-csomagok és connectorbizalom — 2026. december 30.

[OJS #70](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/60829584b9f5ae917e46a0a0edc3ee78930e15a7) (`1.16.1.0` forrásverzió) és [OMP #45](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/2f648e9927f45171323bd04dabb8d6beea893b78) (`1.9.1.0` forrásverzió) HTTPS Studio alapcímet követel; HTTP csak localhost, 127.0.0.1 és `[::1]` esetén elfogadható. Érvényes útvonalprefix megengedett, beágyazott hitelesítő, query, fragment és fordított perjel nem. Hibás korábbi cím esetén az indítás tiltott. Új megosztott titok legalább 32 bájtos; üres mező megőrzi a meglévő nem üres, akár régi gyenge titkot, és sem tárolt, sem elutasított új titok nem jelenik meg az űrlapon. A gyenge korábbi titkot a Stúdióval összehangolva, kifejezetten kell rotálni. A natív beállítási írás megtartja a PKP-adminisztrátori jogosultságot és POST-kezelést. A csomagépítők a tényleges Gallery ZIP/tar archívumokat és SHA-256/MD5 ellenőrzőösszegeket vizsgálják, kizárják a fejlesztői/tesztfájlokat és rögzített ellenőrzőösszegű publikált csomagokról tesztelik a frissítést. Az OJS kiadási tagnek az épített commitra kell mutatnia, a meglévő kiadási fájlok nem írhatók felül. Az aláírt indítás, képességek és szerkesztőségi/privát fájljogosultság változatlan. A pontos forrású CI és kompatibilitási futások sikeresek; a publikálás, Gallery-jóváhagyás és élő frissítési átvétel külön bizonyíték. OJS Stable, OMP Preview marad a meghatározott körben; mind a nyolc mátrixcél és 15 kézi kapu kötelező.

CI: [OJS](https://github.com/open-manuscript-initiative/omi-ojs-plugin/actions/runs/52573978993) · [OJS PKP](https://github.com/open-manuscript-initiative/omi-ojs-plugin/actions/runs/52573979007) · [OMP](https://github.com/open-manuscript-initiative/omi-omp-plugin/actions/runs/52574054091) · [OMP PKP](https://github.com/open-manuscript-initiative/omi-omp-plugin/actions/runs/52574053962).
