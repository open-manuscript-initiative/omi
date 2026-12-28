---
id: implementation-status-matrix
title: OMI Implementation Status Matrix
sidebar_label: Implementation Status Matrix
description: Version-pinned evidence inventory for all 26 OMI models, with core review coverage and explicit maturity gates.
---

import StudioSpecChanges from '@site/src/components/StudioSpecChanges';
import EvidenceLink from '@site/src/components/EvidenceLink';

# OMI Implementation Status Matrix

## Studio 1.0.0 results {/* #studio-1-0-0 */}

The [stable release](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/43a6f6363984c995edee4d226112ac8c0cc394f7) passed [389 tests in 26 suites](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52279513833/job/161676025861) on 28 December 2026. Each suite covers selected behaviour in one Draft. The registry lists **795 requirements**. A test may exercise several rules or only part of one.

The review links 24 suites to selected requirements. **SPEC-220** covers bibliographic lookup with sample records. **SPEC-310** checks the client when it switches servers. Those two results are related evidence only. They leave local record conflicts and server authorization open.

[The separate publication exchange](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52279513833/job/161676349363) passed 63 synthetic checks for REQ-PRJ-021 and REQ-PRJ-022 against [OMI 8cde89d](https://github.com/open-manuscript-initiative/omi/tree/8cde89d70a73264e264c3cbd3123f220d013a599). The selected-row ordering check also passed. Both results are separate from the 389 Studio tests.

<EvidenceLink file="studio-spec-reconciliation-2026-12-28.json">Download the Studio 1.0.0 review and test counts (JSON)</EvidenceLink>. The table at the top of the page distinguishes the release from live Studio runs and OMI reference tests.

### Additional tests after the stable release {/* #studio-220-310 */}

All 404 tests passed in the [Studio PR #1665 run](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52363165270/job/161960050761). Each expanded suite includes both the earlier cases and the new ones.

- **SPEC-220 · 17/17.** The 7 new tests include reopening a manuscript where two records share a DOI. Each citation keeps its local target and page number.
- **SPEC-310 · 9/9.** The 8 new tests exercise server message routes and connection tickets after permission changes. Session lookup and storage are simulated.

The <EvidenceLink file="studio-spec-220-310-2026-12-28.json">supplementary report (JSON)</EvidenceLink> lists the requirements touched by the two suites. The findings cover only the behaviour tested.

## Studio change review {/* #studio-changes */}

The latest accepted Studio interval highlights specifications for editorial review. File and test counts describe changes. They do not establish conformance or change a Draft’s status. See the JSON for individual paths and unresolved references.

<StudioSpecChanges locale="en" />

### SPEC-350 and SPEC-360 · Publication checks

[Studio #1625](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1625) and [OMI #436](https://github.com/open-manuscript-initiative/omi/pull/436) cover reviewed metadata, graphs, mechanics tables, code tables and charts. Even an omitted edit invalidates approval. A separate local comparison shows whether the selected output changes. The mechanics adapter accepts resource versions 1 and 2 inside the 0.1.0 envelope.

The live rows for SPEC-350 and SPEC-360 show the Studio suite and the cross-repository export check separately. Follow the run for individual synthetic cases. The last accepted editorial review can cover an older revision. These results establish neither authority to publish nor complete conformance.

### SPEC-360 · Verify a linked project write

Studio compares the selected file byte for byte after writing. **Save write receipt** exports the size and SHA-256 digest. The [offline checker](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph/visual) compares the file with the receipt and optionally an independently kept original. A cache save cannot issue this receipt. A match does not establish remote upload completion.

Use **Check a saved receipt** in Studio to read the linked file again or select a separate file without importing it. Both checkers identify a matching backup even if the primary file is damaged. They leave both copies and pending decisions untouched.

[Readback profile](https://github.com/open-manuscript-initiative/omi/blob/main/tests/project-graph/linked-readback.md) · [Receipt schema](https://openmanuscript.org/schemas/linked-project-readback-0.1.schema.json)

### SPEC-360 · Resume a graph review

The [offline reviewer](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph/visual) can save unfinished decisions and their undo history separately from the project. Reopen the same three files in the same order and source mode, inspect the summary and confirm before replacing current decisions. A changed input or different review cannot reuse the checkpoint. Only a complete, validated graph can be exported as a project.

On 21 December 2026 all 31 synthetic checkpoint cases passed. The file contains decision history and fingerprints. Keep it private. The checksum detects damage but cannot identify its author. This experiment covers local review under Draft 0.3.0.

Use **Compare decisions** when another reviewer has worked on the same three versions. Select answers to open questions together. Changing an existing answer requires selecting it individually. Each accepted choice can be undone separately. [Decision table](https://github.com/open-manuscript-initiative/omi/blob/main/tests/project-graph/reconciliation.md)

Choose two to eight files in **Load decisions** to review them together. Bulk selection covers only open questions with the same answer in every file. Missing or conflicting answers and changes to existing choices require individual review. If any file fails verification, the current review stays intact.

If the linked project changes during review, **Refresh comparison** reads the new version. **Review previous answers** offers decisions only where all three values still match. Select them explicitly. A saved decision file still requires its original inputs.

After reopening, **Recover earlier decisions** uses a private copy of the earlier remote project and one to eight matching decision files. Keep the original base, local version and source mode. Only unchanged questions are eligible. The optional remote copy contains the entire project.

After the first decision, Studio and the offline reviewer save progress on this device for seven days. Reopen the same versions and source mode in the same profile. **Review autosave** lets you inspect the last completed save and resume or take selected answers. The linked project remains unchanged. Keep a separate decision file if you need a backup.

<EvidenceLink file="graph-review-checkpoint-2026-12-21.json">Checkpoint assessment</EvidenceLink> · [Decision file schema](https://openmanuscript.org/schemas/graph-review-checkpoint-0.1.schema.json)

### SPEC-360 · Visual graph comparison

The [offline reviewer](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph/visual) compares the common base with two edited research projects. Open the Hungarian HTML file from the graph review workflow artifact to try the sample or load three JSON files. Pending choices temporarily show the other version in the preview. You can undo and redo decisions until you start a new review or close the page. Only a complete, validated result can be downloaded as a copy. This prototype does not write to Studio or cloud storage.

### SPEC-360 · Individual names, sources and graph attributes

On 21 December 2026 all 46 item cases and the 80 earlier record and field cases passed. The reference reviewer combined independent name variants, retained source files with the same name but different IDs and kept each Gephi attribute with its type. In 4,225 additional insertion tests it preserved both editors’ order or requested a decision when the orders conflicted.

A source is free text unless the caller explicitly selects one citation per line. Ambiguous changes to a list require a choice for the list. The tests used synthetic data on Linux and the Studio project reader. Live collaboration requires a separate test.

<EvidenceLink file="project-graph-items-2026-12-21.json">Record, field and item assessments</EvidenceLink> · [Item decisions](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph#item-level-decisions)

### SPEC-360 · Concurrent edits to fields in one graph record

On 21 December 2026 all 40 field cases and 40 record regression cases passed. When one editor changed a birth date and another supplied the source, both values survived a local save and reopening with the Studio reader. Two different birth dates required a decision on that field alone. The review retained independent changes to the same person or relationship.

The reviewer keeps the endpoints, direction, type, pedigree and family ID of a relationship together. It checks the resulting graph again after manual choices. These tests cover the reference code with synthetic data on Linux. Live Studio collaboration requires separate testing.

<EvidenceLink file="project-graph-fields-2026-12-21.json">Record and field assessments</EvidenceLink> · [Field decisions and examples](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph#field-level-decisions)

### SPEC-360 · Concurrent edits to a single graph

On 21 December 2026 all 40 reference cases passed with the [Studio graph model](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/aff72b32d19a25f2b6a401ec5494c95210867acf/src/modules/genealogy). The reviewer combined independent node and edge edits by ID and requested a choice for conflicting records. It rejected missing endpoints and ancestry cycles, including those introduced by a manual choice. The Studio reader reopened the combined project after a conditional SQLite save. Both original versions remained available.

The measurement covers synthetic projects on Linux. It excludes live Studio collaboration and hosted storage.

<EvidenceLink file="project-graph-2026-12-21.json">Graph review report</EvidenceLink> · [Decision rules and reproduction](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph)

### SPEC-360 · Concurrent edits and revision conflicts

On 21 December 2026 the reference reviewer passed 24 cases. A change to the beam and a separate change to the graph produced a combined proposal in either order. Different changes to the same resource required a decision. A decision from a previous revision could not authorize a new proposal.

Five SQLite tests released two writers after both had read the same revision. Only one initial write succeeded. Both candidates survived reopening. A third write invalidated an earlier proposal even when a subsequent undo restored the original bytes. The exercise used local synthetic data on Linux. Studio collaboration and hosted storage require separate tests.

<EvidenceLink file="project-concurrency-2026-12-21.json">Concurrent editing report</EvidenceLink> · [Decision rules and reproduction](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-concurrency)

### SPEC-360 · Project archives and local save receipts

On 21 December 2026 the reference reader passed 21 archive checks. The 1,703-byte sample kept the beam inline and stored the graph and an unknown resource as separate files. The project ID and all three resource IDs survived. The reader detected missing, undeclared and changed files without extracting them.

All 11 local readback checks passed. A separate process wrote and synchronized the file. The consumer compared the receipt and reopened bytes with the original. It rejected an older revision even when paired with its own matching receipt. These results cover a restricted ZIP profile on Linux. Studio archive support, cloud saves and recovery after power loss remain unverified.

<EvidenceLink file="project-archive-2026-12-21.json">Archive and receipt report</EvidenceLink> · [Profile and reproduction](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-archive)

### SPEC-360 · Nextcloud restart

On 21 December 2026 the [Studio WebDAV adapter](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/72bbfcc6ef587c8bdf710d0951b60b347145cbe6/server/src/cloud/providers/webdav/WebDavProvider.ts) passed eight checks against an isolated Nextcloud 33.0.12.2 instance. After a container restart, two accounts retrieved distinct objects with the same name. The recovery check rejected a truncated backup and a different project. The mechanics adapter reopened the verified mixed project in a new local process.

Ten offline tests exercised the OneDrive, Dropbox and Google Drive adapter paths and configuration checks. External accounts remain unverified. The isolated run covers parts of REQ-PRJ-010, 011, 026 and 027. It does not establish recovery after disk loss.

<EvidenceLink file="project-provider-nextcloud-2026-12-21.json">Nextcloud report</EvidenceLink> · [Run](https://github.com/open-manuscript-initiative/omi/actions/runs/50738389166) · [Read-only external tests](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-recovery/providers)

### SPEC-360 · Browser and cloud recovery

On 21 December 2026 two [GitHub Actions jobs](https://github.com/open-manuscript-initiative/omi/actions/runs/50729652418) ran 17 cases with Chrome 159 on Linux. All passed. The first job exported a synthetic 1,127-byte project. The second downloaded it from GitHub Actions artifact storage, checked its size and SHA-256 against a separate receipt, and restored it in an empty profile. After another restart the edited beam, graph and unknown resource matched the expected revision.

| Scope | Passed | Observation |
|---|---:|---|
| Browser | 5/5 | Restart, separate storage keys, exhausted quota, corrupt entry and complete export. |
| Local WebDAV | 5/5 | A disconnected write kept the local copy. A stale conditional write returned HTTP 412 and both revisions survived. |
| Cloud transfer | 7/7 | Rejected truncated, modified, foreign and stale backups before replacing local data. |

The Studio adapter ran with a reference transport. This covers parts of REQ-PRJ-010, 011, 013, 014, 026 and 027. It does not certify hosted WebDAV, OneDrive, Dropbox, Google Drive, the full Studio UI or recovery from power loss.

<EvidenceLink file="project-portability-send-2026-12-21.json">Sender report</EvidenceLink> · <EvidenceLink file="project-portability-receive-2026-12-21.json">Recipient report</EvidenceLink> · [Reproduction steps](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-recovery/browser)

### SPEC-360 · Project recovery after a process restart

On 21 December 2026 the [Studio mechanics adapter](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/72bbfcc6ef587c8bdf710d0951b60b347145cbe6/src/modules/mechanics/project.ts) passed 13 cases on Linux with Node 24 and file-backed Web Storage. After a forced stop between writing a second project and selecting it, the previous project reopened. A beam edit preserved the graph and the unknown resource. Six damaged or missing entries produced errors without opening the fallback project.

The cases cover parts of REQ-PRJ-011, 026 and 027. The SPEC-350 assessment applies only to this adapter revision and synthetic local data. The earlier process test excluded browsers, cloud storage and power loss. <EvidenceLink file="project-recovery-2026-12-21.json">Recovery report</EvidenceLink> · [Reproduction steps](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-recovery).

## Specification versions in Studio 1.0.0 review — 2026-12-28

The 26 active Drafts below reflect the current registry. Historical evidence retains its original scope. [Canonical registry](https://openmanuscript.org/docs/governance/specification-registry/).

{/* current-draft-versions:start */}

| Identifier | Model | Current Draft |
|---|---|---|
| `OMI-SPEC-000` | Core Principles | 0.3.0 |
| `OMI-SPEC-100` | Document Model | 0.2.0 |
| `OMI-SPEC-110` | Anchor Model | 0.2.0 |
| `OMI-SPEC-120` | Scholarly Object Model | 0.3.0 |
| `OMI-SPEC-130` | Annotation Model | 0.3.0 |
| `OMI-SPEC-140` | Metadata Model | 0.2.0 |
| `OMI-SPEC-150` | Identity and Contributor Model | 0.2.0 |
| `OMI-SPEC-160` | Versioning and Change Model | 0.2.0 |
| `OMI-SPEC-170` | Translation Model | 0.3.0 |
| `OMI-SPEC-180` | Validation Model | 0.2.0 |
| `OMI-SPEC-190` | Collaboration and Permission Model | 0.2.0 |
| `OMI-SPEC-200` | Review Model | 0.2.0 |
| `OMI-SPEC-210` | Citation Model | 0.3.0 |
| `OMI-SPEC-220` | Bibliographic Record Model | 0.2.0 |
| `OMI-SPEC-221` | Reference Library and Registry Architecture | 0.2.0 |
| `OMI-SPEC-225` | Source and Derivation Model | 0.3.0 |
| `OMI-SPEC-230` | Publishing Model | 0.4.0 |
| `OMI-SPEC-240` | Rendering and Publication Profile Model | 0.4.0 |
| `OMI-SPEC-300` | Plugin Architecture | 0.2.0 |
| `OMI-SPEC-310` | Platform API | 0.2.0 |
| `OMI-SPEC-311` | Open Compute Interface | 0.1.0 |
| `OMI-SPEC-320` | File Format | 0.3.0 |
| `OMI-SPEC-330` | Container Architecture | 0.2.0 |
| `OMI-SPEC-340` | Import and Export Model | 0.8.0 |
| `OMI-SPEC-350` | Capability and Conformance Model | 0.3.0 |
| `OMI-SPEC-360` | Research Project Model | 0.3.0 |

{/* current-draft-versions:end */}

The inventory now contains 795 IDs. SPEC-350 separates module, operation and execution evidence. SPEC-360 covers targeted edits, preservation and recovery. The [mechanics adapter](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/82d41af73c1a926bbbe94c3a36a5c58d708e93eb/src/modules/mechanics/project.ts) is a source observation only. That review did not execute the adapter. <EvidenceLink file="module-review-2026-12-20.json">Review supplement</EvidenceLink>.

[SPEC-311 offline coverage](/docs/specifications/open-compute-interface/#offline-coverage) now includes executable cases for all 39 requirement groups. The original suite covers parts of 26 groups. Another 187 synthetic cases exercise the remaining 13. Independent interoperability and operational tests remain open. [Test index](https://openmanuscript.org/examples/open-compute/coverage-1.json).

### SPEC-311 reference providers

A Python client connected over HTTPS to three locally running Studio services. The [Linux run](https://github.com/open-manuscript-initiative/omi/actions/runs/50692343308/job/156422258995) used the stock launchers and Unix sockets. Each service received 1, 4, 8 and 16 concurrent submissions in successive bursts. At peak, the client released 48 submissions together.

| Profile | Submitted | Verified PDFs | Busy (429) | Burst duration |
|---|---:|---:|---:|---:|
| Fixed specimen | 29 | 4 | 25 | 2.66–2.91 s |
| Institutional | 29 | 4 | 25 | 2.62–2.88 s |
| Personal | 29 | 4 | 25 | 2.65–2.91 s |

Each service has one active slot. Duration runs from the first upload through the post-deletion check and includes PDF verification. Both private services withheld late results after cancellation and returned 503 at admission when their workers stopped. The load figures exclude those checks and four rejected source inputs. This test measures one implementation under short bursts. Sustained capacity and operating-system isolation require separate evidence.

[Unix socket measurements](https://openmanuscript.org/evidence/compute-loopback-311-unix-1.json) · [Separate run with standard streams](https://openmanuscript.org/evidence/compute-loopback-311-stdio-1.json)

**Draft 0.4.0.** SPEC-230 adds scoped illustrated delivery and partial-result requirements. SPEC-240 adds separate evidence for the visible identifier and link target. These checks do not certify a live receiver or independent conformance.

**SPEC-230 Draft 0.3.0.** The receipt checker distinguishes an unknown delivery outcome, receiver-reported reuse, matching native proof identities and conflicting transfers. The native print and interactive PDF retry tests cover an OJS article and a whole OMP monograph on 3.5.0-6.

**9 December update · SPEC-170 Draft 0.3.0.** Three reference cases cover saving and reopening a split translation, retaining a stale review after a target edit, and reevaluating English and German variants after a shared source edit. These cases exercise the snapshot profile. Interchange with a second implementation remains to be tested.

## Studio reconciliation — 2026-12-14 {/* #studio-reconciliation-2026-12-14 */}

All 25 Drafts registered on that date were compared with Studio main at [e18ddd5](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e18ddd5df85357dfc3abd415a973ddd99058500c), including the [LCC-01–13 review](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/lcc-program-review.md). The 14 December inventory contained 750 requirement IDs. This is a dated reconciliation of the affected boundaries, not a result for each requirement. Bounded evidence references specific Studio behavior; related behavior is not a new specification implementation claim. No new claim does not mean unsupported.

<EvidenceLink file="studio-spec-reconciliation-2026-12-14.json">Machine-readable review with pinned source links</EvidenceLink>.

{/* studio-spec-review:start */}

| Specification | Evidence level | Current boundary or next check |
|---|---|---|
| `OMI-SPEC-000` | Related only | Local execution and explicit remote approval strengthen the boundary; compare protected projections across independent exporters. |
| `OMI-SPEC-100` | Related only | The offline reader is read-only. Verify editable structure and note identities after a cold start separately. |
| `OMI-SPEC-110` | No new claim | No new anchor-resolution contract; test split/merge and Unicode range rebinding on a common fixture. |
| `OMI-SPEC-120` | Related only | Article, issue, representation and dependent image identities remain distinct in PKP delivery. Verify portable object identity separately. |
| `OMI-SPEC-130` | Related only | Reader outputs continue to use public projections; test private review and annotations on every enabled publication target. |
| `OMI-SPEC-140` | Bounded evidence | OJS supplies article and issue DOI assertions separately. Compare the displayed DOI, target and metadata against one source; do not infer registration. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/adr-038-live-publication-ojs-handoff.md) |
| `OMI-SPEC-150` | Related only | Institutional native export checks membership in simulation only. Verify identity and permission changes against the real authority later. |
| `OMI-SPEC-160` | Bounded evidence | Collaborative export suppresses stale results in the two-browser fixture. This does not establish a portable revision history. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/lcc-program-review.md) |
| `OMI-SPEC-170` | Bounded evidence | The Studio split-target implementation follows the earlier Draft cases. A second implementation must still reopen and review the same ordered translation. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/adr-029-translation-export-and-application-boundaries.md) |
| `OMI-SPEC-180` | Bounded evidence | Local JATS/EPUB checking binds an artifact digest; receiver and independent PDF/X findings are separate evidence. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/local-publication-validation.md) |
| `OMI-SPEC-190` | Related only | Processor selection does not grant publication or institutional rights. Verify revocation against real membership storage. |
| `OMI-SPEC-200` | Related only | PKP proof delivery is not editorial review or approval. Repeat the test using separate OJS/OMP actors and private/public views. |
| `OMI-SPEC-210` | No new claim | No new citation mapping claim from PDF links; check grouped locators through a native save. |
| `OMI-SPEC-220` | No new claim | A publication DOI link is not a bibliographic identity merge. Verify conflicting source assertions separately. |
| `OMI-SPEC-221` | No new claim | Keep citation-library exchange evidence separate from publication render and cache reuse. |
| `OMI-SPEC-225` | Related only | Exact export input may include manuscript HTML and embedded assets; keep it private and do not infer upstream rights from its digest. |
| `OMI-SPEC-230` | Bounded evidence | Native issue PDF/HTML is separate from article-scoped JATS and dependent images. Test partial success, same basename isolation, anonymous retrieval and harvest as distinct observations. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/adr-038-live-publication-ojs-handoff.md) |
| `OMI-SPEC-240` | Bounded evidence | Test local preview, PDF layout, visible DOI labels/links and actual output bytes independently from provider declarations and press conformance. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/pdf-environment.md) |
| `OMI-SPEC-300` | Related only | Signed workstation package handling is not a portable OMI plugin lifecycle; test installation and rollback on each packaged OS. |
| `OMI-SPEC-310` | Bounded evidence | Negotiated processor contracts and exact byte binding do not prove cross-provider execution or remote commitment. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/pdf-compute-provider.md) |
| `OMI-SPEC-320` | No new claim | Provider receipts, package metadata and read-only reader snapshots do not revise the canonical container schema. |
| `OMI-SPEC-330` | Related only | Local workstation archives use separate trust and installation rules; do not treat them as manuscript containers. |
| `OMI-SPEC-340` | Bounded evidence | Bounded PDF reconstruction is an import aid, not round-trip fidelity or OCR. Keep source bytes and report reading-order and layout losses. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/local-pdf-import.md) |
| `OMI-SPEC-350` | Bounded evidence | Separate automated checks, exact-artifact observations, physical-device runs and independent validation. No lifecycle promotion. [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/lcc-program-review.md) |
| `OMI-SPEC-360` | No new claim | The offline publication reader does not establish durable project resource identity or recovery. |

{/* studio-spec-review:end */}

Local render traffic observations do not remove authentication, collaboration or publication traffic. A reference provider or institutional simulation does not establish a deployed institutional processor. A native galley receipt does not prove public availability or external JATS harvest. Test the actual destination with the exact installed versions before changing the implementation status.

## Historical model review — 2026-12-08

On that date the canonical sources defined 740 requirement IDs across 25 active Drafts. The table pairs the reference evidence inspected with a concrete next test for each model. SPEC-240, SPEC-350 and SPEC-360 have executable artifact, coverage and project checks. CI exports the source-bound inventory as `core-requirement-inventory.json`.

| SPEC | Requirement IDs | Reference evidence | Next test |
|---|---:|---|---|
| 000 | 14 | Core snapshot and Studio export/privacy fixtures | Compare private-data exclusion in two independent exporters. |
| 100 | 16 | Document tree and local authoring fixtures | Compare hierarchy and order after editing and reopening the same manuscript in two editors. |
| 110 | 12 | Unicode range and point resolution | Track the same anchor through a split paragraph and a later merge. |
| 120 | 18 | Object identities and relationship fixtures | Reconcile identities when separately edited object collections are joined. |
| 130 | 18 | Annotation threads and audience projections | Compare private thread visibility before and after editorial handoff. |
| 140 | 18 | Metadata assertion and localized conversion fixtures | Check conflicting localized assertions across an OJS metadata round trip. |
| 150 | 62 | Agent attribution and identifier checks | Test a provider verification receipt through expiry and identity correction. |
| 160 | 28 | Revision DAG, merge and tombstone review | Replay a branched history and compare the resulting manuscript with its stored head. |
| 170 | 43 | Source freshness and metadata/full-text coverage | Repeat translation review after splitting a source passage between two targets. |
| 180 | 46 | Validation reports and freshness checks | Compare two validators' diagnostic paths and completeness on identical inputs. |
| 190 | 54 | Scoped grants, denial and policy epochs | Exercise a mid-session revocation against the actual persistence boundary. |
| 200 | 20 | Round, revision and audience checks | Compare reviewer and author exports of the same double-blind round. |
| 210 | 20 | Citation groups, exact locators and target review | Verify grouped references in edited notes after a native application save. |
| 220 | 22 | Identifiers, provenance and conflicting records | Replay two disagreeing provider responses against one local record. |
| 221 | 20 | Offline selection and refresh proposals | Interrupt a library refresh and verify that the accepted local selection survives a retry. |
| 225 | 18 | Source confirmation bound to local content | Compare derivation and rights assertions after passage-level edits and reimport. |
| 230 | 22 | Planned issues, approvals and artifact bindings | Reconcile a repeated delivery with an actual OJS or OMP publication receipt. |
| 240 | 56 | Style cascade, PDF page boxes, crop strokes, registration targets and mirrored margins on a framed proof | Verify registration ink on individual separations. |
| 300 | 22 | Plugin activation prerequisites and dependency order | Simulate an interrupted activation and inspect persisted dependency state after restart. |
| 310 | 23 | Revision preconditions and operation preflight | Send a retried write through two clients and verify that it has one durable effect. |
| 320 | 72 | Versioned schemas, valid/invalid files and migration review | Compare two readers on retained history and unknown extensions during migration. |
| 330 | 20 | Archive bytes and a shared Studio container fixture | Test a second writer against the same manifest, media and historical digest expectations. |
| 340 | 34 | Six-format route fixtures and scoped loss review | Open, save and re-observe the same note-rich fixture in a named native application build. |
| 350 | 38 | Source-bound case accounting added in this revision | Use the report with a second implementation's independently produced run. |
| 360 | 24 | Inline envelope and supplied-member integrity review added to the existing golden fixture | Exercise an archive reader and durable storage receipts with the same project and resource IDs. |

## Current Draft development — 2026-12-01

**OMI-SPEC-340 Draft 0.8.0:** consolidates the candidate canonical exchange architecture (sections 13.65–13.73; PRs #331–#343): mapping and transformation contracts, loss reporting, diagnostic registry, invariant policies, 36 composed routes and 72 test plans, stage validation, bounded executable checks, Studio adapter review and conformance orchestration. The consolidated #338 and #343 heads passed all their PR-triggered workflows. The references remain experimental and do not certify native interoperability or actual Studio integration. Existing schema/profile identifiers and their pinned contract revisions, all 34 normative requirements and Draft status remain unchanged.

**Historical OMI-SPEC-340 Draft 0.7.0:** consolidates the integrated document and visual exchange reference profiles in sections 13.62–13.64.8.10 (PRs #297–#329): combined body, notes and grouped bibliography, note-local references, merged and nested tables, rich cell and caption text, embedded raster assets, visual references, exact crop and frame geometry, theoretical effective PPI and restricted floating figures across JATS/HTML, DOCX/ODT and EPUB/IDML. All four PR-triggered workflows succeeded on consolidated #329. These are bounded fixture-level observations, not evidence of full native application interoperability, rendering equivalence, canonical integration or Studio conformance. Existing 34 normative requirements, schema/profile identifiers and historical evidence baseline remain unchanged.

**OMI-SPEC-340 Draft 0.6.0:** incorporates the merged informative bibliography and citation evidence in sections 13.40–13.61 (PRs #273–#295): structured contributors and grouped citations across JATS/HTML, DOCX/ODT and EPUB/IDML; CSL bridge, in-text and note-style rendering and per-item options; restricted Zotero and Mendeley document inventory/normalization; BibTeX, BibLaTeX and RIS record exchange; scoped scholarly identifier and relation evidence; and explicit multilingual variants and translation links. The final consolidated #295 head passed 406 native exchange tests and 17 CSL reference rendering tests. These are bounded reference profiles and evidence, not canonical model integration, complete format validation, native application interoperability or Studio conformance. Existing requirement and profile identifiers and the historical evidence baseline remain unchanged.

**OMI-SPEC-340 Draft 0.5.0:** merged restricted reference exchange evidence through section 13.39 (PRs #233–#271), including six-format observations/projections, loss and validation evidence checks, bidirectional fixture conversions, formatted multi-paragraph and mixed notes, a ten-case note corpus, and plain/structured JATS/HTML bibliography. The final stacked head passed 291 native exchange tests; this is reference fixture evidence, not actual Studio conformance or complete native-standard validation. Existing requirement and profile identifiers and the historical evidence baseline remain unchanged.

[OMI-SPEC-340](https://openmanuscript.org/docs/specifications/import-export-model/) advanced to Draft 0.4.0, consolidating the bounded native-format review tooling together with a bounded exchange review schema, consistency validator, six-format mapping catalog and semantic snapshot comparator. Historical Studio evidence below remains unchanged; actual conversion, round-trip equivalence and independent conformance are unverified. A restricted native DOCX/ODT/JATS body extraction prototype and synthetic native-byte tests exercise lexical text, block identity, hierarchy and original SHA-256 digests without claiming full manuscript coverage. A separate partial native-reference observer adds DOCX and ODT footnote/endnote observations and JATS note/bibliography target observations; it does not establish equivalence or Studio conformance. Restricted native table/media observations add span and merge markers, caption candidates/associations, and package-local media byte digests; a separate bounded grid reconstruction now exercises rectangular DOCX/ODT/JATS topology, but complete geometry and independent equivalence remain unverified. A separate partial hierarchy observer captures nested table ownership and ordered cell-content events, including selected explicit marks and language/direction declarations; effective styles and nested merged-grid topology remain unverified. A bounded style-declaration observer records selected DOCX/ODT inheritance chains, direct declaration provenance and JATS language/direction inheritance; effective rendering and complete cascade semantics remain unverified. A separate restricted HTML observer records balanced-document lexical blocks, inline marks, explicit note/bibliography roles, local links and image alternative text; HTML5 tree repair, CSS rendering, external media bytes and converter equivalence remain unassessed. A restricted EPUB observer records OPF metadata, manifest, spine, nested navigation, selected XHTML blocks and local media byte digests; protected packages, fallback chains, complete EPUB validation and rendering remain unassessed. A restricted IDML observer records design map references, spread/page declarations, grouped page items, text-frame threads, story ranges and selected style declarations; it diagnoses inconsistent references and cycles without accessing linked image URIs. Effective styles, page assignment, complex story structures, media bytes and visual equivalence remain unassessed. A common six-format lexical projection now targets the pinned semantic snapshot schema with source digests and native-observation provenance. Explicit one-to-one correspondence supports selected text, kind and language comparisons without inferred identity, whole-document coverage or converter equivalence. A separate common item/link projection adds observed DOCX/ODT/JATS/HTML notes and selected bibliography records, explicitly resolved note/citation and HTML cross-reference links, and SHA-256-backed DOCX/ODT/EPUB assets. Missing or ambiguous endpoints are diagnosed; asset ownership, unobserved media and complete coverage remain unverified. A separate bounded native loss assessment classifies explicitly paired observations, normalization, incomplete scope and link multiplicity using local locators and artifact/correspondence digests. It does not infer omissions or exact loss totals, validate a converter, or claim a completed transformation. An informative six-format, 16-feature representability matrix separates projected, observed, candidate and unassessed constructs; import/export adapters remain unverified. A bounded review planner identifies required and optional checks, not conversion feasibility or loss. An externally attested loss evidence manifest and offline verifier bind supplied artifact/report bytes, check scoped omission and private-review exclusion claims, and verify supplied opaque payload digests. Completeness, producer identity, authority, actual embedding and converter conformance remain unverified.

[OMI-SPEC-110](https://openmanuscript.org/docs/specifications/anchor-model/) is now Draft 0.2.0 with a bounded anchor review schema and local resolver. The October inventory below remains historical (0.1.0); new Studio adoption and independent conformance remain unverified.

[OMI-SPEC-130](https://openmanuscript.org/docs/specifications/annotation-model/) advances to Draft 0.3.0 with 18 requirements and a bounded annotation/thread/audience profile. The October inventory remains historical (0.2.0); no new Studio conformance is claimed.

[OMI-SPEC-150](https://openmanuscript.org/docs/specifications/identity-contributor-model/) advances to Draft 0.2.0 with eight additional normative requirements and a bounded identity review profile. Historical Studio evidence and the October inventory (0.1.0) remain unchanged. No registry verification, authorization or new Studio conformance is claimed.

[OMI-SPEC-160](https://openmanuscript.org/docs/specifications/versioning-change-model/) advances to Draft 0.2.0 with ten additional normative requirements and a bounded revision graph review profile. The historical inventory and pinned Studio evidence remain unchanged; full history replay and Studio adoption are not established.

[OMI-SPEC-180](https://openmanuscript.org/docs/specifications/validation-model/) advances to Draft 0.2.0 with a bounded validation-report schema, consistency/freshness checks and four-model review adapter. Historical inventory and Studio evidence remain unchanged; no new Studio conformance is claimed.

[OMI-SPEC-170](https://openmanuscript.org/docs/specifications/translation-model/) advances to Draft 0.2.0 with a bounded translation snapshot schema, source/target freshness checks and independent metadata/full-text coverage policy. Historical inventory and Studio evidence remain unchanged; no new Studio conformance is claimed.

[OMI-SPEC-190](https://openmanuscript.org/docs/specifications/collaboration-permission-model/) advances to Draft 0.2.0 with a bounded policy-decision review profile, explicit deny precedence, assignment scope, session and epoch checks. Historical inventory and Studio evidence remain unchanged; no operational enforcement or independent conformance is claimed.

[OMI-SPEC-200](https://openmanuscript.org/docs/specifications/review-model/) advances to Draft 0.2.0 with 20 requirements and a bounded workflow review profile. Historical inventory and Studio evidence remain unchanged; operational authorization and complete anonymity are not established.

[OMI-SPEC-210](https://openmanuscript.org/docs/specifications/citation-model/) advances to Draft 0.3.0 with 20 requirements, a bounded citation snapshot schema and anchor/target/group/locator checks. Historical inventory and Studio evidence remain unchanged; no new Studio conformance is claimed.

[OMI-SPEC-220](https://openmanuscript.org/docs/specifications/bibliographic-record-model/) advances to Draft 0.2.0 with 22 requirements, a bounded bibliographic snapshot schema and identifier, provenance, relationship and conflict checks. Historical inventory and Studio evidence remain unchanged; no registry verification or new Studio conformance is claimed.

[OMI-SPEC-221](https://openmanuscript.org/docs/specifications/reference-library-registry/) advances to Draft 0.2.0 with 20 requirements and a composite reference-library review profile covering portable records, selection, provider outcomes and refresh proposals. Historical inventory and Studio evidence remain unchanged.

[OMI-SPEC-225](https://openmanuscript.org/docs/specifications/source-attribution-model/) advances to Draft 0.3.0 with 18 requirements and a bounded source-derivation profile, including confirmation binding and separate rights/import assertions. Historical inventory and Studio evidence remain unchanged; no change to OMI-SPEC-320@0.3.0 is implied.

[OMI-SPEC-230](https://openmanuscript.org/docs/specifications/publishing-model/) advances to Draft 0.2.0 with 22 requirements and a bounded publication-release review profile. Historical inventory and Studio evidence remain unchanged; no live delivery or registry verification is claimed.

[OMI-SPEC-240](https://openmanuscript.org/docs/specifications/rendering-publication-profile-model/) advances to Draft 0.2.0 with 16 requirements and a bounded rendering configuration review profile. Historical inventory and Studio evidence remain unchanged; actual rendering and PDF conformance are not claimed.

[OMI-SPEC-300](https://openmanuscript.org/docs/specifications/plugin-architecture/) advances to Draft 0.2.0 with 22 requirements and a bounded activation-prerequisite review profile. Historical inventory and Studio evidence remain unchanged; no actual sandbox or permission enforcement is claimed.

## Evidence baseline

Version **0.16.0**, core validation, identity/reference, export/privacy, metadata, localized conversion, extension, local authoring, authority-boundary and semantic-relationship and remaining-core evidence updated 2026-11-11. The 24-model source/Studio inventory below retains its 2026-10-31 baseline; the separate Studio suites pin newer candidate commits and do not re-audit the deployed release. Informative evidence report; no lifecycle promotion. The registry and exact versioned normative text remain authoritative.

- Specification baseline: [`b4e12ef`](https://github.com/open-manuscript-initiative/omi/commit/b4e12ef9ffdf53be34cd16bbcb45d9530123c120), plus the proposed core Draft revisions in this change.
- Studio baseline: [`5a69669`](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5a69669131dac56379bce50ce6ce300c9464a900).
- <EvidenceLink file="readiness-2026-10-31.json">Machine-readable inventory with file hashes</EvidenceLink>.
- <EvidenceLink file="core-validation-2026-11-04.json">2026-11-04 core validation supplement</EvidenceLink>, with current manifest/validator digests and bounded behavioral coverage.
- <EvidenceLink file="core-identity-reference-2026-11-04.json">Combined core evidence index</EvidenceLink> and <EvidenceLink file="studio-identity-reference-2026-11-04.json">archived Studio identity/reference report</EvidenceLink>. Studio candidate [b9c80c1](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b9c80c198b920d26d15bf5275b4f1219eed9e1c3), proposed in [PR #856](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/856), supplies bounded editor/serializer observations rather than deployed-release or independent conformance evidence.
- <EvidenceLink file="core-export-privacy-2026-11-04.json">Third-bundle combined index</EvidenceLink> and <EvidenceLink file="studio-export-privacy-2026-11-04.json">archived Studio export/privacy report</EvidenceLink>. Candidate [da5b530](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/da5b53085edfa2fee6b5a036ca9abc40a9642d16), proposed in [PR #857](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/857), adds credential, supported audience-filtering and source-preservation observations. Its deployment and independent conformance are not established here.
- <EvidenceLink file="core-metadata-2026-11-04.json">Fourth-bundle combined index</EvidenceLink> and <EvidenceLink file="studio-metadata-2026-11-04.json">archived Studio metadata report</EvidenceLink>. [PR #858](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/858) adds 12 assertion-state, provenance, visibility, audit-event and portable-preservation scenarios, bound to the source commit in the archive. Synthetic claim fixtures do not establish real-world identity or membership.
- <EvidenceLink file="core-localized-conversion-2026-11-04.json">Fifth-bundle combined index</EvidenceLink> and <EvidenceLink file="studio-localized-conversion-2026-11-04.json">archived localized conversion run</EvidenceLink>. [PR #859](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/859) adds 12 locale-preservation, collision-rejection, editor, portable and office projection/loss scenarios. The archive pins the tested candidate; full metadata mapping and deployment are not established.
- <EvidenceLink file="core-extensions-2026-11-05.json">Sixth-bundle combined index</EvidenceLink> and <EvidenceLink file="studio-extensions-2026-11-05.json">archived extension run</EvidenceLink>. [PR #860](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/860) adds 12 opaque metadata/vocabulary preservation, known-profile boundary, explicit metadata review-profile and office omission scenarios. Foreign semantic interpretation, full cardinalities and independent conformance remain outside scope.
- <EvidenceLink file="core-local-authoring-2026-11-05.json">Seventh-bundle combined index</EvidenceLink> and <EvidenceLink file="studio-local-authoring-2026-11-05.json">archived local authoring run</EvidenceLink>. [PR #861](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/861) adds 12 cases for initialized local-model operations under denied network entry points, editable source metadata/notices, attributed-content deletion/restoration and nested-tree editing. Offline app bootstrap, device recovery and hosted authorization remain outside scope.
- <EvidenceLink file="core-authority-2026-11-05.json">Eighth-bundle combined index</EvidenceLink> and <EvidenceLink file="studio-authority-2026-11-05.json">archived authority-boundary run</EvidenceLink>. [PR #862](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/862) adds 12 cases for identity/rights versus actual collaboration service decisions, missing-fact preservation and federated-admin prerequisites. The real server sources run with an isolated persistence double; live route/database and complete SSO enforcement remain outside scope.
- <EvidenceLink file="core-relationships-2026-11-05.json">Current combined index</EvidenceLink> and <EvidenceLink file="studio-relationships-2026-11-05.json">archived relationship/fallback run</EvidenceLink>. [PR #863](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/863) adds 12 cases for explicit semantic relationships, native note roles and non-equivalent export disclosures. Full adapter mappings, external-editor roundtrips and independent conformance remain open.
- [Studio PR #785](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/785) was open with successful executed checks at review time. Its new 190/340/350 profiles are **proposed**, not merged baseline evidence. This snapshot is historical, not a live PR-status widget.

- <EvidenceLink file="core-remaining-2026-11-11.json">Remaining-core supplement</EvidenceLink> and <EvidenceLink file="studio-remaining-2026-11-11.json">archived 22-case Studio run</EvidenceLink>, pinned to [3a85ebf](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/3a85ebffe2a47828cc1b509c5e3250fee2150a8e) in [PR #900](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/900). All eleven previously untested IDs now have bounded partial observations. This does not certify an integrated deployment or independent conformance.

## Interpretation

A listed file demonstrates related code or tests, not full requirement coverage. Partial means identifiable product behavior with open normative/interoperability gaps. Architectural means principles guide design rather than define a standalone executable feature. No model is labelled conformant. No independent implementation is verified here. The vendored shared validator is not independent evidence.

## All-model inventory

| Model | Draft version | Studio evidence | Review phase | Pinned evidence examples |
|---|---|---|---:|---|
| `OMI-SPEC-000` — Core Principles | 0.2.0 | architectural | 1 | [README.md](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/README.md) |
| `OMI-SPEC-100` — Document Model | 0.2.0 | partial | 1 | [src/types/omi.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/types/omi.ts); [src/app/useStudioStore.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/app/useStudioStore.ts) |
| `OMI-SPEC-110` — Anchor Model | 0.1.0 | partial | 2 | [src/model/namedAnchors.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/namedAnchors.ts); [tests/named-anchors.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/named-anchors.test.ts) |
| `OMI-SPEC-120` — Scholarly Object Model | 0.3.0 | partial | 1 | [src/types/omi.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/types/omi.ts); [src/services/manuscriptValidation.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/services/manuscriptValidation.ts) |
| `OMI-SPEC-130` — Annotation Model | 0.2.0 | partial | 2 | [src/model/notes.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/notes.ts); [tests/notes-model.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/notes-model.test.ts) |
| `OMI-SPEC-140` — Metadata Model | 0.2.0 | partial | 1 | [src/model/scholarlyMetadata.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/scholarlyMetadata.ts); [src/app/scholarlyMetadataActions.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/app/scholarlyMetadataActions.ts) |
| `OMI-SPEC-150` — Identity and Contributor Model | 0.1.0 | partial | 2 | [src/model/identity.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/identity.ts); [tests/identity-model.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/identity-model.test.ts) |
| `OMI-SPEC-160` — Versioning and Change Model | 0.1.0 | partial | 3 | [src/model/versioning.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/versioning.ts); [src/model/workingState.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/workingState.ts) |
| `OMI-SPEC-170` — Translation Model | 0.1.0 | partial | 6 | [src/model/translation.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/translation.ts); [tests/translation-model.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/translation-model.test.ts) |
| `OMI-SPEC-180` — Validation Model | 0.1.0 | partial | 3 | [src/services/manuscriptValidation.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/services/manuscriptValidation.ts); [src/model/validation.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/validation.ts) |
| `OMI-SPEC-190` — Collaboration and Permission Model | 0.1.0 | partial | 6 | [server/src/services/collaborationInvitationService.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/server/src/services/collaborationInvitationService.ts); [server/src/services/collaborationTicketService.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/server/src/services/collaborationTicketService.ts) |
| `OMI-SPEC-200` — Review Model | 0.1.0 | partial | 6 | [src/model/peerReview.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/peerReview.ts); [tests/peer-review-model.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/peer-review-model.test.ts) |
| `OMI-SPEC-210` — Citation Model | 0.2.0 | partial | 4 | [src/model/citations.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/citations.ts); [tests/citation-model.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/citation-model.test.ts) |
| `OMI-SPEC-220` — Bibliographic Record Model | 0.1.0 | partial | 4 | [src/types/omi.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/types/omi.ts); [tests/bibliographic-lookup.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/bibliographic-lookup.test.ts) |
| `OMI-SPEC-221` — Reference Library and Registry Architecture | 0.1.0 | partial | 4 | [src/services/referenceManagerApi.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/services/referenceManagerApi.ts); [tests/reference-manager-integrations.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/reference-manager-integrations.test.ts) |
| `OMI-SPEC-225` — Source and Derivation Model | 0.2.0 | partial | 4 | [src/model/sourceAttributionExport.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/sourceAttributionExport.ts); [tests/source-attribution-lifecycle.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/source-attribution-lifecycle.test.ts) |
| `OMI-SPEC-230` — Publishing Model | 0.1.0 | partial | 7 | [src/model/publicationBuild.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/publicationBuild.ts); [tests/publication-build.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/publication-build.test.ts) |
| `OMI-SPEC-240` — Rendering and Publication Profile Model | 0.1.0 | partial | 7 | [src/model/publicationProfile.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/publicationProfile.ts); [tests/publication-profile.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/publication-profile.test.ts) |
| `OMI-SPEC-300` — Plugin Architecture | 0.1.0 | partial | 9 | [src/modules/registry.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/modules/registry.ts); [tests/studio-module-framework.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/studio-module-framework.test.ts) |
| `OMI-SPEC-310` — Platform API | 0.1.0 | partial | 9 | [src/services/authApi.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/services/authApi.ts); [tests/studio-api-transport.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/studio-api-transport.test.ts) |
| `OMI-SPEC-320` — File Format | 0.3.0 | partial | 5 | [src/model/omiFormatConstants.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/omiFormatConstants.ts); [src/services/omiPortableFormat.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/services/omiPortableFormat.ts) |
| `OMI-SPEC-330` — Container Architecture | 0.1.0 | partial | 5 | [src/services/omiContainer.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/services/omiContainer.ts); [tests/asset-container.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/asset-container.test.ts) |
| `OMI-SPEC-340` — Import and Export Model | 0.1.0 | partial | 8 | [src/services/docxImportStrategy.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/services/docxImportStrategy.ts); [src/components/ExportFormatsPanel.tsx](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/components/ExportFormatsPanel.tsx) |
| `OMI-SPEC-350` — Capability and Conformance Model | 0.1.0 | partial | 9 | [src/model/jatsConformance.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/src/model/jatsConformance.ts); [tests/jats-conformance.test.ts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5a69669131dac56379bce50ce6ce300c9464a900/tests/jats-conformance.test.ts) |

## Core review evidence

The 000/120/100/140 rewrites provide **66 requirement IDs**, **22 versioned fixtures**, a minimal structural schema and a bounded pure validator. The first 2026-11-04 supplement adds **12 validator behavioral cases**, giving validator-only coverage of **25 partial / 41 untested**. The second bundle adds **12 Studio identity/reference scenarios** mapped to seven more requirements; the third adds **12 export/privacy scenarios** and three more newly evidenced requirements. The fourth adds **12 metadata scenarios** and five newly evidenced requirements. The fifth adds **12 localized metadata/conversion scenarios** and three newly evidenced requirements. The sixth adds **12 extension/vocabulary scenarios** and two newly evidenced requirements. The seventh adds **12 local authoring/source editability scenarios** and three newly evidenced requirements. The eighth adds **12 identity/rights authorization-boundary scenarios** and four newly evidenced requirements. The ninth adds **12 semantic-relationship/fallback scenarios** and three newly evidenced requirements. The tenth bundle adds **22 remaining-core scenarios** for all eleven IDs previously lacking observations. Combined role-scoped coverage is **66 partial / 0 untested / 0 complete**. Every requirement still has incomplete normative evidence; this is not a completion percentage for the specifications or product. This supersedes earlier aggregate counts while preserving the separate dated reports and validator-only manifest. No requirement is promoted to complete evidence merely because a case passes. [Detailed scope and exclusions](https://openmanuscript.org/docs/governance/core-model-readiness/).

The Studio companion panel runs this separate experimental profile without changing existing validation-report versions or manuscript producer declarations. It is proposed support until merged and deployed.

## Corrections and current gates

The runtime file-format constants already identify OMI-SPEC-320@0.3.0 and the 0.3 schema; the former claim that Studio still uses 0.2.0 was stale. Source and Derivation is 0.2.0; the registry version and missing dependency row are corrected. The new core Draft versions are not silently substituted into existing producer envelopes.

The citation/library dependency cycle `OMI-SPEC-210 → OMI-SPEC-221 → OMI-SPEC-210` must be reviewed as a coordinated group; no strict independent promotion order is implied for those two models. This Draft cycle remains recorded, not silently removed.

Every stronger status still requires exact normative applicability, code/test mapping, versioned positive and negative fixtures, compatible behavior, public review, meaningful independent evidence and a recorded approval. A successful Studio build is one implementation observation.

## Change history

| Version | Date | Change |
|---|---|---|
| 0.16.0 | 2026-11-11 | Added 22 bounded observations for the eleven remaining core IDs, including paragraph identity-map repairs; combined coverage 66 partial / 0 untested / 0 complete. Nine Studio suites remain one reference implementation. No lifecycle promotion. |
| 0.15.0 | 2026-11-05 | Added semantic-relationship and non-equivalent export disclosure observations; combined coverage 55 partial / 11 untested. Eight Studio suites remain one reference implementation. No lifecycle promotion. |
| 0.14.0 | 2026-11-05 | Added bounded identity/rights authorization observations against real server services with isolated persistence; combined coverage 52 partial / 14 untested. Seven Studio suites remain one reference implementation. No lifecycle promotion. |
| 0.13.0 | 2026-11-05 | Added bounded local authoring and source editability evidence, including nested-tree regression fixes; combined coverage 48 partial / 18 untested. Six Studio suites remain one reference implementation. No lifecycle promotion. |
| 0.12.0 | 2026-11-05 | Added opaque extension/vocabulary preservation and explicit profile-boundary observations; combined coverage 45 partial / 21 untested. Five Studio suites remain one reference implementation. No lifecycle promotion. |
| 0.11.0 | 2026-11-04 | Added localized metadata preservation and explicit DOCX/ODT conversion-loss observations; combined coverage 43 partial / 23 untested. Four Studio suites remain one reference implementation. No lifecycle promotion. |
| 0.10.0 | 2026-11-04 | Added metadata assertion-state, provenance, visibility and audit-event observations; combined coverage 40 partial / 26 untested. Three Studio suites remain one reference implementation. No lifecycle promotion. |
| 0.9.0 | 2026-11-04 | Added export/privacy observations and credential-alias regression checks; combined coverage 35 partial / 31 untested. Two Studio suites remain one reference implementation. No lifecycle promotion. |
| 0.8.0 | 2026-11-04 | Added commit-pinned Studio identity/reference observations for seven more requirements; combined coverage 32 partial / 34 untested, with archived versus local execution explicit. No lifecycle promotion. |
| 0.7.0 | 2026-11-04 | Added 12 requirement-mapped validation behavior cases; current core coverage is 25 partial / 41 untested. Retained dated Studio evidence; no lifecycle promotion. |
| 0.6.0 | 2026-10-31 | Rebuilt all-model source/code inventory, corrected 0.3.0 runtime and version drift, added 66-requirement core review evidence and explicit open gates. No lifecycle promotion. |

Earlier evidence baselines remain available in repository history; their old counts are not current completion percentages.

## Platform API follow-up — 2026-11-29

[OMI-SPEC-310](https://openmanuscript.org/docs/specifications/api/) advances to Draft 0.2.0 with 23 requirements and bounded operation/ledger review. No live API or atomic enforcement is claimed; historical evidence remains unchanged.

## File-format compatibility follow-up — 2026-11-29

OMI-SPEC-320@0.3.0 retains its existing wire schema and approved fixture corpus. Added reference version dispatch, quarantine and bounded migration-candidate tests, plus source-attribution reference checks. The historical Studio and independent implementation evidence remains unchanged.

## Container architecture follow-up — 2026-11-29

[OMI-SPEC-330 Draft 0.2.0](https://openmanuscript.org/docs/specifications/container-architecture/) adds 20 normative requirements and a restricted actual-byte archive review. Historical evidence and Studio serialization remain unchanged; no extraction or independent conformance is claimed.

A bounded SPEC-180/SPEC-340 bridge checks target bytes, validation report digests, independently supplied manifest, raw subject freshness and reported validation outcomes. Validator execution and semantic conformance remain unverified.

An executable restricted JATS/HTML reference round-trip runner compares ordered paragraph identity, kind, text and language on all three native artifacts. Canonical OMI, standard validation and Studio adapters remain unverified. A separate restricted DOCX/ODT runner executes actual package round trips with reversible paragraph identity mapping and independently observed text, kind, order and declared language. Effective language, standard validation and office application interoperability remain unverified. A separate EPUB/IDML synthetic text fixture runner executes both package routes, checking ordered story/paragraph identity and exact lexical text using independent native observers. Language, layout, native-standard validation, InDesign interoperability and Studio adapters remain unverified.

The unified six-route synthetic corpus runner checks explicit expected source/target/returned observations, artifact digests and declared scope, with separate fixture pass/fail/error counts. Native-standard validation and actual Studio conformance remain unverified.

A separate restricted office-note runner performs DOCX/ODT round trips with explicit footnote/endnote identity, lexical content, owner and Unicode code-point anchor checks using the existing native reference observer. Numbering, rendering, effective note language, native standard validity and actual Studio adapters remain unverified.

A separate restricted JATS/HTML note runner checks both actual round-trip routes, explicit profile-specific JATS note class and HTML DPUB-ARIA role, note content, identity, ownership and Unicode anchor offsets. Native standard validity, accessibility, rendering and actual Studio adapters remain unverified.

A restricted EPUB/IDML footnote fixture runner compares ordered record identity, lexical content, note text and Unicode anchor offsets in both directions. IDs are positional; native numbering, endnote mapping, language, layout and application interoperability remain unverified. Endnotes are explicitly rejected.

A bounded IDML endnote observer checks reciprocal Endnote/EndnoteRange links, endnote story roles and frame threads, and selected lexical digests with separate ACE marker observations. Synthetic structural fixtures do not establish native endnote generation or EPUB/IDML endnote conversion; the latter remains explicitly rejected.

A separate restricted EPUB/IDML endnote fixture runner exercises both directed synthetic routes, checking lexical anchors, explicit EPUB note targets, reciprocal IDML relationships and selected text digests. Native application-generated fixtures, numbering, layout, mixed notes and Studio conformance remain unverified. File-format CI path filters now include native exchange tests and scripts.

A separate restricted office multi-paragraph note runner exercises both DOCX/ODT directions, preserving ordered explicit paragraph arrays including empty paragraphs and checking the original native reference inventory and paragraph-boundary evidence. Formatting, numbering, layout and actual Studio conformance remain unverified.

A separate restricted JATS/HTML multi-paragraph note runner exercises both directed routes, reconciling native lexical note observations with explicit ordered paragraph arrays including empty paragraphs. Paragraph-boundary loss can be detected even when the HTML lexical projection is unchanged. Native-standard validation, accessibility, formatting and actual Studio conformance remain unverified.

A separate restricted multi-paragraph publication note runner exercises both EPUB/IDML directions for footnote-only and endnote-only fixtures. Explicit paragraph boundaries, empty paragraphs, lexical observations and reciprocal endnote evidence are checked. Mixed notes, formatting, native numbering/layout, application interoperability and Studio conformance remain unverified.

A separate restricted office formatted-note runner exercises both DOCX/ODT directions with explicit direct run properties and ODF automatic text styles, selected Unicode mark ranges, multi-paragraph content and empty paragraphs. All 24 permitted mark combinations are exercised by regression fixtures; effective styles, rendering, native standard validity and actual Studio conformance remain unverified.

A separate restricted formatted JATS/HTML note runner checks both directed transformations with explicit nested mark elements, ordered paragraphs and Unicode code-point mark ranges. Regression fixtures exercise all 24 permitted combinations in both directions; independent native lexical and element-ancestry observations are reconciled. Effective CSS, native validity, accessibility, rendering and actual Studio conformance remain unverified.

A separate restricted formatted EPUB/IDML note runner exercises both directions for footnote-only and endnote-only fixtures. Explicit XHTML marks and synthetic IDML FontStyle/Underline/Position declarations are compared with lexical text, paragraph boundaries and native relationship evidence. Regression fixtures include 96 combination cases. Font resolution, effective rendering, mixed notes, standard validation and Studio conformance remain unverified.

A separate restricted office note paragraph-declaration runner exercises DOCX/ODT round trips with explicit alignment, left/right and signed first-line indents, before/after spacing and fixed line height. Integral twips and exact ODF point lengths are compared independently of note text and inline mark ranges. Effective styles, automatic/minimum spacing, layout, native validation and Studio conformance remain unverified.

A separate restricted JATS/HTML note paragraph-declaration runner compares seven explicit paragraph properties, exact twip/point values, inline marks and note anchors in both directions. HTML uses inline CSS; JATS carries experimental specific-use metadata, not native layout instructions. Effective CSS, native validation, rendering and Studio conformance remain unverified.

A separate restricted EPUB/IDML note paragraph-declaration runner exercises four directed routes for footnote-only and endnote-only fixtures, preserving exact twip/point values, selected alignment/indent/spacing declarations and numeric leading. Endnote paragraph declarations must agree across the synthetic Br-delimited character ranges. Effective layout, mixed notes, native validity and actual Studio conformance remain unverified.

A separate restricted mixed EPUB/IDML note runner exercises both directions with footnotes and endnotes in one document, preserving class-specific positional identities, equal-offset interleaving, paragraph/inline declarations and native endnote relationships. Native numbering, effective layout, native validation and actual Studio conformance remain unverified.

A unified note-reference suite covers ten pinned cases across the six directed DOCX/ODT, JATS/HTML and EPUB/IDML routes, using existing hand-authored native inputs and separately recorded semantic oracles. It checks all four artifact digests, intermediate inventory and the exact selected invariant sets. Full cross-format coverage, native validation and actual Studio conformance remain unverified.

A separate restricted JATS/HTML bibliography and citation runner exercises both directed routes, preserving ordered plain bibliography entries, explicit languages, local targets, repeated occurrences, Unicode anchor offsets and visible citation labels. Structured metadata, grouped citations, native validation and actual Studio conformance remain unverified.

A separate restricted structured JATS/HTML bibliography runner exercises both directions with journal and book types, ordered personal authors, eleven selected fields and unchanged citation occurrences. Explicit HTML profile metadata and JATS citation elements are compared independently of concatenated lexical text. Identifier validity/resolution, publication-ready rendering, grouped citations, native validity and actual Studio conformance remain unverified.
