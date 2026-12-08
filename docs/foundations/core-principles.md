---
id: core-principles
title: OMI-SPEC-000 — Core Principles
sidebar_label: Core Principles
description: Reviewed-structure Draft for core principles, explicit requirements and bounded core snapshot evidence.
---

# OMI-SPEC-000 — Core Principles

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-000` |
| Title | Core Principles |
| Version | `0.3.0` |
| Status | Draft |
| Document type | Normative Draft with informative examples |
| Normative language | English |
| Editors | OMI maintainers |
| Last updated | 2026-12-08 |
| Replaces | Draft 0.2.0 |
| Replaced by | None |
| Depends on | None |
| Used by | See the Specification Registry; exact released dependency versions govern |
| Schemas | [Core snapshot review projection](/schemas/omi-core-snapshot-0.1.schema.json), not a complete manuscript schema |
| Profiles | `urn:omi:profile:core-snapshot-review:0.1.0` (unapproved Draft review profile), `urn:omi:profile:editorial-decision-review:0.1.0` (local evidence comparison) |
| Implementation status | [Fresh core evidence review](https://openmanuscript.org/docs/governance/core-model-readiness/) |
| Issue tracker | [Specification issues](https://github.com/open-manuscript-initiative/omi/issues) |

## 1. Abstract

This specification defines implementer-facing architectural principles: semantic independence, portability, preservation, human editorial authority, privacy and honest claims. It does not define a file format or certify implementations.

## 2. Status of this document

**Draft 0.3.0** adds two requirements for editors that apply generated changes to canonical scholarly content. Requirements 001–014 retain their existing meaning. The snapshot suite continues to target its original 0.2.0 baseline. The new editorial-decision example provides separate, partial evidence for requirements 010, 015 and 016.

## 3. Conformance

Implementations identify their exact version, role and profile. Producer, consumer, editor, transformer and validator behavior are separate roles. A passing core snapshot test is partial evidence for the inspected invariants, not a suite-wide conformance claim. BCP 14 capitalized requirement terms apply; `REQ-PRI-NNN` IDs are permanent references for this lineage.

## 4. Scope

This specification defines implementer-facing architectural principles: semantic independence, portability, preservation, human editorial authority, privacy and honest claims. It does not define a file format or certify implementations. Cross-specification authorization, full file-format processing, rendering equivalence and scholarly correctness are not established by this document's local schema or fixtures.

## 5. Terminology

A **subject/object** is an addressable semantic entity. **Containment** is structural membership, **relationship** is a declared semantic connection, **projection** is an audience/format-specific derived representation, and **profile** is a versioned scope with explicit preconditions and exclusions. An **assertion** is not independent verification. **Canonical** identifies the controlling representation or publication; it does not mean approved or Stable.

## 6. Design principles

Portability, non-destructive authoring, precise identity, explicit meaning, accessibility, privacy and conservative evidence govern all roles. Implementations may preserve incomplete authoring state; publication policies impose their own declared gates.

## 7. Model overview

An author edits canonical scholarly content; identified models describe its objects and relationships; explicit projections create publications. Account authorization, exchange serialization and review decisions retain their own authorities. Open implementation and long-term preservation do not require a particular vendor.

## 8. Data model

**REQ-PRI-001:** Implementations MUST distinguish canonical scholarly semantics from presentation, transport and local account state.

**REQ-PRI-002:** No vendor, hosted service, editor, database or renderer MUST be required as the sole implementation of an OMI semantic model.

**REQ-PRI-003:** Generating a presentation MUST NOT silently alter canonical intellectual content or object identity.

**REQ-PRI-004:** Object identity MUST NOT change solely because text formatting, page layout or output format changes.

**REQ-PRI-005:** Scholarly relationships MUST be machine-interpretable under an identified model; visual proximity or superscript appearance alone is insufficient.

**REQ-PRI-006:** Scholarly contributor metadata MUST NOT automatically grant account access or editorial authority.

**REQ-PRI-007:** Provenance, import history and annotations MUST NOT by themselves prevent an authorized author from editing or deleting ordinary manuscript content.

**REQ-PRI-008:** Unsupported semantics, incomplete inspection and material information loss MUST be disclosed rather than reported as fully preserved.

**REQ-PRI-009:** Portable exchange MUST exclude operational passwords, access tokens and session credentials.

**REQ-PRI-010:** Automatically generated scholarly changes MUST have attributable provenance and require the acceptance policy of the responsible human/editorial authority; an AI suggestion is not an editorial approval.

**REQ-PRI-011:** Processors MUST preserve supported Unicode, language and accessibility-relevant semantic information or explicitly disclose degradation.

**REQ-PRI-012:** Support and conformance claims MUST identify exact specification revisions, implemented roles/profiles and known limitations.

**REQ-PRI-013:** Missing rights or provenance information MUST NOT be interpreted as permission, verified authorship or public-domain status.

**REQ-PRI-014:** Breaking semantic changes MUST be versioned and accompanied by compatibility and migration guidance.

**REQ-PRI-015:** When applying a generated scholarly change under REQ-PRI-010, the editor MUST bind the editorial decision to the particular proposal and its provenance, the intended manuscript and affected object or objects, the exact base state, and the proposed result. A decision about one proposal MUST NOT authorize a different change.

**REQ-PRI-016:** At the point of committing a generated change, the editor MUST verify that the decision still applies to the current base and proposed result under the responsible authority’s acceptance policy. A rejected, deferred, missing or stale decision MUST NOT be used as approval. A changed base or result requires renewed evaluation under that policy before application.

## 9. Processing model

Identify the input/version/profile; preserve source; inspect structure under bounded policy; report diagnostics and coverage; allow explicit author correction; produce a separately identified output if requested. Validation is observational and never implicit repair. The published review projection checks one current snapshot; revision ledgers and historical identities are outside its live-object uniqueness scope.

## 10. Validation and error handling

The [core review profile](https://openmanuscript.org/docs/specifications/core-snapshot-review-profile/) pins the structural schema, pure semantic validator, resource limits, fixtures and requirement coverage. Results distinguish valid-within-scope, invalid and indeterminate. Invalid evidence takes precedence over incomplete inspection; truncation and resource limits cannot imply zero errors. Schema success is not equivalent to semantic success or full conformance. Codes are language-neutral; JSON-pointer locations avoid embedding manuscript excerpts in diagnostics.

## 11. Extensibility

Declared extension namespaces and type vocabularies may add semantics. Unknown data is not silently reinterpreted. The projection permits opaque additional properties; this is retention policy, not proof that extensions are understood or safe to execute. The serialization owning a property defines its compatibility behavior.

## 12. Versioning and compatibility

Specification, serialization, schema, profile, validator and implementation versions are distinct. Previously declared editions remain the contracts for earlier evidence and claims. No producer envelope is silently rewritten. New profile adoption needs explicit version negotiation, migration tests and recorded loss/identity effects. Normative dependencies are pinned above; a later release must re-evaluate them.

### Migration from 0.2.0

Producers and consumers can continue exchanging existing manuscripts. An editor adopting 0.3.0 must retain enough information about new generated proposals and decisions to check requirements 015–016. A legacy acceptance flag lacking this context cannot be reused for a new application. Already committed text stays in its existing revision. The requirements apply to generated changes to scholarly content. Ordinary manual edits and presentation-only operations retain their existing rules.

## 13. Interoperability

Shared examples cover valid and invalid structure, Unicode, language, identity and timestamp behavior. A Studio-vendored copy of the same validator is shared code, not an independent implementation. Additional implementers must demonstrate equivalent declared behavior before stronger interoperability evidence is recorded. Cross-model dependency contradictions remain review blockers.

## 14. Security, privacy and integrity considerations

Treat inputs, metadata, extensions and assets as untrusted. Bound bytes, depth, node count and diagnostics in each processing layer. Validation performs no network dereference, code execution, authentication or privilege grant. Local file digests show byte integrity, not authorship or permission. Confidential information requires separately enforced audience policy; no public fixture contains a private user manuscript.

## 15. Accessibility considerations

Preserve logical reading order, heading meaning, accessible labels/alternative text, language distinctions and note navigation where supported. The core snapshot validator does not assess complete accessibility, assistive technology behavior or page layout. Missing evidence remains an explicit exclusion.

## 16. Internationalisation considerations

Unicode scalar values and language identifiers retain their meaning across UI languages. The review profile uses modern BCP 47 tags accepted by ECMAScript Intl plus private-use tags; unsupported grandfathered syntax needs a future declared language profile. No casing or Unicode normalization is applied to object IDs. Canonical English requirements prevail over informative summaries.

## 17. Examples

A minimal review projection, **not a complete OMI-SPEC-320 manuscript**:

~~~json
{"id":"m-1","title":"Sample","locale":"hu","createdAt":"2026-10-31T00:00:00Z","updatedAt":"2026-10-31T00:00:00Z","sections":[{"id":"s-1","title":"Section","blocks":[{"id":"b-1","type":"paragraph","content":"Unicode: árvíztűrő 中文"}]}]}
~~~

[Fixture manifest](/examples/omi-core/0.1.0/manifest.json) lists exact expected diagnostic codes and partial requirement mappings.

### Checking an editorial decision

A proposed revision clarifies “folio 12” to “folio 12 recto”. The editor records acceptance. If the author subsequently changes the source to “folio 13”, applying that earlier decision could reverse the author's correction. This example checks the evidence before an editor would apply the change.

The local reference command reads four UTF-8 JSON files, each at most 256 KiB. The [current snapshot](https://openmanuscript.org/examples/omi-spec-000/editorial-decision/current.json) and [proposed snapshot](https://openmanuscript.org/examples/omi-spec-000/editorial-decision/proposed.json) each contain one text object with document, object and revision IDs. The [proposal](https://openmanuscript.org/examples/omi-spec-000/editorial-decision/proposal.json) identifies the generator and binds the exact bytes of both files with SHA-256. The separately supplied [decision](https://openmanuscript.org/examples/omi-spec-000/editorial-decision/decision.json) identifies the actor, the digest of the proposal file and the disposition (`accept`, `reject` or `defer`). Even whitespace changes affect these byte bindings. Run from the repository root:

```sh
d=static/examples/omi-spec-000/editorial-decision
node scripts/review-editorial-decision.mjs "$d/current.json" "$d/proposed.json" "$d/proposal.json" "$d/decision.json"
node scripts/review-editorial-decision.mjs "$d/edited-current.json" "$d/proposed.json" "$d/proposal.json" "$d/decision.json"
```

The first invocation returns `matched` and `accept` (exit 0). The [later author edit](https://openmanuscript.org/examples/omi-spec-000/editorial-decision/edited-current.json) returns `mismatched` with `BASE_CHANGED` (exit 1). Missing or unusable evidence yields `indeterminate` (exit 2). A matching rejection or deferral also has exit code 0: the code measures agreement of the evidence. Read the disposition separately.

The comparison operates offline and makes no edit. Digests bind supplied bytes. The integrating editor must establish the origin of the decision, authorize its actor under the applicable policy, and check the base within the same commit operation as the edit (for example by a revision precondition). The local comparison alone cannot establish those properties. Multi-object proposals, replay after commit and concurrency need separate implementation evidence.

## 18. Normative references

- [Core Principles](https://openmanuscript.org/docs/foundations/core-principles/)
- [Scholarly Object Model](https://openmanuscript.org/docs/specifications/core/scholarly-object-model/)
- [Specification Registry](https://openmanuscript.org/docs/governance/specification-registry/)
- [Specification Lifecycle](https://openmanuscript.org/docs/governance/specification-lifecycle/)
- BCP 14 (RFC 2119 and RFC 8174); Unicode scalar values; BCP 47 language tags under the declared profile.

## 19. Informative references

[Document Model](https://openmanuscript.org/docs/specifications/document-model/), [Metadata Model](https://openmanuscript.org/docs/specifications/metadata-model/), [OMI-SPEC-320 File Format](https://openmanuscript.org/docs/specifications/file-format/), [OMI-SPEC-180 Validation](https://openmanuscript.org/docs/specifications/validation-model/), [OMI-SPEC-350 Capability and Conformance](https://openmanuscript.org/docs/specifications/capability-conformance-model/).

## 20. Implementation status

The [archived 0.2.0 text](https://openmanuscript.org/examples/omi-core/0.1.0/sources/core-principles-0.2.0.md), snapshot suite and dated readiness inventory preserve the earlier evidence. For 0.3.0 the editorial-decision reviewer provides partial evidence for requirements 010, 015 and 016 on single-object changes. Verifying actor authority and enforcing a revision precondition at commit time remain implementation tests. Studio adoption of the two new requirements and independent interoperability remain unverified.

## 21. Unresolved issues

Full requirement coverage; independently developed interoperability evidence; public review and disposition of comments; approved role/profile classes; all specialized object semantics; complete privacy/accessibility tests; vocabulary governance; and migration from previous Draft contracts. These are explicit gates rather than completed work.

## 22. Change history

| Version | Date | Change |
|---|---|---|
| 0.3.0 | 2026-12-08 | Added REQ-PRI-015–016, migration guidance and a runnable check of proposal, base and decision bindings. |
| 0.2.0 | 2026-10-31 | Canonical-template rewrite, 14 stable requirement IDs, bounded core snapshot schema/fixtures/validator, explicit scope and evidence gaps. Remains Draft. |

## 23. Acknowledgements

Prepared for OMI maintainer and community review. Existing model concepts and historical versions remain attributed to their repository history.
