---
id: publishing-model
title: OMI-SPEC-230 — Publishing Model
sidebar_label: Publishing Model
sidebar_position: 16
---

# OMI-SPEC-230 — Publishing Model

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-230` |
| Title | Publishing Model |
| Version | `0.4.0` |
| Status | Draft |
| Document type | Normative Draft with bounded review profile |
| Normative language | English |
| Editors | OMI maintainers |
| Last updated | 2026-12-14 |
| Replaces | 0.2.0 Draft |
| Depends on | OMI-SPEC-100, OMI-SPEC-140, OMI-SPEC-180, OMI-SPEC-210, OMI-SPEC-240, OMI-SPEC-320 |
| Schema | [Bounded publication release schema](https://openmanuscript.org/schemas/omi-publication-release-0.1.schema.json) |
| Profile | `urn:omi:profile:publication-release-review:0.1.0` (unapproved review profile) |
| Implementation status | Historical Studio observations partial; new profile adoption unverified |

**Legacy identifier:** `OMI-SPEC-007`

## Normative requirements

BCP 14 capitalized terms apply. These requirements govern the earlier informative conceptual description. Producer, renderer, validator, release authority, delivery service and registry are separate roles.

**REQ-PUB-001:** A publication MUST retain a stable identity independent of its platform identifier, output format and release revision.

**REQ-PUB-002:** A publication release MUST identify the exact accepted source revision or ordered set of component revisions. A planned issue MUST NOT be interpreted as published.

**REQ-PUB-003:** An issue, monograph or collected volume MUST preserve the explicitly declared order and identity of its components; display numbering MUST NOT substitute for identity.

**REQ-PUB-004:** Rendering MUST NOT silently mutate the accepted semantic source. Substantive corrections MUST be attributable to a new source revision.

**REQ-PUB-005:** A build MUST bind its source state, versioned publication profile, renderer identity/version, and exact generated artifact digest.

**REQ-PUB-006:** An artifact MUST declare its output format and profile. A format label alone MUST NOT imply conformance to PDF/X, PDF/A, JATS, EPUB or an accessibility standard.

**REQ-PUB-007:** Validation evidence MUST bind the exact artifact and required validation profile/version. Stale evidence MUST NOT be accepted for modified bytes or source.

**REQ-PUB-008:** Known failed checks and incomplete required checks MUST prevent a positive release-readiness assertion.

**REQ-PUB-009:** Editorial acceptance, artifact creation, artifact validation, release authorization, actual publication and metadata deposit MUST be independent evidence states.

**REQ-PUB-010:** Release authorization MUST identify the controlling publisher, exact release revision, source inventory, intended artifact set and applicable policy.

**REQ-PUB-011:** A release gate MUST derive required targets and checks from independently supplied trusted policy, not from the subset of successful outputs in the release record.

**REQ-PUB-012:** A release MUST NOT be represented as authorized solely because an imported record asserts approval or possesses a valid schema.

**REQ-PUB-013:** Publication delivery to external systems MUST bind destination authority, intended operation, release identity and artifact evidence; successful transport MUST NOT imply editorial authorization or public availability.

**REQ-PUB-014:** Retries MUST use an explicitly scoped operation identity. Reuse of an operation identity for different payloads MUST be treated as conflict rather than silent replacement.

**REQ-PUB-015:** A DOI or other persistent identifier assertion MUST remain distinct from metadata deposit submission, provider acceptance, registration and resolution.

**REQ-PUB-016:** Failed or pending deposit MUST remain explicit; it MUST NOT silently erase the identifier assertion or imply successful registration.

**REQ-PUB-017:** A correction, replacement or withdrawal MUST preserve prior release identity and attributable history. Previously delivered bytes MUST NOT be silently overwritten as an unchanged release.

**REQ-PUB-018:** Audience-specific output MUST apply explicit disclosure policy; confidential review material, internal credentials and private workflow evidence MUST NOT become public by default.

**REQ-PUB-019:** Exporters MUST preserve required semantics or report known loss; unsupported target formats or incomplete preservation evidence MUST NOT be presented as fully conformant.

**REQ-PUB-020:** An implementation MUST distinguish reproducibility evidence from a claim of byte-identical rebuild; exact regeneration requires the declared dependencies and separately verified output.

**REQ-PUB-021:** A bounded validator MUST be deterministic, non-mutating, and report incomplete inspection separately from validity. Diagnostics MUST avoid manuscript content and confidential delivery data.

**REQ-PUB-022:** Validation of a release snapshot MUST NOT be represented as verification of actual authorization, remote publication, DOI registration, artifact bytes or independent conformance.

## Bounded publication release review profile

The unapproved profile `urn:omi:profile:publication-release-review:0.1.0` is an offline review snapshot, not the OMI-SPEC-320 file format, an OJS/OMP API, or an operational release gate. The [JSON Schema](https://openmanuscript.org/schemas/omi-publication-release-0.1.schema.json) and [local Node.js reference module](https://openmanuscript.org/tools/publication-release-review-0.1.mjs) exercise local evidence consistency. Callers MUST enforce a 2 MiB UTF-8 input limit and validate the envelope before invoking the module.

The snapshot contains one publication and release revision, kind (article, issue, monograph or collected-volume), ordered component inventory, artifacts, validation assertions, optional release approval, optional persistent identifier assertion and delivery/deposit operation records. Each component has a stable local ID, declared source revision, SHA-256 state digest and acceptance state. The profile computes a source binding digest over the exact UTF-8 JSON serialization of the ordered list of tuples [componentId, sourceRevisionId, stateDigest]. This binds order as well as revision/state. A one-component article and a multi-component issue both use the same inventory; actual source digest verification and editorial acceptance evidence remain external. The manifest must contain at least one component.

An artifact has a stable ID, target ID, format, publication profile identity/version, renderer identity/version, source binding and declared SHA-256 artifact digest. Exactly one artifact per target is permitted. Required targets, formats, publication profiles and validation profile IDs/versions are provided by an independently trusted policy, bound to authority, publication, policy ID and version. A report in this profile is only a reference to OMI-SPEC-180-style evidence, with declared outcome and completeness and exact source/artifact bindings; the validator does not execute or authenticate the report. An invalid or stale report cannot make a target ready. An absent required artifact, absent/failed/incomplete check, unaccepted source or unsupported target blocks readiness. Missing trusted policy yields indeterminate inspection.

The module computes an approval binding digest over [publicationId, releaseRevisionId, authorityId, policyId, policyVersion, sourceBinding, target tuples sorted by target ID]. Each target tuple includes target ID, format, publication profile ID/version, renderer ID/version and artifact digest. An approval assertion binds this digest and records approving agent and time. An absent or stale approval blocks readiness. This is a deterministic profile-local encoding, not a signature or proof of actual authorization. A recorded approval cannot override failed/incomplete checks. Validation assertions are separate from the approval binding and must independently satisfy the current policy.

A publication-delivery operation (including OJS/OMP destinations) references a local artifact and the exact digest, destination ID, release revision, operation ID and outcome. A metadata-deposit operation additionally requires a local DOI assertion and exact metadata-artifact digest; the allowed artifact formats for this bounded deposit profile are crossref-xml and datacite-xml. The DOI is a recorded bare ASCII name, not a registry response; lexical checks use a deliberately narrow syntax subset and no remote resolution. Operations have pending, failed or succeeded status, with a receipt reference required for succeeded. Operation IDs are unique in the snapshot; cross-snapshot idempotency enforcement requires external durable history. A recorded successful operation is not a proof of actual remote delivery, public availability or DOI registration. A release with stale or failed current evidence can retain historical operation records, with a readiness finding. A withdrawn release is not ready even if its former evidence remains valid. No network request, state mutation, publication, or deposit is performed.

Limits: 256 components, artifacts, validation assertions and operations per collection, 64 trusted targets; 256 UTF-16 units per string. Diagnostics use codes and structural paths only. The result distinguishes malformed relationships, incomplete inspection and readiness. Even ready-within-scope denotes consistency of supplied evidence against the supplied policy only, not verification of acceptance, rights, authorization, bytes, conformance, remote availability or registration. Real release enforcement requires a trusted authority and atomic revalidation at commitment.

## Reconciling an interrupted PKP PDF proof transfer

**REQ-PUB-023:** Before sending, the producer MUST durably bind the operation ID to its release, revision, artifact, exact bytes and build, delivery format and destination. Each retry MUST use that same binding. When the destination requires a fresh workflow token, the producer MUST inspect the same target again. The inspection token may change. Reusing the operation for a different payload or destination is a conflict.

**REQ-PUB-024:** A sender that loses a response MUST record the result as unknown. To record receipt it MUST match a response from the intended receiver to the request and artifact bytes. A receiver's assertion that it reused a proof is distinct from observing the same native representation and file IDs on two attempts. Conflicting proofs or a repeated write after a recorded success MUST be reported for reconciliation.

The optional `urn:omi:profile:pkp-pdf-delivery-review:0.1.0` profile covers print and interactive PDF proofs for OJS articles and OMP whole publications. It supplements the 0.1 publication-release snapshot. Chapter-specific OMP responses have additional identity fields and require a separate profile.

**Inputs.** Supply the original PDF and a [bounded evidence document](https://openmanuscript.org/schemas/omi-pkp-pdf-delivery-review-0.1.schema.json). Populate `expected` from the saved delivery intent before transmission. Link `operationId`, `releaseId`, `releaseRevisionId`, `artifactId` and `sha256` to the release snapshot's operation ID, publication ID, release revision, artifact ID and artifact digest respectively. The local release ID and the remote PKP publication ID have separate fields. Record each actual request binding and its native receipt in chronological order. Use JSON null for an unavailable response. Retain the complete operation history outside this bounded projection.

The caller obtains installation, context, locale, genre and operation correlation from its own authenticated request journal. An OJS response echoes the native submission, publication and issue scope. OMP also echoes installation and context. Neither receiver echoes every local binding field. An untrusted upload alone cannot establish that a receiver supplied a receipt. In particular, a client MUST NOT fill in missing native proof IDs or claim that a lost response had `unchanged: true`.

The [reference checker](https://github.com/open-manuscript-initiative/omi/blob/main/scripts/review-pkp-pdf-delivery.mjs) recomputes SHA-256 over the supplied PDF bytes. It compares format, build, filename, digest, scope and native identities. It accepts a maximum of 16 attempts, 256 KiB of evidence and 32 MiB of PDF bytes. Run it from a checkout with the repository dependencies installed:

```sh
node scripts/review-pkp-pdf-delivery.mjs evidence.json proof.pdf
```

| Observed evidence | Result |
|---|---|
| Final response lost or unavailable | `indeterminate`. A timeout cannot settle the delivery. |
| One matching receipt, `unchanged: true` | `received / reuse-reported`. The receiver reports reusing an existing proof. |
| One matching receipt, `unchanged: false` | `received / prior-identity-unverified`. The receipt identifies this write. Earlier unobserved writes remain unknown. |
| Two matching receipts, identical representation and file IDs, later receipt declares reuse | `received / same-proof-observed`. |
| Different file or representation IDs, a changed request binding, conflicting bytes, or a later receipt reporting another write | `conflict`. Inspect the destination before further action. |

The [synthetic lost-response example](https://openmanuscript.org/examples/omi-spec-230/lost-ojs-receipt.json) pairs with the [reference PDF](https://openmanuscript.org/examples/omi-spec-240/page-box-review/a5-proof.pdf). Running the checker on these two files yields `received / reuse-reported`. The identifiers in this example are illustrative.

Exit codes are 0 for received, 1 for conflict and 2 for indeterminate. The bounded result describes the supplied observations. Database-wide duplicate detection, physical storage history, editorial authorization, public availability and DOI deposit require independent evidence.

The [OJS receiver](https://github.com/open-manuscript-initiative/omi-ojs-plugin/blob/49c85c355e3139d68b70a9aac473e73ce2fd4d25/StudioIntegrationApiController.php) returns a galley ID and submission file ID. The [OMP receiver](https://github.com/open-manuscript-initiative/omi-omp-plugin/blob/e9f7133861fb5a20f0e099d68ba852c16e9355b5/StudioIntegrationApiController.php) returns a publication format ID and submission file ID. The [native acceptance tests](https://github.com/open-manuscript-initiative/omi/blob/main/.github/workflows/pkp-pdf-delivery.yml) run against disposable OJS and OMP 3.5.0-6 installations. The sender submits the same PDF bytes and filename as two distinct outputs, `pdf-print` and `pdf-interactive`, to the same publication. It loses both initial receipts, inspects the target again before each retry, then resends each output. The observer checks that each output reuses its own representation and file IDs and that the checker rejects the other output’s receipt. For the OMP monograph, a separate read checks that exactly two unapproved, unavailable digital publication formats exist, each with a single non-viewable whole-publication proof matching the receipt. This test calls the pinned receivers directly. It covers delivery identity, not the deployed Studio sender, its durable operation ledger or the mandatory Studio 1.0 E02 matrix. PDF rendering and interactive features have separate acceptance criteria.

## Issue outputs and illustrated article JATS

**REQ-PUB-025:** When a delivery includes an article XML artifact and dependent files, the delivery evidence MUST bind the exact destination installation and article publication scope, source build, XML digest, and ordered dependent-file digests. Filename equality across articles MUST NOT establish native identity or justify reuse. Verification MUST report conflicting bindings and preserve an unconfirmed outcome when the corresponding receipt is unavailable.

**REQ-PUB-026:** For a planned issue with independently delivered outputs, a successful receipt MUST apply only to its own issue or article destination, output type and artifact. A producer MUST retain verified partial results separately from unconfirmed or not-attempted outputs. A receipt MUST NOT be presented as evidence of public availability or of harvestable JATS and figures. A claim of harvestability MUST identify an actual read observation and its access scope.

The 0.4.0 Draft adds these requirements for evidence and reporting; the prior bounded release and PDF receipt profile formats have not changed.

The [Studio planned-issue handoff](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/adr-038-live-publication-ojs-handoff.md) separates issue-wide PDF/HTML galleys from per-article JATS and its dependent files. An issue-level success does not settle any article transfer. Keep the receiver's native scope, exact build, output type and bytes separate. A missing or incompatible response leaves that article unconfirmed; earlier valid receipts remain observations, not permission to replay the batch. Verify storage, anonymous availability and OAI harvest separately. An OAI JATS prefix alone does not establish that the harvested XML contains the article body or anonymously retrievable figures.

### Bounded OJS JATS receipt and file observation

The optional reference command checks a supplied request/receipt projection of unpublished **native OJS article** JATS. It does not implement a sender, a new connector contract, XML validation, OMP transport, or OAI harvesting. The plan has `profile: "urn:omi:profile:ojs-jats-delivery-observation:0.1.0"`, `installationId`, `issueId` and an ordered `articles` array. Each entry supplies the prepared `submissionId`, `publicationId`, `buildId`, `fileName`, XML `sha256`, ordered `imageDigests` and the observed native `receipt` (or null if unavailable). Set `attempted: false` only if no transfer was attempted; this requires a null receipt and is reported separately from an unconfirmed attempt. Obtain installation and correlation from the authenticated request journal, not from assumptions about the receipt.

```sh
node scripts/review-ojs-jats-delivery.mjs evidence.json a.xml a-figure1.png a-figure2.png b.xml b-figure1.png
```

File arguments follow reviewed article order: XML first, then its images in transfer order. The checker recomputes SHA-256, compares the returned build, publication, file and image-digest bindings, and detects reused native identifiers across supplied article scopes. Identical filenames across articles are not collisions; byte identity and article ownership are checked separately. Maximum: 128 KiB for the plan, 32 articles, 128 files and 32 MiB of file inputs in total. Status is `matched` (0), `conflict` (1) or `indeterminate` (2). The checker does not attest that a response came from a live receiver, that an XML image reference resolves or that content is editorially approved, public or registered. Review one exact receiving-installation scope at a time.

## Compatibility and review gates

The historical examples below are informative. In particular, reproducibility and automation are design goals rather than unconditional guarantees. Release correction history, actual output byte verification, complete OMI-SPEC-180 report validation, public disclosure and anonymization, persistent retry ledgers, external API mappings, full DOI registration evidence, Studio integration and independent interoperability require separate evidence. No lifecycle promotion or change to the current OMI file format is performed.


---

# Purpose

The Publishing Model defines how a semantic manuscript is transformed into one or more publication formats.

Unlike traditional publishing workflows, OMI separates scholarly content from presentation.

A manuscript is authored once and rendered many times.

---

# Design Principles

The Publishing Model follows these principles:

- Single source of truth
- Semantic rendering
- Format independence
- Reproducibility
- Interoperability
- Extensibility
- Automation

---

# Publishing Philosophy

Publishing is not document conversion.

Publishing is the process of rendering semantic knowledge into publication-specific representations.

Rendering does not mutate the accepted manuscript revision. Substantive corrections create a new source revision.

---

# Publishing Pipeline

```
Semantic Manuscript

        │

        ▼

