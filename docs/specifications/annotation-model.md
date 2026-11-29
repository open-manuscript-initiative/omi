---
id: annotation-model
title: OMI-SPEC-130 — Annotation Model
sidebar_position: 3
description: Semantic annotation architecture for portable scholarly manuscripts.
---

# OMI-SPEC-130 — Annotation Model

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-130` |
| Version | `0.3.0` |
| Status | Draft |
| Document type | Normative Draft with informative examples |
| Normative language | English |
| Editors | OMI maintainers |
| Last updated | 2026-11-29 |
| Replaces | 0.2.0 Draft |
| Depends on | OMI-SPEC-100@0.2.0, OMI-SPEC-110@0.2.0, OMI-SPEC-120@0.3.0 |
| Schema | [Annotation review schema](https://openmanuscript.org/schemas/omi-annotation-snapshot-0.1.schema.json) |
| Profile | `urn:omi:profile:annotation-snapshot-review:0.1.0` (unapproved review profile) |
| Implementation status | Historical Studio observations partial; new profile adoption unverified |

**Legacy identifier:** `OMI-SPEC-003`

## Normative requirements

BCP 14 capitalized terms apply. The following requirements take precedence over the older informative conceptual description. Producer, editor, validator, renderer and projection roles are distinct.

**REQ-ANN-001:** Annotations MUST have opaque stable identifiers unique among live addressable objects and MUST remain independent of page placement and presentation.

**REQ-ANN-002:** An annotation MUST declare its semantic kind and one or more anchor references in the same document scope; references MUST NOT be silently replaced by page coordinates or guessed targets.

**REQ-ANN-003:** An unresolved anchor MUST remain explicit; an implementation MUST NOT silently discard or reattach the annotation when a target is deleted or changed.

**REQ-ANN-004:** Multiple anchor references MUST preserve declared order and MUST NOT contain duplicates.

**REQ-ANN-005:** The semantic body MUST be distinguishable from its rendering hint. A renderer MUST NOT reinterpret a footnote as an editorial instruction or a comment as an author note.

**REQ-ANN-006:** A body MUST declare its representation. Unsupported rich content MUST be retained or reported with explicit conversion loss; a consumer MUST NOT invent a plain-text equivalent.

**REQ-ANN-007:** A thread reply MUST reference an existing compatible parent; thread containment MUST be acyclic and MUST NOT widen access beyond its parent.

**REQ-ANN-008:** Lifecycle state MUST distinguish open, resolved and withdrawn records. Withdrawal MUST NOT be silently treated as physical deletion or publication approval.

**REQ-ANN-009:** Resolution and reopening MUST be explicit authorized revisioned operations; a resolved record MUST NOT be silently reopened by rendering or importing it.

**REQ-ANN-010:** An annotation MUST distinguish creator identity assertions from verified identity, and creator identity MUST NOT be inferred from a display label.

**REQ-ANN-011:** Visibility MUST be explicit or conservatively inherited under a declared policy. An absent or unknown audience MUST NOT be interpreted as public.

**REQ-ANN-012:** A public projection MUST exclude nonpublic, withdrawn or unresolved annotations and their dependent replies, unless a separately authorized disclosure profile explicitly governs them.

**REQ-ANN-013:** An anonymous review projection MUST NOT disclose reviewer identity, private thread content or hidden annotation payload through metadata, filenames, previews or diagnostics.

**REQ-ANN-014:** Annotation type, identity, anchor references and audience semantics MUST be preserved in lossless exchange. Any weaker export representation MUST be recorded as a conversion loss.

**REQ-ANN-015:** Extension kinds MUST identify their namespace and MUST NOT silently acquire public visibility or executable semantics.

**REQ-ANN-016:** Validation MUST be deterministic, non-mutating and bounded; diagnostics MUST use stable codes and locations rather than private annotation bodies or creator identifiers.

**REQ-ANN-017:** Display numbering, note placement and custom reference marks MUST NOT change annotation identity or create a new semantic annotation.

**REQ-ANN-018:** Editorial decisions, review outcomes and publication authorization MUST be governed by their own specifications; an annotation status alone MUST NOT grant authority.

## Bounded annotation snapshot review profile

This profile is an implementation-independent review projection, not an OMI-SPEC-320 container or the Studio wire format. The envelope contains a single document and revision, a complete schema-validated OMI-SPEC-110 anchor snapshot for that scope, and ordered annotations. An annotation has an ID, kind, anchor IDs, body, audience, lifecycle state and optional parent ID. Text bodies are exact Unicode strings. Rich content, creator verification, revision events, anonymous review payloads, role grants and extension execution are deliberately outside this profile; retain source and report unsupported semantics rather than pretending they are covered.

Core profile kinds are footnote, endnote, author-note, margin-note, comment, editorial, review and translator-note. These are semantic kinds for this projection; display placement remains independent. The review profile permits replies only between matching kinds with identical ordered anchor references. Audience is one of public, author-and-editor or editor-only. Audience ordering restricts replies, but these labels are not access credentials and confer no permission.

The consumer MUST enforce a 2 MiB UTF-8 input limit and validate the complete envelope with the published annotation and anchor schemas before invoking the local validator. Resource limits: 256 annotations, 16 references per annotation, 16384 UTF-16 code units per body, and the anchor profile's own limits. The validator rejects document/revision mismatch, duplicate or colliding identities, missing or unresolved anchors, duplicate anchor references, missing parents, incompatible threads, audience escalation, cycles and public review/editorial/comment payloads. A valid result is limited to these checks; an exhausted inspection is indeterminate.

The [reference module](https://openmanuscript.org/tools/annotation-snapshot-review-0.1.mjs) supplies a deliberately minimal public-note projection: only validated public footnote, endnote, author-note or margin-note records that are not withdrawn and whose complete ancestor chain is eligible. Invalid or indeterminate snapshots produce no public records. The projection exposes only annotation IDs, kind, body and anchor IDs; it is not a review anonymizer, permission engine or authorization to publish. The caller MUST independently authorize publication and construct an appropriately filtered anchor/document projection. It MUST NOT publish the private source envelope alongside this projection. No identity data or private body is emitted in diagnostics.

## Compatibility and review gates

Studio currently represents annotations with a note subtype, rendering hint, anchor and block fields, optional status, reply and visibility. These are implementation observations, not the normative serialization. Legacy records without explicit audience cannot be assumed public. Legacy margin rendering does not by itself prove a margin-note semantic kind. Rich bodies, custom marks, revision lineage and source provenance need loss-aware migration; no data migration is performed here.

Next review gates: structured body representation, authorized transition events, mapping to OMI-SPEC-150/160/190/200, complete confidential projection and anonymization, note/citation exchange, accessible rendering, and independent implementations. This Draft does not approve those unresolved models or assert full conformance.


---

## Abstract

The Annotation Model defines how semantic information is attached to scholarly objects within an Open Manuscript Initiative (OMI) document.

Unlike traditional word processors, annotations are **independent scholarly objects**. They are linked to stable anchors rather than page positions, enabling manuscripts to remain portable, machine-readable, and publication-independent throughout their lifecycle.

This model serves as the foundation for notes, comments, peer review, AI suggestions, editorial instructions, semantic citations, and future annotation types.

---

# 1. Motivation

Traditional document editors treat annotations as formatting artifacts tied to a visual layout.

This approach has significant limitations:

- notes break during editing
- comments are application-specific
- review data cannot easily be exchanged
- AI annotations cannot be preserved
- publication formats require conversion rather than transformation

OMI replaces this model with a semantic architecture.

Annotations are attached to scholarly objects—not to pages.

---

# 2. Design Principles

Annotations SHALL:

- exist independently from document layout
- reference stable anchors
- survive structural editing
- support multiple annotation layers
- remain machine-readable
- remain human-editable
- be portable across publication formats

Annotations NEVER belong to a rendered page.

They belong to semantic objects.

---

# 3. Architecture

```
Manuscript

