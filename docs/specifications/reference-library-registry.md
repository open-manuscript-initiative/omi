---
id: reference-library-registry
title: OMI-SPEC-221 — Reference Library and Registry Architecture
sidebar_label: Reference Library and Registry
sidebar_position: 15
---

# OMI-SPEC-221 — Reference Library and Registry Architecture

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-221` |
| Title | Reference Library and Registry Architecture |
| Version | `0.2.0` |
| Status | Draft |
| Document type | Normative Draft; earlier conceptual sections informative |
| Normative language | English |
| Editors | OMI maintainers |
| Last updated | 2026-12-08 |
| Replaces | 0.1.0 Draft |
| Depends on | OMI-SPEC-140, OMI-SPEC-210@0.3.0, OMI-SPEC-220@0.2.0 |
| Schema | [Bounded reference library schema](https://openmanuscript.org/schemas/omi-reference-library-0.1.schema.json) |
| Profile | `urn:omi:profile:reference-library-review:0.1.0` (unapproved review profile) |
| Implementation status | Historical Studio observations partial; new profile adoption unverified |

**Legacy identifier:** `OMI-SPEC-007`

## Normative requirements

BCP 14 capitalized terms apply. These requirements govern the older informative sections. Discovery provider, library producer, reconciliation authority, renderer and validator are distinct roles.

**REQ-LIB-001:** A manuscript library MUST retain the bibliographic state needed to interpret its citations without relying on an available account, registry or discovery provider.

**REQ-LIB-002:** Personal, institutional, shared and manuscript-local library scopes MUST remain distinct; an external record reference MUST NOT substitute for a required local snapshot.

**REQ-LIB-003:** Copying a record into a manuscript MUST preserve source identity, revision and provenance where available without granting access to the originating library.

**REQ-LIB-004:** Every citation target MUST resolve to a manuscript-local record, or be reported explicitly as unresolved. Citation insertion MUST NOT silently create a different target.

**REQ-LIB-005:** A bibliography selection MUST distinguish cited records, explicitly included uncited records and excluded background records; exclusion MUST NOT silently remove a cited target.

**REQ-LIB-006:** Source derivation MUST remain distinct from intentional citation; inclusion rules for source lists MUST be explicitly defined by the publication profile.

**REQ-LIB-007:** Registry discovery MUST remain optional and MUST NOT require a single central provider.

**REQ-LIB-008:** Provider candidates MUST retain provider identity, retrieval time, source record reference and conflicting assertions; confidence MUST NOT be interpreted as identity verification.

**REQ-LIB-009:** Provider errors, unavailable services and zero search results MUST remain distinguishable; failed resolution MUST NOT destroy existing local records.

**REQ-LIB-010:** Reconciliation MUST distinguish exact-equivalence assertions, probable matches, separate versions, translations, distinct records and unresolved conflicts.

**REQ-LIB-011:** An identifier collision MUST NOT by itself authorize record merging or identity migration.

**REQ-LIB-012:** A merge MUST preserve or explicitly map every affected citation target, source relationship, prior identifier and provenance record; uncertain matches MUST NOT be committed automatically.

**REQ-LIB-013:** Refresh proposals MUST identify the exact local record revision they inspect and the incoming candidate; stale proposals MUST NOT overwrite newer local work.

**REQ-LIB-014:** Locally accepted corrections MUST NOT be overwritten without an explicit authorized decision identifying the replacement and its provenance.

**REQ-LIB-015:** Accepted updates MUST create a new record revision; previously committed manuscript and publication snapshots MUST remain reproducible.

**REQ-LIB-016:** Sharing or exporting a manuscript bibliography MUST NOT expose unrelated private personal-library records, provider credentials or confidential discovery queries.

**REQ-LIB-017:** External resolution and preview requests MUST be separately authorized and protected against unsafe network access; imported metadata MUST remain inert.

**REQ-LIB-018:** Import and export MUST preserve supported local identity, citation relationships, selection and provenance or explicitly report losses.

**REQ-LIB-019:** A library validator MUST separate reference integrity, record readiness and reconciliation evidence; successful local validation MUST NOT imply registry verification or publication authorization.

**REQ-LIB-020:** Validation MUST be deterministic, bounded and non-mutating; missing trusted evidence or incomplete inspection MUST NOT be reported as full conformance.

## Bounded reference library review profile

The unapproved profile is a closed, offline snapshot, not an operational registry API or OMI-SPEC-320 package. Its [JSON Schema](https://openmanuscript.org/schemas/omi-reference-library-0.1.schema.json) and [local validator](https://openmanuscript.org/tools/reference-library-review-0.1.mjs) reuse the OMI-SPEC-210 citation and OMI-SPEC-220 bibliographic review schemas and validators. The caller MUST enforce a 2 MiB UTF-8 byte gate and validate all referenced schemas before invocation.

The envelope binds a document and revision, a complete supplied local bibliographic snapshot, its citation snapshot, library entries, provider candidates and refresh proposals. Each local record has exactly one entry carrying a local record revision ID, optional source-library provenance (scope, library ID, source record and revision), explicit bibliography selection (include, exclude or automatic), and a list of locally protected title assertion IDs. These links are provenance only and do not grant permissions. Citation target stubs must reference local records and the exact entry revision; their status must match the bibliographic status (verified maps to resolved in the narrower citation profile). The profile requires cited targets to be included regardless of automatic selection; explicit exclusion of a cited target is invalid. Uncited records are selected only by explicit inclusion. Source-derivation lists and nonstandard bibliography policies are outside the profile.

Candidates describe a provider outcome using provider ID, retrieval instant, candidate reference and status (found, no-result, unavailable or error). Only found outcomes may contain a source record reference and support a refresh proposal. They are assertions, not actual provider responses verified by this module. A refresh proposal binds an entry, its current revision, candidate, a proposed fresh revision ID and a nonempty ordered set of title-assertion changes. For this bounded profile a change names the existing title assertion and records a replacement text, with decision pending, keep-local or accept-incoming. A pending change cannot be applied; an accepted replacement of a protected assertion requires an explicit approval reference. An applied proposal must have all changes decided, at least one accepted, and an approval reference. The module validates proposals **against the supplied base snapshot**, not the resulting revision, and never applies them. A stale proposal cannot be represented as applied. Pending stale proposals are retained with readiness findings. At most one applied proposal per local base record revision is permitted. Actual atomic updates, actor authorization, candidate value verification and revision persistence require separate evidence.

The validator returns validity of the supplied relationships and a separate readiness result. The bibliographic and citation validators' incomplete inspections are propagated. Local unresolved records or conflicts block readiness only when selected or when a subordinate finding cannot safely be scoped; the implementation conservatively propagates all subordinate bibliographic readiness findings for this first profile. Pending refreshes alone do not erase a valid local record. The separate bibliography-selection function returns only local selected record IDs after structural consistency validation; it is not a public export or access decision. It never returns candidate metadata, personal-library IDs or private query content. No network access, automatic merging or mutation is performed.

Limits: 256 entries, 256 provider candidates, 256 proposals, 32 changes per proposal, 32 protected assertion references per entry, and 256 UTF-16 units per local string. Subordinate profile limits apply. Diagnostics contain structural paths and codes only. No actual provider lookup, credentials, external URLs, permissions, full metadata refresh, source-derivation mapping, identity merge, historical replay, CSL/JATS export or independent conformance is established.

## Citation library exchange check {/* #citation-library-comparison */}

This local procedure checks preservation across two library snapshots of the same manuscript revision. It exercises REQ-CIT-016, REQ-BIB-022 and REQ-LIB-018 together. The [source example](https://openmanuscript.org/examples/omi-spec-221/manuscript.json) cites two works in a group and explicitly includes a third, uncited work. The [returned example](https://openmanuscript.org/examples/omi-spec-221/changed-folio.json) changes the first locator from `12r` to `12v`. Both inputs pass the individual model validators. Run from the OMI repository after installing the dependencies with `npm ci`.

```sh
node scripts/compare-citation-libraries.mjs static/examples/omi-spec-221/manuscript.json static/examples/omi-spec-221/changed-folio.json
```

The example returns `mismatched` with `changed: ["occurrences"]`. The report binds each accepted-size input to its raw SHA-256 digest and records its editorial readiness separately. An unchanged unresolved reference can therefore match while remaining unready.

The check compares anchor objects and selectors, targets, occurrences, groups, records, agents, relations and manuscript library entries by local ID. It preserves locator and group-member order, exact strings, record revisions, contributor and title arrays, supplied source attribution, bibliography selection flags and protected-title membership. Reordering ID-keyed declarations or JSON object keys alone preserves the comparison. The check excludes registry searches, candidates, refresh proposals, display order of the bibliography and rendered citation text.

The CLI accepts UTF-8 JSON files up to 2 MiB each, rejects duplicate keys, and checks both schemas and local references before comparing. Exit codes are 0 for agreement, 1 for an observed change and 2 for an inconclusive comparison, including invalid input or different manuscript revisions. Reports return changed categories without copying private field values. This procedure compares supplied snapshots. End-to-end evidence for an exporter requires an independently captured returned snapshot from that exporter.

## Compatibility and review gates

The existing Studio personal-library implementation note below is historical evidence, not proof of this profile's adoption. Migration, full reconciliation events, provider security, cross-scope authorization and publication integration require separately reviewed implementations. No lifecycle promotion is performed.


---

## Purpose

This specification defines how OMI applications discover, resolve, collect, reuse, synchronize, and export bibliographic records for a manuscript.

The architecture is designed around a simple author workflow:

1. add a cited work once;
2. reuse it throughout the manuscript;
3. cite it with precise locators;
4. update its metadata without rewriting every citation;
5. export the manuscript and bibliography to multiple publishing systems.

---

## Architectural Layers

```text
External bibliographic services and catalogues
                    ↓
          Resolution and reconciliation
                    ↓
       Manuscript Reference Library
                    ↓
           Citation Occurrences
                    ↓
       Rendering and publication exports
