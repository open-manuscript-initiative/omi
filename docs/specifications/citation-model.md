---
id: citation-model
title: OMI-SPEC-210 — Citation Model
sidebar_label: Citation Model
sidebar_position: 14
---

# OMI-SPEC-210 — Citation Model

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-210` |
| Title | Citation Model |
| Version | `0.3.0` |
| Status | Draft |
| Document type | Normative Draft; earlier conceptual sections informative |
| Normative language | English |
| Editors | OMI maintainers |
| Last updated | 2026-12-08 |
| Replaces | 0.2.0 Draft |
| Depends on | OMI-SPEC-110@0.2.0, OMI-SPEC-120@0.3.0, OMI-SPEC-220@0.1.0, OMI-SPEC-221@0.1.0 |
| Schema | [Bounded citation snapshot schema](https://openmanuscript.org/schemas/omi-citation-snapshot-0.1.schema.json) |
| Profile | `urn:omi:profile:citation-snapshot-review:0.1.0` (unapproved review profile) |
| Implementation status | Historical Studio observations partial; new profile adoption unverified |

**Legacy identifier:** `OMI-SPEC-005`

## Normative requirements

BCP 14 capitalized terms apply. The following requirements take precedence over the older informative examples. Producer, consumer, validator and renderer are separate roles.

**REQ-CIT-001:** Each citation occurrence MUST have its own stable identity and reference an identified bibliographic record rather than derive identity from formatted text.

**REQ-CIT-002:** A citation MUST identify its manuscript scope and anchor. A bibliography-only selection that has no act of citing MUST remain distinguishable from a citation occurrence.

**REQ-CIT-003:** Repeated citations of the same identified manifestation MUST reuse its bibliographic record when the identity is established; uncertain equivalence MUST NOT trigger an automatic merge.

**REQ-CIT-004:** A citation MUST preserve its target identity independently of the target's metadata, external identifiers, corrections and display labels.

**REQ-CIT-005:** An unresolved or conflicting target MUST remain explicit. A processor MUST NOT invent or silently substitute a bibliographic target.

**REQ-CIT-006:** A citation locator MUST identify its type and supplied value or range. The locator MUST NOT be silently interpreted as a page number in a different edition or manifestation.

**REQ-CIT-007:** Lexical locators such as folios, archival shelfmarks, roman numerals and legal provisions MUST preserve their original forms. Numeric ordering MUST NOT be inferred without a declared interpretation.

**REQ-CIT-008:** Multiple locators MUST retain their order and distinct types. A renderer MUST disclose any reduction or loss of locator semantics.

**REQ-CIT-009:** Prefix, suffix, citation mode and optional intent MUST remain distinct from the bibliographic record, locator and rendered output.

**REQ-CIT-010:** A citation group MUST preserve ordered occurrence references; all members MUST retain independent identity, target and locator.

**REQ-CIT-011:** A citation occurrence MUST NOT appear in multiple incompatible positions or groups merely because its rendered string matches another occurrence.

**REQ-CIT-012:** An occurrence in a grouped citation MUST refer to the group's declared insertion anchor or an explicitly mapped member anchor under the chosen profile.

**REQ-CIT-013:** Changing citation style, language, numbering or repeated-citation rendering MUST NOT alter the underlying occurrence identity or target.

**REQ-CIT-014:** Abbreviations such as ibid. MUST NOT be the sole retained target identity; the target and locator MUST remain explicit.

**REQ-CIT-015:** Source attribution under OMI-SPEC-225 MUST NOT automatically be converted into a citation occurrence or counted as one.

**REQ-CIT-016:** A lossless exchange MUST preserve citation identity, anchor, target, locator and group order; unsupported semantics MUST be retained or reported as conversion loss.

**REQ-CIT-017:** Validation MUST distinguish malformed relationships from unresolved evidence and editorial warnings. A valid citation graph MUST NOT be presented as verification of the cited claim or source.

**REQ-CIT-018:** A processor MUST NOT automatically fetch or execute external target content merely to validate local citation relationships; external discovery requires a separate declared operation.

**REQ-CIT-019:** Validation MUST be deterministic, bounded and non-mutating; diagnostic output MUST avoid confidential source excerpts and identifier values.

**REQ-CIT-020:** Bibliographic revision history and citation-occurrence revision history MUST remain independently attributable; refreshing metadata MUST NOT silently rewrite a committed occurrence.

## Bounded citation snapshot review profile

The unapproved profile is a closed local projection, not the OMI-SPEC-320 interchange format. The [JSON Schema](https://openmanuscript.org/schemas/omi-citation-snapshot-0.1.schema.json) and [local reference validator](https://openmanuscript.org/tools/citation-snapshot-review-0.1.mjs) reuse the OMI-SPEC-110 anchor snapshot schema and resolver. The caller MUST enforce a 2 MiB UTF-8 byte limit and validate the schema and referenced anchor schema before invoking the module. A single document/revision scope contains an anchor snapshot, bibliographic target stubs, citation occurrences, and ordered groups. Target stubs carry local identity, status (resolved, provisional, unresolved, conflicted or deprecated) and optional opaque record-revision reference. They are not complete OMI-SPEC-220 records. No DOI registry lookup, external identifier reconciliation or metadata verification is performed.

Each occurrence has a stable ID, target ID, anchor ID, ordered locators, mode, optional prefix/suffix and intent. Supported locator types include page, chapter, section, paragraph, figure, table, appendix, line, folio, timestamp, verse, article, clause and archival-unit. A locator is either a single lexical value or a lexical from/to range; the bounded profile also supports explicitly numeric positive-decimal page and line locators. Numeric ranges are checked with integer-safe bounds (up to nine decimal digits); lexical ranges retain their exact strings and are not sorted or interpreted. A folio such as 12r to 13v is a lexical range, not a page range. No target-specific locator compatibility is verified. Repeated occurrences sharing a target are allowed and remain distinct. Groups contain two or more unique occurrence references in declared order, with a shared exact anchor; an occurrence belongs to at most one group. No implicit group, sorting, ibid. inference or metadata deduplication is performed.

The reference validator distinguishes missing/invalid graph references from non-resolved target status. Missing targets or anchors, duplicate identities, invalid scope, unsupported numeric range semantics or incompatible group membership invalidate the projection. Non-resolved target stubs retain their occurrences and produce a separate readiness finding. A valid-within-scope result is local structural/reference validity only. The separate readiness field is ready-within-scope only if every cited target stub is resolved and the graph is valid; otherwise not-ready or indeterminate. Uncited stubs do not create occurrences or readiness findings. This is not bibliography completeness, source verification, style/rendering validity or publication authorization. Actual bibliography-only selections and OMI-SPEC-225 derivations belong to their own models and are not included.

Bounds: 256 targets, 256 occurrences, 256 groups; 16 locators per occurrence and 64 members per group; 256 UTF-16 units per local identifier/locator/affix; anchor profile limits apply independently. Resource exhaustion yields indeterminate. Outputs contain stable codes and structural paths only. No manuscript text, identifiers, or locator strings are copied into diagnostics. No source or target data are mutated. Unknown extensions and richer locators must be retained or explicitly reported unsupported, not discarded by a migration filter.

The [citation library exchange check](./reference-library-registry.md#citation-library-comparison) compares ordered locators, occurrence targets and group membership across two checked manuscript snapshots. Its folio example detects a change from recto to verso even though both occurrences are individually valid.

## Compatibility and review gates

The older examples below are informative, not the bounded profile's wire shape. OMI-SPEC-220/221 govern actual bibliographic records and reconciliation, OMI-SPEC-225 governs source derivation, and OMI-SPEC-240 governs rendering. Full locator vocabularies, editor revision/anchor retargeting, CSL/BibTeX/JATS and note-based rendering fidelity, DOI/ISBN evidence, and independent interoperability remain open. No Studio migration or lifecycle promotion is performed.


---

## Purpose

The Citation Model defines how an OMI manuscript records an individual act of citing a scholarly or cultural object.

A citation is not stored as formatted text. It is a semantic object that connects a location in the manuscript to a structured bibliographic record.

This separation enables consistent rendering, precise locators, machine processing, validation, versioning, and interoperability.

---

## Position in the Reference Architecture

```text
External bibliographic sources
            ↓
