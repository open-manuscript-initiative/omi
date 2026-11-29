---
id: anchor-model
title: OMI-SPEC-110 — Anchor Model
sidebar_label: Anchor Model
sidebar_position: 12
---

# OMI-SPEC-110 — Anchor Model

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-110` |
| Version | `0.2.0` |
| Status | Draft |
| Document type | Normative Draft with informative examples |
| Normative language | English |
| Editors | OMI maintainers |
| Last updated | 2026-11-29 |
| Replaces | 0.1.0 Draft |
| Depends on | OMI-SPEC-000@0.2.0, OMI-SPEC-100@0.2.0, OMI-SPEC-120@0.3.0 |
| Schema | [Anchor review schema](https://openmanuscript.org/schemas/omi-anchor-snapshot-0.1.schema.json) |
| Profile | `urn:omi:profile:anchor-snapshot-review:0.1.0` (unapproved review profile) |
| Implementation status | Historical Studio observations partial; new profile adoption unverified |

**Legacy identifier:** `OMI-SPEC-003`

## Normative requirements

BCP 14 capitalized terms apply. The conceptual description below is informative where it differs. Producer, consumer, editor, transformer and validator roles are separate.

**REQ-ANC-001:** An anchor MUST retain its opaque case-sensitive identity across moves and rendering changes while semantic continuity remains. Live anchor IDs MUST be unique in the manuscript scope.

**REQ-ANC-002:** A target MUST identify its document/revision scope and addressable object. Page numbers and display labels MUST NOT substitute for semantic identity.

**REQ-ANC-003:** An anchor MUST have at least one target. Multiple targets MUST retain order and individual resolution results.

**REQ-ANC-004:** A text selector MUST declare its coordinate unit and source revision. In the review profile UTF-16 offsets are half-open; equal offsets identify a point.

**REQ-ANC-005:** Offsets MUST lie within the declared text projection and MUST NOT split a Unicode surrogate pair. The selected quote MUST match exactly.

**REQ-ANC-006:** Resolution MUST distinguish resolved, missing target, stale revision, selector mismatch and unsupported semantics. Missing evidence MUST NOT cause automatic attachment to another object.

**REQ-ANC-007:** Deletion, split, merge or replacement MUST preserve unresolved targets or record an explicit identity/retargeting decision with provenance.

**REQ-ANC-008:** Editors MUST apply a declared boundary-affinity policy and revision mapping or mark the affected selector unresolved. Heuristic suggestions MUST NOT silently become committed attachments.

**REQ-ANC-009:** Named bookmarks, export labels and presentation IDs MUST remain distinct from anchor identity. Exporters MUST disclose weaker target representations.

**REQ-ANC-010:** Resolution MUST be deterministic and observational for the supplied snapshot and MUST NOT fetch external resources or mutate source.

**REQ-ANC-011:** Validators MUST bound resources and report incomplete inspection rather than complete validity. Diagnostics MUST use stable codes and locations without reproducing manuscript excerpts.

**REQ-ANC-012:** Creation, retargeting and disclosure MUST obey applicable permissions, privacy and revision rules. Unknown extension semantics MUST be retained or reported unsupported.

## Bounded anchor snapshot review profile

This synthetic review projection is not the OMI-SPEC-320 file format. It contains one document and revision, addressable objects with explicit text projections where applicable, and ordered anchors. An object selector addresses an entire object. A text selector addresses exact supplied text, not inferred HTML or editor JSON. A point has equal offsets and an empty quote. IDs are exact, opaque strings. Targets inherit document scope from the envelope and declare their revision individually.

The consumer MUST enforce a 2 MiB UTF-8 JSON input limit and the published schema before invoking the [local reference resolver](https://openmanuscript.org/tools/anchor-snapshot-resolver-0.1.mjs). The resolver additionally enforces 256 objects, 256 anchors, 16 targets per anchor and 16384 UTF-16 units per text/quote. It checks identity collisions, revision, target existence, text availability, Unicode boundaries and exact quote equality. Missing or stale targets remain unresolved even if identical text exists elsewhere. Duplicate identities invalidate the snapshot before resolution. No network lookup, automatic repair or manuscript excerpts in diagnostics. A successful result means valid within this limited scope, not complete conformance.

Example:

~~~json
{"profile":"urn:omi:profile:anchor-snapshot-review:0.1.0","documentId":"d","revisionId":"r1","objects":[{"id":"b","text":"A😀B"}],"anchors":[{"id":"a","targets":[{"objectId":"b","revisionId":"r1","selector":{"kind":"text","unit":"utf16","start":1,"end":3,"quote":"😀"}}]}]}
~~~

## Compatibility and review gates

Named bookmarks from older implementations can be projected as object targets only when source identity and revision are known. Otherwise preserve original data and report missing evidence. The Studio named-anchor and UTF-16 Word bookmark models are historical partial observations, not evidence of new profile adoption. No migration is performed by this change.

Edit mapping and affinity, split/merge provenance, cross-document addressing, authorization, annotation/citation interoperability, accessible presentation, extension vocabulary and export-loss handling remain review questions. Independent implementation and public review are required before promotion. The schema and reference resolver exercise only the bounded validator role.


---

# Purpose

The Anchor Model defines how semantic objects are attached to scholarly content.

Unlike traditional document models that reference page numbers or character positions, OMI introduces persistent semantic anchors.

Anchors provide stable references that survive editing, publishing, and format conversion.

They form the connective layer of the Open Manuscript Initiative.

---

# Design Principles

The Anchor Model is based on the following principles:

- Semantic persistence
- Layout independence
- Stable identity
- Multiple target support
- Version awareness
- Machine readability
- Long-term preservation

---

# What Is an Anchor?

An Anchor is a persistent semantic reference that identifies one or more targets within a manuscript.

An Anchor does not contain content itself.

Instead, it connects semantic objects to meaningful parts of a manuscript.

---

# Why Anchors?

Traditional publishing relies on page numbers and character positions.

These references break whenever text changes.

OMI Anchors remain attached to the semantic content rather than its visual position.

This enables reliable collaboration throughout the manuscript lifecycle.

---

# Anchor Targets

An Anchor may refer to:

- a character range
- a word
- multiple words
- a sentence
- a paragraph
- multiple paragraphs
- a section
- a figure
- a table
- a formula
- a citation
- a bibliography entry
- metadata
- the entire manuscript

---

# Multiple Targets

One Anchor may reference multiple locations.

Example:

```text
Anchor A

