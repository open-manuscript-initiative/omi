---
id: import-export-model
title: OMI-SPEC-340 — Import and Export Model
sidebar_label: Import and Export Model
description: Normative draft for source-to-OMI and OMI-to-target transformations, mapping profiles, preservation, loss reporting, and round-trip evidence.
keywords:
  - Open Manuscript Initiative
  - OMI-SPEC-340
  - import
  - export
  - interoperability
---

# OMI-SPEC-340 — Import and Export Model

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-340` |
| Title | Import and Export Model |
| Version | `0.6.0` |
| Status | Draft |
| Document type | Normative draft with informative examples |
| Normative language | English |
| Editors | OMI maintainers |
| Last updated | 2026-12-01 |
| Replaces | `0.5.0` Draft |
| Replaced by | None |
| Depends on | `OMI-SPEC-100`, `OMI-SPEC-140`, `OMI-SPEC-180`, `OMI-SPEC-220`, `OMI-SPEC-320` |
| Related specifications | `OMI-SPEC-110`, `OMI-SPEC-130`, `OMI-SPEC-160`, `OMI-SPEC-170`, `OMI-SPEC-210`, `OMI-SPEC-225`, `OMI-SPEC-230`, `OMI-SPEC-240`, `OMI-SPEC-330`, `OMI-SPEC-350` |
| Used by | `OMI-SPEC-350` |
| Schemas | [Bounded exchange review schema](https://openmanuscript.org/schemas/omi-exchange-review-0.1.schema.json) (unapproved); [semantic snapshot schema](https://openmanuscript.org/schemas/omi-exchange-semantic-snapshot-0.1.schema.json) (unapproved) |
| Profiles | Import Mapping; Export Mapping; Loss-Aware Exchange; Round-Trip Assessment; bounded exchange review (unapproved) |
| Implementation status | [OMI Implementation Status Matrix](https://openmanuscript.org/docs/governance/implementation-status-matrix/) |
| Issue tracker | [OMI specification issues](https://github.com/open-manuscript-initiative/omi/issues) |

## 1. Abstract

This specification defines interoperable import and export operations between an identified source representation, a canonical OMI manuscript, and an identified target representation. It describes transformation jobs, versioned mappings, semantic preservation, object identity, citations and references, assets, extensions, provenance, failure and loss reports, and qualified round-trip comparisons.

A successful file conversion is not necessarily lossless, editable, reversible, or suitable for publication. An implementation MUST disclose which of those properties it can substantiate. The specification does not prescribe a particular parser, editor, converter library, source-file format, or rendering engine.

## 2. Status of this document

This is **OMI-SPEC-340 Draft 0.6.0**. Its data vocabulary, report serialization, profile registry and test corpus may change incompatibly before a stable edition. The canonical OMI specification registry determines the effective lifecycle state after this draft is merged. No conformant converter, certified format adapter, or approved conformance suite is implied by publishing this document.

Implementations describing support MUST identify the exact specification revision and mapping-profile revision they implement.

## 3. Conformance

### 3.1 Roles and classes

- **Import processor:** converts a declared external representation into an OMI manuscript or explicitly reports failure.
- **Export processor:** converts a declared OMI manuscript to an external representation or explicitly reports failure.
- **Mapping-profile producer:** publishes transformation mappings and their declared preconditions.
- **Transformation-report consumer:** interprets, retains, or audits import/export results.
- **Round-trip evaluator:** compares independently preserved input and returned data against a declared equivalence policy.

Claims MAY combine roles. Import and export are separately claimed; one does not imply the other. A profile that claims lossless behavior must additionally meet the relevant `OMI-SPEC-320` preservation rules.

### 3.2 Normative language

**MUST**, **MUST NOT**, **SHOULD**, **SHOULD NOT**, and **MAY** are interpreted under BCP 14 only when capitalized. Requirement IDs `REQ-IO-001` onward are stable references for future fixtures and claim manifests.

**REQ-IO-001:** A processor MUST declare the direction, source format and version (or detection uncertainty), target format and version, and the exact mapping profile before transformation.

**REQ-IO-002:** An implementation MUST NOT label an operation successful if required output is unavailable, malformed, or failed its declared minimum validation.

**REQ-IO-003:** A processor MUST preserve the original input or an immutable recoverable reference to it until a requested destructive replacement is independently authorized and completed.

**REQ-IO-004:** A processor MUST report unsupported, unknown, transformed, omitted and unverifiable content separately; it MUST NOT silently label omitted material as preserved.

**REQ-IO-005:** Any lossless or round-trip claim MUST identify its equivalence scope, exclusions, tested input class, mapping versions and supporting evidence.

## 4. Scope

Covered: semantic import/export, source identification, parsing boundaries, mapping, target projections, preservation, loss diagnostics, provenance, recovery, version negotiation and round-trip evaluation. Formats MAY include DOCX, ODT, HTML, JATS XML, EPUB, IDML, LaTeX, bibliography records, `.omi.json` and `.omi` containers when an adapter exists.

Excluded: native source-format standards; page rendering algorithms (`OMI-SPEC-240`); publication workflow (`OMI-SPEC-230`); physical container layout (`OMI-SPEC-330`); transport authentication or repository APIs; copyright clearance; scholarly correctness; and claims that every source feature has an OMI equivalent.

## 5. Terminology

- **Source artifact:** original unmodified data and its declared format/identity.
- **Canonical state:** a manuscript represented in accordance with applicable OMI semantic and file-format specifications.
- **Mapping profile:** versioned source/target semantic rule set, with requirements, fallbacks and feature support.
- **Transform operation:** one import, export or round-trip evaluation job.
- **Preserved:** a property retains its declared meaning and referential identity within the comparison scope.
- **Normalized:** representation changed under an identified rule without changing its declared meaning.
- **Degraded:** meaning or capability survives only partially (for example, editable notes become plain text).
- **Omitted:** data is absent from target representation.
- **Opaque preservation:** unsupported data retained without interpretation for later restoration.
- **Round trip:** source → canonical → source, or canonical → target → canonical, evaluated against a declared invariant set; not byte identity by default.

## 6. Design principles

Canonical semantics take precedence over the styling conventions of source applications. The importing author remains able to revise imported content, including headings and attributed text: diagnostics, source attribution and protection of evidence MUST NOT introduce an unexplained editor lock. Transformation is non-destructive, explicit, reproducible within its declared environment, traceable, independently verifiable and privacy-aware. Unknown extensions and external assets are neither trusted nor fetched merely because they are referenced.

## 7. Model overview

A transformation consists of (1) immutable source receipt; (2) format/sniffing and policy check; (3) safe parse; (4) profile selection and capability negotiation; (5) mapping to or from semantic OMI objects; (6) validation; (7) candidate output and asset inventory; (8) loss and provenance report; (9) explicit commit/acceptance. A failed step leaves source intact.

An export may be a **semantic interchange** projection (such as JATS or DOCX) or a **publication artifact** (such as PDF). A publication projection is not presumed to be re-importable as a fully editable manuscript.

## 8. Data model

### 8.1 Transformation request

**REQ-IO-006:** A request MUST identify the operation, input identity or digest, source and target formats, mapping-profile identifier/version, options affecting semantics, and execution policy. If a format/version is autodetected, the request/result MUST record that detection and its confidence or uncertainty.

**REQ-IO-007:** A request SHOULD identify the applicable OMI-SPEC-320 file-format version, required feature set, permitted external-resource policy, and size/depth/time resource limits.

### 8.2 Mapping profile

A mapping profile describes source constructs, target constructs, cardinality, ordering, identifiers, metadata semantics, notes, citations, bibliographic records, cross-references, media, tables, languages, revisions, rights, source attribution, unknown features, fallbacks and anticipated loss.

**REQ-IO-008:** A mapping profile MUST have a stable identifier, immutable version or digest, supported source/target version ranges, direction, mandatory preconditions and a documented unsupported-feature policy.

**REQ-IO-009:** Mapping of addressable semantic objects MUST preserve stable identities where meaningful; generated identities MUST be unique and a source-to-target identity map MUST be available in the report or protected evidence record.

**REQ-IO-010:** Reference targets, anchors, citations, note calls and asset references MUST be checked after mapping. Broken or unresolved references MUST be reported with location and severity, not silently retargeted.

**REQ-IO-011:** When a source concept has no target equivalent, a processor MUST either preserve it as identified opaque data, apply a disclosed fallback, or report its omission; it MUST NOT invent semantic equivalence.

**REQ-IO-012:** Mapping MUST preserve document language and language-of-span information when supported; if the target cannot encode them, the report MUST identify the affected objects.

### 8.3 Result, diagnostics and loss report

Each job records the source and output identifiers/digests where available, direction, mapping and engine versions, execution status, validation profile/outcome, counters, event-level diagnostics, asset treatment and retained evidence. Suggested loss-event fields: `code`, `severity`, `disposition`, `sourceLocator`, `targetLocator`, `feature`, `reason`, `fallback`, `reversibility` and `evidence`.

**REQ-IO-013:** A result MUST distinguish `completed`, `completed-with-loss`, `failed` and `cancelled`; it MUST NOT use `completed` when declared mandatory invariants failed.

**REQ-IO-014:** For each known potentially material loss, a report MUST identify source location or object, affected feature, action taken, and user-visible consequence. Severity and exact-loss counts MUST NOT be inferred from an incomplete scan.

**REQ-IO-015:** If diagnostics or asset inspection are incomplete, the report MUST explicitly identify incomplete coverage and MUST NOT assert zero loss.

**REQ-IO-016:** A result MUST link to validation evidence produced under `OMI-SPEC-180` when validation is claimed; successful parsing alone MUST NOT be presented as manuscript validity.

## 9. Processing model

### 9.1 Import

**REQ-IO-017:** An import processor MUST treat the source as untrusted, validate declared source-format constraints where possible, and produce a separately reviewable OMI candidate rather than mutating an existing manuscript in place without authorization.

**REQ-IO-018:** An import MUST NOT turn source attribution, section origins, or import-history records into immutable manuscript content. Authors MUST retain normal editing rights subject only to independently declared access-control policy.

### 9.2 Export

**REQ-IO-019:** An exporter MUST distinguish canonical manuscript data from output-specific formatting and MUST NOT persist pagination, layout-only transforms, or target formatting into the canonical manuscript as semantic edits.

**REQ-IO-020:** Exports MUST record whether tracked changes, annotations, review confidentiality, revision histories, linked media and non-public metadata were included, excluded or redacted by policy. Absence of private data MUST NOT be mistaken for accidental loss.

### 9.3 Commit and rollback

**REQ-IO-021:** No failed import/export MUST overwrite its input. Cancellation or a transaction failure MUST leave an identifiable recoverable pre-operation state.

**REQ-IO-022:** Repeated processing with the same immutable input, profile, dependencies and declared deterministic environment SHOULD produce semantically equivalent output; known nondeterminism MUST be documented.

## 10. Validation and error handling

**REQ-IO-023:** Preflight MUST distinguish invalid source, unsupported version, unavailable mapping, prohibited resource, resource-limit exceedance and authorization failure. The diagnostic code MUST be stable for a given published profile.

**REQ-IO-024:** A conversion that cannot safely complete its declared mandatory semantic invariants MUST fail or return a non-committable candidate; it MUST NOT silently downgrade those invariants.

**REQ-IO-025:** Consumers MUST keep converter execution errors distinct from errors in the source content and from missing evidence.

Validation reports use `OMI-SPEC-180` semantics; `OMI-SPEC-350` governs what evidence can support a claim that an importer/exporter conforms.

## 11. Extensibility

**REQ-IO-026:** Unknown namespaced OMI data MUST be preserved when the chosen profile claims opaque round-trip support; otherwise the processor MUST identify where it would be discarded and require an explicit non-lossless disposition.

Mapping extensions SHOULD use stable URIs, independent versions, feature flags and deterministic precedence. Vendor-specific extensions MUST NOT redefine an OMI core property.

## 12. Versioning and compatibility

A profile version changes when a mapping or fallback could produce observably different semantics. Engine version, profile version, file-format version and external source-format versions are distinct.

**REQ-IO-027:** Results and round-trip evidence MUST pin all material versions and indicate when a migration has occurred. Implementations MUST NOT treat an unknown major source-format or OMI-format version as known-compatible by default.

**REQ-IO-028:** A migration MUST report identity remapping, default insertion, omitted structures and irreversible actions; any substantive mapping revision SHOULD trigger fixture and compatibility review.

## 13. Interoperability and round-trip criteria

The minimum candidate invariants are document identity (where preservable), text content, semantic hierarchy, author/contributor attribution, language, citation and note linkage, asset references, metadata meaning and extension survival. Layout equivalence, binary equivalence and historical revision fidelity are separate optional claims.

**REQ-IO-029:** A round-trip evaluator MUST declare comparison direction, invariant set, normalization allowances, excluded features, fixture hashes and a pass/fail/indeterminate result per invariant.

**REQ-IO-030:** A comparison whose required evidence is absent MUST be `indeterminate` for that invariant, never `pass`. Different pagination alone MUST NOT be reported as semantic loss unless pagination is in the declared scope.

Proposed profile tests: clean semantic DOCX import; unresolved footnote anchor; missing linked asset; nested JATS sections and xrefs; tracked-change exclusion; private review metadata redaction; unsupported IDML styles; cross-document bibliography identifiers; unknown extension retention; round-trip with multilingual runs; malicious archive entry; corrupted/oversized input.

### 13.1 Bounded exchange review profile (unapproved)

The synthetic profile `urn:omi:profile:exchange-review:0.1.0` defines a closed review representation of an exchange report, not a canonical converter wire contract. Apply the [JSON Schema](https://openmanuscript.org/schemas/omi-exchange-review-0.1.schema.json) first, then the [local consistency validator](https://openmanuscript.org/tools/exchange-review-0.1.mjs). Profile and specification versions are independent.

The report binds an exact direction, source and target format/version, mapping identity/version, engine and canonical version, source and output digests, options digest, explicit execution policy, diagnostic coverage and declared invariant results. Each mandatory invariant must have a pass result and evidence digest for either completed status. Missing evidence is not a pass. A completed report requires complete coverage, successful declared validation and no reported material loss or error. Completed-with-loss must disclose a loss or incomplete coverage; failed and cancelled operations must preserve the original and need not have output. Policy exclusions are distinct from accidental loss. The one-to-one identity map is deliberately limited; split/merge and opaque restoration require a broader profile.

Round-trip review binds the original fixture and returned artifact digests, direction, normalization allowances and exclusions; mandatory invariants cannot be excluded. This bounded profile accepts exact format versions rather than ranges, blocks external resources and active content, and restricts arrays and resource declarations. A structural rejection or inconsistent report cannot be interpreted as a passing conversion.

The reference validator is deterministic and non-mutating and returns stable diagnostic codes without copying input text. It does **not** run converters, recompute hashes, verify evidence or authorization, inspect archives, enforce process resource limits, compare manuscript semantics or establish actual losslessness. A valid-within-scope result means internal consistency only. Synthetic tests exercise REQ-IO-001–006, 008–009, 013–016, 020–021, 024–025, 027 and 029–032 in limited report contexts; they do not establish full coverage of those requirements. All 34 requirements remain subject to independent interoperability and implementation evidence.

### 13.2 Bounded semantic comparison and proposed format mappings (unapproved)

The [mapping catalog](https://openmanuscript.org/examples/omi-exchange/0.1.0/mapping-catalog.json) identifies candidate constructs for DOCX, ODT, JATS, HTML, EPUB and IDML. It is informative: no adapter is certified, version ranges are not negotiated and unpinned standards must not be treated as exact compatibility claims.

For round-trip assessment, independent extractors may produce the [bounded semantic snapshots](https://openmanuscript.org/schemas/omi-exchange-semantic-snapshot-0.1.schema.json) of original and returned artifacts. The [reference comparator](https://openmanuscript.org/tools/exchange-semantic-comparison-0.1.mjs) checks ordered block identities, text, parent/role hierarchy, language, typed items and reference links. Exact identity is required within this profile; split/merge identity and alternate identity mapping are not supported. Item and link inventory order is ignored but multiplicity is preserved. Exact text is the default; explicitly selected Unicode NFC normalization is the only alternative. Incomplete extraction yields indeterminate for affected invariants. Known mismatches yield fail; duplicate identities, cycles, unresolved links in complete projections and resource limits prevent a pass.

The comparator assumes schema-validated, separately extracted inputs with truthful coverage declarations. It neither extracts binary/XML files nor proves that the supplied snapshots represent them. The profile does not assess inline spans, table geometry, note anchors within runs, asset bytes, layout, private review data, revision history or opaque extensions. Asset values are compared as strings, not independently verified hashes. Its outcome is not a full conversion or losslessness claim. The synthetic regression suite exercises limited portions of REQ-IO-005, 009–012, 029–030 and 034; independent format extraction, fixture digests and evidence binding remain required.

### 13.3 Restricted native-body extraction evidence (informative)

The [native-body extraction implementation and tests](https://github.com/open-manuscript-initiative/omi/tree/main/scripts) exercise a deliberately small offline subset of DOCX (WordprocessingML paragraphs and text runs), ODT (plain body paragraphs), and JATS (plain paragraphs and identified nested sections). The input SHA-256 is recomputed from actual artifact bytes, including ZIP bytes for office formats. The tool reads only selected package members in memory; it rejects unsafe archive names, duplicate entries, encryption, unsupported compression, malformed XML, DTD/entity declarations and oversized or deeply nested inputs. This is a bounded reader, not a comprehensive package validator or security certification.

The output snapshot is scoped to body text and block hierarchy, not the entire manuscript. Missing native IDs and unsupported constructs make block coverage incomplete. The extracted text is lexical XML text, not a guarantee of the rendered whitespace or styling semantics of the format. Item and link coverage are always false in this prototype, so a full comparison cannot return pass. Synthetic native-byte fixtures demonstrate matching and changed text across formats; they are not outputs of an independently verified conversion pipeline, and no DTD/Office-format conformance is asserted.

Run `python3 -B -m unittest discover -s tests -p exchange_native_body_test.py` after installing the repository's Node dependencies. The suite checks generated ZIP/XML inputs, byte digests, the published snapshot schema and the existing comparator. Fixture generation is deterministic for the selected stored ZIP entries. Full note, citation, table, asset and language-run extraction, real converter round trips and Studio integration are separate work.

### 13.4 Restricted native note and reference observations (informative)

The offline reference observation tool (`scripts/observe-exchange-references.py`) reads bounded DOCX footnote and endnote parts with exact internal relationship targets, ODT inline note bodies and classes, and JATS footnotes and bibliographic records with typed xrefs, including multiple targets. It records native identities, lexical text, available language metadata, paragraph-level source identifiers, target identifiers and the original artifact digest. Native note identities are qualified by their type. Missing identities, unsupported relationship targets and unresolved calls receive stable diagnostics; duplicate item identities are rejected. No remote references are dereferenced.

This separate experimental observation report always declares partial coverage. The same-format comparator reports observed differences only and returns indeterminate even for equal observations. Native identities across formats are not presumed equivalent. Inline offsets, note formatting, complete citation semantics, styles, language spans, tables, asset bytes, and all non-observed content remain outside the evidence scope. DOCX and ODT bibliography extraction is not implemented. The existing body snapshot schema and profile version remain unchanged.

Run `python3 -B -m unittest discover -s tests -p 'exchange_native_*_test.py'` for the body and note observation regression suites. These synthetic inputs do not establish converter conformance or production Studio adoption.

### 13.5 Restricted table and media observations (informative)

The offline `scripts/observe-exchange-tables-media.py` tool records lexical cell content, DOCX grid spans and vertical merge markers, ODT row/cell repetitions, row/column spans and covered-cell markers, and JATS table groups, header cells and spans. It does not expand repetitions or resolve complete merged-cell topology. Unsupported constructs and missing native identities remain explicit diagnostics.

For DOCX DrawingML and ODT image references, the tool reads only restricted package-local media paths after archive preflight, hashes the referenced bytes using SHA-256, and reports missing or unsupported targets. It does not decode images, verify media types, dereference external resources, or claim that a byte digest establishes visual equivalence. Repeated image references reuse computed digests. DOCX Caption-style paragraphs are unassociated candidates, ODT frame titles and descriptions remain separate metadata, and JATS table/figure captions preserve their explicit parent association. JATS graphic targets are observed without fetching sidecar or remote asset bytes.

The separate observation report always declares partial coverage; the same-format comparator identifies differences in observed tables, media or captions but never asserts full equivalence. Native-file fixtures exercise bounded spans, covered cells, missing or unsafe media targets, digest changes, and captions. Table geometry resolution, nested table semantics, inline formatting, accessibility, media validation, complete caption mapping and Studio adoption remain open.

### 13.6 Bounded rectangular table topology reconstruction (informative)

The offline `scripts/reconstruct-exchange-table-grid.py` tool builds a separate zero-based grid projection from actual native artifact bytes. For the supported rectangular subset, it resolves DOCX gridSpan and consecutive vMerge restart/continue chains, expands ODT row/cell repetitions and explicit covered-cell markers, and places JATS rowspan/colspan cells within their original row group. JATS header cells retain their header flag. Original artifact SHA-256 and partial coverage remain explicit.

Invalid overlap, orphan vertical continuations, inconsistent merge widths, orphan/missing covered cells, and spans crossing the supported JATS row-group boundary or table extent are reported. Missing DOCX grids, unsupported grid offsets, legacy horizontal merge, ODT grouped rows, nested tables, nonrectangular grids and other unassessed structures prevent a resolved-within-scope result. Bounds are 256 rows/columns, 16,384 occupied slots per grid, 65,536 aggregate slots, and 1,000,000 expanded text code points. These are review limits, not format constraints.

The positional comparator evaluates geometry and lexical cell text across resolved grids, but never establishes native table identity, header equivalence, layout, nested table semantics, or full exchange conformance. Equal projections return an indeterminate overall result with the bounded equality observation. Synthetic positive and negative fixtures run under the existing native-file CI discovery. The preceding raw-observation tool remains separate and its limitations still apply.

### 13.7 Native nested-table hierarchy and cell content observations (informative)

The offline `scripts/observe-exchange-table-hierarchy.py` tool observes DOCX, ODT and JATS table ancestry using document-local positional table and cell indices. Nested table events preserve their position in the owning cell's content sequence; descendant cell text is not flattened into the parent cell. Native identifiers, row-group markers, ODT repetition declarations, and JATS header flags are recorded where present.

The supported cell-content event stream records DOCX explicit run marks (including explicit false), language attributes, RTL and paragraph-direction declarations, tabs and breaks; ODT inline style references and language declarations; and selected JATS inline semantic elements with explicit language/direction attributes. Style references are not resolved into effective formatting. Positional identifiers do not establish stable cross-conversion identity, and native row/cell ordinals are not reconstructed merged-grid coordinates. Repeated nested cells, effective bidi rendering, style inheritance, non-cell content and complete inline semantics remain outside the profile.

The report is bound to the original artifact SHA-256, limits table/cell/event counts and text size, and always declares partial coverage. The comparator reports observed same-format hierarchy and content changes only. Equal reports remain indeterminate for complete exchange equivalence. Regression fixtures run under existing native-file CI discovery. No change to the normative Draft version or production Studio conformance is implied.

### 13.8 Bounded style-declaration cascade and language provenance (informative)

The offline `scripts/observe-exchange-style-cascade.py` tool records selected native style declarations and their origins for lexical text segments. DOCX review follows the canonical internal styles relationship, document defaults, paragraph and character basedOn chains, and selected direct run/paragraph properties. Word style-level toggles are deliberately marked unresolved rather than treated as ordinary overrides; explicit direct boolean declarations are recorded separately. Missing parents, cycles and duplicate style IDs cannot silently produce a resolved chain.

ODT review reads paragraph defaults, named and automatic paragraph/text styles, parent-style chains and inline span overrides, recording language/country declarations, selected font properties and writing mode. JATS review records inherited xml:lang and explicit dir declarations and selected semantic marks. Nested inline declarations do not leak into following text. These observations represent property declarations, not computed language tags, full style-cascade semantics or effective rendering.

The report retains the original artifact SHA-256, limits style counts, chain depth, records and aggregate output, and always declares partial coverage. Table and numbering style contributions, Word toggle semantics, ODT ancestor/table context, font fallback, Unicode bidi layout and complete native-format conformance are outside its scope. Native-byte regression fixtures run under the existing CI discovery. The normative Draft version and Studio conformance state are unchanged.

### 13.9 Restricted native HTML observations (informative)

The offline `scripts/observe-exchange-html.py` reader accepts a bounded UTF-8, explicitly balanced HTML document with a body. It records selected block types, native identifiers, nearest identified section, positional parent-block relationships, lexical text, inline mark sequences, language and direction declarations. Character references are decoded; explicit line breaks are recorded. Nested blocks remain separately observed.

Explicit DPUB-ARIA footnote/endnote and bibliography entry roles identify note and reference observations. Explicit note/bibliography/backlink roles and ordinary local fragment links are recorded separately; unresolved fragments and mismatched target roles receive diagnostics. External URLs, encoded fragment targets and media bytes are not resolved. Image alternative text is observed without copying image URLs or embedded data URIs. Active and unsupported content is not executed or fetched.

The parser is not an HTML5 tree builder: implicit end tags, malformed nesting requiring repair, unsupported declarations and non-void self-closing tags are rejected when detected. Balanced inputs alone do not establish HTML5 validity. The report retains the original artifact SHA-256, bounds document size, tree depth, node count, records and output, and always declares partial coverage. CSS, hidden-content rendering, complete table geometry, exact inline anchors, stable cross-format identity and browser rendering remain unassessed. The same-format comparator reports observed differences only, with an indeterminate overall outcome. The native fixture suite exercises these boundaries; this is not Studio or converter conformance evidence.

### 13.10 Restricted native EPUB observations (informative)

The offline `scripts/observe-exchange-epub.py` reader exercises a restricted subset of the [EPUB 3.3 package and navigation architecture](https://www.w3.org/TR/epub-33/). It preflights ZIP members without extracting them, checks the mimetype and single container rootfile, reads the OPF package, selected Dublin Core metadata, manifest identities and media declarations, spine order and linear flags, and page-progression direction. Duplicate manifest identities and unresolved spine references are rejected.

Selected XHTML documents are observed in spine order, followed by navigation documents not already selected. The reader captures lexical blocks, explicit section identifiers, language/direction declarations, local link targets and image alternative text. Nested navigation lists record their parent entry; references to missing package resources and unobserved or missing fragments receive diagnostics. Manifest-listed local image, audio and video members retain SHA-256 byte digests; the report retains both original package and selected XHTML byte digests. No external resource is fetched or executed.

The reader accepts only bounded UTF-8 XML, a single EPUB 3 package and restricted literal package-relative paths. It rejects protected/obfuscated packages, unsafe archives, unsupported base declarations, and XML entities/DTDs (the inert XHTML HTML5 doctype is allowed). Encoded/nonlocal paths, fallback chains, multiple renditions, media overlays, inline style semantics, complete accessibility and EPUB rendering remain outside scope. Lexical blocks may include nested content; the observation is not a normalized semantic snapshot. The report always declares partial coverage. The comparator reports observed differences, not full equivalence; no EPUBCheck result or Studio conformance is implied. Native synthetic regression fixtures use the existing CI discovery.

### 13.11 Restricted IDML package observations

The reference prototype `scripts/observe-exchange-idml.py` exercises a restricted offline subset of the [IDML package structure](https://idml.paged.media/package-anatomy/content-parts/) and its [cross-part references](https://idml.paged.media/package-anatomy/how-parts-reference/). It checks the package mimetype, design map, referenced spread, master spread, story and style parts, preserving SHA-256 digests of the original package and selected XML members. It records declared spread and page order, page bounds and item transforms without inferring physical page ownership or computing rendered geometry.

Selected page items retain native identities, group containment, declared object styles and text-frame story/thread references. Missing story, frame, master and style references, inconsistent neighboring frame links and cycles in frame threads or style inheritance receive diagnostics. Story paragraphs preserve ordered character ranges, explicit style references, simple text and break events. Selected paragraph, character and object style declarations and base-style references are recorded without evaluating the effective cascade. Image observations record native identity, containing item and link count; external file and network URIs are neither copied nor dereferenced.

The reader uses the existing bounded ZIP and UTF-8 XML preflight. It rejects unsafe paths, duplicate declared parts or observed identities, missing selected parts, unsupported XML base declarations and XML entities/DTDs. Complex story structures, anchored items, notes, tables, master overrides, media bytes, exact page assignment, overset text, font metrics and visual layout remain outside scope. The observation and comparator always declare partial/indeterminate coverage; synthetic regression fixtures are included in existing native CI discovery. Neither full IDML validation nor Studio import/export conformance is established.

### 13.12 Common native lexical projection

The reference prototype `scripts/project-exchange-native-snapshot.py` projects bounded DOCX, ODT, JATS, HTML, EPUB and IDML observations into the existing pinned semantic snapshot schema. The report retains source-byte SHA-256, diagnostic codes and a separate provenance inventory connecting each local observation identifier to its available native identity and extraction location. Local observation identifiers are not stable manuscript identifiers and do not establish correspondence across formats.

The projection records selected lexical blocks and explicit parent relationships where supported. EPUB uses linear spine occurrences, excluding navigation-only and nonlinear resources unless present in the linear sequence; repeated occurrences remain distinct. IDML uses declared story order, not inferred page reading order, and preserves text ranges and break events without inferring effective language or style. Nested EPUB lexical blocks may overlap. All whole-document coverage flags remain false; items and links are not projected by this stage.

The selected-pair comparison accepts explicit one-to-one correspondence between local observation IDs, reports lexical text, kind and declared language differences, and counts unpaired observations without treating them as proven loss. Unknown language is not a match. Exact comparison is the default; Unicode NFC normalization is opt-in. Both equal and different selected observations retain an overall indeterminate outcome. The published snapshot schema and whole-document comparator are unchanged. Synthetic tests validate native projections for all six formats against the existing schema and exercise correspondence, exclusions and diagnostic behavior; actual conversion and round-trip equivalence remain unverified.

### 13.13 Common item and link projection

The separate reference prototype `scripts/project-exchange-native-items.py` extends the lexical projection without changing its profile or the pinned snapshot schema. It creates a new partial report profile, retaining original source-byte digest and separate local identity provenance. DOCX and ODT footnote/endnote records map to snapshot notes while retaining native note class in provenance. JATS note and bibliography records and explicit HTML DPUB-ARIA note/bibliography records map to the corresponding snapshot items. The selected-pair item comparator observes kind, value and known declared language differences; an item-kind mismatch does not establish comparable values.

Only explicit calls with uniquely resolved projected block and correctly typed item endpoints become note/citation links. Ambiguous native source IDs, missing targets and links from unprojected blocks are diagnosed instead of guessed. HTML local cross-references are included only when their endpoints resolve; backlinks remain outside the schema. Links retain observed multiplicity but do not claim inline anchor or offset fidelity.

Digest-backed DOCX/ODT package media and EPUB manifest assets map to asset items with SHA-256 values. Asset digest equality concerns the observed bytes only, not visual equivalence or asset identity. External or unavailable bytes, HTML and JATS image URLs, IDML linked media, asset ownership, contributor identities, and EPUB note/link ownership are not projected. No media target URI is emitted by the projection. Whole-document coverage flags remain false; no inferred correspondence or converter conformance is asserted. Native regression groups validate all six formats against the pinned schema, with additional tests for reference ambiguity, missing endpoints, asset bytes and external target exclusion.

### 13.14 Bounded observed loss assessment

The reference prototype `scripts/assess-exchange-native-loss.py` independently reads two supplied native artifacts and an explicit, one-to-one block/item correspondence. Its [separate assessment schema](https://openmanuscript.org/schemas/omi-native-observed-loss-assessment-0.1.schema.json) identifies the report as incomplete and indeterminate, not a transformation-job report under the pinned exchange review schema. The original source and returned byte digests and a deterministic digest of the correspondence bind the observation inputs. No converter is invoked.

The assessment classifies selected exact matches as preserved within the observed feature, explicit Unicode NFC matches as normalized, observed kind/value/language or resolved-parent differences as degraded observations, unknown declared languages as unknown, and incomparable values, incomplete parent scope and unpaired observations as unverifiable. Link occurrence multiplicity is checked only for observed triples with explicit paired endpoints; unmatched occurrences are unconfirmed, not proven omissions. Event locators use generated local observation identifiers rather than native IDs or raw manuscript values. Counts enumerate observed events, not lost objects or exact loss totals.

Omitted, opaque and policy-excluded dispositions require separate evidence and are deliberately not generated. No transformation status, authorization assertion, target representability, complete validation, round-trip execution or full semantic preservation is claimed. Asset comparisons concern observed byte digests, not visual equivalence. Synthetic tests exercise explicit normalization, ambiguous correspondence rejection, partial coverage, link multiplicity, deterministic reporting, privacy and schema validation. The assessment is a bounded diagnostic input for a future conversion report; it does not replace that report.

### 13.15 Informative representability and review planning matrix

The [six-format matrix](https://openmanuscript.org/examples/omi-exchange/0.1.0/representability-matrix.json) and its [bounded schema](https://openmanuscript.org/schemas/omi-exchange-representability-matrix-0.1.schema.json) enumerate 16 selected features for DOCX, ODT, JATS, HTML, EPUB and IDML. The matrix supplements the historical construct catalog and is derived from the existing draft mappings, native observers and projections. It does not assert the complete capabilities or limitations of the external standards.

Each cell distinguishes `projected` (selected constructs enter the common snapshot), `observed` (selected native evidence outside that projection), `candidate` (proposed mapping requiring verification), or `unassessed` (insufficient evidence). Every cell records its limitation. Import and export adapter status remain separately unverified for every format.

The helper `static/tools/exchange-representability-0.1.mjs` checks unique format and feature coverage after schema validation and plans an explicitly selected required/optional feature review for one format and direction. It identifies independent semantic checks, projection extensions, mapping verification or investigation needs. It rejects duplicate or unknown requests. A plan always has incomplete coverage and an indeterminate outcome; neither an observed construct nor an unassessed cell proves preservation, impossibility, actual loss or successful conversion. Existing schemas and normative requirement IDs remain unchanged.

### 13.16 Externally attested loss and exclusion evidence

The separate [loss evidence manifest schema](https://openmanuscript.org/schemas/omi-exchange-loss-evidence-0.1.schema.json) and offline reference verifier `scripts/review-exchange-loss-evidence.mjs` supplement the pinned exchange review report. They bind the exact supplied report, source artifact and target artifact bytes through SHA-256. The manifest identifies feature-scoped source and target inventories in a declared stable source-identity namespace, distinct producer identifiers, claimed inventory completeness and the diagnostic index of each `omitted`, `opaque` or `policy-excluded` claim.

Omission requires a declared complete source and target inventory, an attested source record and absence of its source identity from the target inventory and report identity map. Opaque retention requires a matching declared opaque target record and separately supplied payload bytes matching the source-record digest. This checks supplied payload integrity, not its embedding in the target, original extraction or recoverability. Private-review exclusion additionally requires an explicit scoped exclusion decision, declared authority and a report policy recording granted authorization and excluded private data. Other policy classes and redaction remain outside this profile.

The verifier rejects mismatched artifact digests, missing or conflicting claims, ambiguous inventory identities, incomplete inventories and contradictory absence claims. The existing bounded exchange report schema and consistency validator remain unchanged. Producer identities, authority and inventory completeness are externally attested and are not independently authenticated or verified by this tool. No source or target parser, converter, signature verification, independently proven omission or publication approval is implied. A consistent claim is reported as consistent with attested evidence only; the aggregate outcome is indeterminate and coverage incomplete. No raw payload is echoed in the returned assessment. Synthetic tests exercise byte binding, manifest consistency, policy scope and negative cases.

### 13.17 SPEC-180 validation evidence bridge

The offline reference helper `scripts/review-exchange-validation-evidence.mjs` links the pinned exchange review report to a separately supplied [OMI-SPEC-180 validation report](https://openmanuscript.org/schemas/omi-validation-report-0.1.schema.json) and actual target bytes. Both report schemas and consistency validators are reused without modification. The caller must independently supply the expected check manifest and representation; a manifest declared solely by the submitted validation report is insufficient.

The bridge recomputes the SHA-256 target byte digest and the exact validation report digest and checks their bindings to the exchange report. This restricted profile accepts only a raw-file validation subject with `raw-file-bytes` canonicalization and the expected representation. A semantic working state or revision digest is not a substitute for raw artifact identity. The existing SPEC-180 freshness comparison detects stale or mismatched subjects and profiles.

A reported pass requires a complete valid summary and all expected checks passed without truncation. An indeterminate summary cannot support a pass/fail claim. Both completed and completed-with-loss operations require a reported valid result in this bridge profile; missing evidence is unverified, not successful. A consistent reported failure remains distinct from an invalid report. The aggregate bridge assessment remains incomplete and indeterminate because it does not execute or authenticate the external validator, prove mandatory semantic invariants, or grant release approval. Synthetic tests exercise binding, completeness, trusted manifest, stale report and failure cases.

### 13.18 Executable restricted reference round trips

The offline reference runner `scripts/run-exchange-reference-roundtrip.py` executes actual JATS-to-HTML-to-JATS and HTML-to-JATS-to-HTML transformations through a serialized neutral paragraph fixture. It accepts a deliberately restricted XML-compatible subset: fixed fixture metadata, flat paragraphs, explicit unique identifiers and declared languages, UTF-8 lexical content and no inline elements. Unsupported markup, changed metadata, unsafe declarations and resource-limit violations are rejected rather than silently flattened. The neutral paragraph fixture is not a canonical OMI manuscript; the generated JATS and HTML artifacts are not certified against native standards.

The runner independently observes the original, emitted target and returned artifact using the existing native body/HTML observers, comparing ordered identity, block kind, lexical text and declared language at every leg. It records SHA-256 digests of the source, serialized intermediate, target and returned bytes. A restricted fixture pass requires all three comparisons to pass, including the forward comparison, so a returning transformation cannot hide an observed intermediate difference. The report retains incomplete coverage and an indeterminate aggregate conformance outcome.

For an accepted input, run `python3 scripts/run-exchange-reference-roundtrip.py jats html INPUT.xml NEW_OUTPUT_DIRECTORY` (or reverse the two format arguments for HTML input). The directory must not already exist. The runner writes the intermediate JSON, target, returned artifact and report without overwriting the input or an existing run. A failed I/O operation may leave a partial output directory; an output report is required for a completed run. The regression fixtures are independently authored and include multilingual text, entity escaping, normalization-sensitive text, deliberate mutations, unsupported content and output safety. No DTD validation, Studio converter execution, notes, tables, media, metadata conversion or full round-trip conformance is established.

### 13.19 Executable restricted DOCX/ODT reference round trips

The offline runner `scripts/run-exchange-office-roundtrip.py` adds DOCX-to-ODT-to-DOCX and ODT-to-DOCX-to-ODT transformations using a serialized neutral office paragraph fixture. It accepts a deliberately narrow package inventory with fixed content types, root relationship or ODF manifest, and flat paragraphs. Extra package members, unsupported formatting, notes, sections, unsafe archives and markup, and complex whitespace are rejected rather than silently discarded.

The restricted identity mapping prefixes a positive eight-digit hexadecimal Word paragraph identifier (leading digit 1–7) with `p` in the intermediate and ODT XML identity; the return mapping removes that prefix. Declared Word run language and ODT paragraph XML language are compared without inferring effective language or style. The existing native body extractor plus a separate Word run-language observation reads all three artifacts independently of the converter. The runner compares ordered mapped identities, block kind, text and declared language on each leg, records source/intermediate/target/returned byte digests, and writes deterministic packages and a report to a new directory only.

Run `python3 scripts/run-exchange-office-roundtrip.py docx odt INPUT.docx NEW_OUTPUT_DIRECTORY` or the reverse route. This is a synthetic fixture adapter, not general DOCX/ODT conversion or native standard validation. Effective formatting, whitespace rendering, ODF language style semantics, package compatibility with office applications, canonical OMI and actual Studio adapters remain unverified. A fixture pass is distinct from the aggregate indeterminate outcome. Regression cases cover both actual routes, multilingual text, identity mapping, byte binding, mutation detection and rejected package/content cases.

### 13.20 Executable restricted EPUB/IDML text fixture round trips

The offline runner `scripts/run-exchange-publication-roundtrip.py` executes EPUB-to-IDML-to-EPUB and IDML-to-EPUB-to-IDML text fixture transformations through a serialized neutral record model. It accepts a deliberately narrow package inventory: one linear XHTML content document and fixed EPUB metadata/navigation, or a synthetic IDML spread and one simple story per text record. Explicit restricted story identifiers correspond to EPUB paragraph identifiers. This is not a general IDML writer or a canonical OMI representation.

The runner independently observes the original, emitted target and returned artifact using the existing native EPUB/IDML observers. Ordered story/paragraph identity and exact Unicode text are checked on all three legs. Language and layout checks remain indeterminate, including when the restricted text fixture passes. SHA-256 binds all four artifacts, including the serialized intermediate. Every package member must match the supported fixture structure; altered metadata, navigation, geometry, extra resources, inline content and unsafe archives are rejected, not silently flattened.

Run `python3 scripts/run-exchange-publication-roundtrip.py epub idml INPUT.epub NEW_OUTPUT_DIRECTORY` or the reverse route. The runner produces deterministic fixture packages and never overwrites an existing input or output directory. Independently authored regression fixtures exercise both actual routes, mutation detection, package inventory, resource limits and CLI behavior. The generated synthetic IDML package is not demonstrated to open in InDesign; EPUBCheck, effective reading order, language, layout, fonts, notes, tables, media, native standard validation and Studio adapters remain unverified. Together with sections 13.18 and 13.19, this provides six experimental directed round-trip routes across six formats, not all pairwise conversions or complete conformance.

### 13.21 Unified reference round-trip suite

The offline runner `scripts/run-exchange-roundtrip-suite.py` executes the six directed reference routes from sections 13.18–13.20 using the versioned [synthetic corpus](https://openmanuscript.org/examples/omi-exchange/0.1.0/reference-roundtrip-corpus.json). The corpus contains independently authored native XML or package members and explicit expected observations. For each case the suite checks source, emitted target and returned observations against the expected records, independently recomputes artifact digests, and checks the runner's declared scope and leg results. The aggregate JSON separates fixture pass, failure and execution error; an execution error in one route does not suppress the remaining routes. The corpus byte digest identifies the exact fixture set.

Run `python3 scripts/run-exchange-roundtrip-suite.py` for JSON output and a process exit code, or add a new output directory argument to retain the source, intermediate, target, returned artifacts and per-case reports. Existing directories are not overwritten. The optional artifacts contain synthetic public fixture data, not production manuscripts. Six successful fixture cases do not establish native-standard conformance, canonical OMI conversion or Studio adapter validation; aggregate coverage remains incomplete and the conformance outcome indeterminate. EPUB/IDML language and layout checks remain indeterminate on each leg.

### 13.22 Restricted office footnote/endnote round trips

The offline runner `scripts/run-exchange-office-note-roundtrip.py` executes DOCX-to-ODT-to-DOCX and ODT-to-DOCX-to-ODT conversions of restricted synthetic paragraphs with footnotes and endnotes. Its neutral fixture records note class, positive native number, owner paragraph, Unicode code-point offset in the plain paragraph text, and one plain note paragraph. Note identities are scoped by class, so footnote 1 and endnote 1 remain distinct. The ODT identity has an explicit class prefix; the DOCX identity uses the separate native note parts. The reversible paragraph identity mapping from section 13.19 is retained.

The existing native reference observer independently reads note records and calls; a separate lexical anchor walk excludes note body and citation text from the containing paragraph and checks offsets and call order. Six selected invariants compare paragraph identity/order, paragraph text, declared paragraph language, note identity/type, note text and anchor/order across the source, target and returned files. All four artifact byte digests are recorded. The runner rejects unsupported formatting, extra package members, orphan notes, duplicate calls, external relationships, custom citation labels and other structures outside the fixture rather than silently discarding them.

Run `python3 scripts/run-exchange-office-note-roundtrip.py docx odt INPUT.docx NEW_OUTPUT_DIRECTORY` or the reverse route. The runner is separate from the six-case plain-text corpus in section 13.21 and its regression tests enter the same native exchange test discovery. A restricted fixture pass does not certify canonical OMI, Word/LibreOffice interoperability, native standard validity, automatic numbering or placement, effective note language, multi-paragraph/formatted notes or actual Studio conversion. Aggregate conformance remains incomplete and indeterminate.

### 13.23 Restricted JATS/HTML footnote/endnote round trips

The offline runner `scripts/run-exchange-web-note-roundtrip.py` executes both JATS–HTML–JATS and HTML–JATS–HTML synthetic note transformations. It reuses the bounded neutral paragraph/note fixture from section 13.22. The JATS `xref ref-type="fn"` targets a `fn` whose `specific-use` is explicitly `omi-footnote` or `omi-endnote`; these values belong to this experimental mapping profile, not a normative JATS classification. HTML `doc-noteref` links target explicitly classified `doc-footnote` or `doc-endnote` asides. Note identities are class-scoped. The runner rejects missing or conflicting class markers and does not infer a class from the native identifier alone.

Existing native reference/body and HTML observers independently read record values, calls and declared paragraph languages. Separate native anchor walks exclude visible reference labels from paragraph text and measure Unicode code-point offsets. Six selected invariants compare source, target and returned observations, including note identity/class, text, owner and anchor order. SHA-256 binds all four artifacts. Strict fixture structure rejects extra content, orphan or duplicate calls, unsupported formatting, arbitrary labels and unsafe markup rather than silently flattening them.

Run `python3 scripts/run-exchange-web-note-roundtrip.py jats html INPUT.xml NEW_OUTPUT_DIRECTORY` or the reverse route. This is a separate synthetic test fixture, not a general JATS/HTML converter or canonical OMI representation. Native standard validation, accessibility and rendering, automatic numbering/placement, note language, multi-paragraph/formatted notes and Studio adapters remain unverified. Aggregate conformance remains incomplete and indeterminate.

### 13.24 Restricted EPUB/IDML footnote fixture round trips

The offline runner `scripts/run-exchange-publication-footnote-roundtrip.py` extends the synthetic publication text packages of section 13.20 with plain footnotes. EPUB `epub:type="noteref"` targets a local `epub:type="footnote"` aside; IDML uses the nested `Footnote` element within a character range, with a restricted plain-text nested range. See the [IDML story structure reference](https://idml.paged.media/stories-text/story-structure/) for the structural distinction from editorial notes. This synthetic package does not establish InDesign marker, numbering, layout or application compatibility.

The fixture identity is derived from the owner story identity and local footnote ordinal. It is not a persistent native ID across edits. Existing EPUB/IDML observers and separate lexical anchor walks compare ordered record identity, text, note content and Unicode code-point offsets across the source, target and returned files. All four artifact digests are retained. The restricted profile rejects unsupported IDs, orphan or repeated calls, extra resources, altered structure and unsupported note formatting. EPUB endnote/rearnote roles and IDML endnote structures are explicitly rejected with `ENDNOTE_MAPPING_UNVERIFIED`, not flattened into plain text or footnotes. IDML endnote representation requires separate source/target relationships and independent evidence (see [example of EndnoteRange](https://gitlab.com/mihnita/Okapi/-/issues/856)).

Run `python3 scripts/run-exchange-publication-footnote-roundtrip.py epub idml INPUT.epub NEW_OUTPUT_DIRECTORY` or the reverse route. Each leg distinguishes four selected fixture checks from indeterminate language, layout, native numbering and endnote checks. Native standard validation, actual Studio adapters, canonical OMI and complete conversion conformance remain unverified. These tests are separate from the six-case plain-text corpus.

### 13.25 Bounded IDML endnote relationship observation

The offline tool `scripts/observe-exchange-idml-endnotes.py` observes the native relationships described by the [generated story schema](https://github.com/metanorma/idml/blob/main/reference-docs/schemas/package/Stories/Story.rnc), [spread schema](https://github.com/metanorma/idml/blob/main/reference-docs/schemas/package/Spreads/Spread.rnc) and [reported native endnote story example](https://gitlab.com/mihnita/Okapi/-/issues/856). An `Endnote` source may reference an `EndnoteRange` through `EndnoteTextRange`; the range references its source through `SourceEndnote`. The observer identifies separate `IsEndnoteStory` stories and `EndnoteTextFrame` parent-story and thread declarations. It reports reciprocal links, orphan/unresolved ranges, wrong story roles, and inconsistent or cyclic frame threads.

Selected lexical content in a range is represented by a SHA-256 digest and code-point length, not raw text. Processing instructions are retained during parsing; observed numeric ACE instructions are reported separately without interpreting their numbering semantics. Unknown lexical events invalidate the selected lexical digest. This is a partial structural observation, not an assertion that the entire story, anchors, typography, numbering, or IDML package is valid. The fixtures are synthetic structural examples, not application-generated conformance fixtures.

Run `python3 scripts/observe-exchange-idml-endnotes.py INPUT.idml` to obtain a bounded JSON report. Native endnote generation, EPUB/IDML endnote conversion, independent InDesign validation and actual Studio adapter conformance remain unverified. Section 13.24 continues to reject endnotes explicitly.

### 13.26 Restricted EPUB/IDML endnote fixture round trips

The offline runner `scripts/run-exchange-publication-endnote-roundtrip.py` executes both directed synthetic endnote routes using separate plain-text endnote fixtures. The EPUB output uses a section with `epub:type="endnotes"` and `role="doc-endnotes"`, an ordered list of explicitly identified entries and local `noteref` links, following the [EPUB structural semantics vocabulary](https://www.w3.org/TR/epub-ssv/). The individual deprecated `endnote` and `rearnote` vocabulary terms are not emitted. The IDML output has a separate synthetic endnote story and frame, reciprocal Endnote/EndnoteRange links, and a retained synthetic ACE event. The positional test identity is derived from the owner story and local ordinal; it is not a persistent native ID across edits.

The runner requires an exact restricted package structure, performs both actual transformations, checks the selected text and anchor observations, and independently checks the IDML reciprocal links, frame and text digests with the observer in section 13.25. Existing EPUB observations check the explicit link targets and lexical records. All four artifact digests are recorded. Native language, layout, numbering and complete endnote semantics remain indeterminate on each leg. Mixed footnotes/endnotes, formatted notes, alternative native structures and extra resources remain outside this fixture. The footnote-only runner still rejects endnotes rather than flattening them.

Run `python3 scripts/run-exchange-publication-endnote-roundtrip.py epub idml INPUT.epub NEW_OUTPUT_DIRECTORY` or the reverse route. The file-format CI workflow now triggers for native exchange scripts, regression tests and exchange fixture/schema/tool changes, so the existing Python test discovery runs even for stacked pull requests. A successful synthetic fixture does not establish a native application-generated conformance corpus, EPUBCheck/InDesign validation, canonical OMI or actual Studio converter conformance. Aggregate coverage remains incomplete.

### 13.27 Restricted multi-paragraph office note fixture round trips

The offline runner `scripts/run-exchange-office-multiparagraph-note-roundtrip.py` adds a separate synthetic DOCX/ODT note profile with an ordered array of plain note paragraphs, including explicitly empty paragraphs. It retains the existing class-scoped note identity, owner paragraph and Unicode code-point anchor model from section 13.22. Each note is limited to 16 paragraphs and the fixture to 256 note paragraphs, with existing text, archive and XML resource limits. The earlier single-paragraph profile is unchanged.

Both directed conversions create native paragraph elements rather than encoding paragraph boundaries as inline newlines. The existing native reference observer independently checks the original note text, calls and ownership; a separate native walk checks paragraph arrays and their correspondence to the joined text. Seven selected invariants compare the source, target and returned observations, including an explicit note-paragraph-boundary check. SHA-256 binds all four artifacts. Strict package reconstruction rejects formatted or nested notes, lists, unknown markup, orphan notes and extra package resources instead of flattening them.

Run `python3 scripts/run-exchange-office-multiparagraph-note-roundtrip.py docx odt INPUT.docx NEW_OUTPUT_DIRECTORY` or the reverse route. Native-standard validation, automatic numbering, pagination, note formatting and effective note language, canonical OMI and actual Studio adapter conformance remain unverified. Aggregate coverage remains incomplete.

### 13.28 Restricted multi-paragraph JATS/HTML note fixture round trips

The offline runner `scripts/run-exchange-web-multiparagraph-note-roundtrip.py` extends the separate plain multi-paragraph note model from section 13.27 to JATS and HTML. It retains the experimental note-class markers and local reference mappings from section 13.23, class-scoped IDs, owning paragraph and Unicode code-point offsets. Each note contains an ordered array of up to 16 plain paragraphs, including empty paragraphs, with a total limit of 256 note paragraphs per fixture. Both directed transformations emit explicit native paragraph elements.

The existing native JATS and HTML observers read the original note inventory, text and anchors. JATS joins note paragraphs with a line feed, whereas the HTML lexical observer concatenates their content without separators. A separate native paragraph walk checks the ordered array and reconciles it with the format-specific lexical observation. Seven selected invariants compare the source, target and returned observations. Regression fixtures demonstrate that merging or deleting empty HTML paragraphs can leave the original lexical observation unchanged, but is detected by the new paragraph-boundary check. SHA-256 binds all four artifacts.

Run `python3 scripts/run-exchange-web-multiparagraph-note-roundtrip.py jats html INPUT.xml NEW_OUTPUT_DIRECTORY` or the reverse route. Strict reconstruction rejects unknown structure, formatting, orphan notes and repeated calls. The previous single-paragraph profiles remain unchanged. The JATS class markers are profile-specific, not normative classifications. Native-standard validation, accessibility, rendering, effective note language, numbering, formatted note content, canonical OMI and actual Studio adapter conformance remain unverified. Aggregate coverage remains incomplete.

### 13.29 Restricted multi-paragraph EPUB/IDML note fixture round trips

The offline runner `scripts/run-exchange-publication-multiparagraph-note-roundtrip.py` extends the synthetic publication note fixtures from sections 13.24 and 13.26. Footnote-only and endnote-only inputs remain separate; both EPUB-to-IDML and IDML-to-EPUB routes are exercised for each class. Note identity remains positional, and the fixture preserves the owning record, Unicode code-point anchor, ordered plain note paragraphs and explicit empty paragraphs (at least one paragraph must contain text). A note has at most 16 paragraphs and a fixture at most 256 note paragraphs; inline newlines and tabs are excluded.

The EPUB fixture emits explicit XHTML paragraphs within note containers. The synthetic IDML footnote fixture uses nested paragraph ranges; the endnote fixture retains one reciprocal EndnoteRange per note, with Br events between successive character ranges and the existing synthetic ACE marker. These are restricted fixture structures, not a claim of native application-generated markup or valid InDesign pagination. The existing note adapters check the unchanged anchor projection, while original EPUB observations verify links, body text and paragraph blocks; original IDML footnote observations verify text and anchors, and the independent endnote observer verifies reciprocal links, frame and LF-separated lexical digests. A separate paragraph-array comparison detects dropped empty paragraphs or reordered content even when concatenated text alone is insufficient. Five selected checks and four indeterminate checks are reported on each leg. All four artifacts are digest-bound.

Run `python3 scripts/run-exchange-publication-multiparagraph-note-roundtrip.py epub idml footnote INPUT.epub NEW_OUTPUT_DIRECTORY` (or specify `endnote` and the desired direction). Strict package reconstruction rejects unsupported markup. Mixed notes, formatting, effective language, numbering, layout, native-standard validation, canonical OMI and actual Studio adapter conformance remain unverified. Earlier single-paragraph profiles remain unchanged.

### 13.30 Restricted office note inline formatting fixture round trips

The offline runner `scripts/run-exchange-office-formatted-note-roundtrip.py` extends the separate multi-paragraph office note fixture from section 13.27 with ordered text runs and explicit mark sets. The supported declarations are bold, italic, single underline, superscript and subscript; superscript and subscript are mutually exclusive. The restricted profile defines 24 combinations including the unmarked case, preserves empty paragraphs, and bounds the total number of nonempty runs at 2048. Adjacent runs with identical marks are outside the canonical fixture form.

DOCX uses direct run properties; ODT uses explicit automatic text-family style declarations and span references. The ODT mapping uses the font-weight, font-style, text-underline-style and text-position attributes from [ODF 1.3 Part 3](https://docs.oasis-open.org/office/OpenDocument/v1.3/os/part3-schema/OpenDocument-v1.3-os-part3-schema.html), with a fixed 58% relative size for subscript and superscript in this profile. These are selected declaration mappings, not effective formatting or pixel-equivalent rendering. Unknown, contradictory or unresolved declarations and nested content are rejected. Style names alone do not establish formatting.

The existing native lexical and paragraph observers check the original artifacts. Native run/automatic-style declarations are separately read and checked against the selected lexical inventory. Eight selected invariants include explicit per-note, per-paragraph Unicode code-point mark ranges. Tests cover independently authored native fixtures, all 24 permitted combinations, unchanged lexical text with shifted mark boundaries, and unsupported declarations. SHA-256 binds all four artifacts.

Run `python3 scripts/run-exchange-office-formatted-note-roundtrip.py docx odt INPUT.docx NEW_OUTPUT_DIRECTORY` or the reverse route. Earlier profiles remain unchanged. Effective inherited styles, script-specific properties, other formatting, paragraph styles, numbering, layout, native-standard validation, canonical OMI and actual Studio adapter conformance remain unverified. Aggregate coverage remains incomplete.

### 13.31 Restricted JATS/HTML note inline formatting fixture round trips

The offline runner `scripts/run-exchange-web-formatted-note-roundtrip.py` extends the restricted multi-paragraph JATS/HTML note profile from section 13.28 with the ordered text runs and explicit mark sets from section 13.30. It exercises both directed transformations with 24 permitted combinations, including unmarked text, and retains empty paragraphs, class-scoped note identities, owners and Unicode code-point anchor offsets.

The fixture maps JATS bold, italic, underline, sup and sub elements to the HTML b, i, u, sup and sub elements respectively. It uses a fixed nesting order for combinations and excludes alternative nesting, arbitrary attributes, CSS, semantic emphasis equivalence, unknown elements and conflicting vertical positions. This is a restricted declaration mapping, not a normative assertion of identical semantics or rendering for all JATS and HTML content. Strict reconstruction rejects out-of-profile markup rather than silently discarding it.

Existing native reference observations check lexical text and note relationships; separate JATS XML and balanced HTML parser walks derive mark sets from native element ancestry. Eight selected invariants compare the source, target and returned observations, including explicit paragraph boundaries and Unicode code-point mark ranges. Regression fixtures exercise all 24 permitted combinations in both directions and detect changed mark boundaries with unchanged note text. SHA-256 binds all four artifacts.

Run `python3 scripts/run-exchange-web-formatted-note-roundtrip.py jats html INPUT.xml NEW_OUTPUT_DIRECTORY` or the reverse route. Earlier profiles remain unchanged. Effective CSS and style inheritance, accessibility, rendering, numbering, native-standard validation, canonical OMI and actual Studio adapter conformance remain unverified. Aggregate coverage remains incomplete.

### 13.32 Restricted EPUB/IDML note inline formatting fixture round trips

The offline runner `scripts/run-exchange-publication-formatted-note-roundtrip.py` extends the separate footnote-only and endnote-only multi-paragraph profiles of section 13.29 with ordered text runs and the 24 permitted mark combinations from section 13.30. Both directed transformations are exercised for each note class. Empty paragraphs and Unicode code-point offsets are retained; at least one paragraph per note contains text.

XHTML uses the restricted b, i, u, sup and sub element nesting of section 13.31. Synthetic IDML character ranges declare FontStyle (Bold, Italic, or Bold Italic), Underline (true) and Position (Superscript or Subscript). These attribute names are documented in the [generated IDML story schema](https://github.com/metanorma/idml/blob/main/reference-docs/schemas/package/Stories/Story.rnc). FontStyle strings are fixture conventions, not universal font-face identifiers. The profile does not resolve installed fonts, inherited styles, effective CSS, or rendering. Endnotes retain one reciprocal range and the existing synthetic ACE marker; Br events delimit paragraphs. Unknown attributes, markup, conflicting positions and alternative structures are rejected.

Original native lexical observations, note targets, endnote relationships, frame and text digests are reconciled with explicit paragraph and mark-range observations. Six selected invariants and four indeterminate checks are reported on each leg. Regression fixtures cover independent native examples, all 24 combinations for each of the four directed routes (96 combination cases), and declaration or boundary mutations with unchanged text. All four artifacts are digest-bound.

Run `python3 scripts/run-exchange-publication-formatted-note-roundtrip.py epub idml footnote INPUT.epub NEW_OUTPUT_DIRECTORY` (or specify `endnote` and the desired direction). Earlier profiles are unchanged. Mixed notes, paragraph formatting, effective typography, numbering, layout, native-standard validation, canonical OMI and actual Studio adapter conformance remain unverified. Aggregate coverage remains incomplete.

### 13.33 Restricted DOCX/ODT note paragraph declaration round trips

The offline runner `scripts/run-exchange-office-paragraph-note-roundtrip.py` extends the direct inline-mark fixture in section 13.30 with an optional explicit paragraph declaration for each note paragraph. It preserves left, center, right and justified alignment; left and right indents; signed first-line indent (negative for hanging indent); before and after spacing; and fixed positive line height. Unspecified declarations remain distinct from explicit zero values. All dimensions use bounded integral twips; ODT point values are converted exactly without floating-point rounding.

DOCX uses direct pPr spacing, ind and jc declarations. ODT uses explicit automatic paragraph-family styles with alignment, margins, text-indent and line-height properties. The restricted profile maps exact Word line spacing to a fixed ODF length; automatic, proportional and minimum line spacing remain outside this profile. Style names are deterministic fixture identifiers; the declarations themselves are read and checked. Unknown properties, unresolved styles, nonintegral twips and unsupported spacing rules are rejected. The mapping establishes selected declaration preservation, not effective layout equivalence.

The original native reference observations establish the lexical and anchor inventory; paragraph declarations are read from native XML, while the paragraph-only projection reuses the inline-mark observer and is reconciled with the original lexical inventory. Nine selected invariants compare the source, target and returned observations, including paragraph declarations separately from text, paragraph boundaries and character marks. Regression fixtures exercise both directions, all four alignments, positive/negative/zero first-line indents, exact fractional point values, styled empty paragraphs and changed paragraph spacing with unchanged text. All four artifacts are digest-bound.

Run `python3 scripts/run-exchange-office-paragraph-note-roundtrip.py docx odt INPUT.docx NEW_OUTPUT_DIRECTORY` or the reverse route. Earlier profiles remain unchanged. Effective inherited styles, writing-direction effects, automatic and minimum line spacing, layout, native-standard validation, canonical OMI and actual Studio adapter conformance remain unverified. Aggregate coverage remains incomplete.

### 13.34 Restricted JATS/HTML note paragraph declaration round trips

The offline runner `scripts/run-exchange-web-paragraph-note-roundtrip.py` combines the formatted JATS/HTML note fixture of section 13.31 with the paragraph declaration model of section 13.33. Each note paragraph may have no declaration or an explicit seven-field declaration: alignment, left and right indents, signed first-line indent, before and after spacing, and fixed positive line height. Integral twips are retained without rounding.

The HTML fixture maps these values to inline CSS text-align, margin-left, margin-right, text-indent, margin-top, margin-bottom and line-height with exact point lengths. The JATS fixture uses a profile-specific `specific-use="omi-para-v1:alignment:left:right:firstLine:before:after:lineHeight"` value (length fields are integral twips). This marker carries experimental interchange metadata only: it is not a native JATS layout declaration or a claim that a JATS renderer applies it. Both representations require the restricted canonical declaration syntax; other attributes, CSS shorthands, duplicate properties, relative lengths, priorities and unknown profile versions are rejected.

Original native lexical and note-anchor observations are reconciled with independently read HTML declarations and mark ancestry, and original JATS XML mark ancestry. A declaration-only projection reuses the existing formatted-note adapter. Nine selected invariants compare all three legs, including paragraph declarations separately from text, mark ranges and paragraph boundaries. Seven regression groups cover both routes, all four alignments and three signed indent cases in both directions, styled empty paragraphs, fractional point lengths, unsupported declarations and changed spacing with unchanged text. SHA-256 binds all four artifacts.

Run `python3 scripts/run-exchange-web-paragraph-note-roundtrip.py jats html INPUT.xml NEW_OUTPUT_DIRECTORY` or the reverse route. Earlier profiles remain unchanged. The restricted profile does not establish effective CSS cascade, margin collapse, automatic/minimum line spacing, layout, native-standard validation, canonical OMI or actual Studio adapter conformance. Aggregate coverage remains incomplete.

### 13.35 Restricted EPUB/IDML note paragraph declaration round trips

The offline runner `scripts/run-exchange-publication-paragraph-note-roundtrip.py` combines the formatted publication notes of section 13.32 with the optional seven-field paragraph declaration of section 13.33. Both directions are exercised separately for footnote-only and endnote-only fixtures. Alignment, left/right and signed first-line indents, before/after spacing and fixed positive line height remain integral twips in the intermediate; explicit point values are converted exactly.

EPUB uses the restricted inline CSS of section 13.34. IDML uses Justification (LeftAlign, CenterAlign, RightAlign, LeftJustified), LeftIndent, RightIndent, FirstLineIndent, SpaceBefore and SpaceAfter attributes and numeric Properties/Leading declarations, following attribute/property names in the [generated story schema](https://github.com/metanorma/idml/blob/main/reference-docs/schemas/package/Stories/Story.rnc). The footnote profile declares these values on paragraph ranges. The synthetic endnote profile repeats the same declarations on all character ranges within a Br-delimited paragraph and rejects inconsistent declarations. Numeric leading is a selected declaration mapping, not a claim that CSS line boxes and InDesign baselines are equivalent. Automatic leading and minimum line spacing remain outside this profile.

Original lexical observations and endnote relationships are reconciled with the paragraph-only projection and the existing inline-mark observer. Seven selected invariants and four indeterminate checks are reported on each leg. Regression fixtures cover independent native examples, all four alignments and three signed indent cases for each of the four directed routes (48 combination cases), styled empty paragraphs, declaration mutations with unchanged text, and inconsistent endnote ranges. All four artifacts are digest-bound.

Run `python3 scripts/run-exchange-publication-paragraph-note-roundtrip.py epub idml footnote INPUT.epub NEW_OUTPUT_DIRECTORY` (or specify `endnote` and the desired direction). Earlier profiles are unchanged. Mixed notes, inherited styles, effective CSS and font resolution, line composition and pagination, native-standard validation, canonical OMI and actual Studio adapter conformance remain unverified. Aggregate coverage remains incomplete.

### 13.36 Restricted mixed EPUB/IDML note fixture round trips

The offline runner `scripts/run-exchange-publication-mixed-note-roundtrip.py` combines the separate formatted footnote and endnote fixtures of section 13.35 into one synthetic document. Both note classes are required. The neutral fixture retains class-specific positional identifiers, owning records, Unicode code-point offsets and a single ordered call inventory, including distinct calls at identical offsets. The combined resource limits apply across both classes, not independently per class.

EPUB carries footnote asides and an endnote section in the same XHTML document, with a single ordered noteref sequence. IDML carries inline Footnote events and Endnote references in the same story and retains the separate reciprocal endnote story and frame. The existing restricted note paragraph and inline declaration mappings remain intact. Strict package reconstruction rejects orphaned or repeated calls, mismatched identities and targets, unknown markup and additional resources rather than flattening notes.

Original EPUB lexical blocks and link inventory and original IDML body and endnote relationship observations are reconciled with native note-content, paragraph and declaration scans. Eight selected invariants and four indeterminate checks are reported on each leg, including a separate mixed-note call-order check. Seven regression groups cover both directions with independently authored native structures, equal-offset calls in opposite class orders, declaration changes, unresolved and cross-class targets, resource limits and CLI artifact binding.

Run `python3 scripts/run-exchange-publication-mixed-note-roundtrip.py epub idml INPUT.epub NEW_OUTPUT_DIRECTORY` or the reverse route. All four artifacts are digest-bound. Earlier single-class profiles remain unchanged. Global fixture labels are not native automatic numbering; persistent identity, effective typography, pagination, full native-standard validation, canonical OMI and actual Studio adapter conformance remain unverified. Aggregate coverage remains incomplete.

### 13.37 Unified note reference round-trip corpus

The offline runner `scripts/run-exchange-note-roundtrip-suite.py` executes ten pinned fixture cases: mixed DOCX/ODT and JATS/HTML in both directions, plus footnote-only, endnote-only and mixed EPUB/IDML in both directions. The case inventory and independent semantic oracles are recorded in `static/examples/omi-exchange/0.1.0/reference-note-roundtrip-corpus.json`. Native source bytes are materialized from the existing hand-authored regression fixtures under tests/, not generated by the converter or inferred from its output. The suite deliberately covers six directed format routes, not every possible ordered pair of six formats.

For each case, the runner compares original, target and returned observations with the pinned oracle, checks the intermediate note inventory and selected body fields, verifies the exact expected invariant set on each leg and reconciles the SHA-256 digests of all four artifacts. The manifest digest identifies the case inventory and oracles; the per-case artifact digests identify the actual materialized inputs and outputs. A failed or exceptional case does not suppress other cases. Aggregate coverage remains incomplete and the outcome indeterminate, even when every selected fixture passes.

Run `python3 scripts/run-exchange-note-roundtrip-suite.py` for JSON output or supply a new output directory to retain the case artifacts and reports. Seven regression groups cover all ten cases, wrong independent oracles, false scope and missing checks, altered intermediate bytes and digests, invalid case inventory, isolated route failures and exclusive output creation. The existing plain-text suite and individual profiles remain unchanged. Actual Studio adapter conformance, automatic numbering, persistent publication identity, inherited styles, effective rendering and native-standard validity remain unverified.

### 13.38 Restricted JATS/HTML bibliography and citation round trips

The offline runner `scripts/run-exchange-web-bibliography-roundtrip.py` adds a separate plain-text bibliography and single-target citation fixture. Each ordered bibliography entry has an explicit local ID, language and text; entries without citation calls are retained. Each citation occurrence carries its owning paragraph, Unicode code-point offset in the body text excluding citation labels, local target ID and exact visible label. Repeated calls and distinct calls at identical offsets retain their order.

The restricted JATS representation uses ref-list/ref/mixed-citation with plain text and xref ref-type="bibr" with a single rid. The HTML representation uses an ordered list in a doc-bibliography section, explicit doc-biblioentry items and doc-biblioref anchors. These are fixture mappings, not claims of complete native schema or accessibility conformance. Strict reconstruction rejects unknown structure, multiple-target calls, unresolved targets, duplicate identities, remote links, and structured or formatted citation content rather than flattening it.

Independent native reference inventories and body-text observations are reconciled with explicit anchor and label scans. Nine selected invariants compare the source, target and returned observations, including bibliography order/text/language and citation target order, offsets and labels. Eight regression groups cover both directions with independently authored native documents, uncited entries, repeated calls, same-offset order, altered labels and offsets, invalid targets, unsupported markup, limits and exclusive artifact output. SHA-256 binds all four artifacts.

Run `python3 scripts/run-exchange-web-bibliography-roundtrip.py jats html INPUT.xml NEW_OUTPUT_DIRECTORY` or the reverse route. Earlier profiles remain unchanged. Structured bibliographic fields, DOI semantics, grouped citations, citation-style processing, bibliography/notes coexistence, native validation, canonical OMI and actual Studio adapter conformance remain unverified. Aggregate coverage remains incomplete.

### 13.39 Restricted structured JATS/HTML bibliography round trips

The offline runner `scripts/run-exchange-web-structured-bibliography-roundtrip.py` extends the separate bibliography fixture of section 13.38 with journal-article and book records. Each entry retains its local ID, explicit language, publication type, ordered personal authors (family and given names), and an explicit field inventory: title, journal, year, publisher, volume, issue, first and last pages, DOI, ISBN and ISSN. The restricted profile requires authors, title and four-digit year, plus journal name for journal articles or publisher for books. Optional fields remain absent rather than being inferred. Identifier strings and leading zeroes are preserved exactly; identifier checksums, registration and resolution are not verified.

JATS uses element-citation, person-group/name/surname/given-names, article-title/source, year, publisher-name, volume, issue, fpage/lpage, pub-id with pub-id-type="doi", isbn and issn, following the [JATS 1.4 citation element inventory](https://jats.nlm.nih.gov/publishing/tag-library/1.4/element/element-citation.html). HTML uses explicit experimental data-omi-biblio-type, data-omi-role and data-omi-field span attributes inside the bibliography item. The lexical concatenation in this synthetic HTML fixture is not publication-ready citation formatting. No field inference from formatted prose is attempted. Unknown, repeated or incompatible fields and unsupported markup are rejected rather than silently flattened.

The existing native reference observers inspect the original bytes and reconcile the lexical inventory, language and citation targets with the structured field scan and plain projection. Twelve selected invariants compare all three legs, including publication type, author order and exact structured fields separately from concatenated text. Eight regression groups cover both directions with independently authored native documents, unchanged lexical text with shifted field boundaries, ordered authors, optional identifiers, unsupported content, resource bounds and exclusive artifact output. SHA-256 binds all four artifacts.

Run `python3 scripts/run-exchange-web-structured-bibliography-roundtrip.py jats html INPUT.xml NEW_OUTPUT_DIRECTORY` or the reverse route. Earlier profiles remain unchanged. Other publication types, corporate authors, editors, identifiers beyond the selected fields, multiple identifiers per type, grouped citations, citation-style processing, native validation, canonical OMI and actual Studio adapter conformance remain unverified. Aggregate coverage remains incomplete.

### 13.40 Restricted book chapters, edited collections and contributor roles

The offline runner `scripts/run-exchange-web-contributor-bibliography-roundtrip.py` introduces a separate experimental reference profile. It preserves journal articles, authored books, book chapters and editor-only collected volumes; the chapter title and containing book title are distinct fields. Ordered contributors retain author, editor or translator roles, with personal family/given names or an institutional literal name. Roles are grouped in author/editor/translator order, preserving member order within each role; interleaved roles are outside this bounded profile. A collection requires editors and no authors, whereas a chapter requires authors, a containing title, year and publisher. Optional publication place, pages and identifiers are not inferred.

JATS uses `publication-type="book"`, `part-title` and `source` for chapters, and `person-group` with role-specific `name` or `collab` members, following the [JATS 1.4 part-title inventory](https://jats.nlm.nih.gov/publishing/tag-library/1.4/element/part-title.html). HTML uses experimental explicit type, role, kind and field attributes. The existing original-byte reference observations are reconciled with the selected lexical projection. Twelve checks compare each leg, including contributor order, role, kind and exact field boundaries. Tests cover independently authored examples in both directions, role and chapter boundary changes with unchanged text, invalid role/type combinations, unsupported markup and optional fields. Earlier profiles and all normative requirement identifiers are unchanged.

Run `python3 scripts/run-exchange-web-contributor-bibliography-roundtrip.py jats html INPUT.xml NEW_OUTPUT_DIRECTORY` or the reverse route. This is not a production citation formatter, complete JATS validator, CSL processor or verified Studio adapter. Grouped citations, general mixed bibliographic markup, identifier resolution, other formats and effective rendering remain unverified. Aggregate coverage remains incomplete.

### 13.41 Restricted grouped scientific citation round trips

The offline runner `scripts/run-exchange-web-grouped-citation-roundtrip.py` extends the contributor bibliography fixture of section 13.40 with ordered citation groups. Each occurrence retains its owning paragraph, Unicode code-point offset, an ordered array of one to sixteen distinct local bibliography targets and its exact visible label. Separate occurrences at the same offset and repeated targets across groups remain distinct. The combined target count is bounded at 256; empty, duplicate or unresolved targets are rejected.

JATS represents a group as one `xref ref-type="bibr"` with space-separated `rid` tokens. HTML uses a restricted experimental `data-omi-citation-targets` attribute on the first target's `doc-biblioref` anchor. The original visible label is retained without guessing its internal segmentation. Secondary HTML targets are metadata only, not independently navigable links; this is explicitly reported as a limitation, not accessibility equivalence. The original JATS expanded reference inventory and an independent HTML parser's group inventory are reconciled with the primary-target projection and structured bibliography observations.

Fourteen selected checks cover the three comparison legs, including full target order and occurrence boundaries independently of primary targets and visible labels. Six regression groups cover both independently authored directions, secondary target reordering, group boundary changes, equal-offset occurrences, unresolved or duplicate targets, resource limits and legacy single-target profiles. SHA-256 binds all four artifacts.

Run `python3 scripts/run-exchange-web-grouped-citation-roundtrip.py jats html INPUT.xml NEW_OUTPUT_DIRECTORY` or the reverse route. This reference profile does not perform citation-style rendering, interpret per-item locators or prefixes/suffixes, establish complete native validation, or prove Studio adapter or accessibility conformance. All earlier profiles and normative requirement identifiers remain unchanged. Aggregate coverage remains incomplete.

### 13.42 Restricted CSL-JSON preparation and context-assisted reconstruction

The offline runner `scripts/run-exchange-csl-bibliography-bridge.py` projects the grouped contributor bibliography of section 13.41 into separate CSL bibliographic items and citation objects, using the field vocabulary of the [CSL 1.0.2 input data schema](https://github.com/citation-style-language/schema/blob/v1.0.2/schemas/input/csl-data.json) and the [CSL citation object schema](https://github.com/citation-style-language/schema/blob/master/schemas/input/csl-citation.json). Journal articles, authored books, book chapters and edited volumes map to article-journal, book, chapter and book respectively; an edited volume retains its editor list. Personal names and literal institutional names are separated by author, editor and translator roles. Title, container title, year-only issued date, language, publisher and place, volume, issue, page and page-first, DOI, ISBN and ISSN retain selected input values. The separate page endpoints and original record kind are retained outside the CSL object.

The `items.json` array is bibliographic input for a CSL processor. `citations.json` is a collection of separate citation objects with ordered citationItems and deterministic local occurrence IDs. noteIndex is zero for this restricted body-paragraph profile. No locator, prefix, suffix, suppression flag or citation-style semantics are inferred from the existing displayed label. `context.json` retains the source paragraphs, original labels, anchor positions and local occurrence bindings, original publication type and exact page endpoints. It is an experimental OMI reference sidecar, not a CSL schema extension or a canonical OMI file. Exact reconstruction requires all three artifacts; without context, the CSL data alone is insufficient to reconstruct the document. Reconstructed records are revalidated and reprojected, rejecting unsupported fields or inconsistent context rather than silently discarding them. Supported edits may reconstruct changed content; only comparison to the original and its artifact digests can establish the selected fixture preservation evidence.

Run `python3 scripts/run-exchange-csl-bibliography-bridge.py jats INPUT.xml NEW_OUTPUT_DIRECTORY` or specify html. The report binds source and all three JSON artifacts with SHA-256, compares the fourteen selected grouped-bibliography invariants with native observations and separately checks exact context-assisted reconstruction. Seven regression groups cover independent native sources and expected CSL items, citation order, exact page/year reconstruction, unsupported fields, malformed JSON, edited content and exclusive output. No CSL schema execution, CSL style rendering, locale resolution, general CSL import, native validation, canonical OMI or actual Studio adapter conformance is claimed. Aggregate coverage remains incomplete.

### 13.43 Offline CSL style rendering reference

The separate Node reference package at `scripts/csl-reference/` runs the pinned citeproc-js npm package 2.4.63 without adding a website runtime dependency. It consumes all three artifacts of section 13.42, verifies them using the existing context-assisted reconstruction, then supplies cloned CSL items and citation objects to the processor. It uses stateful processCitationCluster transactions in document order and applies updates to previously processed citations, retaining occurrence identity and original anchor and label separately. makeBibliography returns the processor's ordering and entry identifiers; the runner reconciles the complete expected item inventory, optionally including uncited records. Text rendering is not an edit to the source document.

The package includes unmodified upstream APA 7th, Chicago 18th author-date and MLA 9th in-text styles and en-US, hu-HU and de-DE locales with original CC BY-SA 3.0 attribution and pinned asset blob identifiers. The processor's package and license are separate. A trusted local independent in-text style may also be supplied. The selected locale is forced; missing requested locales are recorded, not silently equated with complete localization. Remote resources are never fetched; DTD/entity declarations, dependent styles and note styles are outside the profile. Full CSL schema validation, arbitrary untrusted stylesheet isolation and general citation locator/affix semantics are not assessed.

Run `npm ci --ignore-scripts --prefix scripts/csl-reference`, then `node scripts/csl-reference/render.mjs BRIDGE_DIRECTORY apa en-US NEW_OUTPUT_DIRECTORY` (or chicago-author-date, modern-language-association, or a trusted local style path). Use the optional --include-uncited flag to include uncited items. The report binds input, style and locale bytes by SHA-256, preserves source labels and records text outputs and their item/occurrence associations. An isolated CI workflow tests actual bundled styles, stateful author-year disambiguation, locale selection, bibliography selection, invalid inputs and exclusive output. These are restricted executable reference observations, not claims of complete APA, Chicago, MLA or CSL compliance, publication layout or Studio adapter conformance. Aggregate coverage remains incomplete.

### 13.44 Restricted native DOCX/ODT bibliography exchange

The offline runner `scripts/run-exchange-office-bibliography-roundtrip.py` introduces a separate shared-field office fixture. It maps Word bibliography sources in an explicitly related custom XML part and simple CITATION fields to ODF 1.3 text:bibliography-mark elements. See [Microsoft bibliography source handling](https://learn.microsoft.com/en-us/office/vba/word/concepts/working-with-word/working-with-bibliographies) and the [ODF 1.3 schema](https://docs.oasis-open.org/office/OpenDocument/v1.3/os/part3-schema/OpenDocument-v1.3-os-part3-schema.html). The selected record types are books and journal articles with a literal institutional author, title, year and applicable publisher, journal, volume, issue, page string and publication place. Identifiers are local tags; labels are stored results, not regenerated field output. Repeated ODF marks must carry identical metadata. All records must be cited, and record order must equal first citation order so that no separate uncited source inventory is silently discarded.

The restricted package inventory, internal relationships and exact native structures are checked; unknown metadata, complex fields, grouped citations, personal name decomposition, inconsistent repeated records, unresolved tags and extra parts are rejected rather than approximated. Unicode body offsets, equal-position call order, declared paragraph languages, cached labels and selected record fields are retained. The original XML observations are reconciled with the existing body extractor on an explicit citation-removed projection. Ten comparisons per leg and four artifact digests describe the selected fixture evidence.

Run `python3 scripts/run-exchange-office-bibliography-roundtrip.py docx odt INPUT.docx NEW_OUTPUT_DIRECTORY` or the reverse route. Six regression groups cover independently authored native structures, repeated metadata conflicts, field and label changes, unsupported fields and relationships, unresolved or uncited sources and extra members. Word/LibreOffice field refresh, structured personal names, grouped citations, complete bibliographic source types, native schema conformance, canonical OMI and actual Studio adapter conformance remain open. Aggregate coverage remains incomplete.

### 13.45 Restricted EPUB/IDML bibliography hyperlink round trips

The offline runner `scripts/run-exchange-publication-bibliography-roundtrip.py` adds a separate plain bibliography fixture. Ordered body stories and bibliography records retain unique local identifiers and exact lexical text, including uncited entries. Ordered single-target citations retain body owner, Unicode code-point offset and visible label, including repeated calls and equal-offset occurrences. EPUB uses biblioref anchors and a bibliography section with biblioentry list items. IDML uses HyperlinkTextSource, HyperlinkTextDestination and designmap Hyperlink objects with explicit destination relationships, following the [story schema](https://github.com/metanorma/idml/blob/main/reference-docs/schemas/package/Stories/Story.rnc) and [designmap schema](https://github.com/metanorma/idml/blob/main/reference-docs/schemas/package/designmap.rnc). The bibliography destination name prefix and separate trailing story inventory are experimental fixture conventions, not a native IDML bibliographic database.

The scanner reconciles original EPUB link and lexical observations and original IDML story/frame observations with the explicit source/destination inventory. Exact package reconstruction rejects orphaned or unresolved relationships, duplicate identities, extra parts and unknown markup. Seven selected invariants and four indeterminate checks per leg describe the evidence. Six regression groups cover both independently authored directions, label and target mutations, unresolved or orphaned links, uncited records, unsupported markup and resource limits.

Run `python3 scripts/run-exchange-publication-bibliography-roundtrip.py epub idml INPUT.epub NEW_OUTPUT_DIRECTORY` or the reverse route. All four artifacts are SHA-256 bound. Structured metadata, grouped citations, effective language, native hyperlink behavior, layout, native schema validation, canonical OMI and actual Studio adapter conformance remain unverified. Aggregate coverage remains incomplete.

### 13.46 Restricted DOCX/ODT contributor-name exchange

The offline runner `scripts/run-exchange-office-contributor-bibliography-roundtrip.py` extends the shared-field fixture of section 13.44 without changing that earlier profile. The Word bibliography source uses the native Author container with Author, Editor and Translator role groups, NameList/Person records with Last, First and Middle fields, and a single Corporate author where applicable, following the [Open XML bibliography schema metadata](https://github.com/dotnet/Open-XML-SDK/blob/main/data/schemas/schemas_openxmlformats_org_officeDocument_2006_bibliography.json). The restricted model preserves role order, person order, exact family, given and middle name boundaries and institutional-author identity. Corporate editors/translators, mixed corporate and personal author lists, unknown roles and unsupported name fields are rejected, not approximated.

ODF bibliography marks retain a deterministic literal author and, where present, editor projection. A separate experimental OMI contributor XML part named `omi-bibliography-contributors.xml`, explicitly declared in the ODF manifest, retains the structured records by source identifier, including translators. It is not a native ODF contributor data model. Import requires the sidecar, reconciles every repeated author/editor projection, and rejects missing, conflicting, orphaned or undeclared context. It never parses literal names to guess their components. Native application retention of the extra part after editing and resaving is not established.

Run `python3 scripts/run-exchange-office-contributor-bibliography-roundtrip.py docx odt INPUT.docx NEW_OUTPUT_DIRECTORY` or the reverse. Thirteen checks per comparison leg include role order, contributor kind and name components independently of literal text. Six regression groups cover independent native fixtures, component boundaries with unchanged visible names, missing or inconsistent context, role changes, restricted roles and unknown markup. Four artifact digests bind the reference evidence. Grouped citations, uncited sources, native schema and field-refresh validation, general ODF interoperability and Studio integration remain open; coverage is incomplete.

### 13.47 Restricted DOCX/ODT grouped citation exchange

The offline runner `scripts/run-exchange-office-grouped-citation-roundtrip.py` builds on section 13.46 while preserving its existing profile. Word simple CITATION fields contain an ordered primary tag and repeated `\m` switches, as documented in [MS-OI29500 §17.16.5.8](https://learn.microsoft.com/en-us/openspecs/office_standards/ms-oi29500/70651763-1bd2-4fa2-ae94-420b4a980998). Each occurrence retains an ordered list of one to sixteen distinct local targets, the owning paragraph, Unicode code-point offset and exact cached group label. Equal-offset occurrences and repeated targets across groups remain distinct. The expanded target inventory is bounded at 256 and the earlier first-citation record ordering and cited-only restrictions remain.

ODF uses one bibliography mark per target. The first mark retains the complete cached group label; secondary marks have empty cached text. A separate experimental, manifest-declared `omi-bibliography-citation-groups.xml` records occurrence ordinal, owner, offset and ordered target identifiers. The contributor context part from section 13.46 remains required. The profile does not invent a label partition or use an invisible delimiter to infer groups. The internal single-target projection uses a synthetic nonempty label for secondary calls only during verification; it is not emitted into target packages. Unknown switches, malformed contexts, inconsistent target inventories, nonempty secondary cached labels, unresolved or duplicate targets and unsupported structures are rejected. The projection is reconciled with previous contributor and body observations; full native structures are checked by exact reconstruction.

Run `python3 scripts/run-exchange-office-grouped-citation-roundtrip.py docx odt INPUT.docx NEW_OUTPUT_DIRECTORY` or the reverse. Six regression groups cover independent native fixtures, group boundaries even when the expanded projection is equal, ordering, invalid switches, missing or contradictory context and resource limits. Sixteen checks per comparison leg and four artifact digests bind the reference evidence. Word/LibreOffice field refresh and preservation of empty secondary cached labels or custom parts after editing are not established. Per-source locators, prefixes, suffixes, uncited records, native schema validation and Studio adapters remain open. Aggregate coverage remains incomplete.

### 13.48 Restricted EPUB/IDML structured bibliography metadata exchange

The offline runner `scripts/run-exchange-publication-structured-bibliography-roundtrip.py` extends the hyperlink fixture of section 13.45 without changing its prior profile. It reuses the structured contributor and publication field validation of section 13.40. Each entry retains its original visible text and local identifier separately from the publication type, declared record language, ordered personal or institutional authors, editors and translators, title, container title, publication year, publisher, location, volume, issue, page endpoints and verbatim DOI/ISBN/ISSN strings where applicable. Uncited records remain in order.

EPUB stores a canonical JSON record in an experimental `data-omi-bibliography` attribute on the bibliography list item. IDML stores that same record in the destination's Properties/Label/KeyValuePair with key `omi.bibliography.record.v1`, using the [IDML story schema](https://github.com/metanorma/idml/blob/main/reference-docs/schemas/package/Stories/Story.rnc). Both representations are profile conventions, not a standardized native bibliography model. Each record includes its identifier, profile and digest of the original visible bibliography text; the digest detects stale text binding but does not authenticate metadata. No names or fields are inferred from the visible text. Duplicate JSON members, unknown fields, missing or misbound records, mismatched text digests, unsupported structures and extra parts are rejected.

Run `python3 scripts/run-exchange-publication-structured-bibliography-roundtrip.py epub idml INPUT.epub NEW_OUTPUT_DIRECTORY` or the reverse. Fifteen checks per leg include four new metadata comparisons and retain four indeterminate native-semantics checks. Six regression groups cover independent native fixtures, metadata changes with unchanged display, missing or stale context, malformed metadata, uncited records and unsupported package contents. Four SHA-256 artifact digests bind the evidence. Native reader/InDesign retention after editing, structured bibliography processing in native applications, grouped citations, identifier validity and resolution, layout, native schema conformance and Studio adapters remain open. Aggregate coverage remains incomplete.

### 13.49 Restricted EPUB/IDML grouped scientific citation exchange

The offline runner `scripts/run-exchange-publication-grouped-citation-roundtrip.py` extends the structured bibliography metadata fixture of section 13.48. Each citation occurrence has an ordered array of one to sixteen distinct local bibliography targets, its owning body story, Unicode code-point offset and exact visible label. Separate occurrences at the same offset, repeated targets across groups and uncited records remain distinct. The combined target count is bounded at 256 and the occurrence count at 128.

EPUB stores a canonical JSON group record in the experimental `data-omi-citation-group` attribute on the primary bibliography anchor. IDML stores the same record in the HyperlinkTextSource Properties/Label/KeyValuePair with key `omi.citation.group.v1`. Every occurrence, including single-target calls, requires its own context. The record binds occurrence ordinal, owner, offset, target order and visible label digest to the native primary hyperlink. Secondary targets are retained as metadata only; they are not independently navigable hyperlinks. The original label is not partitioned or regenerated. The digest detects a stale label binding, not metadata authenticity. Unknown structures, duplicate or unresolved targets, missing context, inconsistent ordinal/anchor/primary/label bindings and extra label properties are rejected.

Run `python3 scripts/run-exchange-publication-grouped-citation-roundtrip.py epub idml INPUT.epub NEW_OUTPUT_DIRECTORY` or the reverse. Eighteen checks per comparison leg include fourteen selected comparisons and four indeterminate native-semantics checks; group target order and occurrence boundaries are compared separately from primary links. Six regression groups cover independent native fixtures, secondary target reordering and group changes with identical primary projections, stale or missing bindings, malformed metadata, uncited records and limits. Four artifact digests bind the evidence. Native multi-target navigation, application retention after editing, citation locators and affixes, style rendering, full native validation, canonical OMI and Studio integration remain open; coverage is incomplete.

### 13.50 Offline CSL note-style rendering reference

The isolated reference processor of section 13.43 additionally supports independent CSL note styles with a separately provided, explicit note context. The bundled unmodified Chicago Manual of Style 18th edition notes-and-bibliography style is pinned by upstream blob identifier and retains its CC BY-SA 3.0 attribution. The original three bridge artifacts remain unchanged and continue to pass the exact reconstruction verifier. A separate bounded `notes.json` contains profile `urn:omi:profile:reference-csl-note-context:0.1.0`, SHA-256 contextDigest and citationsDigest of the original bridge files, and ordered notes records with citationID and positive integer noteIndex (maximum 1000000). Every citation occurrence must be covered exactly once in document order; repeated note indexes and gaps are permitted, decreasing indexes, unknown fields, duplicate JSON members and mismatched bindings are rejected.

The engine receives explicit noteIndex in each cloned citation object and in the preceding-citation transaction list. Prior output updates remain applied. Full and subsequent citations, immediate repetition and grouped notes are evaluated by the style processor rather than synthesized or inferred from cached labels. Output retains each occurrence's original label, anchor and noteIndex, with the note context artifact digest and distinct note-rendering profile. Note mode requires a note-class style, while the existing in-text mode still rejects note styles. This is a document-order reference profile, not a generator of note markers, note placement, note numbering or native note import. Arbitrary per-item locators and affixes remain outside its scope.

Run `node scripts/csl-reference/render.mjs BRIDGE_DIRECTORY chicago-notes-bibliography en-US NEW_OUTPUT_DIRECTORY --notes PATH_TO_NOTES_JSON`; the existing optional --include-uncited flag remains available. Four added regression groups cover the actual Chicago style, independent position-sensitive style output and note-index gaps/repetition, malformed or stale context and exclusive CLI output. The bounded XML parser and offline restrictions remain in force. Full CSL validation, native application integration and general Chicago conformity remain unverified.

### 13.51 Explicit CSL citation-item locators and affixes

The offline rendering reference accepts an optional separate `citation-options.json` with profile `urn:omi:profile:reference-csl-citation-options:0.1.0`, SHA-256 itemsDigest, contextDigest and citationsDigest of the original bridge artifacts, and an ordered citations array. Each citation row has citationID and an ordered items array; each item contains id and options (possibly empty). Every occurrence and target must match the verified bridge inventory exactly. The supported options are the CSL citation-item fields locator, label, prefix and suffix, as specified by the [CSL citation input schema](https://github.com/citation-style-language/schema/blob/master/schemas/input/csl-citation.json). A locator and explicit label are required together. Supported labels are book, chapter, column, figure, folio, issue, line, note, page, paragraph, part, section, table, verse and volume. The profile does not infer a locator from the bibliographic page range or parse the cached citation label. Archival references can be retained as literal section locators or plain-text affixes; there is no native archival hierarchy or standardized archival label asserted.

The verifier rejects stale digests, incomplete or reordered inventories, duplicate JSON members, unknown keys, invalid locator pairs, control characters, angle-bracket markup and oversized values. Locator text is bounded to 256 characters, affixes to 512 characters and the context to 512 KiB. Affix whitespace is retained. The renderer passes only validated fields to citeproc-js, with the original note-index context when provided, and retains exact citation-item values and original labels in the output. The three bridge files remain unchanged, and legacy rendering without the options file retains its profile and behavior. Rendering is style-dependent; verbatim preservation of input values does not imply a style prints all of them. The digest bindings are not authentication.

Run `node scripts/csl-reference/render.mjs BRIDGE_DIRECTORY apa en-US NEW_OUTPUT_DIRECTORY --citation-options PATH_TO_OPTIONS_JSON`; note styles additionally require `--notes PATH_TO_NOTES_JSON`. Six new regression groups cover ordered groups, page ranges, folios, archival literals, affixes, actual APA and Chicago styles, invalid contexts, unchanged CLI artifacts and empty inventories. Native DOCX/ODT/EPUB/IDML option mapping, author-only/suppress-author options, complete locator vocabulary, general CSL validation, layout and Studio integration remain open.

### 13.52 Restricted Zotero and legacy Mendeley DOCX citation inventory

The read-only offline runner `scripts/observe-exchange-docx-citation-managers.py` recognizes Zotero's [ADDIN ZOTERO_ITEM CSL_CITATION field](https://www.zotero.org/support/kb/word_field_codes) and the legacy Mendeley-compatible ADDIN CSL_CITATION representation documented by the [legacy Mendeley plugin](https://github.com/Mendeley/mendeley-legacy-desktop-openoffice-plugin/blob/master/src/MendeleyDesktopAPI.py). The generic legacy field marker is a compatibility indicator, not proof of producer identity. The current [Mendeley Cite content-control representation](https://www.elsevier.support/mendeley/answer/how-do-i-remove-the-mendeley-code-from-a-document-in-mendeley-cite) is explicitly not imported by this profile.

Simple Word fields and paragraph-local complex begin/instruction/separate/result/end fields are scanned in native occurrence order, including split instruction and cached-result runs. The supported scope is direct body paragraphs and conventional internally related footnote/endnote parts, with part, note ID, paragraph ordinal, optional native paragraph ID and Unicode code-point offsets in text excluding recognized citation labels. These coordinates are observational, not globally stable identifiers or calculated note numbers. Unsupported blocks, rich paragraphs and content controls are reported as unassessed. Nested, malformed and unclosed fields in scanned paragraphs fail closed. Other recognized field structures retain their visible cached text without interpreting their instructions.

The bounded JSON payload is retained as inert evidence, preserving per-item IDs, embedded itemData, URI strings, locator/affix values, groups and unknown manager-specific properties without executing fields or resolving external links. Each occurrence and each candidate item has its own ordinal. Missing embedded item data and conflicting copies for the same manager-scoped typed ID are diagnosed; no cross-manager merging or automatic CSL normalization is performed. Duplicate JSON members, invalid item identities, malformed field instructions, oversized payloads, unsafe archives and unsafe XML are rejected. The original source digest, instruction digests and candidate item-data digests accompany the evidence; they do not establish authenticity. Output can contain confidential embedded library data and must be treated as manuscript data.

Run `python3 scripts/observe-exchange-docx-citation-managers.py INPUT.docx NEW_INVENTORY.json`. Six regression groups cover independent native simple and complex fields, mixed manager data, note location and internal relationships, conflicting or missing data, malformed fields, unsupported content controls, limits and exclusive output. Input bytes are never modified. No active-field export, ODT plugin-mark import, modern Mendeley Cite metadata import, live manager integration, full CSL schema validation, general native conformance or Studio adapter is claimed. Aggregate coverage is incomplete.

### 13.53 Restricted citation-manager normalization into the CSL bridge

The offline runner `scripts/run-exchange-docx-citation-manager-normalization.py` consumes the source DOCX through the inventory of section 13.52. It creates a bounded reference bibliography model compatible with section 13.42 and a per-item options context compatible with section 13.51. Supported records are CSL book, article-journal and chapter, including editor-only books as collections under the earlier model constraints. Ordered personal and institutional contributors, explicit record language, publication year, common publication fields, simple ASCII page endpoints, and DOI/ISBN/ISSN strings are mapped. The original source inventory is retained separately, including raw manager-specific JSON. The caller must explicitly supply the paragraph language and may separately supply a fallback for records with no language field. No language, missing date, name components or locator is inferred.

Exact repeated embedded copies are reused only when manager, typed source ID, ordered URI inventory and embedded data are identical. Generated local record and paragraph IDs are not persistent library identities. Conflicting copies, missing embedded data, duplicate group targets, unsupported fields, options, richer Word content and note locations block creation of a complete bridge. Valid records remain available as candidates in the report; no partially renderable citation collection is silently exported. Note IDs are not used as note numbers, and body citations are the only renderable scope of this profile. Unknown manager options and opaque extensions are retained in the inventory rather than applied. No external identifier lookup, active field execution or native field export occurs.

Run `python3 scripts/run-exchange-docx-citation-manager-normalization.py INPUT.docx NEW_OUTPUT_DIRECTORY PARAGRAPH_LANGUAGE [RECORD_LANGUAGE_FALLBACK]`. A ready result contains model.json, the original three bridge artifacts, citation-options.json, inventory.json and report.json. The existing bridge reconstruction and options verifier must accept the artifacts before they are emitted. A blocked result returns a nonzero exit status and writes only the inventory and report; input bytes are unchanged. Six regression groups cover independent native source fields, exact bridge reconstruction, explicit language fallback, conflicting/missing or unsupported data, option checks, typed identities, URI scope, duplicate groups and exclusive output. Aggregate coverage remains incomplete: native note order and import, ODT plugin marks, modern Mendeley Cite, broader CSL record types, schema validation, actual rendering of these imported fixtures and Studio integration remain open.

### 13.54 Restricted Zotero ODT reference marks and bookmark normalization

The offline runner `scripts/run-exchange-odt-zotero-normalization.py` recognizes the current Zotero LibreOffice integration's paired reference marks whose names contain `ZOTERO_ITEM CSL_CITATION` JSON and a ten-character RND suffix, and paired bookmarks named `ZOTERO_BREF_` plus twelve alphanumeric characters. The latter resolve to exact, consecutive numbered user-defined string properties in meta.xml, each at most 255 UTF-16 code units, following the upstream [ReferenceMark](https://github.com/zotero/zotero-libreoffice-integration/blob/master/build/source/org/zotero/integration/ooo/comp/ReferenceMark.java), [Bookmark](https://github.com/zotero/zotero-libreoffice-integration/blob/master/build/source/org/zotero/integration/ooo/comp/Bookmark.java) and [Properties](https://github.com/zotero/zotero-libreoffice-integration/blob/master/build/source/org/zotero/integration/ooo/comp/Properties.java) storage conventions. No fallback to a shortened bookmark name or legacy mark prefix is attempted. Missing, duplicate, nonconsecutive or malformed chunks and mismatched or nested ranges are rejected; unused property groups block bridge output. The original source is unchanged.

Direct body paragraphs with simple text spans, explicit spaces and supported paired marks are observed with Unicode offsets excluding cached citation labels. Note paragraphs are inventoried separately, but note placement and numbering are not inferred. Unsupported blocks and non-Zotero marks block a complete bridge. The shared normalization from section 13.53 verifies structured records and citation options before emitting the same bridge artifacts. Six regression groups cover both independently specified storage forms, repeated groups, Unicode offsets, broken ranges, malformed property chunks, orphan properties, note inventories and conflicting records. Run `python3 scripts/run-exchange-odt-zotero-normalization.py INPUT.odt NEW_OUTPUT_DIRECTORY PARAGRAPH_LANGUAGE [RECORD_LANGUAGE_FALLBACK]`. Native application behavior, active Zotero export, legacy storage variants, note ordering, general ODF/CSL conformance, Mendeley ODT and Studio adapters remain open. Coverage is incomplete.

### 13.55 Restricted Mendeley Cite v3 DOCX content-control inventory and normalization

The offline runner `scripts/run-exchange-docx-mendeley-cite-normalization.py` recognizes the observed `MENDELEY_CITATION_v3_` Base64 JSON tag in Word structured document tags, distinct from legacy ADDIN fields. The representation is described by independent [BiblioJSON format observations](https://github.com/fiduswriter/BiblioJSON/blob/main/CITATIONS_IN_DOCS.md) and [Mendeley Cite conversion research](https://github.com/rustam-bioinfo/mendeley-cite-to-desktop); [Elsevier support](https://www.elsevier.support/mendeley/answer/how-do-i-remove-the-mendeley-code-from-a-document-in-mendeley-cite) confirms content controls, but does not publish this JSON as a stable interoperability contract. No third-party implementation code is included. Strict Base64, bounded inert JSON, typed identities and original visible label/anchor inventory are validated. The optional conventional word/webextensions/webextension1.xml MENDELEY_CITATIONS property is inspected without activating the add-in; the exact decoded tag inventory must agree with the document controls. This is corroboration of observed storage, not general OPC webextension relationship validation.

The shared normalization of section 13.53 accepts only supported inline body controls. Inactive false v3 flags, empty affixes, and an explicitly inactive manual-override record whose citeproc text agrees with the visible label may be removed only in a rendering copy. The original complete payload remains in inventory.json. Active or unrecognized options, conflicting records, unsupported bibliographic fields and full dates, unsupported controls or note locations, and cached bibliography controls block bridge output. Block citation controls with a single paragraph are inventoried separately without inferring placement; the cached bibliography is observed as text, not parsed into references. No additional references are inferred from the webextension or bibliography text. Unknown versions are not interpreted.

Run `python3 scripts/run-exchange-docx-mendeley-cite-normalization.py INPUT.docx NEW_OUTPUT_DIRECTORY PARAGRAPH_LANGUAGE [RECORD_LANGUAGE_FALLBACK]`. Six regression groups cover hand-authored v3 fixtures, exact bridge reconstruction, inactive and active flags, malformed tags, optional metadata agreement, block controls and bibliography evidence, and conflicting records. Coverage remains incomplete: real Mendeley-generated corpus and application validation, native note order, general rich content, full CSL records, active export and Studio integration remain open.

### 13.56 Restricted legacy Mendeley ODT citation marks and bookmark normalization

The offline runner `scripts/run-exchange-odt-mendeley-normalization.py` reuses the bounded ODT range scanner from section 13.54 with a separate legacy Mendeley-compatible identity. The archived upstream [Mendeley OpenOffice plugin](https://github.com/Mendeley/mendeley-legacy-desktop-openoffice-plugin) documents the ADDIN CSL_CITATION code in src/MendeleyDesktopAPI.py, reference-mark RND suffix and numbered document properties in external/zoteroLib.vb, and Mendeley_Bookmark naming in src/mendeleyMain.vb. Supported forms are paired reference marks with a ten-alphanumeric-character RND suffix and ADDIN CSL_CITATION or CSL_CITATION JSON, a bounded earlier Mendeley Citation/Edited Citation prefix with embedded JSON, independently observed bare CSL_CITATION reference marks, and exact Mendeley_Bookmark_ plus ten-alphanumeric-character bookmarks resolved through consecutive meta.xml property chunks. The generic CSL marker is a compatibility indicator, not proof of producer identity. The earlier bookmark scanner's 255 UTF-16 code-unit bound is used as a restricted profile; other historical variants are not inferred.

The original payload, cached label, typed source identity, target order and offsets are retained. The shared normalization may remove only the explicitly recognized cache-only mendeley object from a rendering copy when all three string fields (formattedCitation, plainTextFormattedCitation, previouslyFormattedCitation) exactly equal the cached visible label. Opaque extensions, differing cached values and explicit Edited Citation prefixes block bridge output; original data is retained. Other managers' marks are not misclassified. Bibliography sections, notes, unsupported blocks and orphan property groups block full bridge generation. No active field export, manual override processing, mixed-manager normalization, automatic note order or library synchronization is claimed.

Run `python3 scripts/run-exchange-odt-mendeley-normalization.py INPUT.odt NEW_OUTPUT_DIRECTORY PARAGRAPH_LANGUAGE [RECORD_LANGUAGE_FALLBACK]`. Six regression groups cover both independently specified storage forms, repeated group identity, cache-only and opaque extensions, malformed marks and chunks, other-manager separation, bibliography and note blockers. Existing Zotero ODT behavior is retained. Native historical application fixtures, wider CSL fields, general ODF conformance and Studio integration remain open; coverage is incomplete.

### 13.57 Restricted UTF-8 BibTeX bibliography record exchange

The offline runner `scripts/run-exchange-bibtex-records.py` imports and exports a bounded standalone bibliographic database using the structured records of section 13.40. The classic [BibTeXing field and entry conventions](https://www.openoffice.org/bibliographic/btxdoc.html) underpin article, book and incollection mapping to journal, book/collection and chapter. An editor-only book maps to collection under the existing record constraints. The profile preserves record order and keys, explicit comma-separated family/given names and brace-protected institutional names, ordered author/editor/translator roles, title, journal/booktitle, year, publisher, address, volume, number and simple page endpoints. DOI, ISBN, ISSN, language and translator are extension fields rather than a claim that classic bibliography styles render them. The input may explicitly supply a fallback BCP-47-like language for missing language fields; no language is inferred. Export always emits the declared language.

The restricted UTF-8 parser accepts braced entries and braced or quoted values, plus bare four-digit years. Names require explicit Family, Given form or a brace-protected institutional literal; suffixes, ambiguous unstructured names and TeX case-protection groups are not guessed. Macros, string/preamble directives, concatenation, crossref inheritance, unknown fields, duplicate field names or case-folded keys, unsafe literal characters and unsupported page lists fail closed. No TeX engine is invoked. Export re-imports its result and requires exact semantic equality. The CLI writes a record database, canonical .bib file and digest-bound evidence without modifying the input. The record validator uses an internal placeholder paragraph only for validation; no document text or citation anchors are invented or exported.

Run `python3 scripts/run-exchange-bibtex-records.py import INPUT.bib NEW_OUTPUT_DIRECTORY [LANGUAGE_FALLBACK]` or `python3 scripts/run-exchange-bibtex-records.py export RECORDS.json NEW_OUTPUT_DIRECTORY`. Six regression groups cover independently authored native input, four publication types, record order, languages, contributor structure, identifiers and leading-zero pages, unsupported expressions, duplicate names/keys, limits and exclusive output. Five selected comparisons and three indeterminate checks remain separate. Full BibTeX and BibLaTeX syntax, RIS, TeX rendering, native application interoperability and Studio integration remain open; coverage is incomplete.

### 13.58 Restricted UTF-8 BibLaTeX extended bibliography record exchange

The offline runner `scripts/run-exchange-biblatex-records.py` reuses the bounded lexical parser of section 13.57 with an isolated type/field allowlist. The upstream [BibLaTeX data model](https://github.com/plk/biblatex/blob/dev/tex/latex/biblatex/blx-dm.def) defines article, book, collection, incollection, proceedings, inproceedings, thesis, report and online entry types, and fields such as journaltitle, location, date, urldate, institution, language and langid. The experimental extended record projection preserves nine distinct types, ordered contributors, titles and subtitles, publication and event dates at year/month/day precision, access dates, institution, genre, edition, series, event title and venue, page endpoints, identifiers and inert HTTP(S) URL values. Exact journal/journaltitle and address/location aliases are accepted but ambiguous dual declarations are rejected. Only one literal value is supported for list-valued language, publisher, location and institution. The languageLabel and localizationId are intentionally distinct; neither is silently interpreted as a BCP 47 tag. No missing date or author is inferred.

The expanded record envelope is not the previous canonical reference subset. An optional internal core_projection function accepts an explicitly supplied language tag and only records whose type and fields can be mapped without dropping extended fields; a year-only date may map to the earlier year value. Full dates, language/localization metadata and other extended fields block that projection. The original BibTeX parser remains restricted to its own profile. Both profiles reject unsupported expressions, macros, inheritance, malformed or duplicate fields, and ambiguous names. No Biber or TeX execution or URL resolution occurs. Export re-imports the produced database and requires exact semantic equality.

Run `python3 scripts/run-exchange-biblatex-records.py import INPUT.bib NEW_OUTPUT_DIRECTORY` or `python3 scripts/run-exchange-biblatex-records.py export RECORDS.json NEW_OUTPUT_DIRECTORY`. Six regression groups cover independent native fixtures for nine types, aliases, optional core projection, date validity and precision, separate language/localization metadata, URL restrictions, unsupported syntax, legacy parser isolation and exclusive output. Four selected comparisons and four indeterminate checks remain separate. Full BibLaTeX/Biber semantics, broader name and list grammar, native application conformance, RIS and Studio integration remain open; coverage is incomplete.

### 13.59 Restricted UTF-8 RIS bibliography record exchange

The offline runner `scripts/run-exchange-ris-records.py` imports and exports a bounded standalone RIS record database using the extended experimental record envelope of section 13.58. The [ResearchSoft RIS tagged-output description](https://www.knime.com/sites/default/files/direct_export_ris_documentation_0.pdf) and [Zotero RIS translator field observations](https://github.com/zotero/translators/blob/master/RIS.js) inform the type-dependent mapping; this is not a universal mapping for every RIS producer. Supported types are JOUR, BOOK, EDBOOK, CHAP, CPAPER, THES, RPRT and ELEC. Editor-only BOOK maps to collection; ambiguous CONF is not interpreted. CPAPER uses the explicit Zotero-compatible C3 proceedings-title, T2 event-title and C1 place conventions. SN is type-dependent (ISSN, ISBN or report number). SP/EP are accepted for article/chapter/conference-paper only, not a book page count. AU/A1 are author aliases; ED, selected A2 or A3 are type-dependent editor conventions, and A4 is supported as translator outside conference-paper. Each name uses explicit Family, Given or a trailing comma for an institutional literal. Ambiguous names, duplicate alias declarations and unrepresented contributor roles are rejected.

Records require exact TY and ER boundaries and two-character tag lines. Missing IDs receive deterministic collision-avoiding local IDs, recorded with the source identity (null when absent) in the evidence; these are not global library identifiers. Explicit dates accept a bounded ISO or slash-separated year/month/day syntax, with compatible PY/DA redundancy and exclusive DA/Y1 aliases; conflicting dates, seasons and date ranges are not guessed. LA preserves a literal language label, not a guessed language tag. Unsupported tags, attachments, multiline continuations, malformed data and unmapped extended fields block the exchange. No external URI or attachment resolution occurs. Export re-imports its result and requires exact semantic equality. The same supported record envelope can be passed to the BibLaTeX reference serializer without silently dropping fields.

Run `python3 scripts/run-exchange-ris-records.py import INPUT.ris NEW_OUTPUT_DIRECTORY` or `python3 scripts/run-exchange-ris-records.py export RECORDS.json NEW_OUTPUT_DIRECTORY`. Six regression groups cover independent native fixtures for eight types, compatible BibLaTeX exchange, deterministic local identities, type-specific aliases, date precision and conflicts, malformed or unsupported data, encoding and exclusive output. Four selected comparisons and four indeterminate checks remain separate. Broader producer-specific tags, full RIS name/date syntax, native application validation, canonical OMI compatibility and Studio adapters remain open; coverage is incomplete.

### 13.60 Offline scoped scholarly identifiers and related-resource evidence

The offline runner `scripts/run-exchange-bibliography-identifiers.py` accepts the extended record database from sections 13.58–13.59 and an explicit digest-bound context (profile `urn:omi:profile:bibliography-identifier-context:0.1.0`, recordsDigest, ordered identifiers and relations arrays). Each identifier specifies recordId, scope, scheme and original value. The publication, edition and container scopes distinguish identifiers of a publication from its edition or enclosing serial/book. Person and organization identifiers bind to a one-based contributorOrdinal and the contributor's declared kind. An affiliation identifier additionally requires the explicit affiliationName of a personal contributor; it is an assertion, not a verified employment relationship. Original inputs remain unchanged. Output preserves each source value, normalized identifier, optional resolver URI, local validation method and resolution status not-checked.

The profile uses restricted DOI and ARK syntax and the public [DOI Handbook](https://www.doi.org/doi-handbook/html/), [ARK specification](https://arks-org.github.io/arkspec/draft-kunze-ark.html), [ISBN Agency](https://www.isbn-international.org/content/what-isbn/10), [ISSN checksum description](https://loc.gov/issn/basics/basics-checkdigit.html), [ORCID structure](https://support.orcid.org/hc/en-us/articles/360006897674-Structure-of-the-ORCID-Identifier) and [ROR identifier pattern](https://ror.readme.io/docs/identifier). ISBN-10 is checked and converted to its 978 ISBN-13 equivalent; ISBN-13 and ISSN use their check digits, ORCID and ISNI use MOD 11-2, ROR uses Crockford base32 and MOD 97-10. No identifier registration ranges, authority assignment or ownership are verified. DOI case normalization is restricted to ASCII; non-profile DOI characters, encoded values and ARK variants outside the simple supported syntax are rejected, not repaired. No network resolution occurs. Scalar DOI/ISBN/ISSN fields require matching explicit scoped bindings (chapter/conference-paper ISBN is container; journal ISSN is container). Duplicate normalized identifiers within the same scope/owner are rejected. Shared publication/edition identifiers across distinct records trigger review evidence without automatic record merging.

Relations use explicit recordId, relation and external scoped identifier target. A restricted subset of the [DataCite relation vocabulary](https://datacite-metadata-schema.readthedocs.io/en/4.7/properties/relatedidentifier/) includes citation, part/whole, version, supplement, derivation and identity relationships. Duplicate and self-target relations are rejected; inverse links, identity equivalences and graph transitivity are not inferred. No actual DataCite export or relation truth is asserted. Run `python3 scripts/run-exchange-bibliography-identifiers.py RECORDS.json IDENTIFIER_CONTEXT.json NEW_OUTPUT_DIRECTORY`. Six regression groups cover explicit bindings, checksum examples, scope errors, duplicate aliases, cross-record conflicts, relation validation, source digest and exclusive output. General identifier coverage, MTMT-specific identifiers, registry lookup, native format mapping, canonical OMI integration and Studio remain open.

### 13.61 Explicit multilingual bibliography evidence and display selection

The offline runner `scripts/run-exchange-bibliography-languages.py` accepts the extended record database from sections 13.58–13.59 with an explicit context (profile `urn:omi:profile:bibliography-language-context:0.1.0`, recordsDigest, ordered records, selections and translationLinks arrays). Each context record binds the exact recordId, explicit workLanguage, primary language inventory and ordered variants to the unchanged database. The primary inventory covers each present title, subtitle, journal and containerTitle field and each one-based contributorOrdinal. A contributor-name variant preserves the original kind and complete family/given pair or institutional literal. The work language is separate from the language of titles or names and from the original languageLabel and localizationId fields. The restricted [BCP 47](https://www.rfc-editor.org/rfc/rfc5646) shape supports two- or three-letter language, optional script and region, with conventional casing; registry membership, aliases and the full tag grammar are not validated.

Variants have distinct local IDs, owner, role (parallel, translation or transliteration), explicit language and value. The restricted parallel/translation profile requires a different primary language; transliteration requires the same language with explicit different scripts and a supplied scheme label. No translation, transliteration, script detection or scheme verification is performed. Duplicate semantic variants, ambiguous owner references and mismatched name kinds fail closed. Display selections refer explicitly to recordId and variantId, at most one variant per owner; all unselected owners retain primary values. The output display selection is not a rewritten bibliographic record and does not change the work language, contributor identities or identifier bindings. No implicit locale preference or fallback is applied.

A translated publication remains its own record. An explicit translationLinks entry references the originalRecordId of a separate local record, with a different work language; the evidence exposes the original title and its language from that record. Self-links, missing records, multiple originals and cycles are rejected. No link is inferred from matching title variants or identifiers; relationship truth is not verified. Both original inputs remain byte-for-byte unchanged and the output carries digest bindings. Run `python3 scripts/run-exchange-bibliography-languages.py RECORDS.json LANGUAGE_CONTEXT.json NEW_OUTPUT_DIRECTORY`. Six regression groups cover explicit Cyrillic/Latin name and title variants, independent language metadata, selection and fallback behavior, malformed/duplicate identities, separate translation links, cycles, source integrity and exclusive output. Native multilingual JATS, CSL, BibLaTeX and RIS mapping, complete BCP 47 validation, canonical OMI integration and Studio remain open. Coverage is incomplete.

### 13.62 Integrated document reference model and component projections

The offline runner `scripts/run-exchange-integrated-document.py` introduces a bounded informative integration envelope (profile `urn:omi:profile:reference-integrated-document:0.1.0`). It has one ordered paragraphs array using the existing restricted paragraph identity/language/text shape, a notes array using the formatted multi-paragraph note model (including footnote/endnote class and inline mark runs), a structured bibliography array and a grouped citations array from section 13.41. All existing component validators remain in force. A callOrder array contains one-based `{kind,index}` references to every note and citation occurrence exactly once, in paragraph/Unicode code-point offset order; equal-offset cross-kind order is explicitly supplied, not inferred. Each component's own occurrence order is retained. The model rejects overlapping paragraph/bibliography/native-prefixed note identities, unresolved targets and invalid component data. Both notes and bibliography must be present in this initial profile; citations may be empty within the existing validator.

The runner projects the shared body and separate note/bibliography components without changing their existing schemas. A canonical component-context.json binds both component JSON artifacts and the integrated model by SHA-256, with the explicit cross-kind order. Reconstruction requires exact shared body equality, a complete ordered occurrence inventory, matching digests and canonical component re-projection. Digests provide consistency evidence, not authenticity. A changed context or component is not silently reconciled. The same canonical integrated model is reconstructed from the component artifacts.

Four native component probes (formatted notes and grouped structured bibliography, separately in JATS and HTML) reuse the previous encode/decode and independent observation functions and compare each against its explicit component model. The probe artifacts are separate documents, not a combined native document; their equality does not prove cross-kind anchor order or full-document interoperability. Run `python3 scripts/run-exchange-integrated-document.py MODEL.json NEW_OUTPUT_DIRECTORY`. Six regression groups cover exact reconstruction and probe observations, equal-offset mixed order, occurrence inventory, identity collisions, component validation, changed digests and shared body, duplicate JSON and exclusive output. The original source is unchanged. Coverage remains incomplete: combined native conversion, notes containing citations, tables, media, styles, cross-references, equations, revision data, integration with the canonical OMI schemas, native-standard validation and Studio adapters remain open. No existing normative requirements or profile versions change.

### 13.63 Combined JATS/HTML body, formatted notes and structured grouped citations

The offline runner `scripts/run-exchange-integrated-web-roundtrip.py` applies the integrated reference envelope from section 13.62 to actual combined JATS and HTML reference fixtures. The existing note and grouped bibliography serializers supply native definitions and calls. The shared body is assembled in the explicit mixed occurrence order, including equal-offset calls; JATS carries fn-group and ref-list under back, HTML carries note asides and the bibliography section. The previously defined note-class markers and HTML secondary-target metadata conventions remain in force. Notes retain direct inline marks and paragraph boundaries, including empty paragraphs. Bibliography records retain structured contributor roles and fields, grouped target order and uncited records.

Decoding splits the original native document into two exact restricted component projections, removing only the other kind of call label while retaining its body-text tail, and derives mixed occurrence order directly from original native elements. It reconciles the shared body and re-encodes the entire native structure for strict structural comparison, rejecting extra unsupported constructs. Independent component observers validate note and bibliography semantics; the unchanged original native reference and body observers also reconcile mixed link order, record lexical inventory and visible body text. HTML secondary group targets remain metadata-only, unlike native JATS multi-target references. Both directions and the return leg are tested, with five selected comparison groups and SHA-256 artifact evidence. The overall result remains indeterminate and coverage incomplete.

Run `python3 scripts/run-exchange-integrated-web-roundtrip.py SOURCE_FORMAT TARGET_FORMAT INPUT NEW_OUTPUT_DIRECTORY` for jats/html or html/jats. Six regression groups cover separately authored combined native fixtures, exact mixed occurrence order, marks and group mutations, invalid targets, unsupported structures, identity collisions, label rules and exclusive output. Citations within notes, tables, media, other inline content, general document metadata, DOCX/ODT and EPUB/IDML combined adapters, canonical OMI integration, native standard validation and Studio remain open. No existing profile or normative requirement changes.

## 14. Security, privacy and integrity considerations

**REQ-IO-031:** Processors MUST bound resource consumption, reject unsafe archive paths and active payload execution, and MUST NOT fetch remote resources or dereference external entities without an explicit allowlist and authorization.

**REQ-IO-032:** Import/export processing MUST apply the invoking principal's authorization and confidentiality policy before emitting review, identity, credentials, private annotations or unlicensed external assets.

Content digests and provenance are evidence of bytes and transformations, not proof of copyright, authenticity or scholarly correctness. Temporary files, logs and retained originals require defined access and retention policies.

## 15. Accessibility considerations

**REQ-IO-033:** A mapping profile MUST document accessibility-relevant transformations (heading roles, alternative text, table headers, language marks, logical reading order and note navigation); material regressions MUST be reportable.

## 16. Internationalisation considerations

**REQ-IO-034:** Processors MUST preserve Unicode text and represent language/script metadata according to the applicable semantic model; unsupported RTL, vertical-script, bidi or hyphenation semantics MUST be declared rather than silently lost. Diagnostics SHOULD be localizable while preserving machine-readable codes.

## 17. Examples (informative)

A *conceptual* loss-aware export result, not a published JSON schema or a conformance fixture:

~~~json
{
  "model": "OMI-SPEC-340",
  "specVersion": "0.1.0",
  "operation": "export",
  "source": {"format": "omi-manuscript", "version": "0.3.0", "digest": "sha256:example"},
  "target": {"format": "docx"},
  "mapping": {"id": "example:docx-semantic", "version": "0.1.0"},
  "status": "completed-with-loss",
  "coverage": "complete",
  "lossEvents": [{
    "code": "TARGET_NO_EDITABLE_REVISION_HISTORY",
    "severity": "warning",
    "disposition": "omitted",
    "sourceLocator": "revisionHistory",
    "feature": "portable-revision-history",
    "reason": "selected profile excludes historical graph"
  }]
}
~~~

The example values are illustrative; `sha256:example` is not an actual digest. The bounded review schema in section 13.1 is not this conceptual example's wire format. The project has not approved a canonical wire schema or conformance suite for OMI-SPEC-340.

## 18. Normative references

- [OMI-SPEC-100 — Document Model](https://openmanuscript.org/docs/specifications/document-model/)
- [OMI-SPEC-140 — Metadata Model](https://openmanuscript.org/docs/specifications/metadata-model/)
- [OMI-SPEC-180 — Validation Model](https://openmanuscript.org/docs/specifications/validation-model/)
- [OMI-SPEC-220 — Bibliographic Record Model](https://openmanuscript.org/docs/specifications/bibliographic-record-model/)
- [OMI-SPEC-320 — File Format](https://openmanuscript.org/docs/specifications/file-format/)
- [OMI Specification Registry](https://openmanuscript.org/docs/governance/specification-registry/)
- BCP 14 (RFC 2119 and RFC 8174), normative-keyword interpretation

## 19. Informative references

- [OMI-SPEC-240 — Rendering and Publication Profile Model](https://openmanuscript.org/docs/specifications/rendering-publication-profile-model/)
- [OMI-SPEC-330 — Container Architecture](https://openmanuscript.org/docs/specifications/container-architecture/)
- [OMI-SPEC-350 — Capability and Conformance Model](https://openmanuscript.org/docs/specifications/capability-conformance-model/)
- [Roadmap to OMI 1.0](https://openmanuscript.org/docs/governance/roadmap-to-omi-1.0/)

## 20. Implementation status

Studio has DOCX import and several export paths; these do not by themselves demonstrate compliance with this draft. Draft 0.2.0 proposes a bounded report review schema and consistency validator; Draft 0.3.0 adds a six-format construct catalog, bounded semantic snapshot schema and comparator with synthetic tests. Draft 0.4.0 consolidates the merged informative native DOCX/ODT/JATS body, reference, table/media, grid, nested hierarchy and style-declaration review tools (sections 13.3–13.8). Draft 0.5.0 incorporates the merged informative evidence in sections 13.9–13.39 (PRs #233–#271): six-format native observations and projections, bounded loss and validation checks, restricted bidirectional conversions, multi-paragraph and formatted notes, mixed note classes, the ten-case note corpus, and plain and structured JATS/HTML bibliographies. The final stacked head passed 291 native exchange tests. Draft 0.6.0 incorporates the merged informative bibliography and citation evidence in sections 13.40–13.61 (PRs #273–#295): structured contributors and grouped citations across JATS/HTML, DOCX/ODT and EPUB/IDML; CSL bridge, in-text and note-style rendering and per-item options; restricted Zotero and Mendeley document inventory/normalization; BibTeX, BibLaTeX and RIS record exchange; scoped scholarly identifier and relation evidence; and explicit multilingual variants and translation links. The final consolidated #295 head passed 406 native exchange tests and 17 CSL reference rendering tests. These are bounded reference profiles and evidence, not canonical model integration, complete format validation, native application interoperability or Studio conformance. The earlier evidence remains historical. The existing schema and profile identifiers and all 34 normative requirement identifiers remain unchanged. Canonical mapping/report schemas, approved format-specific mappings and conformance suites, production conversion, complete native validation, Studio integration and independent evidence remain open. Refer to the [implementation matrix](https://openmanuscript.org/docs/governance/implementation-status-matrix/) for the evidence boundary.

## 21. Unresolved issues

1. Canonical mapping-profile and transformation-report JSON Schema, diagnostic code registry and schema-version negotiation.
2. Minimum invariant sets for Core Semantic Exchange, Preservation Round Trip and Publication Projection.
3. Format-specific mappings and corpus ownership (DOCX, ODT, JATS, HTML, EPUB, IDML, bibliography/metadata exchanges).
4. Public privacy-safe fixture licenses, conformance runner and independent verifier.
5. Normative minimum retention rules for original files, protected media and source provenance.

## 22. Change history

| Version | Date | Change |
|---|---|---|
| 0.6.0 | 2026-12-01 | Consolidated informative bibliography and citation reference profiles, CSL processing, citation-manager inventory and normalization, BibTeX/BibLaTeX/RIS, identifiers and multilingual evidence (PRs #273–#295; sections 13.40–13.61). No normative requirement, existing schema/profile identifier or lifecycle change. |
| 0.5.0 | 2026-11-30 | Consolidated informative six-format reference exchange, loss/validation evidence, formatted and mixed notes, unified note corpus and structured bibliography (PRs #233–#271; sections 13.9–13.39). No normative requirement, existing schema/profile identifier or lifecycle change. |
| 0.4.0 | 2026-11-30 | Consolidated merged native-format observation and bounded topology/style review evidence (PRs #227–#232); no change to the normative requirement set, existing schema identifiers or lifecycle. |
| 0.3.0 | 2026-11-29 | Proposed six-format mapping catalog and bounded semantic snapshot comparison; no lifecycle promotion. |
| 0.2.0 | 2026-11-29 | Bounded exchange review schema, report consistency rules and synthetic regression tests; all 34 requirement identifiers retained. |
| 0.1.0 | 2026-10-31 | First canonical Draft: transformation semantics, mapping profiles, loss/provenance reporting and round-trip rules. |

## 23. Acknowledgements

Prepared for review by the Open Manuscript Initiative community; no independent conformance certification is implied.
