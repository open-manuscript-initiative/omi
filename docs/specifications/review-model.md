---
id: review-model
title: OMI-SPEC-200 — Review Model
sidebar_label: Review Model
sidebar_position: 15
---

# OMI-SPEC-200 — Review Model

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-200` |
| Title | Review Model |
| Version | `0.2.0` |
| Status | Draft |
| Document type | Normative Draft; earlier conceptual sections informative |
| Normative language | English |
| Editors | OMI maintainers |
| Last updated | 2026-11-29 |
| Replaces | 0.1.0 Draft |
| Depends on | OMI-SPEC-110@0.2.0, OMI-SPEC-130@0.3.0, OMI-SPEC-150@0.2.0, OMI-SPEC-160@0.2.0, OMI-SPEC-190@0.2.0 |
| Schema | [Bounded review workflow schema](https://openmanuscript.org/schemas/omi-review-workflow-snapshot-0.1.schema.json) |
| Profile | `urn:omi:profile:review-workflow-snapshot:0.1.0` (unapproved review profile) |
| Implementation status | Historical Studio observations partial; new profile adoption unverified |

**Legacy identifier:** `OMI-SPEC-006`

## Normative requirements

BCP 14 capitalized terms apply. The following requirements govern the earlier informative conceptual sections. Review producer, consumer, validator, projection producer and editorial authority are separate roles.

**REQ-REV-001:** Each review process MUST identify its manuscript, controlling editorial authority, review policy, and exact policy version.

**REQ-REV-002:** Each review round MUST bind the inspected manuscript revision. Later manuscript edits MUST NOT silently change the revision assessed in an existing report.

**REQ-REV-003:** An assignment MUST identify its round, responsible agent assertion, review kind, scope and lifecycle independently of any operational account or access grant.

**REQ-REV-004:** Professional, language and other review assignments MUST NOT be conflated. Review types, anonymity and recommendation vocabularies MUST be declared by policy rather than presumed universal.

**REQ-REV-005:** An invitation or pending assignment MUST NOT by itself authorize manuscript access; effective permission remains subject to OMI-SPEC-190.

**REQ-REV-006:** A report MUST identify its assignment and reviewed revision. A submitted report MUST be immutable in the committed history; correction MUST create a new linked report through an authorized transition.

**REQ-REV-007:** Submission, withdrawal, supersession and reopening MUST be explicit, attributable transitions. A submitted assignment MUST NOT silently regain write access.

**REQ-REV-008:** Review comments MUST retain stable references to their reviewed revision and applicable anchor or declared manuscript scope. Missing anchors MUST NOT be guessed or silently retargeted.

**REQ-REV-009:** Private and editor-only findings MUST remain distinct from author-visible findings. Public disclosure MUST require separately authorized policy.

**REQ-REV-010:** Author responses MUST reference the review comment and its reviewed revision, and MUST distinguish the revision containing the response or correction.

**REQ-REV-011:** A recommendation MUST remain advisory; it MUST NOT automatically create an editorial decision or authorize publication.

**REQ-REV-012:** An editorial decision MUST identify its decision authority, target revision, round when applicable, and supporting evidence. Evidence from another revision MUST NOT silently be represented as current.

**REQ-REV-013:** An acceptance or rejection MUST be distinct from publication authorization, rendering validation and deposit success.

**REQ-REV-014:** Anonymity policy MUST govern both directions of disclosure, including identity assertions, content metadata, attachments, author responses, presence, notifications, exports and audit evidence.

**REQ-REV-015:** A projection MUST fail closed when trusted audience policy is absent or redaction cannot be enforced. Removing identity fields alone MUST NOT be represented as complete double-blind anonymity.

**REQ-REV-016:** Machine-generated assistance MUST be identified and MUST NOT be treated as a human review or editorial approval without explicit accountable human assessment.

**REQ-REV-017:** Review completion and the readiness of a publication MUST be assessed against independently supplied policy and evidence; missing required evaluations MUST NOT be reported as completed.

**REQ-REV-018:** A review validator MUST be bounded, deterministic and non-mutating. Diagnostics MUST NOT disclose confidential content or identities, and incomplete inspection MUST NOT imply validity.

**REQ-REV-019:** Portable review data MUST exclude operational credentials and MUST NOT reactivate foreign permissions on import. Unsupported semantics MUST be retained or reported as loss.

**REQ-REV-020:** Validation of a workflow snapshot MUST NOT be represented as proof of historical immutability, actual authorization, reviewer competence, scholarly quality or full anonymity.

## Bounded review workflow snapshot profile

The unapproved profile is a closed, synthetic projection of one manuscript under one editorial authority. Its [JSON Schema](https://openmanuscript.org/schemas/omi-review-workflow-snapshot-0.1.schema.json) and [local reference module](https://openmanuscript.org/tools/review-workflow-snapshot-0.1.mjs) are review artefacts, not an operational editorial or authorization service. Callers MUST enforce a 2 MiB UTF-8 input limit and schema validation before invoking the module.

The snapshot contains a revision inventory, rounds, assignments, reports, comments, responses and editorial decisions. IDs are exact opaque strings unique across record collections. Round numbers are positive and unique; each round references an included revision. The profile supports professional and language assignments and review modes single-blind, double-blind and open. These are not universal review policies. Each assignment has exactly one round and agent assertion; language assignments additionally identify a language variant. Assignment states are pending, active, submitted, completed and revoked. Submitted/completed assignments require exactly one current submitted report. Pending/active assignments may have a draft report; revoked assignments may retain prior reports. A superseded report MUST be linked from its successor in the same assignment and round revision. The bounded profile permits a linear supersession chain, not a fork; history completeness and actual immutable persistence are not proven by a snapshot.

Comments belong to an identified report and its reviewed revision, with explicit author-visible or editor-only audience. An optional anchor must resolve against a supplied revision-scoped anchor inventory. That inventory asserts existence only, not semantic anchor validity. An author response references an author-visible comment and a revision in the same manuscript inventory. Revision ancestry, actual content correspondence, and permission to respond require separate evidence. Submitted reports have a recommendation and submission time; draft reports cannot claim submitted state. Recommendations never constitute decisions. Decisions identify the controlling authority, accountable editor assertion, round, revision and evidence report IDs; only current submitted reports from that round and revision may support a decision. A decision of accept requires independently supplied policy specifying minimum professional and language reports; the reference evaluator does not authorize acceptance or publication. No publication decision is modeled. Other editorial outcomes include revision-required and reject. Absent trusted policy yields indeterminate inspection, not approval. The independently supplied policy MUST bind authority, manuscript, policy ID/version and review mode.

The module also offers a deliberately minimal author-facing structural index. It requires a separately trusted audience context binding the authority, manuscript, policy and role author. Invalid/indeterminate snapshots yield no index. The index exposes only round numbers, review kind, recommendation and counts of author-visible comments for current submitted reports on submitted/completed assignments. It omits all record IDs, actor IDs, prose, private comments, responses, timestamps, language variant IDs and internal metadata. This is not a complete author-facing review or double-blind anonymizer: free text, files, timing, count-based inference and identity linkage need separate disclosure review. No public projection or reviewer-facing author projection is supplied. A caller MUST independently authorize each disclosure and MUST NOT publish the private envelope.

Limits: 256 records per collection; 16 report references per decision; 256 UTF-16 units per identifier and 16384 units per body. Diagnostics contain only stable codes and structural paths. Resource exhaustion returns indeterminate. A successful result means consistency within this profile, not complete review, trustworthy identities, authorized decisions, verified revision ancestry, anonymity or scholarly quality.

## Compatibility and review gates

Existing Studio/OJS/OMP review workflows are implementation observations, not this wire format. The profile does not migrate existing data or require all journals to follow a particular blind-review policy. Detailed invitation and reopening authorization, reviewer assignments and language-pair enforcement, full annotation interoperability, conflict-of-interest management, AI-assistance provenance, external editorial system authority, complete anonymization, historical revision verification, signed audit and independent interoperability remain open. The earlier conceptual sections below are informative where they differ from these requirements.


---

# Purpose

The Review Model defines how scholarly review processes are represented within the Open Manuscript Initiative (OMI).

Rather than treating peer review as an external workflow, OMI models reviews as semantic objects connected directly to the manuscript.

This approach enables collaborative editing, transparent review histories, and interoperability across publishing platforms.

---

# Design Principles

The Review Model follows these principles:

- Semantic first
- Workflow independent
- Reviewer independent
- Platform independent
- Transparent
- Extensible
- Persistent
- Machine readable

---

# Review as a Semantic Layer

A review is not part of the manuscript content.

Instead, reviews form an independent semantic layer attached through Anchors.

```
Document
    │
    ├── Content Layer
    ├── Annotation Layer
    └── Review Layer