```

The layers are intentionally separated.

- External services help discover and enrich records.
- The reference library stores the manuscript's selected records.
- Citation occurrences point to library records.
- Renderers produce footnotes, author-date citations, bibliographies, links, and structured exports.

---

## Manuscript Reference Library

Each manuscript may contain or reference a dedicated library of works used by that manuscript.

The library is not merely a formatted bibliography. It is a collection of structured [Bibliographic Records](https://openmanuscript.org/docs/specifications/bibliographic-record-model/).

```json
{
  "referenceLibrary": {
    "records": [
      "bib_01JXYZ",
      "bib_01JXYA"
    ]
  }
}
```

A record may exist in the library before it is cited. This supports preliminary reading lists, source collection, editorial verification, and later insertion.

---

## Add Once, Cite Many Times

When an author adds a work, OMI creates or reuses one bibliographic record.

Every citation occurrence points to that record:

```text
Reference Library
└── bib_01: Example Book
    ├── Citation 1: p. 12
    ├── Citation 2: pp. 55–57
    └── Citation 3: chapter 4
```

This avoids repeated metadata entry and ensures consistent rendering.

---

## Discovery and Import

Applications may support several entry methods:

- DOI lookup;
- ISBN lookup;
- URL import;
- title or contributor search;
- repository identifier lookup;
- library catalogue search;
- paste formatted reference;
- import CSL JSON, BibTeX, BibLaTeX, RIS, EndNote XML, or other supported formats;
- manual entry;
- selection from another OMI manuscript or user library.

Imported data must be normalized into the Bibliographic Record Model while preserving source provenance.

---

## External Sources

An OMI implementation may query public or authorized services such as:

- Crossref
- DataCite
- OpenAlex
- PubMed
- Europe PMC
- ORCID
- ROR
- library catalogues
- institutional repositories
- disciplinary repositories
- national bibliographies
- archival catalogues

The architecture does not require one central provider.

OMI defines interfaces and data expectations so that implementations can combine several providers and remain operational when one provider is unavailable.

---

## No Central Bibliographic Monopoly

OMI should not create a mandatory central database that every manuscript must contact.

A valid OMI manuscript must remain usable when:

- the original lookup service is offline;
- the author moves to another OMI implementation;
- a publisher processes the manuscript in a disconnected environment;
- an external record changes or disappears.

Therefore, the manuscript or its package must retain the bibliographic data required to interpret and render its citations.

External services are discovery and enrichment sources, not single points of authority or availability.

---

## Resolution Workflow

A typical resolution sequence is:

```text
User input
   ↓
