---
id: source-attribution-model
title: OMI-SPEC-225 — Source and Derivation Model
sidebar_label: Source and Derivation Model
sidebar_position: 15
description: Semantic links between OMI objects and the bibliographic records of sources from which they derive.
---

# OMI-SPEC-225 — Source and Derivation Model

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-225` |
| Title | Source and Derivation Model |
| Version | `0.3.0` |
| Status | Draft |
| Document type | Normative Draft with bounded review profile |
| Normative language | English |
| Editors | OMI maintainers |
| Last updated | 2026-11-29 |
| Replaces | 0.2.0 Draft |
| Depends on | OMI-SPEC-120, OMI-SPEC-220@0.2.0 |
| Related | OMI-SPEC-110, OMI-SPEC-210, OMI-SPEC-320 |
| Schema | [Bounded source derivation review schema](https://openmanuscript.org/schemas/omi-source-derivation-0.1.schema.json) |
| Profile | `urn:omi:profile:source-derivation-review:0.1.0` (unapproved review profile) |
| Implementation status | Historical Studio observations partial; profile adoption unverified |

## Normative requirements

BCP 14 capitalized terms apply. The following requirements supplement the existing normative clauses below. The executable profile is a deliberately narrower review projection and does not replace the existing OMI-SPEC-320@0.3.0 sourceAttributions serialization.

**REQ-SRC-001:** Each attribution MUST retain an opaque stable identity, derived object identity and bibliographic source identity independently of rendering and citation insertion.

**REQ-SRC-002:** Source attribution MUST remain distinct from an intentional citation occurrence, technical import provenance, authorship and rights assertions.

**REQ-SRC-003:** A single object MAY derive from several sources; repeated source uses MUST retain their individual roles and locators.

**REQ-SRC-004:** An attribution MUST identify its relationship predicate and assertion status. A machine-inferred assertion MUST NOT become author-confirmed without an explicit accountable human action.

**REQ-SRC-005:** Confirmation evidence MUST bind the exact derived object state, source record revision, predicate, role and locator that were confirmed; altered evidence MUST NOT silently retain current confirmation.

**REQ-SRC-006:** A locator MUST preserve its source-specific semantics and original lexical value. A folio or archival designation MUST NOT be silently interpreted as an ordinary page number.

**REQ-SRC-007:** Missing or changed source identity MUST be reported explicitly. A processor MUST NOT infer replacement identity from matching title or imported filename.

**REQ-SRC-008:** Retargeting following reconciliation MUST preserve attributable decision evidence and MUST NOT silently redirect an attribution to another manifestation.

**REQ-SRC-009:** Deletion of a derived object MUST remove or explicitly resolve its live attribution in the same transaction; historical assertions MAY be retained separately from live relations.

**REQ-SRC-010:** Attribution MUST NOT impose editing restrictions or make a derived object immutable.

**REQ-SRC-011:** Import alone MUST NOT assert derivation or create an intentional citation; a self-authored import MAY proceed without either.

**REQ-SRC-012:** A self-authored import declaration MUST remain a historical assertion, not verification of authorship, ownership, public-domain status or subsequent edits.

**REQ-SRC-013:** Any rights assertion MUST remain distinct from provenance and cite its own evidence. An asserted licence or source access URL MUST NOT by itself authorize reproduction, adaptation or publication.

**REQ-SRC-014:** Public or anonymous-review projections MUST omit confidential technical import information, including own-work declarations where required by the declared profile; they MUST NOT expose credentials, private paths or account identifiers.

**REQ-SRC-015:** An exporter MUST preserve the source relationship or explicitly report representation loss. It MUST NOT fabricate a visible citation or rights statement as a substitute.

**REQ-SRC-016:** Validation MUST distinguish malformed relations, unresolved references and stale confirmation from evidence of actual derivation. It MUST NOT fetch source content or mutate the manuscript.

**REQ-SRC-017:** A bounded validator MUST report incomplete inspection rather than full validity; diagnostics MUST avoid source excerpts and private identifiers.

**REQ-SRC-018:** Local graph consistency and recorded confirmation MUST NOT be represented as independently verified source fidelity, plagiarism detection, legal permission or publication authorization.

## 1. Purpose

This specification defines a portable semantic relationship between an OMI object and the bibliographic work or resource from which that object was derived, transcribed, adapted, or otherwise obtained.

## 2. Distinctions

- A bibliographic record describes a work under OMI-SPEC-220.
- A source attribution states that a particular OMI object derives from or uses that source.
- A citation occurrence under OMI-SPEC-210 records an intentional act of citing the source at a manuscript anchor.
- Import provenance records technical facts such as file format, import time, source part, agent, or transformation.

A source attribution MUST NOT automatically create a visible citation. A citation MUST NOT be inferred solely from import provenance. Source attribution is not a rights statement and does not establish permission, ownership, authorship, or licence.

## 3. Source-attribution object

A source attribution is an independently identified relationship object from the derived manuscript object to the bibliographic record identifying its source.

~~~json
{
  "id": "srcattr_01JXYZ",
  "sourceObjectId": "block_01JABC",
  "targetBibliographicRecordId": "bib_01JDEF",
  "predicate": "prov:wasDerivedFrom",
  "role": "import-source",
  "locator": { "type": "page-range", "value": "12–13" },
  "assertionStatus": "author-confirmed",
  "createdAt": "2026-10-11T18:00:00Z"
}
~~~

The required properties are id, sourceObjectId, targetBibliographicRecordId, predicate, and assertionStatus. For source derivation, predicate MUST be prov:wasDerivedFrom, corresponding to PROV-O.

The optional role describes the source function, such as transcription-source, illustration-source, data-source, or translation-source. The optional locator identifies a relevant page, folio, section, timestamp, or other location. Locators are separate from citation locators if no citation occurrence exists.

## 4. Assertion status

assertionStatus MUST be one of:

- machine-inferred: proposed by software and not yet confirmed by a person;
- author-declared: declared by an author;
- author-confirmed: reviewed and confirmed by an author or responsible contributor.

An implementation MUST NOT upgrade an inferred assertion to confirmed without an explicit human action. It MUST preserve the distinction between these states.

## 5. Cardinality and identity

One manuscript object MAY have multiple source attributions, and one bibliographic record MAY be the source of multiple manuscript objects. Each attribution has its own stable identifier.

If a bibliographic record is merged or replaced, every attribution targeting it MUST be updated or explicitly resolved. Implementations MUST NOT leave dangling references or silently retarget the relation to another work.

## 6. Import provenance and privacy

Technical import provenance MAY record portable facts such as source format, import time, source part, importing agent, and software. It MUST remain separate from the bibliographic source claim.

Importing a manuscript MUST NOT, by itself, create a source attribution or a
visible citation. An application MAY offer the author a source-attribution
prompt. It MUST allow an author who identifies the imported work as their own
to continue without adding a source attribution or citation. The absence of a
source attribution means that no source relationship was asserted; it does
not assert authorship, ownership, permission, or public-domain status.

An attribution is metadata about a manuscript object and MUST NOT make that
object immutable or prevent ordinary editing, restructuring, or deletion. If
the attributed object is deleted, the attribution MUST be removed or resolved
in the same transaction so that it cannot become a dangling relationship.

Local filesystem paths, temporary URLs, access tokens, and private reviewer or account data MUST NOT be copied into portable public attribution fields.

A declaration that imported work was previously authored outside OMI MUST NOT be presented as independently verified authorship. It does not require a public citation to a local file.

Applications MAY retain an explicit own-work declaration as document-level
technical import metadata. Studio uses the existing namespaced extension
`https://openmanuscript.org/extensions/manuscript-import-origin/1` with
`version: 1`, `sourceFormat` (`docx`, `odt`, or `pdf`), `importedAt` (UTC
timestamp), and `assertion: "author-declared:self-authored-outside-omi"`.
This extension has no content target and MUST NOT constrain editing, moving,
replacing or deleting any document part. It describes the declaration made at
import time, not the authorship of subsequent edits. It contains no filename,
path, URL or account identity. Working files and core snapshots preserve it;
public publication and anonymous review projections omit it. This optional
extension does not require a new OMI file-format version.