```

The manuscript remains unchanged while review information evolves independently.

---

# Review Objects

A review consists of semantic objects.

Examples include:

- Review
- Reviewer
- Recommendation
- Review Comment
- Editorial Decision
- Author Response
- Revision Request

Each object has its own identifier and metadata.

---

# Review Roles

OMI distinguishes multiple participant roles.

Examples:

- Author
- Reviewer
- Editor
- Guest Editor
- Managing Editor
- Publisher
- AI Assistant

Additional roles may be introduced through plugins.

---

# Review Models

OMI supports multiple review workflows.

Examples include:

- Single-blind
- Double-blind
- Triple-blind
- Open review
- Transparent review
- Collaborative review
- Post-publication review

The workflow is defined by the publication profile rather than the manuscript itself.

---

# Review Comments

Review comments are semantic annotations attached through Anchors.

A comment may refer to:

- a word
- a sentence
- a paragraph
- a figure
- a table
- a formula
- metadata
- the entire manuscript

Comments remain valid even when the manuscript is reformatted.

---

# Review Metadata

Each review contains:

- Identifier
- Reviewer
- Review Type
- Recommendation
- Timestamp
- Version
- Visibility
- Status

---

# Review Recommendations

Typical recommendations include:

- Accept
- Minor Revision
- Major Revision
- Resubmit
- Reject

Publication profiles may define additional recommendations.

---

# Editorial Decisions

Editorial decisions are separate semantic objects.

Examples:

- Desk Reject
- Send to Review
- Revision Required
- Accept
- Reject
- Publish

Each decision may reference one or more reviews.

---

# Author Responses

Authors may respond directly to review comments.

```
Reviewer Comment