├── Metadata
├── Sections
├── Blocks
├── Figures
├── Tables
├── Equations
├── References
├── Notes
└── Annotations
```

Annotations form an independent collection.

Document objects never contain embedded annotation data.

---

# 4. Target Model

Every annotation references one or more anchors.

```
Annotation
      │
      ▼
Anchor
      │
      ▼
Scholarly Object
```

Anchors are defined by the Anchor Model and provide stable references even after editing.

---

# 5. Supported Targets

Annotations MAY target:

- manuscript
- section
- subsection
- paragraph
- inline text range
- figure
- figure region
- table
- table cell
- equation
- bibliography entry
- citation
- glossary entry
- metadata field
- author
- review comment
- external resource

Future object types MAY extend this list.

---

# 6. Annotation Types

OMI defines annotations by semantic role rather than presentation.

## Notes

- footnote
- endnote
- author note
- editor note
- translator note

---

## Comments

- comment
- reply
- discussion thread
- resolved comment

---

## Review

- major revision
- minor revision
- question
- recommendation
- approval
- rejection

---

## Citation

- supports claim
- contradicts
- background
- primary source
- secondary source

---

## AI

- rewrite suggestion
- grammar suggestion
- translation
- terminology suggestion
- fact-check
- consistency warning

---

## Publishing

- copyediting
- proofreading
- production instruction
- typesetting instruction
- publisher note

---

# 7. Data Model

Example:

```json
{
  "id": "annotation-001",

  "type": "footnote",

  "target": {
    "anchor": "anchor-15"
  },

  "body": {
    "content": "The original manuscript contains a different reading."
  },

  "creator": "orcid:0000-0002-1234-5678",

  "created": "2026-07-21T12:00:00Z",

  "modified": "2026-07-21T12:10:00Z"
}
```

---

# 8. Multiple Targets

One annotation MAY reference multiple scholarly objects.

Example:

```
Paragraph 2

