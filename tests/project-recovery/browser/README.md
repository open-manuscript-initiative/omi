# SPEC-360 · Browser and cloud recovery

This suite uses the same eight pinned Studio source files as the [process restart
experiment](../). It bundles the mechanics project adapter with the OMI copy of
Ajv 8.20.0. It uses a real Chromium profile and the adapter’s own load, validate,
edit and save operations. The harness supplies profile keys, browser download,
transfer and receipt checks. It does not drive the full Studio UI or authenticate
to an end user's cloud account.

## Three distinct scopes

| Scope | Cases | What is exercised |
|---|---:|---|
| Browser | 5 | Reopen a persistent profile, isolate two caller keys sharing a project ID, exhaust storage quota, refuse a corrupt entry despite a fallback and export an edited project. |
| WebDAV | 5 | Check a PUT by reading it back, disconnect the browser, update the object conditionally, reject a stale ETag with 412 and restore the remote revision while preserving the local candidate. |
| Transfer | 7 | Verify a receipt, reject truncation, same-size modification, a different project and a stale revision, then reopen in an empty profile and after a browser restart. |

The browser contacts a disposable WsgiDAV server on loopback. Only a single
synthetic object is available. The conditional requests are implemented by this
reference client. These checks do not assert equivalent behavior by the Studio
server's WebDAV connector, any hosted WebDAV service or a public cloud drive.

In GitHub Actions the sender uploads only the exported project as the transfer
artifact. A separate hosted job receives its name, byte count and SHA-256 through
job outputs. The recipient downloads that artifact without receiving any browser
profile. It compares the transfer against a revision independently constructed
from the repository fixture. The file's declared project and resource identity,
load change, graph, unknown resources and extensions must all match before save.
Both jobs upload separate SPEC-350 reports. A failed assertion fails the job.
The public example contains synthetic data only. Never supply production files.

The reports bind the Studio manifest, specification, fixture, runner and test
environment to each plan. Passing a subset of cases does not establish full
coverage. Neither transport demonstrates a remote provider's backup retention,
credential handling, direct application-to-provider transfer or power-loss safety.

## Local replay

Use Linux with Node 24, Python 3.12 and Chrome or Chromium. From the OMI root,
point `STUDIO` to a checkout of the commit in `tests/project-recovery/studio.json`.
Run in a disposable directory outside an existing browser profile.

```sh
npm ci --ignore-scripts
D=tests/project-recovery/browser
npm ci --prefix "$D" --ignore-scripts
WORK=$(mktemp -d)
python3 -m venv "$WORK/venv"
. "$WORK/venv/bin/activate"
python3 -m pip install --no-deps -r "$D/requirements.txt"
export CHROME_BIN=$(command -v google-chrome || command -v chromium)
node "$D/run.mjs" send "$STUDIO" "$WORK/out"
FILE="$WORK/out/project.json"
node "$D/run.mjs" receive "$STUDIO" "$WORK/in" "$FILE" \
  "$(sha256sum "$FILE" | cut -d' ' -f1)" "$(stat -c%s "$FILE")"
node --test tests/project-portability.test.mjs
```

Local replay uses the same file and records `local-replay`. Run the
**SPEC-360 browser and cloud recovery** workflow for the actual hosted transfer.
The temporary browser profiles and WebDAV collection are removed on exit.
The reports remain in `out/send.json` and `in/receive.json` below `WORK`.