↓

Author Response

↓

Editorial Decision
```

The complete discussion remains linked through persistent identifiers.

---

# Visibility

Review objects support different visibility levels.

Examples:

- Private
- Reviewer Only
- Editors Only
- Authors
- Public

Visibility may change during the manuscript lifecycle.

---

# Versioning

Reviews are version-aware.

The system preserves:

- original review
- revised review
- author responses
- editorial decisions

Nothing is overwritten.

---

# Review Timeline

Every review event is recorded.

Example:

```
Submission

↓

Editorial Screening

↓

Reviewer Invitation

↓

Peer Review

↓

Revision

↓

Acceptance

↓

Publication
```

The timeline becomes part of the manuscript history.

---

# AI-assisted Review

Artificial intelligence may assist reviewers.

Examples include:

- language analysis
- metadata validation
- citation verification
- consistency checking
- accessibility review
- plagiarism indicators

AI suggestions are clearly identified and never replace human judgement.

---

# Interoperability

Future mappings include:

- OJS Review Workflow
- JATS Peer Review
- DocMaps
- COAR Notify
- Web Annotation
- Hypothes.is

---

# Plugin Extensions

Plugins may introduce:

- discipline-specific review models
- review templates
- scoring systems
- editorial workflows
- publication policies

without modifying the OMI Core.

---

# Future Work

Future specifications will define:

- Editorial Workflow Model
- Decision Model
- AI Review API
- Review Analytics
- Reviewer Reputation

---

# Change history

- **0.2.0** — Added 20 permanent normative requirements and bounded workflow schema, evaluator and author-facing structural index; Draft retained.
- **0.1.0** — Migrated from provisional `OMI-SPEC-006` to canonical `OMI-SPEC-200`.

---

# Summary

The OMI Review Model treats peer review as a first-class semantic component of scholarly communication.

By separating review information from manuscript content while connecting both through persistent Anchors, OMI enables transparent, portable, and platform-independent scholarly review workflows.
