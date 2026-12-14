# Implementation map and evidence boundary

**Proposal:** Open Compute Interface, proposed OMI-SPEC-311 reservation (Reserved / Exploratory)

**Editorial package revision:** 0.1.1; technical proposal/requirements and schema/suite contract remain 0.1.0. The reservation awaits branch/PR review and is not yet registered on main.

**Evidence date:** 2026-12-14

**Studio baseline:** `1ae90cc26017e20815b8438cc8308232bbc8cd68`

**Status:** source review and proposed requirements; not a new Studio release or
a statement that a deployed provider is certified.

This map distinguishes what the requested implementation baseline already
contains, what the proposal formalizes, and what remains future work. The
normative draft and conformance suite must be read with this boundary.

## 1. Sources and chronology

[#1391](https://github.com/open-manuscript-initiative/open-manuscript-studio/issues/1391)
is an **issue**, titled *LCC-01–13: Local-first client computing, open compute
providers and coordination-only Studio server*. It defines the program and
the provisional Open Compute Provider Interface working name. It does not
assign an OMI-SPEC identifier. The issue's mutable checklist still marks
LCC-13 open in the copy retrieved on 2026-12-14.

All five requested PRs were merged on 2026-12-13. The timestamps below are displayed in Europe/Budapest (UTC+01:00). The
original GitHub UTC timestamps are preserved in sources.json.

| PR and exact title | Merged at (Europe/Budapest) | Merge commit |
| --- | --- | --- |
| [#1482 — LCC-13a: verify local PDF jobs against the exact request and returned bytes](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1482) | 2026-12-13 17:23:54 +01:00 | [7916e2bf7ab4483e3e467c009a812168e12aceee](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7916e2bf7ab4483e3e467c009a812168e12aceee) |
| [#1483 — LCC-12e: preserve footnote navigation when exporting individual articles](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1483) | 2026-12-13 17:50:55 +01:00 | [708c437121597e39a6603f8564175b4fd6e398fe](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/708c437121597e39a6603f8564175b4fd6e398fe) |
| [#1484 — LCC-13b: discover HTTPS providers and verify the full PDF test job lifecycle](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1484) | 2026-12-13 18:44:17 +01:00 | [236d7d1c558f0fbb037b8431bb35165a04687a0f](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/236d7d1c558f0fbb037b8431bb35165a04687a0f) |
| [#1485 — LCC-13c: authorize one institutional PDF export for an approved manuscript snapshot](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1485) | 2026-12-13 19:41:43 +01:00 | [70968b69385a7534fd548948ad7e5e8f08bc1bd6](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/70968b69385a7534fd548948ad7e5e8f08bc1bd6) |
| [#1486 — LCC-13d: verify the fee and resource limits before a direct PDF export to a personal VPS or provider](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1486) | 2026-12-13 20:14:00 +01:00 | [1ae90cc26017e20815b8438cc8308232bbc8cd68](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1ae90cc26017e20815b8438cc8308232bbc8cd68) |

The implementation links below use the final merge commit, so the complete
combined tree can be inspected without relying on a moving branch. The current
OMI specification registry is reviewed separately in the proposal's overlap
analysis. Later Studio work must not be attributed to these five PRs.

## 2. Issue #1391 requirements against the baseline

Here **implemented** means present in the inspected source at the stated
commit, not independently accepted on every platform or deployment.

| #1391 requirement | Baseline evidence | Assessment |
| --- | --- | --- |
| Local computation is the default; failed jobs never silently change destination | Captured local processing session; remote workflows leave ordinary selection unchanged; one submission per attempt | Implemented for the documented PDF paths |
| Open, versioned provider discovery and jobs | Fixed probe, institutional and personal profiles; closed routes, receipts and artifact verification | Implemented as experimental PDF-specific profiles |
| Local reference adapter first | `PdfComputeProvider`, `render-pdf/1`, legacy workstation compatibility | Implemented by #1482 |
| Independently hosted reference service | Separate HTTPS launchers and isolated worker transport | Implemented reference code; live public/institutional hosting not demonstrated by this review |
| Scoped authorization and explicit transfer consent | Probe key; institution permit plus browser nonce; personal bidirectional HMAC; consumed snapshot approval | Implemented with different profile-specific authorities |
| Resource, price, retention and region limits | Personal exact EUR cents, byte/time limits; fixed free institution/probe terms | Implemented within the profiles' closed limits; no billing or cumulative budget enforcement |
| Job ownership, retries and idempotency | Remote owner binding, duplicate job handling, tombstones, one status lookup after uncertain PUT | Implemented for remote profiles; local POST has no job ledger |
| Renderer/tool/font/ICC discovery | Fixed Vivliostyle renderer/version | Partial: no generic tool/font/ICC negotiation |
| Browser/native/local broker support | Loopback local adapter and web manuscript exports | Native manuscript export and general broker protocols are outside this baseline |
| Format/print verification | Exact byte binding and PDF framing; separate slice fidelity regression | Transport verification is implemented; independent PDF/X or scholarly compliance is not implied |
| No Studio relay of job bodies, assets, results or provider secrets | Separate client/provider requests; compact institutional commitment or personal bodyless permission GET | Implemented architectural separation; live no-relay evidence remains an acceptance obligation |
| Separate OMI-SPEC after registry/naming review | Existing architecture document explicitly points to 230/240/310/350 | This proposal supplies the review and requests OMI-SPEC-311 Reserved/Exploratory in registry 0.17.0; the reservation is pending and no Draft promotion is claimed |

Source:
[issue #1391](https://github.com/open-manuscript-initiative/open-manuscript-studio/issues/1391),
[local provider design](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/docs/architecture/pdf-compute-provider.md),
[remote lifecycle](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/src/services/remotePdfJob.ts).

## 3. What each PR contributes

### #1482: local byte-bound rendering

A paired workstation advertises the optional `render-pdf/1` profile. A missing
advertisement keeps the earlier local protocol available; an unknown, empty
or duplicated advertisement refuses PDF rendering before upload. Once the
profile has been negotiated, failure cannot authorize a downgrade.

The input identity is SHA-256 of the entire transmitted UTF-8 JSON envelope,
including its filename. Each attempt has a fresh 128-bit random job ID.
The client checks the response profile, job/input binding, output digest,
exact byte length, PDF signature and terminal marker, renderer/version,
cancellation and captured session before returning an artifact.

There is one POST and no retained local replay ledger. The draft must not
turn a remote-provider idempotency rule into a false claim about the existing
local transport.

Sources:
[implementation](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/src/services/pdfComputeProvider.ts),
[client tests](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/tests/pdf-compute-provider.test.ts).

### #1483: slice fidelity, separate from compute transport

This PR is LCC-12e. It restores Chromium named footnote destinations when
extracting article pages. The implementation uses physical page positions,
rebases page references and keeps target coordinates. Only targets used by
retained links and lying inside the retained page range are restored. DOI
annotations remain in the output.

The actual regression constructs two two-page studies with note links,
cross-article links and DOI links, and checks both single-range paths and
the batch path. The fix is limited to the supported named `/Dest` links and
`/Dests /XYZ` targets; it is not a universal PDF catalog preservation claim.

This is evidence that equal bytes and a well-formed transport response are
insufficient to establish correct publication output. It belongs in the
operation's fidelity requirements and its relationship with 230/240.
It **does not** add a remote slicing operation to the three remote profiles.

Sources:
[slicing implementation](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/server/src/services/issuePdfSlice.ts),
[regression tests](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/tests/vivliostyle-pdf.test.ts),
[PR changes](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1483/files).

### #1484: the synthetic remote probe

The probe profile accepts only its built-in two-page Hungarian specimen.
It establishes credential-free capability discovery followed by explicitly
approved, authenticated job submission, bounded polling, cancellation,
artifact verification and independent deletion. It cannot receive the open
manuscript, select the normal processor or publish the returned artifact.

A client sends one PUT. If the acknowledgement is uncertain it may perform
one status lookup for the original ID, then continue only from a valid
receipt. It never automatically resends the body. DELETE acknowledges logical
removal and leaves replay protection for the documented period.

Sources:
[protocol](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/src/services/pdfProviderProtocol.ts),
[operator/design documentation](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/docs/architecture/external-pdf-probe.md),
[client tests](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/tests/external-pdf-probe.test.ts),
[provider tests](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/tests/pdf-probe-provider.test.mjs).

### #1485: institution-approved manuscript snapshot

The institutional profile requires both institutional permission for the
exact input digest and fresh user approval. The Studio API signs a compact
commitment using Ed25519. The browser adds its own nonce; its hash, but not
the nonce, reaches the API. A permit alone is therefore not the usable
provider bearer. The provider checks admission before the browser uploads
the document directly.

The profile covers one configured EU country, free processing, a reviewed
non-confidential snapshot, regular PDF and the web workflow at this baseline.
Account/session/institution/membership gates and publication authority remain
outside the provider's rendering authority.

Sources:
[profile](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/src/services/institutionalPdfProtocol.ts),
[deployment and authorization](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/docs/architecture/institutional-pdf-export.md),
[client tests](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/tests/institutional-pdf-client.test.ts),
[provider tests](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/tests/institutional-pdf-provider.test.mjs).

### #1486: personal provider offers and exact budgets

A personal installation can use an explicitly chosen HTTPS provider after
checking its exact advertised country, fee and resource limits. A changed
offer requires new approval even when the changed price is lower. The
personal provider's secret is not transmitted; HMAC-SHA-256 proves possession
with separate `job` and `admit` directions. Both proofs bind the origins,
complete terms, job, input digest and timestamp.

The price is declared per attempt in EUR micros, restricted to whole cents:
one cent is 10000 micros. The client does not collect payment or enforce an
invoice. Studio receives two bodyless permission GETs, without provider
URL, document digest or provider credential. Disabling that permission does
not revoke an independently issued provider key.

Sources:
[terms and proof serialization](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/src/services/personalPdfProtocol.ts),
[client](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/src/services/personalPdf.ts),
[documentation](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/docs/architecture/personal-pdf-export.md),
[client tests](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/tests/personal-pdf-client.test.ts),
[provider tests](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/tests/personal-pdf-provider.test.mjs).

## 4. Compatibility details that the proposal must preserve

| Concern | Observed contract | Consequence for the draft |
| --- | --- | --- |
| Capability members | Institutional/probe have no currency or maxRenderSeconds; personal has both | Use profile-specific closed schemas, not one invented superset |
| Receipt shape | Exactly protocol, job, input, status, progress, output | Extra endpoint URLs or unknown fields fail the existing clients |
| Terminal receipt | Completed requires 100 and output digest; every other state has 0–99 and null | Failed/cancelled can lower progress; active states cannot |
| Hash identity | Transport hashes the exact JSON request; build provenance hashes raw HTML and final PDF | Never substitute the raw-HTML digest for the authorization/transport digest |
| Admission | Private HEAD proves present permission but reserves no capacity | Recheck authorization and budget on PUT |
| Consent | Single use, 120 seconds, exact source/account/settings/origin | Recheck after asynchronous admission and before upload |
| Client deadlines | 120-second whole attempt, or personal quoted maxRenderSeconds | Do not call this solely a worker CPU/runtime limit |
| Provider deadlines | Admission by issued+30 s; render budget starts at admission; private retention from issuance | Distinguish clocks and test boundary races |
| Cleanup | One independent five-second DELETE after attempted submission | Cancellation/timeout must not cancel cleanup; missing acknowledgement remains visible |
| Deletion | Logical access removal; already-dispatched worker may drain | Do not claim physical erasure or instant process termination |
| Idempotency | Remote ledger/tombstones; local POST has none | Qualify by profile, lifetime, owner and process epoch |
| Restart | Private provider rejects proofs older than next whole-second startup cutoff | Do not claim durable exactly-once execution |
| Region/price | Provider declarations | Require operator review; cryptographic binding cannot establish physical facts |

Sources:
[shared lifecycle and verifier](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/src/services/remotePdfJob.ts),
[snapshot approval](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/src/services/privatePdfSnapshot.ts),
[private provider lifecycle](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/1ae90cc26017e20815b8438cc8308232bbc8cd68/scripts/private-pdf-provider.mjs).

## 5. Formalization, hardening and deferred work

### Formalization grounded in the baseline

The draft can normatively specify role separation, explicit destination and
consent, exact byte identities, bounded job state transitions, asynchronous
remote lifecycle, artifact verification, profile-specific authorization,
per-attempt budgets, cancellation, no automatic fallback and no Studio payload
relay. These rules should be tested independently of UI wording.

### Hardening or additional conformance obligations

The draft may require stricter duplicate-key handling, portable endpoint
negative tests, independent fixed cryptographic vectors, or explicit
conformance reports. Such requirements must not be described as already
universally satisfied by the old code.

In particular, the inspected remote JSON parser uses JSON.parse. It adds
a duplicate-field check for the flat personal capability offer, but not
universally for every receipt or discovery profile. JSON Schema alone cannot
detect duplicate keys after parsing. Likewise, a schema cannot prove actual
TLS use, approval, isolation, credential secrecy, retention or absence of
a relay; those require procedural, trace or deployment evidence.

### Deferred or separately accepted work

Generic cloud adapters, arbitrary operations, font/ICC/tool negotiation,
native manuscript export at this baseline, paid billing, confidential-material
authorization, production institutional deployment, physical erasure,
independent PDF/X qualification, and full cross-platform acceptance remain
outside what #1482–1486 establish. Supporting such features later requires
explicit profiles and acceptance evidence; an unknown capability never
authorizes a silent fallback.

## 6. Evidence levels and test reporting

The source tests inspected above include malformed output, wrong ownership,
changed terms, reflected HMAC, cancellation/timeout races, idempotency,
deletion replay protection and bounded admission. PR descriptions also
report historical local/CI runs and synthetic 74-page and 400-page acceptance
fixtures. Those reports are useful provenance, but are not re-executions
performed while preparing this proposal.

The proposal's own offline suite reports only the checks actually executed
against its schemas, fixtures and reference validators. It must not be
presented as a deployment certificate, as re-running Studio's full CI, or as
independent validation of a real PDF renderer. A live provider assessment must
add TLS/Origin/Host checks, network traces and server metrics for no relay,
real worker cancellation/drain and retention checks, and operation-specific
fidelity/print evidence where claimed.
