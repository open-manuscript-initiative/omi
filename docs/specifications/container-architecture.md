---
id: container-architecture
title: OMI-SPEC-330 — Container Architecture
sidebar_label: Container Architecture
sidebar_position: 21
description: Defines the portable package layout for OMI manuscripts and their associated resources.
---

# OMI-SPEC-330 — Container Architecture

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-330` |
| Version | `0.2.0` |
| Status | Draft |
| Normative language | English |
| Last updated | 2026-11-29 |
| Replaces | 0.1.0 Draft |
| Depends on | OMI-SPEC-320 |
| Profile | `urn:omi:profile:container-archive-review:0.1.0` (unapproved) |

**Legacy identifier:** `OMI-SPEC-012`

## Normative requirements

BCP 14 capitalized terms apply. The earlier layout below is informative.

**REQ-CTR-001:** Container version, logical manuscript version and serialization profile MUST remain distinct.

**REQ-CTR-002:** An unsupported declared profile MUST NOT silently become editable or overwritable.

**REQ-CTR-003:** Every payload MUST have a unique manifest path, logical role, media type, size and integrity evidence.

**REQ-CTR-004:** Paths MUST be relative and portable; traversal, absolute paths, device names and file/directory conflicts MUST be rejected.

**REQ-CTR-005:** Ambiguous duplicate paths MUST be rejected under the declared case and Unicode policy.

**REQ-CTR-006:** Readers MUST enforce byte, entry, expansion and processing limits before materialization.

**REQ-CTR-007:** Local and central archive headers MUST agree; truncated or overlapping records MUST NOT be accepted.

**REQ-CTR-008:** Links, devices and executable archive entries MUST NOT be materialized as ordinary manuscript resources.

**REQ-CTR-009:** Cryptographic checksums MUST bind exact bytes; CRC alone MUST NOT imply cryptographic fixity.

**REQ-CTR-010:** Checksum coverage MUST be explicit, without circular self-digests; missing or unlisted payloads MUST be reported.

**REQ-CTR-011:** Declared media type MUST NOT establish content safety or authenticity.

**REQ-CTR-012:** The principal manuscript MUST bind the declared identity and logical format version.

**REQ-CTR-013:** Packaged asset identities MUST resolve uniquely; external resources MUST NOT be fetched by default.

**REQ-CTR-014:** Externalized parts MUST reassemble without changing logical identities, order or completeness.

**REQ-CTR-015:** Existing historical states and digest subjects MUST NOT be silently rewritten.

**REQ-CTR-016:** Unknown opaque resources MUST be preserved or loss reported; inspection MUST NOT activate code.

**REQ-CTR-017:** Extraction MUST be separately authorized and confined against link traversal, races and unsafe overwrites.

**REQ-CTR-018:** Checksum consistency, signature verification and signer trust MUST remain distinct.

**REQ-CTR-019:** Public packaging MUST apply explicit disclosure policy; private package validity MUST NOT grant publication permission.

**REQ-CTR-020:** Review MUST be deterministic, non-mutating and bounded; incomplete inspection MUST NOT imply full conformance.

## Bounded archive byte review profile

The independent review profile is a deliberately restricted ZIP32 STORE subset, not a replacement for the Studio asset-previews profile. The Python standard-library reference reader `scripts/container-archive-review.py` inspects exact bytes without extraction or network access. Limits: 16 MiB archive, 256 members, 8 MiB per member, 256 KiB manifest and 2 MiB document. The accepted subset has a single disk, no extra fields, comments, encryption, descriptors, ZIP64, appended or prepended bytes, gaps or overlaps. Only ordinary non-executable files and flags zero or UTF-8 are supported. Local and central metadata must agree; CRC32 is recomputed.

Paths are ASCII, 1–240 characters, up to 16 slash-separated segments of at most 64 characters; letters, digits, underscore, hyphen and interior dots only. DOS device names, case-insensitive collisions and file/directory conflicts are prohibited. Unicode paths are outside this review subset, not prohibited throughout OMI.

The exact member set is META-INF/manifest.json plus its declared entries. The manifest declares profile, containerVersion (0.1.0 of this separate profile), manuscriptFormatVersion (0.2.0 or 0.3.0), manuscriptId and entries with path, role, mediaType, size, sha256 and assetId only for asset entries. Roles are mimetype, manuscript, asset, opaque. Manifest self-digest is excluded; all payload hashes and sizes are recomputed. META-INF/mimetype contains exactly the provisional media type application/vnd.openmanuscript.omi+zip. The sole logical document is manuscript/document.json; assets are under media/ and opaque payloads under extensions/. Strict UTF-8 JSON rejects duplicate decoded keys, nonfinite constants, BOM and unpaired surrogates. The reader checks logical envelope, identity, exact schema URI and one-to-one asset inventory with matching declared media type and optional size/SHA-256; URI-bearing assets are outside the profile. It does not validate the full manuscript schema or inspect MIME content. No payload is returned or written.

A valid-within-scope result is limited to these byte and relationship checks. Unsupported features fail closed; unknown profile is quarantined; resource exhaustion is indeterminate. The existing Studio golden archive, wire schemas and historical digest semantics remain unchanged. Broader ZIP features, Unicode paths, externalized history reassembly, signature trust, actual extraction, content safety, full semantics and independent interoperability require separate evidence.

## Purpose

The Container Architecture defines the portable package structure used to exchange and preserve an OMI manuscript together with its metadata, history, annotations, citations, assets, profiles, and extensions.

The container complements the [File Format](https://openmanuscript.org/docs/specifications/file-format/): OMI-SPEC-320 defines the logical manuscript representation, while this specification defines how the related files are assembled into one package.

## Choosing between `.omi` and `.omi.json`

For ordinary saving, sharing, transfer, or backup of a complete manuscript, use the `.omi` package. It is designed to keep the manuscript together with associated resources such as media assets, metadata, history, profiles, and package integrity information. For most users, one `.omi` file is sufficient; exporting both formats is not a normal production requirement.

Use `.omi.json` when a workflow specifically needs the logical manuscript as directly readable JSON, such as inspection, automation, or a software integration. It is not the ZIP container and does not necessarily include related media files. If you are unsure which format to choose, use `.omi`.

---

## Recommended Container Layout

The following directory structure is the current recommended layout. It remains provisional while this specification is in Draft status.

```text
paper.omi
├── META-INF/
│   ├── manifest.json
│   ├── mimetype
│   ├── checksums.json
│   └── signatures.json
├── manuscript/
│   ├── document.json
│   ├── metadata.json
│   ├── history.json
│   └── review.json
├── annotations.json
├── citations.json
├── anchors.json
├── provenance.json
├── media/
│   ├── images/
│   ├── figures/
│   ├── assets/
│   └── datasets/
├── profiles/
└── plugins/
```

---

## Package Principles

An OMI container should be:

- self-describing;
- platform independent;
- inspectable with standard archive tools;
- suitable for validation;
- safe for long-term preservation;
- capable of preserving unknown extensions;
- independent of one editor or publishing system.

---

## `META-INF`

The `META-INF` directory contains package-level control information.

### `manifest.json`

The manifest identifies package members, their media types, logical roles, versions, and optional dependencies.

### `mimetype`

The `mimetype` file identifies the package media type. Its exact value and placement requirements will be fixed before Review Candidate status.

### `checksums.json`

Checksums allow implementations to detect accidental modification or corruption.

### `signatures.json`

Digital signatures are optional in the Draft architecture. A future integrity profile will define signature algorithms, canonicalization, trust, and verification requirements.

---

## Manuscript Components

The `manuscript` directory stores the principal structured representations:

- `document.json` — manuscript structure and content;
- `metadata.json` — descriptive, administrative, and preservation metadata;
- `history.json` — version and change history;
- `review.json` — review objects included in the package.

A publication or preservation profile may restrict which components are permitted or required.

---

## Relationship Files

The package may store relationship collections separately:

- `annotations.json`;
- `citations.json`;
- `anchors.json`;
- `provenance.json`.

Separating these collections supports independent processing while preserving stable identifiers between them.

---

## Media and Assets

Binary and externally authored resources belong under `media`.

Implementations must prevent unsafe paths, executable-content confusion, archive traversal, and uncontrolled remote-resource resolution.

Every packaged asset should be referenced by a manifest entry and checksum.

---

## Profiles and Plugins

The `profiles` directory may contain declared publication, discipline, validation, or preservation profiles.

The `plugins` directory may preserve extension data required to interpret plugin-defined objects. Packaging extension data does not imply that every consumer must execute plugin code.

A conforming preservation processor should retain unknown extension resources when it can do so safely.

---

## Compression and Serialization

The physical archive format, compression method, entry ordering, filename encoding, and canonical byte representation will be defined before this specification reaches Implementation Candidate.

A container must not depend on operating-system-specific path syntax.

---

## Validation

Container validation should include:

- required control files;
- manifest completeness;
- unique and safe paths;
- checksum integrity;
- declared media types;
- referenced-file existence;
- identifier consistency;
- unsupported or unknown extensions;
- maximum resource and expansion limits.

---

## Security Considerations

Implementations must treat containers as untrusted input.

Processors should defend against:

- path traversal;
- archive bombs;
- duplicate or ambiguous paths;
- malicious active content;
- unsafe symbolic links;
- misleading media types;
- signature spoofing;
- unbounded decompression or parsing.

Opening a container must not automatically execute packaged code.

---

## Non-normative Studio implementation profile — 2026-11-01

Proposed implementation: [Studio #816](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/816), pending merge/CI. The Studio Draft writer declares `serializationProfile: urn:omi:studio:container:asset-previews:1` in `META-INF/manifest.json`. This is a bounded **Studio implementation profile**, not promotion of OMI-SPEC-330 or a new canonical file-format generation. The container remains `0.1.0-alpha.1`; absent profile is the existing experimental reader path. Unknown explicitly declared profiles must not become silently editable/overwritable packages.

The profile uses STORE ZIP, manifested paths, raw-byte SHA-256 and the existing separate 0.3 Draft core-snapshot document/history parts. It recursively resolves current asset-backed image references in embedded section and block trees, verifies retained as well as referenced binary assets, and replaces current-document preview `src` with an empty string. Missing/corrupt payloads prohibit a purported complete export. Duplicate, case/NFC-ambiguous, traversal, drive-root and control-character paths are invalid.

**Historical snapshot states are preserved exactly**, including legacy image previews, identifiers, events and existing digest declarations. The earlier proposal to strip all historical previews is superseded: the existing `omi-manuscript-state-json-v1` implementation did not exclude previews within embedded section children. Removing those bytes can change old digest/signature subjects. Never repair this by silently changing v1 canonicalization or overwriting an existing digest. A future history normalization needs an explicitly versioned, evidence-preserving contract. Current output quotas remain; preserving history may keep redundant preview bytes in the history part.

The [shared synthetic golden fixture](/examples/studio-container-profile-v1/golden.json) is copied byte-for-byte to Studio `tests/fixtures/container-profile-v1.json`. Frozen archive SHA-256: `e27470ca7de4c5e0c02f8b2f3942ebb8bfe1db207e5156a2090097947ae45ee3`. Studio tests exercise the actual reader and historical state digests; OMI uses Python's independent ZIP/CRC/SHA-256 processing for this fixture. This is cross-repository package evidence, not complete independent semantic conformance or schema freeze.

## Change history

- **0.2.0** — Added 20 requirements and restricted archive-byte review; Studio profile unchanged.
- **0.1.0** — Migrated from provisional `OMI-SPEC-012` to canonical `OMI-SPEC-330`; repaired the malformed Markdown structure and expanded the initial package requirements.

---

## Summary

The OMI Container Architecture packages a semantic manuscript and its related resources into a portable, inspectable, and preservable unit.

It defines organization and integrity at the package level while leaving manuscript semantics to the OMI File Format and related model specifications.
