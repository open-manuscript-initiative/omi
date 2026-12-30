---
title: OJS/OMP 3.5 support — 2026-12-10
sidebar_label: OJS/OMP support and acceptance
---

# OJS/OMP support and release evidence — 2026-12-10

## Support decision

| Publishing system | Versions | Studio tier | Required acceptance |
| --- | --- | --- | --- |
| OJS | 3.5.0-4, 3.5.0-5, 3.5.0-6, 3.5.0-7 | Stable acceptance scope | Four version-specific E02 jobs/archives and four manual gates. |
| OMP | 3.5.0-4, 3.5.0-5, 3.5.0-6, 3.5.0-7 | Preview | All four E02 regression jobs/archives are mandatory; this does not promise Stable OMP feature coverage. |

This explicitly refines ADR-010 and ADR-019. A Preview feature is not generally release-blocking, but the declared eight-target PKP regression matrix is a required release contract. Missing, failed, skipped, cancelled, stale or foreign-SHA evidence for any declared target blocks E02. Privacy, security and data-loss defects remain blocking for every tier. Existing checks are retained without `continue-on-error`.

The connector discovers capabilities and uses existing signed application protocols. Installed plugin version, server-advertised capability and user/assignment permissions determine executable functions; a supported version alone grants no access. OJS/OMP remain authoritative for their workflow, decisions, review completion and private files. No OMI schema/container, API-v1, credential or database contract changes.

## Manual acceptance

The current v1 receipt requires exactly **15** manual gates, including `ojs-3.5.0-4`, `ojs-3.5.0-5`, `ojs-3.5.0-6` and `ojs-3.5.0-7`. All start pending. Each OJS acceptance requires the selected source SHA, an actual observation timestamp and a redacted HTTPS evidence reference; record the external plugin SHA and exercised scopes in that evidence. Automated green jobs do not provide owner attestations.

Historical 13- and 14-gate receipts keep their original bytes, subject, timestamps and hashes. They remain historical evidence for the earlier scope and cannot approve the expanded matrix. Generate a fresh draft for the real candidate/artifacts; do not copy approvals or invent a PASS. This support reconciliation is neither an RC approval nor a production PKP upgrade.

## Source and CI evidence

Studio reads each chapter’s author order from OMP when importing or appending chapters. This follows the chapter-specific sequencing fixed in OMP #10570. The OJS and OMP connectors test installation and upgrade on 3.5.0-7 with PHP 8.3 and 8.4. The Studio matrix runs both 3.5.0-7 applications using the official PKP images.

Release notes: [OJS 3.5.0-7](https://github.com/pkp/ojs/blob/3_5_0-7/docs/release-notes/README-3.5.0) · [OMP 3.5.0-7](https://github.com/pkp/omp/blob/3_5_0-7/docs/release-notes/README-3.5.0)

Test runs: [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/48530483929) · [OJS](https://github.com/open-manuscript-initiative/omi-ojs-plugin/actions/runs/48528931241) · [OMP](https://github.com/open-manuscript-initiative/omi-omp-plugin/actions/runs/48528946849)

Studio #877, OJS-plugin #34, OMP-plugin #26 and OMI #190 introduced the -6 compatibility extension. On 2026-11-07, the [Studio six-target workflow](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/42344206487), [OJS plugin installation matrix](https://github.com/open-manuscript-initiative/omi-ojs-plugin/actions/runs/42344311652) and [OMP plugin installation matrix](https://github.com/open-manuscript-initiative/omi-omp-plugin/actions/runs/42344357858) succeeded for their own commits. These are historical inputs, not evidence for a later repair commit, a deployed server or a published plugin archive.

OJS -6 uses its official image. The OMP -6 application uses exact official source `9e2a7fd0054ca73e5f5a04c40fdcf9da2545dc6c`, recursive submodules and locked Composer dependencies on the official -5 PHP/Apache runtime while the -6 Docker tag is unavailable. CI checks the actual application version; the runtime image is not advertised as an official OMP -6 image. Existing plugin download versions are unchanged; compatibility CI does not create a new release archive.

## Architecture reconciliation

[Studio ADR-033](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-033-pkp-support-and-release-evidence.md) records alternatives, consequences and review conditions. The Target Architecture, Gap Analysis, Refactoring and PR Plan, ADR Register and Executive Summary use this support/evidence policy. C06–C09 and D08 retain connector/capability work; E02–E05 require the full automated matrix plus the fresh 15-gate receipt before promotion. The original 54 planned units are not renumbered or marked complete by this update. Revisit on a version/tier change or a new acceptance/distribution requirement.

[Studio implementation PR #878](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/878).

## Gallery packages and connector trust — 2026-12-30

[OJS #70](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/60829584b9f5ae917e46a0a0edc3ee78930e15a7) (source `1.16.1.0`) and [OMP #45](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/2f648e9927f45171323bd04dabb8d6beea893b78) (source `1.9.1.0`) require HTTPS for Studio base URLs, except HTTP on localhost, 127.0.0.1 and `[::1]`; valid path prefixes remain supported, embedded credentials, query, fragment and backslashes are rejected. An invalid existing URL blocks launch. New shared secrets require at least 32 bytes; blank input preserves an existing nonempty secret, including legacy weak values, and neither stored nor rejected submitted secrets are rendered. Rotate legacy weak secrets explicitly in coordination with Studio. Native settings writes retain PKP administrator authorization and POST handling. The package builders verify actual gallery ZIP/tar archives and SHA-256/MD5 checksums, exclude test/development files and exercise upgrades from checksum-pinned published artifacts; OJS release tags must point at the checked-out commit and existing assets are not overwritten. The signed launch, capabilities and editorial/private-file authority remain unchanged. Exact-source CI and compatibility runs are green; publication, Gallery approval and live upgrade acceptance remain separate. OJS stays Stable in the declared scope, OMP Preview; all eight matrix targets and 15 manual gates remain required.

CI: [OJS](https://github.com/open-manuscript-initiative/omi-ojs-plugin/actions/runs/52573978993) · [OJS PKP](https://github.com/open-manuscript-initiative/omi-ojs-plugin/actions/runs/52573979007) · [OMP](https://github.com/open-manuscript-initiative/omi-omp-plugin/actions/runs/52574054091) · [OMP PKP](https://github.com/open-manuscript-initiative/omi-omp-plugin/actions/runs/52574053962).