Publication Profile

        │

        ▼

Rendering Engine

        │

        ▼

Publication Format
```

Every publication is generated from the same semantic source.

---

# Publication Profiles

A Publication Profile defines how a manuscript should appear for a specific target.

Profiles may define:

- typography
- citation style
- note style
- layout
- metadata mapping
- accessibility requirements
- branding

The manuscript itself remains unchanged.

---

# Supported Outputs

OMI is designed to support multiple publication formats.

Examples include:

- HTML
- PDF
- EPUB
- DOCX
- JATS XML
- Crossref XML
- DataCite XML
- Markdown
- Plain Text

Future formats may be added without changing the manuscript.

---

# Multi-Target Publishing

One manuscript may generate several outputs simultaneously.

Example:

```
Semantic Manuscript

        │

 ┌──────┼──────────────┐

 ▼      ▼              ▼

HTML    PDF       JATS XML

 ▼      ▼              ▼

Website Print     Repository
```

Each output is derived independently.

---

# Rendering Engine

The Rendering Engine interprets semantic objects and applies publication rules.

Examples:

Heading

↓

HTML

```
<h2>
```

↓

PDF

Large Heading

↓

JATS

```
<title>
```

The semantic object remains identical.

---

# Notes

Annotations may be rendered differently.

Examples:

PDF

↓

Footnotes

HTML

↓

Tooltips

EPUB

↓

Endnotes

JATS

↓

Semantic elements

---

# Citations

Citation rendering depends entirely on the publication profile.

Examples:

APA

↓

(Author, Year)

Chicago

↓

Footnote

IEEE

↓

[15]

The Citation Model itself never changes.

---

# Figures

Publication Profiles determine:

- placement
- captions
- numbering
- cross references
- accessibility

---

# Tables

Profiles may define:

- responsive HTML tables
- printable tables
- accessibility metadata
- long table handling

---

# Equations

Supported rendering may include:

- MathML
- LaTeX
- SVG
- PDF vector output

---

# Metadata

Metadata is exported independently for each target.

Examples:

Crossref XML

↓

Crossref Schema

DataCite XML

↓

DataCite Schema

JATS XML

↓

JATS Metadata

No metadata is duplicated manually.

---

# Accessibility

Publishing Profiles should preserve accessibility.

Examples:

- semantic headings
- image descriptions
- table headers
- keyboard navigation
- tagged PDF
- EPUB accessibility metadata

Accessibility requirements should be configurable.

---

# Preservation

Publication formats intended for long-term preservation should maintain semantic integrity.

Preferred preservation formats include:

- JATS XML
- PDF/A
- EPUB
- Markdown

Future mappings may support institutional repository standards.

---

# Automation

Publishing workflows may be fully automated.

Example:

```
Review Completed

