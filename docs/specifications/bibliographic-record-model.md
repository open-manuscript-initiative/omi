---
id: bibliographic-record-model
title: OMI-SPEC-220 — Bibliographic Record Model
sidebar_label: Bibliographic Record Model
sidebar_position: 13
---

# OMI-SPEC-220 — Bibliographic Record Model

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-220` |
| Title | Bibliographic Record Model |
| Version | `0.2.0` |
| Status | Draft |
| Document type | Normative Draft; earlier conceptual sections informative |
| Normative language | English |
| Editors | OMI maintainers |
| Last updated | 2026-12-08 |
| Replaces | 0.1.0 Draft |
| Depends on | OMI-SPEC-120@0.3.0, OMI-SPEC-140@0.2.0, OMI-SPEC-150@0.2.0 |
| Schema | [Bounded bibliographic snapshot schema](https://openmanuscript.org/schemas/omi-bibliographic-snapshot-0.1.schema.json) |
| Profile | `urn:omi:profile:bibliographic-snapshot-review:0.1.0` (unapproved review profile) |
| Implementation status | Historical Studio observations partial; new profile adoption unverified |

**Legacy identifier:** `OMI-SPEC-006`

## Normative requirements

BCP 14 capitalized terms apply. The following requirements take precedence over the earlier informative description. Producer, consumer, validator, resolver and reconciliation authority are separate roles.

**REQ-BIB-001:** A bibliographic record MUST have an opaque stable local identity independent of display text, external identifier and metadata refresh.

**REQ-BIB-002:** An implementation MUST distinguish work, expression, manifestation and item when the distinction is material to citation or retrieval; different editions MUST NOT be silently conflated.

**REQ-BIB-003:** External identifier assertions MUST declare scheme, referent scope and provenance; syntax or checksum validity MUST NOT imply assignment, resolution or verification.

**REQ-BIB-004:** A processor MUST retain the original identifier assertion when comparing normalized values. Normalization MUST be scheme-specific and MUST NOT silently discard unsupported syntax.

**REQ-BIB-005:** An ISBN assertion MUST NOT be used as evidence that all editions, languages or formats of a work are identical; ISBN-10/ISBN-13 equivalence MUST use the applicable conversion and checksum.

**REQ-BIB-006:** An ISSN for a serial MUST NOT be interpreted as a unique identifier of each article. Linking ISSN and medium-specific ISSN MUST remain distinct.

**REQ-BIB-007:** An identifier collision across distinct local records MUST be reported without automatic merging; rejected assertions MUST remain distinguishable from active assertions.

**REQ-BIB-008:** Multilingual title assertions MUST preserve original language, role and provenance; a translated title MUST NOT silently replace the original.

**REQ-BIB-009:** Competing metadata assertions MUST be retained or explicitly documented as loss. An imported value MUST NOT silently overwrite an accepted local correction.

**REQ-BIB-010:** Contributors MUST be represented with explicit role and ordered identity references or explicit unresolved assertions; display names MUST NOT establish identity.

**REQ-BIB-011:** Partial, approximate or unknown dates MUST NOT be silently completed with invented month or day values.

**REQ-BIB-012:** Container relations MUST preserve identified parent records; cyclic containment MUST NOT be interpreted as a valid hierarchy.

**REQ-BIB-013:** Translation, version, correction, retraction and reproduction relations MUST remain distinguishable and MUST NOT imply identity equivalence.

**REQ-BIB-014:** Archival reference codes MUST identify their repository scope and, where supplied, collection context. Identical shelfmarks from different repositories MUST NOT imply identity.

**REQ-BIB-015:** Availability assertions, access locations and rights statements MUST remain distinct; a URL MUST NOT confer permission to redistribute content.

**REQ-BIB-016:** Unresolved, provisional, conflicted, deprecated, resolved and verified record states MUST remain explicit. Verification claims MUST reference recorded evidence.

**REQ-BIB-017:** A metadata refresh or merge MUST NOT silently rewrite committed citation occurrences; any identity migration MUST be attributable and preserve prior reference resolution evidence.

**REQ-BIB-018:** Lossless exchange MUST preserve supported assertion provenance, record identity, metadata, relationships and conflicts; weaker formats MUST report loss.

**REQ-BIB-019:** A local validator MUST NOT access external providers, dereference URLs or execute supplied metadata by default.

**REQ-BIB-020:** Validation MUST distinguish malformed records, unresolved identity evidence and publication readiness; valid metadata MUST NOT be treated as verification of a scholarly claim.

**REQ-BIB-021:** Validation MUST be deterministic, non-mutating and bounded; incomplete inspection MUST NOT be represented as complete validity, and diagnostics MUST NOT disclose private metadata values.

**REQ-BIB-022:** Manuscript-specific citation locators and source-derivation claims MUST remain outside the bibliographic record; the record MAY be referenced by both models.

## Bounded bibliographic snapshot review profile

The unapproved profile is a closed local projection, not OMI-SPEC-320, CSL JSON or a complete bibliographic interchange format. The [JSON Schema](https://openmanuscript.org/schemas/omi-bibliographic-snapshot-0.1.schema.json) and [local reference module](https://openmanuscript.org/tools/bibliographic-snapshot-review-0.1.mjs) inspect a collection of records, agent stubs, identifier/title assertions, contributor references and typed relationships. IDs are case-sensitive opaque strings unique across collections. The caller MUST enforce a 2 MiB UTF-8 input limit and the published schema before invoking the module.

Records declare a work, expression, manifestation or item level, resource type, status and optional date. A resolved or verified record requires at least one original title assertion. Each title has a language, role (original, translated, short), selection state and source assertion; alternatives remain stored. At most one selected title per role and language is permitted. The review profile accepts only a lexical BCP 47 subset (two- or three-letter lowercase primary, optional title-case script and uppercase region or three-digit region); no language registry lookup is performed. Dates have year, month or day precision in the proleptic Gregorian calendar (years 0001–9999); invalid dates are rejected, unknown dates omitted. Approximate and non-Gregorian dates require a different profile and must not be invented by migration.

The profile supports bare DOI names in a deliberately bounded ASCII subset (10. followed by one or more decimal digits with optional dot-separated numeric subdivisions, a slash, and a nonempty visible ASCII suffix). The original spelling is preserved; comparison folds only ASCII letters. This is not a complete DOI syntax validator: Unicode names, URI wrappers and other unsupported forms need a separate profile. ISBN-10 and ISBN-13 are compact unhyphenated values; ISBN-10 uses modulo 11, ISBN-13 uses alternating 1/3 weights and prefix 978 or 979. Valid ISBN-10 is compared with its 978 ISBN-13 equivalent. ISBN assertions in this profile refer to manifestations. ISSN uses the canonical four-character hyphen four-character form and modulo 11 with weights 8 to 2. Medium-specific ISSN assertions refer to serial manifestations of type journal or series; ISSN-L is deliberately outside the profile. Rejected assertions are retained but excluded from collision checks. Identifier syntax/checksum validity never verifies registry assignment. Registry-verified assertions and verified record states require recorded evidence references, not necessarily independently trusted evidence.

Identifiers of type archival-code require a repository agent stub of kind organization and optional collection code. Comparisons use exact repository, collection and code; no fuzzy matching. Active identifier collisions across distinct local records yield review findings and prevent ready-within-scope, but do not merge records or erase provenance. Within a record, duplicate equivalent assertions may retain distinct provenance. Record status and readiness are separate; any unresolved, provisional, conflicted or deprecated record blocks collection readiness in this profile. The caller must select the intended collection; this is not a citation-driven release gate.

Contributors reference included agent stubs; role and optional position are separate from authorship verification. Positions, where supplied, are unique per record and role. Relations use typed directed edges between local records: expression-of, manifestation-of, item-of, part-of, version-of, translation-of, corrects, retracts and supplements. The first three require their declared adjacent levels; containment and level hierarchy combined must be acyclic. Other relations do not imply equivalence. Self-relations and duplicate edges are rejected. This does not validate historical claims about the relationships.

Bounds: 256 records, 256 agents, 512 relationships; 32 title, identifier and contribution assertions per record; 256 UTF-16 units per string. Diagnostics use structural paths and codes, never manuscript excerpts, identifier values or titles. A valid-within-scope result means local consistency only. A separate readiness result concerns record status and identifier conflicts, not external access, source truth, publication authorization or citation completeness. No records are mutated, fetched or merged.

The [citation library exchange check](./reference-library-registry.md#citation-library-comparison) compares complete local records, agent declarations and typed relations across two checked snapshots. Changes in titles, assertion provenance and contributor order are reported separately from changes in occurrence-specific locators.

## Compatibility and review gates

The preceding review profile is deliberately narrower than the abstract model. The older examples below remain informative. Full multilingual assertion negotiation, historical calendars, ISSN-L, Unicode DOI names, rich contributor identities, claim conflict reconciliation, authority verification, access and rights assertions, CSL/BibTeX/RIS/JATS/MODS mappings and independent interoperability remain open. The next model, OMI-SPEC-221, governs reference-library selection and reconciliation. Existing OMI-SPEC-210@0.3.0 target stubs are not automatically replaced by these records. No Studio migration or lifecycle promotion is performed.

### Identifier reference material

- [DOI Handbook](https://www.doi.org/doi-handbook/html/) — DOI name syntax and ASCII case-insensitive comparison.
- [International ISBN Agency](https://www.isbn-international.org/content/what-isbn/10) and [ISBN calculator](https://www.isbn-international.org/index.php/content/isbn-calculator) — ISBN structure and historical conversion.
- [ISSN International Centre](https://www.issn.org/understanding-the-issn/what-is-an-issn/) and [ISSN-L](https://www.issn.org/services/online-services/access-to-issn-l-table/) — check digit and medium-specific versus linking identifiers.


---

## Purpose

The Bibliographic Record Model defines how OMI represents a cited work independently from any one citation occurrence or manuscript.

A bibliographic record is the normalized description of a scholarly or cultural object such as an article, book, chapter, dataset, archival source, software package, image, map, legal document, or web resource.

The model allows one work to be cited many times without duplicating its metadata. It also provides stable targets for source-attribution relationships defined by [OMI-SPEC-225 — Source and Derivation Model](../source-attribution-model).

---

## Position in the OMI Architecture

```text
External bibliographic sources
            ↓