├── Paragraph 2
├── Figure 4
└── Table 1
```

This allows a single semantic object to describe relationships spanning different parts of the manuscript.

---

# Semantic Relationships

Anchors connect scholarly objects.

Examples include:

Annotation
↓

Anchor

↓

Text Range

or

Citation

↓

Anchor

↓

Bibliography Entry

or

Translation

↓

Anchor

↓

Original Paragraph

---

# Objects Using Anchors

Nearly every semantic object within OMI may reference one or more Anchors.

Examples include:

- annotations
- citations
- figures
- tables
- glossary entries
- translations
- reviewer comments
- editorial notes
- AI suggestions
- tasks
- cross references
- hyperlinks

---

# Anchor Metadata

Each Anchor contains:

- Identifier
- Type
- Target
- Creator
- Creation Timestamp
- Modification History
- Status

---

# Stable Identifiers

Every Anchor receives a globally unique identifier.

Example:

```text
anchor:3d91f88f-5d61-4d7e-a857-bf5b44d9f8a1
```

Persistent identifiers ensure reliable references across versions.

---

# Editing Behaviour

Anchors should survive ordinary editing operations.

Examples include:

- inserting text
- deleting text
- moving paragraphs
- splitting sections
- merging sections

The system continuously maintains Anchor integrity.

---

# Anchor Resolution

If the original target changes substantially, the system attempts semantic reattachment.

Possible strategies include:

- exact match
- structural match
- contextual match
- semantic similarity

Implementations may combine multiple strategies.

---

# Visibility

Anchors themselves are invisible.

Users interact with the semantic objects attached to them.

For example:

Footnote

↓

Anchor

↓

Selected Text

---

# Rendering

Different publication formats render Anchor-based objects differently.

Example:

PDF

↓

Footnote

HTML

↓

Tooltip

EPUB

↓

Endnote

JATS XML

↓

Semantic element

The Anchor itself is never rendered.

Only the attached semantic object is displayed.

---

# Versioning

Anchors participate in document version control.

The same Anchor identifier should remain valid across manuscript revisions whenever possible.

This enables reliable comparison between versions.

---

# Interoperability

Future mappings may include:

- Web Annotation Data Model
- W3C Selectors
- JATS XML
- HTML Fragment Identifiers
- DOCX Comments
- PDF Annotations

---

# Plugin Extensions

Plugins may define additional Anchor types.

Examples:

History Profile

- Archival Document
- Charter Fragment

Mathematics Profile

- Proof Step
- Equation Component

Biology Profile

- Gene Sequence
- Taxonomic Node

---

# Future Work

Future specifications will define:

- Anchor Resolution Algorithms
- Cross-document Anchors
- Persistent Global Anchors
- Linked Data Integration
- Collaborative Conflict Resolution

---

# Change history

- **0.2.0** — Added 12 normative requirements and bounded anchor review schema/resolver; Draft retained.
- **0.1.0** — Migrated from provisional `OMI-SPEC-003` to canonical `OMI-SPEC-110`.

---

# Summary

The Anchor Model is the semantic foundation of OMI.

Rather than relying on page numbers or visual positions, Anchors connect scholarly objects directly to meaning.

This allows annotations, citations, peer review, AI assistance, translations, and future scholarly services to remain stable across editing, publishing, and preservation.

Anchors transform a manuscript from a formatted document into an interconnected knowledge object.
