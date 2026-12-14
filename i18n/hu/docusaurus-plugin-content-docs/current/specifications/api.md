---
id: platform-api
title: OMI-SPEC-310 — Platform API
sidebar_label: Platform API
sidebar_position: 19
---

# OMI-SPEC-310 — Platform API

**0.2.0 Draft — 2026. november 29.**

Tájékoztató magyar összefoglaló; a [teljes angol specifikáció](https://openmanuscript.org/docs/specifications/api/) az irányadó.

Az API a szemantikus objektumokat verziózott műveletekkel kezeli. A hitelesítés, jogosultság, validálás és végrehajtás külön ellenőrzés. Módosítás csak megfelelő revízió-előfeltétellel történhet; egy másik szerkesztő munkáját nem szabad csendben felülírni. Az ismételt műveletek azonosítói a felhasználó és intézményi hatókör szerint elkülönítendők. Az eltérő tartalommal újrahasznált azonosító konfliktust jelent.

A [gépi séma](https://openmanuscript.org/schemas/omi-api-operation-0.1.schema.json) és [helyi ellenőrző](https://openmanuscript.org/tools/api-operation-review-0.1.mjs) vizsgálja a pontos API- és jogosultsági kontextust, a forrásrevíziót, a kérés SHA-256 kötését és a külön megbízható műveleti napló bizonyítékát. Az azonos, korábban véglegesített művelet csak visszajátszási döntést kaphat, új végrehajtást nem. A függő vagy bizonytalan művelet külön helyreállítást igényel. A visszavont jogosultság a visszajátszást is megakadályozza.

A webhookok, események, szinkronizálás és kötegelt műveletek normatív követelményei rögzítve vannak, de a referencia-profil nem valós HTTP API, nem végez tranzakciót, hitelesítést, webhook-küldést vagy Studio/PKP-integrációt. A teljes OpenAPI leírás, tényleges szerveroldali érvényesítés és független interoperabilitás további fejlesztést igényel. Draft státusz változatlan.

## Feldolgozói műveletek (tájékoztató)

A [Studio PDF-feldolgozói protokollja](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/pdf-compute-provider.md) megvalósítási példa, nem kötelező OMI API. A bájtlenyomat, a kiválasztott feldolgozó és a megszakítás feltételei ugyanahhoz a feladathoz tartoznak. Az időtúllépés vagy a megszakítás kérése nem igazol végrehajtást, törlést vagy biztonságos újraküldést. A natív intézményi útvonal csak szimulációban ellenőrzött.
