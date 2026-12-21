# SPEC-360 · Provider recovery

The [isolated run](https://github.com/open-manuscript-initiative/omi/actions/runs/50738389166)
used Nextcloud 33.0.12.2 and Studio revision
[72bbfcc6](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/72bbfcc6ef587c8bdf710d0951b60b347145cbe6).
The eight cases cover parts of REQ-PRJ-010, 011, 026 and 027.
The [record](../../../static/evidence/project-provider-nextcloud-2026-12-21.json)
binds the SPEC-350 assessment to that test environment and source set.

## Reproduce the isolated test

Use Linux with Node 24, Docker, Bash, curl, jq and OpenSSL. Run from the OMI
checkout with the pinned Studio checkout in a sibling directory. The shell
script creates a disposable container, publishes its HTTP port only on loopback,
generates temporary credentials, and removes the container and anonymous volumes
on exit. No existing Nextcloud account or server is used.

```sh
npm ci --ignore-scripts
export STUDIO_SOURCE=../open-manuscript-studio
node --test tests/provider-evidence.test.mjs tests/project-recovery/providers/oauth.test.mjs
bash tests/project-recovery/providers/nextcloud.sh "$STUDIO_SOURCE" provider-report.json
```

The Studio WebDAV adapter writes the known mixed project and two negative
samples. A second account first sees no object under the selected name and
then stores its own version. After an actual Docker restart a new client reads
both accounts. It rejects a truncated object and a different project even if
the latter comes with a matching digest. Only verified bytes reach a new local
profile. The Studio mechanics adapter saves and reopens that profile in separate
processes. The setup checks a service restart with retained storage. It does
not simulate disk loss, a restored database backup or a production failover.

The harness loads six digest-checked cloud source files and the eight existing
mechanics sources. It supplies the execution mode instead of loading the entire
Studio server and disables OAuth refresh. The ten offline tests use real
download methods with synthetic HTTP responses. They cannot establish live
provider availability, authentication, synchronization or durability.

## Külső fiók csak olvasható vizsgálata

A **SPEC-360 provider recovery** munkafolyamat kézzel indítható a főágról.
Az alapértelmezett `isolated` beállítás elkülönített Nextcloudot indít.
Élő méréshez külön tesztfiókot használj, személyes vagy szerkesztőségi
dokumentumok nélkül.

1. Helyezd el a [próbafájlt](../../../static/examples/project-recovery/omi-spec-360-recovery.json)
   változtatás nélkül a tesztfiókban. A fájl a tár gyökeréből a
   `node tests/project-recovery/providers/run.mjs fixture` paranccsal is előállítható.
   A fájl pontosan 1127 bájt, a végén nincs sortörés.
2. Az OMI tárban a szolgáltatóhoz tartozó GitHub-környezetet korlátozd a
   `main` ágra. A hitelesítő adatokat a környezet titkaiként add meg.
   Használj rövid élettartamú, csak olvasásra jogosító hozzáférést, ahol lehetséges.
3. Az Actions felületen indítsd a munkafolyamatot a megfelelő `provider` értékkel.
   A vizsgálat csak a kijelölt objektumot tölti le. Nem kér fájllistát, nem
   frissít tokent, nem ír és nem töröl a távoli tárhelyen.

| Szolgáltató | GitHub-környezet | Szükséges titkok |
|---|---|---|
| `onedrive` | `spec-360-onedrive` | `SPEC360_ACCESS_TOKEN` és `SPEC360_OBJECT_ID` a fájl driveItem-azonosítójával |
| `dropbox` | `spec-360-dropbox` | `SPEC360_ACCESS_TOKEN` és `SPEC360_OBJECT_ID` a fájl `id:` előtagú azonosítójával |
| `google-drive` | `spec-360-google-drive` | `SPEC360_ACCESS_TOKEN` és `SPEC360_OBJECT_ID` a fájl azonosítójával |
| `nextcloud` | `spec-360-nextcloud` | `SPEC360_DAV_URL`, `SPEC360_DAV_USER` és `SPEC360_DAV_PASSWORD` az alkalmazásjelszóval |

A Nextcloud URL formája `https://cloud.example.org/remote.php/dav/files/username/`.
A fájl neve a felhasználó gyökérkönyvtárában `omi-spec-360-recovery.json`.
A többi szolgáltatáshoz a fájl azonosítóját használd, megosztási hivatkozás nélkül.

A sikeres külső mérés három ellenőrzést rögzít. A méret és az ellenőrzőösszeg
egyezik, a projekt erőforrásai sértetlenek, az új folyamat meg tudja nyitni
a mentést. Az eredmény a `spec-360-external-recovery` csomagban érhető el.
Hiányzó beállítás, olvasási hiba vagy eltérés esetén a futás sikertelen.
A kihagyott vagy sikertelen futásból nem keletkezik pozitív igazolás.