Identifier normalization
   ↓
Provider lookup
   ↓
Candidate records
   ↓
Reconciliation and deduplication
   ↓
User or automated selection
   ↓
Local bibliographic record
```

A resolver should return:

- candidate records;
- matched identifiers;
- source and retrieval time;
- confidence;
- conflicts;
- access locations;
- warnings about retractions, corrections, or uncertain identity where available.

---

## Reconciliation

Different providers may return different metadata for the same work.

Reconciliation must consider:

- persistent identifiers;
- normalized title;
- contributor names and identifiers;
- publication year;
- container title;
- volume, issue, and pages;
- edition and version;
- language;
- source authority and freshness.

The system should not silently choose a conflicting value when the conflict may affect scholarly meaning.

Possible outcomes include:

- exact match;
- probable match;
- separate version;
- translation or edition relationship;
- unresolved conflict;
- distinct record.

---

## Reference implementation note — Studio 0.3.0-beta.1

Open Manuscript Studio now implements a concrete personal-library layer above the manuscript-local record set. Authenticated authors can save structured bibliographic records to an account-level library and reuse them in multiple manuscripts. When a record is added to a manuscript, Studio copies a portable bibliographic snapshot into that manuscript so opening or publishing the document does not depend on the author's account library remaining online.

Each manuscript can additionally select uncited records for inclusion in its rendered bibliography. Records that are actually cited are included automatically and cannot be accidentally removed from the bibliography. The same selection is propagated through HTML, JATS, custom publication export and Studio-native review snapshots.

This implementation is evidence for the architecture described below; it does not make the Studio persistence schema normative.

## Local and Shared Libraries

Implementations may support several scopes:

- manuscript library;
- workspace or project library;
- personal library;
- institutional library;
- public shared collection.

A manuscript must identify which records are part of its authoritative package, even when those records originated in a shared library.

Updates to a shared record should not automatically alter a submitted or published manuscript without an explicit versioning decision.

---

## Citation Insertion

The editor should allow authors to search the manuscript library and insert a citation without re-entering bibliographic metadata.

Citation insertion may collect:

- locator type and value;
- prefix;
- suffix;
- citation mode;
- suppression of author or date where supported;
- citation intent or relationship;
- note or annotation.

The inserted object follows the [Citation Model](https://openmanuscript.org/docs/specifications/citation-model/).

---

## Online Access and Preview

When a bibliographic record contains an online location, an application may offer:

- open landing page;
- open full text;
- show abstract or metadata preview;
- display repository availability;
- show license and access conditions;
- embed content when technically and legally permitted.

OMI must distinguish between:

- metadata availability;
- public access to the resource;
- permission to embed;
- permission to redistribute.

A URL alone does not imply redistribution rights.

---

## Reference Lists and Reading Lists

A library record may have a manuscript-specific state:

- cited;
- uncited;
- background reading;
- excluded from final bibliography;
- editorially verified;
- requires verification.

Publication profiles determine which states appear in the rendered bibliography.

This supports disciplines where source lists, archival inventories, primary-source lists, or further-reading sections differ from conventional references.

---

## Duplicate Prevention

Before adding a new record, an implementation should check the manuscript library and relevant shared libraries.

A likely duplicate should present the existing record and explain the match basis.

The user may:

- reuse the existing record;
- merge records;
- keep separate versions;
- reject the suggested match.

Merging must preserve identifiers, provenance, local corrections, and previous citation links.

---

## Offline Operation

Core reference management must work without continuous network access.

Offline-capable implementations should allow:

- manual record creation;
- citation insertion from cached records;
- bibliography rendering;
- queued resolution and validation;
- later synchronization with external sources.

Network-dependent enhancements must not make the manuscript unreadable or uncitable.

---

## Synchronization and Change Control

External metadata may change after import. OMI implementations may offer refresh operations, but updates must be reviewable.

A refresh comparison should distinguish:

- newly available fields;
- formatting-only differences;
- corrected metadata;
- conflicting metadata;
- version or status changes;
- removed or redirected access locations.

Accepted updates create a new record revision. Published manuscript versions retain the bibliographic state used for that publication.

---

## Validation

Reference-library validation may report:

- unresolved records;
- duplicate records;
- missing required metadata;
- malformed identifiers;
- broken or redirected links;
- cited records absent from the library;
- unused records;
- retracted or corrected targets;
- inconsistent dates, volumes, issues, or pagination;
- unsupported resource types;
- metadata conflicts between sources.

Validation rules are configurable by publication and discipline profiles.

---

## Import and Export

The library should support interoperable exchange through formats such as:

- CSL JSON
- BibTeX
- BibLaTeX
- RIS
- JATS XML
- Crossref XML
- DataCite XML or JSON
- MODS
- Dublin Core
- Zotero-compatible formats

Exports should preserve stable OMI identifiers when the target format permits extensions.

The complete OMI package should include enough bibliographic metadata to render and validate citations without querying external services.

---

## API Responsibilities

A reference service API may expose operations such as:

```text
search(query, providers)
resolve(identifier)
import(record, source)
reconcile(candidates)
addToLibrary(recordId, manuscriptId)
mergeRecords(sourceIds, targetId)
refresh(recordId)
validateLibrary(manuscriptId)
exportLibrary(manuscriptId, format)
```

The specification defines behavior and data contracts, not one required network protocol or implementation language.

---

## Privacy and Security

Implementations must consider that reference collections can reveal research interests, unpublished projects, collaborators, and sensitive sources.

Requirements include:

- explicit control over sharing;
- least-privilege access to workspace libraries;
- no mandatory public disclosure of uncited records;
- clear provider requests and privacy notices;
- protection against malicious imported metadata;
- safe handling of remote URLs and embedded previews.

---

## Example Workflow

1. The author enters a DOI.
2. The resolver queries configured providers.
3. Candidate metadata is reconciled.
4. The selected work is stored as `bib_01JXYZ` in the manuscript library.
5. The author inserts citations to pages 12 and 45–47.
6. The editor verifies the record.
7. A publication profile renders footnotes and a bibliography.
8. The approved manuscript exports structured references to JATS XML and Crossref metadata.

---

## Future Work

Future specifications may define:

- federated public bibliographic registries;
- signed or verifiable metadata assertions;
- citation graph exchange;
- citation intent vocabularies;
- authority control services;
- collaborative record curation;
- provenance scoring;
- links between cited claims and exact source passages.

---

## Change history

- **0.2.0** — Added 20 permanent requirements, a bounded composite library schema, reference/selection and refresh-proposal checks; Draft retained.
- **0.1.0** — Migrated from provisional `OMI-SPEC-007` to canonical `OMI-SPEC-221`.

---

## Summary

The Reference Library and Registry Architecture allows authors to add a work once and cite it consistently throughout a manuscript.

It combines external discovery with a portable manuscript-level library, avoids dependence on one provider, supports online and offline workflows, preserves provenance, and enables reliable export to scholarly publishing systems.