↓

Accept

↓

Generate HTML

↓

Generate PDF

↓

Generate JATS XML

↓

Deposit Metadata

↓

Publish
```

No manual document recreation is required.

---

# Plugin Architecture

New publication formats are added through plugins.

Examples:

```
OMI Core

        │

        ├── HTML Renderer

        ├── PDF Renderer

        ├── EPUB Renderer

        ├── JATS Renderer

        ├── DOCX Renderer

        └── Custom Renderer
```

The Core Publishing Model remains unchanged.

---

# Interoperability

Future integrations include:

- Open Journal Systems (OJS)
- Open Monograph Press (OMP)
- Open Preprint Systems (OPS)
- Crossref
- DataCite
- Zenodo
- Institutional Repositories

---

# Versioning

A publication should retain sufficient evidence to support reproducibility; byte-identical regeneration must be verified separately.

A published output should always be traceable to:

- manuscript version
- publication profile
- rendering engine version
- exact generated artifact
- validation/release conditions that governed delivery

This ensures reproducibility and transparency.

## Change history

| Version | Date | Change |
|---|---|---|
| 0.4.0 | 2026-12-14 | Add illustrated article transfer binding and partial-batch outcome requirements; retain the existing receipt and release profile identifiers. |
| 0.3.0 | 2026-12-09 | Add interrupted PDF proof transfer and bounded receipt reconciliation. |

## Reference implementation note

Open Manuscript Studio currently demonstrates this model with validated JATS, semantic HTML and paged PDF publication builds. JATS uses semantic-fidelity gates plus pinned offline JATS 1.4 Article Authoring DTD validation; PDF uses a pinned Vivliostyle renderer; and JATS/HTML/PDF artifacts can be paired with portable `.omi-build.json` provenance sidecars containing revision, profile, renderer and artifact digests.

See [Publication Output Validation and Provenance](/docs/foundations/publication-output-validation-provenance) for the implementation-level pipeline. This evidence is informative and does not by itself change the normative status of this Draft specification.

---

# Future Work

Future specifications will define:

- Rendering API
- Template Language
- Publication Profiles
- Workflow Automation
- Continuous Publishing
- Dynamic Publications

---

# Change history

- **0.3.0** — Added requirements 023–024 and a bounded profile for reconciling native PKP PDF transfer receipts.
- **0.2.0** — Added 22 permanent requirements and a bounded publication release review schema, evidence binding and executable checks; Draft retained.
- **0.1.0** — Migrated from provisional `OMI-SPEC-007` to canonical `OMI-SPEC-230`.

---

# Summary

The OMI Publishing Model transforms a single semantic manuscript into multiple publication formats without altering the original scholarly content.

By separating semantic meaning from presentation, OMI enables automated, reproducible, and interoperable publishing workflows across journals, repositories, and future scholarly communication platforms.