## 7. Validation

A conforming consumer or validator MUST check that attribution IDs are unique, sourceObjectId resolves to an addressable object, targetBibliographicRecordId resolves to a bibliographic record, predicate and assertionStatus are valid, and an optional locator is structurally valid.

A missing target MUST be reported as an unresolved reference. Implementations MUST NOT silently discard the attribution.

## 8. Interoperability

The prov:wasDerivedFrom predicate maps to PROV-O. Where richer derivation detail exists, implementations MAY preserve associated activity, agent, role, and usage in qualified provenance structures.

When an output format cannot represent the attribution, an exporter SHOULD preserve it in a documented extension or issue a loss diagnostic. It MUST NOT fabricate a visible citation or rights statement as a substitute.

## 9. Bounded source derivation review profile

The unapproved profile `urn:omi:profile:source-derivation-review:0.1.0` is an offline, synthetic review snapshot, not a canonical file format or an authorization service. Its [JSON Schema](https://openmanuscript.org/schemas/omi-source-derivation-0.1.schema.json) and [local Node.js reference module](https://openmanuscript.org/tools/source-derivation-review-0.1.mjs) reuse the OMI-SPEC-220 bounded bibliographic schema and validator. The caller MUST enforce a 2 MiB UTF-8 byte limit and validate the complete envelope and referenced schema before invoking the module.

The envelope identifies one document/revision, a supplied inventory of addressable text or non-text objects, a local bibliographic snapshot, record revision bindings, attributions, separate rights assertions and optional document-level import declarations. Object state is represented by a declared SHA-256 digest; the validator does not recompute content digests or establish that the inventory is complete. Each record has exactly one revision binding. Attributions preserve the existing sourceObjectId, targetBibliographicRecordId, predicate and assertionStatus terminology. Optional role and lexical locator identify source use without creating a citation. Live attributions require current objects and record bindings; retained unresolved attributions may reference absent objects or records and must explicitly declare unresolved state. An unresolved record never authorizes automatic retargeting. An unresolved relation is retained as a readiness finding, not removed.

For an author-confirmed attribution, a separate confirmation assertion records responsible agent, time and binding digest. The reference module computes the binding digest from the UTF-8 JSON serialization of the ordered tuple [documentId, attributionId, sourceObjectId, objectStateDigest, targetBibliographicRecordId, recordRevisionId, predicate, role-or-null, locatorType-or-null, locatorValue-or-null]. The digest is a profile-local encoding, not a general canonical JSON standard. Only the exact same declared inputs yield current confirmation. Missing or stale confirmation is a readiness finding; machine-inferred and author-declared assertions never count as current confirmation. Confirmation is a recorded claim, not proof of a human action or authenticated agent. An attribution without confirmation may remain valid within graph scope.

Rights assertions carry their own attribution reference, stated basis, evidence reference and assessment state (asserted, reviewed or disputed); the evaluator never grants legal permission. Technical own-work import declarations accept only the existing extension's version, docx/odt/pdf format, date-time and self-authored-outside-omi assertion. No file path, URL, account ID or content target is accepted. Such declarations have no effect on attribution validity, citation creation, editing or rights. The minimal structural attribution index returns only counts by assertion state and unresolved state after valid graph inspection; it is not a public disclosure decision and contains neither import declarations, identifiers, source text, rights evidence nor generated citations.

Bounds: 256 objects, record bindings, attributions and rights assertions per collection, 16 import declarations and 256 UTF-16 units per string. Bibliographic profile limits apply independently. Diagnostics use codes and structural paths only. Structural invalidity, incomplete inspection and readiness remain distinct. The reference module conservatively propagates all bibliographic readiness findings. Even ready-within-scope means only resolved, currently confirmed relations in this supplied graph, not source-text correspondence, authorship, rights clearance, verified provenance or publication readiness. No actual edit, deletion transaction, registry lookup, source retrieval, identity merge or publication is performed.

## 10. Compatibility and review gates

The existing OMI-SPEC-320@0.3.0 representation and Studio import-origin extension remain unchanged. Additional review fields are not automatically migrated into the wire format. Structured media selectors, source content comparison, full PROV-O qualification, actual revision/digest verification, identity and permission enforcement, legal review, public/anonymous disclosure, transactional retargeting, export interoperability and independent implementations require separate evidence. This revision remains Draft.

## 11. Change history

- **0.1.0** — Initial source-attribution and derivation model.
- **0.3.0** — Added 18 permanent requirements, bounded source-derivation schema, confirmation binding and local reference validator; Draft retained.
- **0.2.0** — Clarified that import alone does not assert a bibliographic source, own-work imports may omit attribution, and source metadata must not restrict editing or deletion.