Bibliographic Record
            ↓
Manuscript Reference Library
            ↓
Citation Occurrence
            ↓
Rendered citation and bibliography
```

The [Bibliographic Record Model](https://openmanuscript.org/docs/specifications/bibliographic-record-model/) describes the cited work. The [Reference Library and Registry Architecture](https://openmanuscript.org/docs/specifications/reference-library-registry/) describes discovery, reconciliation, storage, reuse, and export. This specification describes the individual citation occurrence inside the manuscript.

---

## Core Distinction

A bibliographic record and a citation occurrence are different objects.

```text
Bibliographic Record
  Example Book

Citation A
  page 12

Citation B
  pages 45–47
```

The work is described once. Each occurrence adds manuscript-specific context such as locator, prefix, suffix, intent, and anchor. Source derivation without an intentional citation is represented separately under OMI-SPEC-225.

---

## Design Principles

The Citation Model is:

- semantic first;
- presentation independent;
- anchored to a precise manuscript location;
- reusable;
- machine readable;
- style independent;
- versionable;
- extensible.

---

## Citation Object

A citation occurrence may contain:

- local identifier;
- bibliographic target identifier;
- manuscript anchor;
- locator or locator range;
- prefix;
- suffix;
- citation mode;
- citation intent or relationship;
- note;
- version metadata.

Example:

```json
{
  "id": "cit_01JXYZ",
  "target": "bib_01JABC",
  "anchor": "anchor_01JDEF",
  "locator": {
    "type": "page-range",
    "value": "45–47"
  },
  "prefix": "see also",
  "suffix": null
}
```

---

## Anchoring

Every citation occurrence should be associated with an OMI anchor.

An anchor may identify:

- an insertion point;
- a text range;
- a block;
- a note;
- a table cell;
- a figure caption;
- another identifiable scholarly object.

Anchoring allows citations to survive editing, review, comparison, and transformation more reliably than raw character offsets.

---

## Bibliographic Target

A bibliographic record may be targeted by citations and source-attribution relationships. Source attribution does not create a citation occurrence or rendered citation.

The target is normally a record in the manuscript reference library.

A citation must not duplicate the complete bibliographic metadata unless required for interchange or preservation. The authoritative relationship is expressed by the record identifier.

A target may represent:

- journal article;
- book;
- chapter;
- conference paper;
- thesis or dissertation;
- dataset;
- software;
- preprint;
- standard;
- web resource;
- archival source;
- manuscript;
- charter;
- image;
- map;
- audio or video;
- legislation or case law;
- another extensible resource type.

---

## Locators

A locator identifies the cited part of the target.

Supported locator types may include:

- page;
- page range;
- chapter;
- section;
- paragraph;
- figure;
- table;
- appendix;
- line;
- folio;
- timestamp;
- verse;
- article or clause;
- archival unit.

Locators should be stored structurally rather than as a complete formatted phrase.

```json
{
  "type": "folio",
  "from": "12r",
  "to": "13v"
}
```

Publication profiles decide whether this becomes `fols. 12r–13v`, another localized form, or structured XML.

---

## Citation Modes

A citation occurrence may express a mode such as:

- parenthetical;
- narrative;
- note citation;
- bibliography-only;
- source note;
- cross-reference;
- hidden machine-readable citation.

The supported modes depend on discipline and publication profile.

---

## Prefixes and Suffixes

Prefixes and suffixes contain citation-specific text that is not part of the bibliographic record.

Examples:

- `see`;
- `compare`;
- `quoted in`;
- `emphasis added`;
- `translation by the author`.

Applications should keep these values separate from the locator and rendered citation.

---

## Citation Intent and Scholarly Relationships

A citation may optionally express why the target is cited.

Examples include:

- supports;
- refutes;
- extends;
- discusses;
- compares;
- reproduces;
- translates;
- critiques;
- provides data;
- provides method;
- reviews;
- corrects.

Intent vocabularies must remain extensible and should not be required when the author or discipline does not use them.

---

## Grouped Citations

Several citation occurrences may form one citation group.

```text
(Smith 2022; Jones 2024, 18–20; Example 2026)
```

The group controls ordering, delimiters, and shared affixes while each member retains its own target and locator.

---

## Repeated Citations

Repeated citations must point to the same bibliographic record rather than duplicate it.

Publication profiles may render repeated citations using:

- full citation;
- shortened title;
- author-date form;
- `ibid.` or equivalent conventions;
- numeric reference;
- hyperlink.

These are rendering decisions, not changes to the citation object.

---

## Citation Styles

Citation styles are presentation profiles.

Examples include:

- APA;
- Chicago;
- MLA;
- Harvard;
- IEEE;
- Vancouver;
- OSCOLA;
- Turabian;
- journal-specific styles.

Changing the style must not change the underlying bibliographic record or citation occurrence.

---

## Discipline Profiles

Profiles may introduce specialised locators, resource types, and rendering rules.

History may include archival shelfmarks, folios, charters, and regests.

Law may include cases, statutes, treaties, articles, sections, and clauses.

Medicine may include trial registrations, clinical guidelines, and dataset versions.

Computer science may include repositories, software releases, packages, commits, and API documentation.

---

## Rendering

A single citation occurrence may be rendered differently by output format.

```text
OMI citation object
├── HTML inline citation
├── PDF footnote
├── EPUB hyperlink
├── JATS <xref> and <ref>
├── CSL processor input
└── Crossref or DataCite metadata
```

Rendering is determined by the publication profile, language, citation style, and output format.

---

## Validation

Validation may check:

- target record exists;
- anchor exists;
- locator type is valid for the target or profile;
- locator range is well formed;
- required citation fields are present;
- citation group ordering is valid;
- duplicate occurrences are intentional;
- target record is unresolved, conflicted, corrected, or retracted;
- citation style can render the available metadata.

Validation severity may be informational, warning, or error.

---

## Interoperability

Citation occurrences and their targets should map to or from:

- CSL JSON;
- BibTeX and BibLaTeX;
- RIS;
- JATS XML;
- Crossref metadata;
- DataCite metadata;
- Zotero-compatible formats;
- EndNote formats;
- repository and library exchange formats.

OMI should preserve citation-specific information that cannot be represented by a target format.

---

## Versioning

Citation occurrences participate in manuscript version control.

Tracked changes may include:

- inserted or deleted citation;
- changed target;
- changed locator;
- changed prefix or suffix;
- changed intent;
- changed anchor;
- membership changes in a citation group.

Bibliographic record revisions are tracked independently from citation-occurrence revisions.

---

## Plugin Extensions

Plugins and profiles may introduce:

- citation modes;
- locator types;
- intent vocabularies;
- validation rules;
- rendering rules;
- domain-specific relationships.

Extensions must not require modifying the OMI Core.

---

## Future Work

Future specifications may define:

- citation graph exchange;
- linked open citation vocabularies;
- exact links between claims and source passages;
- citation-context analysis;
- verifiable citation provenance;
- collaborative citation verification.

---

## Change history

- **0.3.0** — Added 20 normative requirements, bounded citation snapshot schema, validator and executable cases; Draft retained.
- **0.2.0** — Migrated from provisional `OMI-SPEC-005` to canonical `OMI-SPEC-210`.

---

## Summary

The Citation Model represents each act of citation as a structured, anchored, presentation-independent object.

By separating citation occurrences from bibliographic records and rendering, OMI allows authors to add a work once, cite it many times with precise locators, and publish the same manuscript through different scholarly styles and formats.
