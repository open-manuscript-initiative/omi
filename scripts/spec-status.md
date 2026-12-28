# Per-specification public status

The canonical English registry is the inventory. Every active SPEC appears in
the registry page, implementation matrix and its own canonical document in
every website locale. No localized copy owns status metadata. The component
has English, Hungarian and German wording; other locales use English.

The website build runs the bounded mapped Node reference suites once per build
and uploads one snapshot to all locale shards. The default locale publishes
`/evidence/current-spec-status.json`. Local `npm run build` generates its own
snapshot; `npm start` without a snapshot clearly reports tests as not run.

The snapshot records the exact OMI commit, spec version and source SHA-256,
runner UTC timestamp and CI run ID. It distinguishes pass, fail, skipped/todo,
cancelled, missing/error and unmapped. Shared suites are labelled and not added
together as global coverage. For new suites, edit `spec-status-suites.mjs`: map a
test file only when it directly exercises that model or a named shared profile.

Implementation evidence is a separate projection of accepted readiness,
reconciliation, Studio-core, compute loopback and role-scoped reports in
`static/evidence`. Related-only reviews, test counts and impact matches cannot
promote a model. Historical versions and source mismatches stay visible;
version-only records do not imply matching source bytes. Case observations may
use reference code plus selected Studio code, not necessarily the complete
Studio application. No aggregate percentage or certification is inferred.

The Studio specification sync already checks Studio main every 30 minutes and
proposes an update when changes are identified. Its accepted cursor and latest
interval review candidates are displayed. Accepted evidence changes and OMI
main pushes rebuild and publish the site using its existing deployment gates.
The last published results cannot assert anything about a newer unreviewed
Studio commit. Follow the workflow link for runs newer than the deployed
snapshot (including failures that prevent publishing). The sync still requires
maintainer review and merge; no lifecycle or normative changes happen here.

Run locally:

```sh
npm ci
npm run test:spec-status
node scripts/build-spec-status.mjs .generated/spec-status.json --execute
OMI_SPEC_STATUS_REPORT=.generated/spec-status.json node scripts/build-locales.mjs en hu de
```

All mapped test counts are bounded reference-suite results. Independent
application interoperability, production execution and complete normative
coverage still need separate, role- and version-scoped evidence.

## Live Studio observations and automated technical publication

The homepage links the standards, Studio, implementation matrix and
integration architecture. The live Studio column is intentionally separate
from the accepted implementation evidence and OMI reference-suite counts.

Studio's `omi-spec-observations.yml` runs one explicitly named bounded suite
per active SPEC. Each command runs real Studio tests and produces a dated,
commit-pinned counts artifact. In the public Actions API the step conclusion
is the directly available suite verdict: success means every reported test
passed; non-success may indicate an actual test failure, an incomplete suite
or an execution/setup problem. Individual counts are in the linked CI
artifact, not reconstructed from the step result. A new suite mapping needs
review; new/unmapped specifications remain unverified.

The OMI `studio-ci-status.yml` polls the public main-branch runs twice an hour
(and can be dispatched immediately by Studio using its existing optional
dispatch token). It accepts only the canonical repository's push/manual main
runs, pins the run attempt and main commit, and compares an earlier completed
revision only if the workflow-file identity and suite scope agree. Pending
or absent current evidence never becomes a pass from an older revision.
Comparison does not prove a cause or full conformance.

That workflow publishes only the untracked
`/evidence/studio-ci-status.json` via the existing pinned Plesk SSH identity.
It validates, atomically replaces and publicly verifies the feed under the
same deployment lock as full site releases. It neither writes Git refs nor
changes the Docusaurus managed-file manifest. Failed collection or verification
preserves the prior feed; the frontend explicitly marks unavailable or stale
(90 minutes) data. No browser token is used. The existing accepted
Studio–SPEC synchronization still requires maintainer PR review and merge,
and normative specification content, versions and lifecycle stay unchanged.

Website builds also optionally read the previous deployed reference snapshot
and compare matching source fingerprints and named suites. This reports
status and count changes with the prior OMI commit; it is not a claim that
test code or coverage itself is unchanged. Earlier invalid, missing, or
unexecuted results and different source versions remain uncomparable.

## SPEC-350 and SPEC-360 publication exchange

The live Studio feed carries an optional `publicationExchange` with
`current` and `previous` observations. The main-branch run selection and
attempt-specific jobs API are the same as for the local Studio suites.
Only one job named `SPEC-350/360 publication exchange v1 @ <40-hex OMI SHA>`
can supply a result. Its head, run and attempt must match. A pass requires
both job success and the successful `Verify 63 synthetic publication checks`
step. An incomplete job, missing step or different revision cannot silently
reuse a previous pass. Changes to this contract require a new profile name.

The website links the exact run and both commits. It flags a different
website build, and reports unavailable or stale feeds separately. The
Studio job retains its case report for 30 days. The exchange is scoped
implementation evidence for REQ-PRJ-021/022 using the reporting principles
of REQ-CON-013–017 and 025. It does not update the accepted editorial
cursor, certify conformance or change a Draft. The reciprocal OMI job
is reported in Core model review and does not replace the Studio result.

### Evidence for a selected-row comparison

The experimental `row-order-v1` observation concerns one SPEC-360 operation.
It compares Studio's local source-impact check with the OMI reader using
synthetic result tables and charts (resource schema version 1). The ten
cases in `tests/project-publication/row-order-v1.json` start from the named
Studio pairs, exchange the two rows' values, then apply zero-based edits
including the header at row zero. The chart type may also change.

The collector binds `Compare selected row order with OMI v1` to the Studio commit, workflow run,
attempt, job and OMI revision of the publication exchange. A pass requires
the baseline exchange and the distinct v1 step to succeed. The optional\n`rowOrderV1` field is absent from legacy observations. A prior run,
missing step or skipped comparison supplies no pass. The website presents
this observation separately so a successful baseline cannot stand in for
it. This is partial self-assessment under REQ-CON-025 and 039–041. It does
not establish full requirement coverage, independent certification, author
consent or the behaviour of a particular device.

## Studio 1.0.0 release evidence

The [2026-12-28 review](../static/evidence/studio-spec-reconciliation-2026-12-28.json)
records the stable tag separately from the moving Studio CI feed. Each
`models[].suite` is the unmodified JSON result from the corresponding
`studio-spec-observations-1` file in [run 52279513833](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52279513833).
The step names in the tagged workflow map each SPEC to the comma-separated
test filenames. The downloaded ZIP digests are recorded before extraction.
The `requirements` arrays are editorial links to selected behaviour. A suite
result never assigns a verdict to each listed requirement.

The other ZIP, `publication-exchange-1`, supplies
`publicationExchange.report` for the two revisions recorded in that report.
The separate row-order verdict comes from the named workflow step. Neither
is part of the 389 Studio tests. The dated reviews from December 14 and 20
keep their original scopes.

To check the bindings against a Studio clone with the historical commits,
run `node scripts/validate-studio-spec-reconciliation.mjs ../open-manuscript-studio`.
To reproduce the test counts after artifact expiry, check out Studio
`v1.0.0` and run the preparation and observation steps in
`.github/workflows/omi-spec-observations.yml` with `GITHUB_SHA` set to the
tagged commit. Compare each file in `.generated/spec-observations/` with
its stored suite. For the exchange, use the OMI revision in the report.