+

Figure 5

+

Table 3
```

This allows one scholarly explanation to describe several related objects simultaneously.

---

# 9. Rich Annotation Bodies

Annotation bodies are themselves OMI documents.

Therefore annotations MAY contain:

- formatted text
- citations
- mathematical expressions
- figures
- tables
- semantic links
- nested annotations

Annotations are not limited to plain text.

---

# 10. Stable Anchoring

Annotations MUST NOT depend on:

- page numbers
- rendered coordinates
- visual layout

Instead they reference stable anchors defined by OMI-SPEC-110.

---

# 11. Rendering

Presentation is renderer-dependent.

The same annotation may appear as:

| Output | Rendering |
|---------|-----------|
| HTML | Popup |
| PDF | Footnote |
| EPUB | Endnote |
| DOCX | Native footnote |
| JATS XML | `<fn>` |
| Web Review | Sidebar comment |

The manuscript itself never changes.

Only the rendering changes.

---

# 12. Collaboration

Annotations support collaborative workflows.

Each annotation stores its own:

- creator
- timestamps
- revision history
- status
- permissions

This enables:

- collaborative writing
- peer review
- editorial workflows
- AI-assisted editing

---

# 13. Extensibility

Publishers and software MAY introduce additional annotation types.

Examples:

- legal note
- taxonomic annotation
- linguistic analysis
- historical source note
- chemical warning
- clinical observation

Custom annotation types SHOULD declare their semantic role to preserve interoperability.

---

# 14. Relationship to Other Specifications

This specification depends on:

- OMI-SPEC-100 — Document Model
- OMI-SPEC-110 — Anchor Model
- OMI-SPEC-120 — Scholarly Object Model

and provides the foundation for:

- OMI-SPEC-200 — Review Model
- OMI-SPEC-190 — Collaboration and Permission Model
- OMI-SPEC-210 — Citation Model
- OMI-SPEC-230 — Publishing Model

---

# 15. Change history

- **0.3.0** — Added 18 normative requirements, bounded snapshot schema, thread/audience validation and minimal public-note projection. Draft retained.
- **0.2.0** — Migrated from provisional `OMI-SPEC-003` to canonical `OMI-SPEC-130` and corrected dependencies.

---

# 16. Philosophy

In OMI, annotations are first-class scholarly objects.

A footnote, peer-review remark, editorial instruction, AI suggestion, or semantic citation are all instances of the same concept:

> **A semantic relationship attached to a stable scholarly anchor.**

By separating content, relationships, and presentation, OMI enables truly portable scholarly manuscripts that can evolve throughout writing, review, publication, preservation, and reuse without losing semantic meaning.