Bibliographic Record
            ↓
Manuscript Reference Library
            ↓
Citation Occurrences
```

The Bibliographic Record Model describes the second layer. The [Citation Model](https://openmanuscript.org/docs/specifications/citation-model/) describes individual citation occurrences. The [Reference Library and Registry Architecture](https://openmanuscript.org/docs/specifications/reference-library-registry/) describes how records are discovered, resolved, stored, reused, synchronized, and exported.

---

## Core Principle

A cited work and a citation occurrence are different objects.

- The **bibliographic record** describes the work.
- The **citation occurrence** records where and how the work is cited.
- The **rendered citation** is a presentation generated from both.

```text
Bibliographic Record
  title: Example Article
  DOI: 10.1234/example

Citation Occurrence A
  locator: p. 12

Citation Occurrence B
  locator: pp. 45–47
```

---

## Record Identity

Each bibliographic record has an OMI-local identifier.

```json
{
  "id": "bib_01JXYZ...",
  "type": "journal-article"
}
```

The local identifier remains stable even when external metadata is refreshed or additional identifiers are discovered.

A record may contain multiple external identifiers:

- DOI
- ISBN
- ISSN
- PMID
- PMCID
- arXiv identifier
- Handle
- ARK
- URN
- URL
- repository identifier
- catalogue identifier
- archival reference code

External identifiers are evidence for identity, not replacements for the OMI-local identifier.

---

## Work, Expression, and Manifestation

The model distinguishes between levels when necessary:

- **Work**: the abstract intellectual or creative work.
- **Expression**: a language, version, revision, translation, or edition.
- **Manifestation**: a specific published or distributed form.
- **Item**: a particular physical or digital copy when item-level description is required.

Simple records may use only one level. Complex records may express relationships between levels.

Examples:

- an original article and its translated version;
- a preprint and the version of record;
- multiple editions of a book;
- a manuscript and a digitized surrogate;
- a dataset and a specific release.

---

## Supported Resource Types

The core vocabulary includes:

- journal article
- book
- book chapter
- conference paper
- thesis
- dissertation
- report
- preprint
- dataset
- software
- standard
- legal case
- legislation
- treaty
- archival source
- manuscript
- charter
- map
- image
- audio
- video
- web page
- repository record
- catalogue record

Profiles and plugins may introduce domain-specific types without modifying the core model.

---

## Core Metadata

A bibliographic record may contain:

- title
- subtitle
- translated title
- short title
- resource type
- creators and contributors
- container title
- edition
- volume
- issue
- series
- publisher
- place of publication
- publication date
- access date
- pagination or extent
- language
- abstract
- keywords
- identifiers
- URLs
- rights information
- version information
- provenance
- source-specific metadata

Fields may be structured, multilingual, and repeatable where appropriate.

---

## Contributors

Contributors are represented as structured agents rather than display strings.

```json
{
  "role": "author",
  "agent": {
    "type": "person",
    "familyName": "Example",
    "givenName": "Ada",
    "orcid": "0000-0000-0000-0000"
  }
}
```

Supported agent types include:

- person
- organization
- project
- consortium
- unidentified or historical agent

Supported roles include:

- author
- editor
- translator
- compiler
- illustrator
- photographer
- director
- contributor
- issuing body

The role vocabulary is extensible.

---

## Multilingual Metadata

Titles, subtitles, abstracts, notes, and selected contributor names may be multilingual.

```json
{
  "title": {
    "und": "Original title",
    "en": "English title",
    "hu": "Magyar cím"
  }
}
```

The record should preserve original-language metadata and distinguish it from translated or normalized values.

---

## Containers and Hierarchies

Bibliographic resources may belong to containers.

Examples:

- article → journal issue → journal
- chapter → edited volume → series
- archival item → file → collection → archive
- dataset release → dataset → research project

Container relationships are modeled explicitly rather than flattened into one formatted string.

---

## Provenance

Each imported or asserted metadata value may record provenance.

```json
{
  "value": "Example title",
  "source": "crossref",
  "retrievedAt": "2026-08-06T12:00:00Z",
  "confidence": "authoritative"
}
```

Provenance may include:

- source system
- source record identifier
- retrieval date
- importing user or service
- assertion method
- confidence level
- transformation history

OMI must not silently overwrite user-corrected metadata with lower-quality external data.

---

## Record Status

A record may have one of the following states:

- unresolved
- provisional
- resolved
- verified
- conflicted
- deprecated

A provisional record may be created from incomplete user input and enriched later.

---

## Deduplication and Equivalence

Two records may represent the same work even when their metadata differs.

Deduplication may use:

- exact persistent identifiers;
- normalized title and contributor matching;
- container, date, volume, issue, and page comparison;
- repository or catalogue identifiers;
- user confirmation.

The system must distinguish between:

- exact equivalence;
- probable equivalence;
- version relationship;
- translation relationship;
- retraction or correction relationship;
- unrelated records with similar metadata.

Merging records must preserve provenance and an audit trail.

---

## Availability and Access

A record may describe one or more access locations:

```json
{
  "access": [
    {
      "url": "https://example.org/article",
      "format": "html",
      "accessType": "open"
    },
    {
      "url": "https://example.org/article.pdf",
      "format": "pdf",
      "accessType": "open"
    }
  ]
}
```

Access metadata may identify:

- landing page
- full text
- abstract page
- repository copy
- publisher copy
- digitized surrogate
- machine-readable representation

OMI records availability but does not assume that a link grants permission to redistribute or embed the resource.

---

## Use as a Source-Attribution Target

A bibliographic record may identify the work from which a manuscript object was derived. OMI-SPEC-225 defines that relationship and references this record by its OMI-local identifier. The record itself MUST NOT contain manuscript-specific derivation claims or import details.

## Corrections, Retractions, and Versions

Bibliographic records may express relationships such as:

- isVersionOf
- hasVersion
- isTranslationOf
- hasTranslation
- corrects
- isCorrectedBy
- retracts
- isRetractedBy
- supplements
- isSupplementedBy

These relationships allow a manuscript to cite the intended scholarly object rather than an ambiguous text string.

---

## Serialization and Interoperability

The model should map to or from:

- CSL JSON
- BibTeX and BibLaTeX
- RIS
- Crossref metadata
- DataCite metadata
- JATS XML
- MODS
- Dublin Core
- schema.org
- Zotero translators
- library catalogue formats

Mappings may be lossy. OMI must retain unmapped source data when possible.

---

## Validation

Validation may check:

- required fields by resource type;
- identifier syntax and checksums;
- date consistency;
- contributor structure;
- container relationships;
- duplicate identifiers;
- impossible page, volume, or issue combinations;
- unresolved conflicts;
- broken or redirected URLs.

Validation severity may be informational, warning, or error.

---

## Minimal Example

```json
{
  "id": "bib_01JXYZ",
  "type": "journal-article",
  "title": {
    "en": "A Structured Scholarly Article"
  },
  "contributors": [
    {
      "role": "author",
      "agent": {
        "type": "person",
        "familyName": "Example",
        "givenName": "Ada"
      }
    }
  ],
  "container": {
    "title": "Journal of Open Manuscripts"
  },
  "issued": "2026",
  "identifiers": [
    {
      "scheme": "doi",
      "value": "10.1234/example"
    }
  ],
  "status": "resolved"
}
```

---

## Change history

- **0.2.0** — Added 22 permanent normative requirements and bounded bibliographic snapshot schema, validator and executable cases; Draft retained.
- **0.1.0** — Migrated from provisional `OMI-SPEC-006` to canonical `OMI-SPEC-220`.

---

## Summary

The Bibliographic Record Model gives OMI a stable, normalized, provenance-aware representation of cited works.

It prevents metadata duplication, supports multilingual and discipline-specific description, preserves links to external authority sources, and provides the shared target used by manuscript reference libraries and citation occurrences.
