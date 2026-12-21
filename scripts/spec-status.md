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
