---
id: roadmap-to-omi-1.0-2026-12-02
title: Roadmap to OMI 1.0
sidebar_position: 2
description: Current programme, completed foundations, reference-implementation progress, active priorities, and release criteria for Open Manuscript Initiative 1.0.
archived: true
archived_date: "2026-12-02"
---

# Roadmap to OMI 1.0

**2 December 2026 — RC7:** Studio RC7 source preparation (#1150) includes merged #1148/#1149. All eight workflows for #1149 passed; RC7 exact-build, deployment and publication acceptance remain pending. Last verified web RC6; last verified direct Android APK RC2; public desktop beta.13 and Store channels remain separate.

Normal native Save verifies the last observed file digest and reads back exact UTF-8 content. Own-device working-file overwrite waits for the existing IndexedDB recovery checkpoint. A separate safe new copy uses no-replace publication on supported Linux filesystems, Windows NTFS and macOS APFS/HFS+. Android and iOS offer verified new provider copies, not atomic publication. Existing-file atomic replacement, complete ACL preservation, cloud provider durability, long-document measurements and power-loss validation remain open. No stable release or specification promotion is implied. OMI-SPEC-320@0.3.0 remains unchanged. Exact-SHA evidence, 14 manual receipts and owner Go/No-Go are required before public release.

[RC7](/docs/studio/releases/1.0.0-rc.7) · [#1150](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1150) · [#1148](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1148) · [#1149](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1149) · [CI](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/46802873221)

**Updated 29 November 2026.** Web Studio RC6 is deployed (PR #1121); RC6 source also includes merged #1122, whose production rollout and long-document acceptance are not yet verified. The last verified direct Android APK is RC2; desktop and Store channels remain separate. [Development update](/docs/studio/updates/2026-11-29) · [RC6](/docs/studio/releases/1.0.0-rc.6) · [Studio #1121](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1121) · [Studio #1122](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1122) · [Deployment evidence](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/46286851711)

### Reference-implementation priorities before 1.0

- ICC-managed PDF/X-4 and PDF/X-1a targets, configurable inks, crop/registration/bleed marks, CMYK and gray control strips, fold marks and job tickets for AM/FM/hybrid RIP screening. An eight-page PDF/X-4 proof and marks were observed in production; long documents and independent PDF/X validation remain open.
- OJS/OMP role-specific return, review closure, translation-language isolation, localized metadata and work statements; batch author metadata updates and protected OMP volume identity. Plugin source versions: OJS 1.13.0.0; OMP 1.8.0.0 (Preview).
- Unified menu with account and language selection, compact toolbar, read-only mobile publication presentation, reduced repeated layout measurements and prewarmed editor caches. Long-document and device performance acceptance continues.
- Complete long-issue and monograph press acceptance, bounded asynchronous job processing, cancellation, progress and artifact retention; independent PDF/X validation and printer preflight (TAC, resolution, trapping and bleed coverage) remain required for stronger print-readiness claims.
- Complete exact-version PKP acceptance, independent interoperability, canonical schemas and public review. Studio RC7 does not promote any specification lifecycle state.

**Historical update — 20 November 2026:** [RC2 versions and build evidence](/docs/studio/releases/1.0.0-rc.2). See the new guides for [publication templates, cover sheets and OJS Production](/docs/studio/publication-editor), [editable notes](/docs/studio/notes-and-formatting) and [family trees/research projects](/docs/studio/research-projects).

**20 November 2026 — Web and Android RC2 available.** Web Studio and the direct-install Android APK use `1.0.0-rc.2`. [Open Web Studio](https://studio.openmanuscript.org) or [download the Android RC package](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/44704656922/artifacts/14615141484). Desktop downloads remain `0.3.0-beta.13`; Linux native and macOS are Preview, iOS/iPadOS Experimental. See [RC2 availability and changes](/docs/studio/releases/1.0.0-rc.2).

## Building an Open Standard for Scholarly Publishing

## Document metadata

| Field | Value |
|---|---|
| Document type | Governance and planning |
| Status | Draft |
| Version | 0.5.1 |
| Normative language | English |
| Last updated | 2026-12-02 (RC7 preparation; exact-build acceptance pending) |
| Planning horizon | OMI 1.0 |
| Authoritative identifier source | [OMI Specification Registry](/docs/governance/specification-registry) |
| Product implementation baseline | [Studio Implementation Status](/docs/governance/studio-implementation-status) |
| Integration implementation baseline | [Integration Implementation Status](/docs/integrations/implementation-status) |

## 1. Purpose

This roadmap defines the work required to transform the Open Manuscript Initiative from an evolving project architecture into a coherent, implementable, testable and governable open standard for scholarly manuscripts.

It records both specification progress and reference-implementation evidence. These two dimensions are deliberately kept separate: a Studio feature may be operational before the corresponding OMI specification is conformant, and a specification may be mature before every reference feature is implemented.

The [OMI Specification Registry](/docs/governance/specification-registry) is authoritative for specification identifiers, titles, canonical paths, allocation states, lifecycle states and versions.

## 2. Strategic direction

OMI is not intended to become only another manuscript editor, journal platform or publishing workflow. Its objective is an implementation-independent semantic standard that can be adopted by authors, journals, publishers, repositories, libraries, editorial systems, conversion services and independently developed scholarly software.

Open Manuscript Studio is the primary reference implementation. It tests specifications in real author, reviewer, editor and publishing workflows, but it does not define normative meaning.

## 3. Progress summary

The programme has moved well beyond the initial documentation-audit stage. Governance, identifiers, documentation architecture and the first specification families are established, while the Studio now exercises substantially more of the intended lifecycle than the August 6 baseline recorded.

| Programme area | Status | Current summary |
|---|---|---|
| Documentation audit | **Completed** | Original English documentation was inventoried, classified and reorganised. |
| Governance foundation | **Largely completed** | Charter, lifecycle, versioning, style, terminology, registry, documentation architecture, specification template and code-signing policy are published. |
| Website/product synchronization | **Active and maintained** | The public Studio page and dated Studio status report track implemented product capabilities separately from normative conformance, with separate verified web, source, direct APK, desktop and Store identities. |
| Identifier migration | **Completed for active specifications** | Active specifications use the canonical `OMI-SPEC-*` allocation architecture. |
| Core semantic models | **In progress** | Identity/contributor and versioning/change models have substantive reference implementation evidence; translation, validation and collaboration/permission models are now Drafts, while canonical validation/authorization artefacts, independent fixtures and cross-server authorization remain incomplete. |
| Reference implementation | **Web RC6; last verified direct Android APK RC2; desktop beta/Preview** | Structured editing, multilingual UI/help, server-backed accounts, accepted-invitation live collaboration, peer review, native OJS/OMP integration, imports/exports, publisher profiles, search, desktop/mobile builds, cross-platform update notifications, immutable release provenance, nine domain-focused research modules, semantic source attribution for imported visuals, viewport-aware study notes and Android version-code diagnostics in Help are present. |
| Peer review | **Operational implementation** | Double-blind review foundations, reviewer workspaces, editor review dashboard and externally assigned review handling are implemented. Formal specification conformance remains future work. |
| OJS integration | **Operational / configuration-dependent** | The current OJS plugin source is 1.13.0.0; the Studio workflow provide signed author/editor/reviewer launch, scoped file transfer, native review forms, corrections, separated feedback and signed writeback; native OJS 3.5 E2E verification is green. Full profile coverage and conformance remain incomplete. |
| OMP integration | **Operational / configuration-dependent** | The current OMP plugin source is 1.8.0.0 (Preview); the Studio workflow provide signed author/editor/reviewer launch, monograph/publication/study mapping, assigned-study-only review access, native forms, corrections, separated feedback and signed writeback; native OMP 3.5 E2E verification is green. |
| Identity integrations | **Configuration-dependent** | ORCID OAuth deployment infrastructure and ROR/bibliographic identity foundations exist. Production configuration is deployment-specific. |
| Integration platform | **Operational foundation / configuration-dependent execution** | Integrations catalog, provider registry and provider authentication modes are present. Structured DeepL translation and provider-neutral agent execution are available when the corresponding external services are configured. |
| Multilingual product support | **Operational implementation** | Studio exposes 47 selectable interface languages with localized help and reviewed translation overlays. Normative specification bodies remain English. |
| Import/export | **Substantive implementation** | DOCX import and broad publication/export targets are implemented, including JATS, HTML, EPUB, printed and interactive PDF, IDML, XPress Tags, FrameMaker MIF, Scribus SLA and LaTeX-oriented outputs. |
| Desktop distribution | **Operational beta** | Windows, Linux and macOS packages are built automatically; desktop/cross-platform update notifications are implemented. Current release automation binds published tags to exact build commits and does not replace assets of existing releases. Code-signing work remains in progress. |
| Canonical schemas and conformance | **Draft suite implemented; release gate open** | OMI-SPEC-320@0.3.0 has a versioned Draft 2020-12 schema, 14 fixtures, strict parser and validator tests, CI enforcement, and a traceability register for all 72 normative requirements (10 tested, 33 partial, 29 untested). The approval recorded in issue #121 applies only to the 0.2.0 corpus; approval of the 0.3.0 profile and fixtures as an initial reviewable set is recorded in issue #135. Complete Studio behavior coverage, a shared validation-report schema, and independent implementation evidence remain pre-1.0 gates. |
| Independent implementations | **Not yet verified** | Interoperability evidence beyond the primary reference implementation remains required for OMI 1.0 confidence. |

## 4. Completed foundation work

Published governance and architecture foundations include:

- [OMI Charter](/docs/governance/charter);
- [Architecture Audit](/docs/governance/architecture-audit);
- [Specification Lifecycle](/docs/governance/specification-lifecycle);
- [Versioning Policy](/docs/governance/versioning-policy);
- [Specification Style Guide](/docs/governance/style-guide);
- [Terminology and Definitions](/docs/governance/terminology);
- [OMI Specification Registry](/docs/governance/specification-registry);
- [Documentation Architecture](/docs/governance/documentation-architecture);
- [OMI Specification Template](/docs/governance/specification-template);
- [OMI Implementation Status Matrix](https://openmanuscript.org/docs/governance/implementation-status-matrix/);
- [Studio Implementation Status](/docs/governance/studio-implementation-status);
- [Code Signing Policy](/docs/governance/code-signing-policy);
- [Integration Implementation Status](/docs/integrations/implementation-status).

The documentation site also provides a canonical sidebar architecture, stable documentation routes, English/Hungarian/German site navigation and explicit separation between normative specification status and product implementation status.

## 5. Current specification architecture

The canonical specification family is organised by permanent identifier range.

### 5.1 Foundations and core semantic models

| Identifier | Specification | Allocation | Current state |
|---|---|---|---|
| `OMI-SPEC-000` | Core Principles | Active | Draft |
| `OMI-SPEC-100` | Document Model | Active | Draft |
| `OMI-SPEC-110` | Anchor Model | Active | Draft |
| `OMI-SPEC-120` | Scholarly Object Model | Active | Draft |
| `OMI-SPEC-130` | Annotation Model | Active | Draft |
| `OMI-SPEC-140` | Metadata Model | Active | Draft |
| `OMI-SPEC-150` | Identity and Contributor Model | Active | Draft |
| `OMI-SPEC-160` | Versioning and Change Model | Active | Draft |
| `OMI-SPEC-170` | [Translation Model](https://openmanuscript.org/docs/specifications/translation-model/) | Active | Draft 0.1.0 |
| `OMI-SPEC-180` | [Validation Model](https://openmanuscript.org/docs/specifications/validation-model/) | Active | Draft 0.1.0 |
| `OMI-SPEC-190` | [Collaboration and Permission Model](https://openmanuscript.org/docs/specifications/collaboration-permission-model/) | Active | Draft 0.1.0 |

### 5.2 Scholarly workflow, references and publishing

| Identifier | Specification | Allocation | Current state |
|---|---|---|---|
| `OMI-SPEC-200` | Review Model | Active | Draft |
| `OMI-SPEC-210` | Citation Model | Active | Draft |
| `OMI-SPEC-220` | Bibliographic Record Model | Active | Draft |
| `OMI-SPEC-221` | Reference Library and Registry Architecture | Active | Draft |
| `OMI-SPEC-230` | Publishing Model | Active | Draft |
| `OMI-SPEC-240` | Rendering and Publication Profile Model | Active | Draft |

### 5.3 Platform, exchange and conformance

| Identifier | Specification | Allocation | Current state |
|---|---|---|---|
| `OMI-SPEC-300` | Plugin Architecture | Active | Draft |
| `OMI-SPEC-310` | Platform API | Active | Draft |
| `OMI-SPEC-320` | File Format | Active | Draft |
| `OMI-SPEC-330` | Container Architecture | Active | Draft |
| `OMI-SPEC-340` | Import and Export Model | Active | Draft |
| `OMI-SPEC-350` | Capability and Conformance Model | Active | Draft |

The registry remains authoritative when this summary and the registry differ.

## 6. Reference implementation baseline

Open Manuscript Studio now provides evidence across much more of the scholarly workflow than the initial alpha editor baseline.

### 6.1 Authoring and document handling

Current implementation evidence includes structured rich-text editing, semantic manuscript sections and blocks, stable identifiers, revision history, notes/citations, document navigation, structured search/replace, DOCX import and portable/local-first desktop storage.

### 6.2 Identity and accounts

Server-backed account and profile infrastructure exists alongside OMI agent/contributor separation. ORCID OAuth deployment support and ROR-related affiliation/identity foundations are present, subject to deployment configuration.

### 6.3 Multilingual operation

The Studio supports 47 selectable interface languages, localized help and multilingual manuscript workflows. This is product implementation evidence; it does not mean the full normative OMI specification suite has official translations.

### 6.4 Review and editorial workflow

Double-blind peer review foundations are implemented with authenticated review APIs, anonymity projections, reviewer workspaces, editor-facing review dashboards and support for externally assigned review contexts. In addition, DNS-verified journals and presses without OJS/OMP can use the Studio-native workflow for submission, reviewer assignment, author revision, immutable revision-bound editorial acceptance and verified-domain publication. These capabilities materially advance the reference implementation beyond the earlier exploratory review baseline.

### 6.5 Publishing-platform integration

OJS and OMP are operational external workflow integrations. Both provide signed role-aware launch, scoped file access, native review forms, corrections, separated author/editor feedback and signed review writeback, with native end-to-end verification against PKP 3.5. OJS remains authoritative for journal workflow and OMP for monograph workflow, while Studio remains authoritative for Studio-native manuscript and review state. OMP additionally preserves monograph/publication/study mapping and restricts reviewers to the assigned study.

### 6.6 Publishing outputs

The Studio supports multiple publication-oriented outputs and profiles, including JATS XML, HTML5, DOCX, EPUB, PDF and several DTP-oriented formats. PDF output distinguishes print/archive documents, where active links are removed, from interactive documents that preserve usable internal and external links. This implementation must still be mapped to formal import/export and conformance requirements before OMI 1.0.

ICC-managed PDF/X-4 and PDF/X-1a targets, configurable inks, crop/registration/bleed marks, CMYK and gray control strips, fold marks and job tickets for AM/FM/hybrid RIP screening. An eight-page PDF/X-4 proof and marks were observed in production; long documents and independent PDF/X validation remain open. The press proof is not a contract proof and requested screening is executed by the printer RIP, not baked into the PDF. See [29 November update](/docs/studio/updates/2026-11-29).

### 6.7 Desktop distribution

Tauri desktop builds are produced for Windows, Linux and macOS, with Android built from the same shared release line and an iOS/iPadOS simulator smoke target in CI. Cross-platform update notifications are implemented. Current release automation binds a release tag to the exact successful build commit and treats already published assets as immutable. Windows code-signing preparation is underway; unsigned or not-yet-reputation-established builds may still trigger platform warnings.

## 7. OMI 1.0 objectives

The OMI 1.0 programme must:

1. maintain a stable and understandable specification hierarchy;
2. preserve one canonical document and route for each normative concept;
3. use permanent identifiers consistently across prose, schemas, examples and tests;
4. advance draft translation and validation models to reviewed interoperable schemas, and complete remaining collaboration and rendering requirements;
5. migrate active Draft specifications to the canonical specification structure;
6. publish canonical machine-readable schemas and controlled vocabularies;
7. provide valid, invalid, minimal, comprehensive, multilingual and discipline-sensitive examples;
8. define explicit conformance classes and testable requirements;
9. document compatibility, migration, error handling and information-loss behaviour;
10. map substantive Studio behaviour to specification requirements without treating implementation as normative authority;
11. validate specifications through reference and independent implementations;
12. establish governance capable of maintaining the standard after version 1.0.

## 8. Programme phases

### Phase 1 — Documentation audit

**Status:** Completed

The original documentation was inventoried, classified and reorganised. Identifier conflicts, duplicates and missing areas were identified and documented.

### Phase 2 — Governance foundation

**Status:** Largely completed

Core governance, lifecycle, versioning, terminology, registry, style and documentation architecture are published.

Remaining priorities include a more explicit contribution/decision process, implementation/conformance policy and formal approval rules for later lifecycle transitions.

### Phase 3 — Structural refactoring and status hygiene

**Status:** Largely completed; continuous maintenance required

Canonical routes, specification identifiers and documentation categories are established. Product implementation status, integration status and normative specification status are now documented separately.

Remaining work includes automated checks for stale status dates, broken links, duplicate identifiers and registry/path drift.

### Phase 4 — Core model completion

**Status:** In progress

Identity/contributor and versioning/change implementation evidence is substantial. Next specification work should consolidate requirements for working-state batching, checkpoint semantics, tombstones, state digests, stable anchoring, validation and explicit requirement mapping.

Exit criterion: a minimum semantic manuscript, its objects, contributors, identifiers, versions and changes can be represented and validated without relying on undocumented implementation behaviour.

### Phase 5 — Workflow, permissions and multilingual semantics

**Status:** Implementation ahead of specification in several areas

Peer review, accepted-invitation live collaboration, scoped server access, roles and multilingual product behaviour exist in Studio. The [OMI-SPEC-170 Draft](https://openmanuscript.org/docs/specifications/translation-model/) and [OMI-SPEC-190 Draft](https://openmanuscript.org/docs/specifications/collaboration-permission-model/) provide separate semantic contracts; neither feature availability nor a Draft constitutes formal conformance.

Priority: review OMI-SPEC-170 and OMI-SPEC-190 together; formalize manuscript/section/translation/review scopes, deny-by-default action evaluation, invitation acceptance, active-session revocation, reviewer anonymity, accountable delegation, policy epochs and confidential audit evidence. Publish canonical grants/decision/event schemas and adversarial cross-API/export tests; establish independent interoperability evidence.

Exit criterion: collaboration, review, annotation, permission and multilingual relationships are representable as structured, version-aware scholarly objects.

### Phase 6 — Bibliography and citation completion

**Status:** Product implementation ahead of specification in reference-library reuse

Citation and bibliographic models exist, and Studio now implements an account-level personal reference library whose records can be reused across manuscripts with per-document bibliography selection.

Priority: standardize the implemented separation between citation occurrences, portable document records and reusable account-level libraries; define source provenance, identifier reconciliation, deduplication, synchronization/conflict semantics and caching without making one hosted account service normative.

The reference implementation now demonstrates this direction across documents as well: a work can be curated once in the author's personal library, copied as a portable record snapshot into multiple manuscripts, cited repeatedly, and independently included or excluded from each document bibliography when it is not cited.

### Phase 7 — Validation, rendering and publication profiles

**Status:** Product implementation partially ahead of specification

Publishing profiles and broad export behaviour exist in Studio. OMI-SPEC-180 is now a Draft, backed by a proposed Studio experimental report profile; canonical report schema, approved fixtures, independent validation and complete release-gate mapping are still outstanding.

Priority: review the [OMI-SPEC-180 Draft](https://openmanuscript.org/docs/specifications/validation-model/), standardize versioned report/profile manifests, semantic-source binding, errors/warnings, outcome versus completeness, deterministic output, normative fixtures and independent validators. [Studio PR #783](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/783) is experimental evidence, not conformance.

Exit criterion: implementations can determine whether a manuscript satisfies a declared profile and generate outputs without silently changing the semantic source.

### Phase 8 — Canonical schemas and examples

**Status:** Initial OMI-SPEC-320 schema and fixture corpus published; suite-wide work remains open

OMI-SPEC-320@0.3.0 now has a versioned Draft 2020-12 schema, a 14-fixture corpus, strict parser and validator tests, CI enforcement, and requirement traceability. The 0.2.0 corpus approval is recorded in issue #121; the 0.3.0 profile and corpus are approved as an initial reviewable set under issue #135. Studio main already declares the 0.3.0 runtime/schema boundary. The separate core review profile adds partial structural/metadata evidence for 000/120/100/140. Remaining work includes complete behavioral coverage, other model schemas, explicit migration evidence and independent validation.

Exit criterion: independent implementations validate the same version-pinned fixtures and obtain equivalent structural results.

### Phase 9 — Import, export and interoperability mappings

**Status:** Reference implementation active; normative model incomplete

Studio already exercises DOCX import and multiple publishing exports. [OMI-SPEC-340 — Import and Export Model](https://openmanuscript.org/docs/specifications/import-export-model/) is now a Draft 0.1.0 contract for mapping, non-destructive processing, loss reporting, provenance and round-trip assessment. Versioned schema artifacts, format-specific mappings, executable fixtures and independent interoperability evidence are still required.

Priority mappings include JATS XML, HTML, DOCX, EPUB, CSL JSON/BibTeX/RIS where applicable, Crossref/DataCite metadata, OJS exchange and preservation packages.

Exit criterion: unsupported constructs, omitted history and information loss are explicit and testable rather than silent.

### Phase 10 — Integration profiles and interoperability

**Status:** OJS and OMP operational; other profiles incomplete

The platform-neutral integration architecture and OJS/OMP profiles have substantive implementation evidence, including native PKP 3.5 end-to-end tests. Cross-version compatibility, deployment hardening and formal conformance remain active work.

Priorities:

- harden OJS and OMP round-trip, review integration and cross-version compatibility;
- document deployment, recovery and operator diagnostics for both PKP connectors;
- define capability discovery/version negotiation;
- formalize provider authentication modes;
- mature cloud, identity, translation and repository adapters;
- preserve strict no-cross-database coupling.

Exit criterion: at least two independently meaningful external workflow integrations demonstrate the same platform-neutral OMI principles.

### Phase 11 — Capability and conformance testing

**Status:** Draft conformance profile and executable fixture suite available; the 0.2.0 corpus approval and 0.3.0 initial reviewable-set approval are recorded in issues #121 and #135; formal OMI 1.0 approval and Stable release remain open.

The Implementation Status Matrix and Studio status reports provide evidence baselines, but focused unit tests do not constitute OMI conformance testing.

[OMI-SPEC-350 — Capability and Conformance Model](https://openmanuscript.org/docs/specifications/capability-conformance-model/) now defines a Draft 0.1.0 vocabulary for capability disclosures, scoped claims, test suites, evidence and independent verification. Remaining deliverables include approved machine-readable schemas and conformance suites, full requirement-mapped results, an adopted shared validation-report format, documented deviations and independent implementation evidence.

Exit criterion: OMI 1.0 behaviour is demonstrated through executable, versioned evidence rather than prose alone.

### Phase 12 — Independent implementation and public review

**Status:** Planned

The project should seek external implementers, PKP/community review and interoperability prototypes before declaring OMI 1.0 stable.

Deliverables include Review Candidate documents, public normative review, resolved substantive comments, migration guidance and implementation reports.

### Phase 13 — OMI 1.0 release

**Status:** Planned

Deliverables:

- Stable specification suite;
- canonical schemas and examples;
- conformance test release;
- versioned website publication;
- archived and reproducible release package;
- implementation-status report;
- governance and maintenance plan for the 1.x series.

Exit criterion: the governing process formally approves the suite as Stable and publishes a reproducible OMI 1.0 release.

### Phase 14 — Official translations

**Status:** Product localization advanced; normative document translation deferred

Studio interface/help localization and website navigation demonstrate multilingual implementation capability. Full official translations of normative specifications should follow stabilization of the English 1.0 suite to avoid maintaining divergent normative texts during rapid Draft evolution.

## 9. Immediate priorities

The [core review programme](https://openmanuscript.org/docs/governance/core-model-readiness/) now pins all 24 model/source versions and Studio evidence. The 000/120/100/140 Draft rewrites, 66-requirement inventory and 22-fixture review profile are prepared. Continue with requirement applicability and public review before promoting lifecycle states; apply the documented foundation-first order. Security and production fixes remain continuous.


The highest-value next steps are:

**Additional reference-product acceptance track:** verify a complete journal issue and monograph, implement bounded asynchronous press jobs with safe cancellation and progress, exercise printer preflight, and complete physical-device and PKP role/translation acceptance. This track supplements, not replaces, normative release criteria.

1. finish production hardening of server-side persistence and the remaining database integration work;
2. map operational peer-review behaviour back to `OMI-SPEC-200` requirements;
3. harden OJS synchronization and document verified compatibility boundaries;
4. harden OMP cross-version compatibility, deployment and recovery against the published profile;
5. review the [OMI-SPEC-190 Draft](https://openmanuscript.org/docs/specifications/collaboration-permission-model/) and OMI-SPEC-170/180; publish canonical authorization/grant/invitation/audit vocabularies, versioned fixtures and requirement-mapped tests for review anonymity and membership revocation;
6. maintain the versioned OMI-SPEC-320 schema/fixture set through review, and publish canonical schemas and fixtures for the other applicable specifications;
7. advance the OMI-SPEC-340 Draft mapping, loss-report and round-trip contracts into reviewable schemas and test fixtures, while mapping Studio implementation evidence;
8. complete Windows release-signing integration after signing-service approval;
9. continue integration-provider work while keeping vendor credentials and authentication models isolated;
10. recruit at least one independent implementation or interoperability prototype before OMI 1.0.

### Collaboration and permission milestones (OMI-SPEC-190)

| Milestone | Evidence required | Status |
|---|---|---|
| C1 — Semantic Draft | Scoped grants, effective actions, invitations, revocation, confidentiality, revisions and federation boundaries in a public Draft | **Proposed Draft 0.1.0** |
| C2 — Canonical contract | Reviewed versioned grant, invitation, decision and audit schemas; controlled action vocabulary and policy epoch semantics | **Open** |
| C3 — Adversarial verification | Executable negative fixtures for pending/expired invitations, cross-manuscript access, viewer WebSocket writes, role escalation, revoke/reconnect and double-blind leaks | **Open** |
| C4 — Studio evidence | Requirement-to-code/test mapping covering REST, WebSocket, export, review projection, local/offline paths and revision checkpoints | **Partial; not conformance** |
| C5 — Independent interoperability | At least one non-Studio implementation or interoperable validator demonstrates scoped grant and denial semantics across a second authority | **Not verified** |

OMI 1.0 collaboration readiness requires C2–C5 evidence; live co-editing alone cannot satisfy the standard. Existing local editing and portable semantic manuscripts must remain available without a central collaboration server.

## 10. Release criteria for OMI 1.0

OMI 1.0 MUST NOT be declared Stable merely because Open Manuscript Studio is feature-rich.

A 1.0 release requires, at minimum:

- a complete defined core specification scope;
- stable permanent identifiers and canonical routes;
- canonical machine-readable schemas;
- explicit versioning and compatibility rules;
- validation semantics and conformance classes;
- canonical collaboration authorization, invitation/revocation, confidentiality and audit semantics with independently executable negative tests;
- normative import/export behaviour for declared mappings;
- executable conformance fixtures and tests;
- documented implementation evidence from Studio;
- meaningful independent implementation or interoperability evidence;
- public review with no unresolved issue known to prevent interoperable implementation;
- reproducible release artifacts and post-1.0 governance.

## 11. Status maintenance policy

This roadmap should be updated when programme priorities or release criteria change. Fast-moving product details should primarily be updated in [Studio Implementation Status](/docs/governance/studio-implementation-status) and [Integration Implementation Status](/docs/integrations/implementation-status), then reflected here when they materially affect the OMI 1.0 programme.

This separation is intentional: the roadmap describes where the standard is going, while the dated status reports describe what the current reference implementation can actually do.
