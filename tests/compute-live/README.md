# SPEC-311 reference-provider lab

This suite starts three real Studio HTTPS services on the test host. It accepts
only synthetic input. All TLS connections go to 127.0.0.1 with separate
temporary certificates checked against the requested test names. No public
DNS, operator key, account or external deployment is involved.

## Reproduce

Use an isolated Linux test machine and a fresh checkout of
[Studio 82d41af](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/82d41af73c1a926bbbe94c3a36a5c58d708e93eb).
The runner checks the source hashes in `studio.json`. Build fresh JavaScript in
`server/dist` before running. The source checks do not attest compiled output.
Use Node 24, Python 3.12 with the proposal's `requirements.txt`, OpenSSL,
pdftotext and fonts with Hungarian glyphs. The
[Linux workflow](../../.github/workflows/spec-311-providers.yml) installs the
pinned tools and compiles the worker entry points. The TypeScript step emits
JavaScript only. It is not a full Studio build or type check.

From the OMI root, with the paths from that workflow, run

```sh
python -B tests/compute-live/run.py --studio reference-studio \
  --cli "$VIVLIOSTYLE_CLI_JS" --browser "$VIVLIOSTYLE_EXECUTABLE_BROWSER" \
  --transport unix > result.json
python -B tests/compute-live/verify.py result.json unix
```

Unix mode uses both stock private HTTPS launchers and two separate Unix socket
workers. Loss of each worker must produce 503 at admission. Run the upstream
provider tests with `OMI_RUN_VIVLIOSTYLE_SMOKE=1` too. Those cover the Studio
issuer and the cold-start boundary. Without this setting some tests are skipped.

Where Unix sockets are unavailable, explicitly select `stdio` in both commands.
The alternate launcher uses the same Studio HTTP handlers and passes HTML
to a fresh worker process over standard input. It does not test the original
socket transport, restart policy or worker-loss check. The fixed specimen always
uses the original probe executable. Both modes run Vivliostyle CLI 11.0.4,
Chromium and Poppler. There is no automatic transport fallback.

## Interpretation

- **Interoperability.** A separate Python client uses the proposal checker,
  ephemeral personal and institutional authorities and the public specimen.
  It checks discovery, admission, receipt identity, response headers, digests,
  page order, Hungarian text, job-specific markers and removal. The institutional
  authority here is synthetic. The three endpoints share one Studio implementation.
- **Load.** Each step releases 1, 4, 8 or 16 submissions per service together,
  up to 48 in the lab. Private HEAD requests happen first and reserve no slots.
  Each endpoint has one active slot. Expect one 202 per service and step.
  Other simultaneous submissions must receive 429. No automatic retries.
  `putMs` contains sorted PUT latencies. `waveMs` runs from the first PUT through
  polling, download, text checks and the post-delete check. It excludes setup
  and HEAD. A burst is not a sustained throughput or production capacity test.
- **Isolation.** Two private providers each reject an active element and an
  external image before dispatch. Both withhold a result after cancellation,
  keep the slot busy during drain, recover admission and leave no renderer
  staging directory. The private worker environment excludes provider
  configuration. This process-level check cannot establish kernel sandboxing,
  blocked network egress, storage erasure or isolation between operating-system users.

The load totals exclude four source refusals and two cancelled renders. No
PDFs, manuscript text, temporary credentials or job IDs enter the JSON report.
Evidence relates to REQ-OCI-006, 010, 018, 020, 022–031 and 039 at the observed
scope only. The offline case index and its historical results stay separate.
