---
id: research-project-model
title: OMI-SPEC-360 — Research Project Model
sidebar_label: OMI-SPEC-360 — Research Project Model
description: Draft model for portable, provider-neutral research projects and their versioned module resources.
keywords:
  - Open Manuscript Initiative
  - OMI-SPEC-360
  - research project
  - project resource
  - research module
---

# OMI-SPEC-360 — Research Project Model

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-360` |
| Title | Research Project Model |
| Version | `0.3.0` |
| Status | Draft |
| Document type | Normative draft; examples and implementation notes informative |
| Normative language | English |
| Editors | OMI maintainers |
| Last updated | 2026-12-20 |
| Replaces | None |
| Replaced by | None |
| Depends on | OMI-SPEC-120, OMI-SPEC-140, OMI-SPEC-160, OMI-SPEC-180, OMI-SPEC-320, OMI-SPEC-330 |
| Used by | Studio genealogy/network and mechanics inline adapters (partial) |
| Schemas | [Draft envelope schema](https://openmanuscript.org/schemas/research-project-0.1.schema.json) |
| Profiles | Research Project Core (proposed) |
| Implementation status | Bounded inline JSON, project-scoped caches, linked-file review and experimental local publication projections. See section 20 for scope and limits. |
| Issue tracker | OMI specification issues |

## 1. Abstract

OMI-SPEC-360 defines an implementation-independent model for research projects
that own versioned research-module data and may reference one or more manuscripts,
datasets, sources, and publication outputs. A project is a portable scholarly
object whose lifetime is independent of any one editor, account, server, or
cloud-storage provider.

The specification separates project semantics from storage transport. A project
package describes its identity, resources, schema versions, provenance, and
integrity metadata. A user or institution chooses where its bytes are stored.
Provider credentials, device-specific paths, and service-specific object IDs are
not project content.

This Draft does not define a database service, a mandatory central server, a
provider OAuth protocol, a collaboration protocol, a publication website, or a
particular research-module schema. Those are separate implementations or
specifications.

## 2. Status of this document

This is a proposed **Draft 0.3.0**. Its data model and requirements may change
incompatibly.

**REQ-PRJ-001:** Implementations claiming support MUST identify the exact version
or immutable repository revision. Draft publication does not establish Stable
status, complete conformance, or production readiness.

## 3. Conformance

This Draft identifies the following implementation roles:

- **Project producer** creates or updates a project package.
- **Project consumer** opens, displays, searches, or edits a project.
- **Resource producer/consumer** writes or interprets a module-specific resource.
- **Storage adapter** reads and writes package bytes at a user-selected location.
- **Publication projector** produces a deliberate audience-specific output from
  selected project resources.

**REQ-PRJ-002:** Roles MAY be combined. A conformance claim MUST identify the exact specification
version, supported resource types, import/export and migration behavior, package
limits, integrity checks, and known loss conditions. Studio feature parity alone
does not establish conformance.

## 4. Scope

This specification defines project identity, portable project metadata,
versioned project resources, resource ownership, provenance, package integrity,
processing behavior, migration boundaries, and publication projection
principles.

It does not define manuscript semantics (OMI-SPEC-100/320), identity or access
grants (OMI-SPEC-150/190), a cloud provider's API, a database schema, or module
domain semantics such as genealogy, laboratory experiments, or corpus
annotations. A project can reference manuscripts without absorbing or rewriting
their document state.

## 5. Terminology

| Term | Meaning |
|---|---|
| **Research project** | Portable root object that groups project metadata and versioned resources for a scholarly activity. |
| **Project resource** | Versioned byte or structured-data member owned by a project, such as a module dataset or source asset. |
| **Resource type** | Stable namespaced identifier declaring the semantic model used by a resource. |
| **Resource version** | Version of the resource's own schema, independent from the project package version. |
| **Storage location** | External location selected to hold project-package bytes. It is not a project identity or semantic authority. |
| **Location binding** | Local or account-scoped mapping from a project ID to a provider/object location; it may be absent from portable exchange. |
| **Publication projection** | Explicit subset and transformation of project data prepared for a target audience or publication. |

## 6. Design principles

1. **Project-owned data:** modules contribute data to a research project, not to
   a Studio user account or an application-global workspace.
2. **Portability:** the project and its resources remain interpretable when
   opened by another conforming application or stored with another provider.
3. **Provider neutrality:** storage providers store and return project bytes;
   they do not define project identifiers, module schemas, or semantic updates.
4. **Explicit authority:** a resource's owning project and schema version are
   identifiable; an application cache is never the sole durable authority when
   a durable location has been configured.
5. **Integrity and conflict visibility:** consumers verify package checksums and
   do not silently replace a newer remote revision with a stale write.
6. **No implicit publication:** private project resources are not public merely
   because a provider can create a public link or a web projection exists.
7. **No implicit manuscript mutation:** project resources are not copied into a
   manuscript unless a separate reviewed, typed contribution operation is
   explicitly confirmed.

## 7. Model overview

A research project has a stable project ID, descriptive metadata, timestamps, a
project-format version, and an ordered manifest of resources. Each resource has
a stable resource ID, a namespaced resource type, an independent schema
identifier/version, a media type, a relative package path or inline JSON value,
and integrity metadata. Resources MAY include module data, source files,
derived indexes, or publication snapshots.

**REQ-PRJ-003:** The package is the portable semantic unit. A selected cloud service, removable
drive, local folder, or institutional repository is a storage location for that
package. A Studio-specific location binding MAY remember how to find the
package, but MUST NOT be required to interpret it.

## 8. Data model

### 8.1 Project envelope

**REQ-PRJ-004:** A project envelope MUST identify:

- `format`: the fixed value `omi-research-project`;
- `version`: the project envelope version;
- `projectId`: a stable, globally unique identifier;
- `title`: a human-readable project title;
- `createdAt` and `updatedAt`: valid timestamps;
- `resources`: a nonempty collection of project-resource descriptors.

The envelope MAY include description, language, keywords, contributors,
references to OMI manuscripts, project-level provenance, declared profiles,
version history, and namespaced extensions.

### 8.2 Resource descriptor

**REQ-PRJ-005:** Each resource descriptor MUST identify a unique `resourceId`, a namespaced
`resourceType`, a resource `schemaVersion`, a media type, and exactly one of an
`inline` JSON value or a safe relative `path`. A path MUST NOT be absolute,
contain a parent-directory segment, or resolve outside the package root.

**REQ-PRJ-006:** Resource IDs MUST be unique within the project. The Draft envelope schema bounds a single package to 1,000 resource descriptors; consumers MUST publish any narrower supported subset.

**REQ-PRJ-007:** Each external package member MUST declare its byte size and SHA-256 digest.
Importers MUST verify the digest and size before exposing the resource as
validated project data. Unknown resource types MUST be preserved as opaque data
or reported as unsupported; they MUST NOT be deleted or reinterpreted during an
unrelated edit.

### 8.3 Module resources

**REQ-PRJ-008:** A module resource is identified by a stable namespaced module ID and its own
schema version. The module name shown in a user interface is descriptive and
MUST NOT be used as the stable identifier. One project MAY contain resources
from multiple modules and multiple instances of one resource type.

**REQ-PRJ-009:** Module resource versions are independent of the project envelope, OMI manuscript
format version, container version, and application release version. A consumer
that cannot interpret a resource MUST preserve it losslessly unless the user
explicitly removes it.

## 9. Processing model

### 9.1 Opening and saving

**REQ-PRJ-010:** A consumer MUST validate the project envelope before presenting its resources as
editable. A successful save to a configured durable location MUST be confirmed
by the storage adapter, including the written byte size and digest or equivalent
provider revision evidence. Local cache writes MUST NOT be reported as remote
provider saves.

**REQ-PRJ-011:** An application MAY cache resources for responsiveness or offline recovery. The
cache MUST be scoped to the project ID and MUST be rebuildable from the portable
project package. A cache MUST NOT silently become a competing project authority.

### 9.2 Storage adapters and data transfer

**REQ-PRJ-012:** Storage adapters operate on package bytes and opaque location bindings. They
MUST NOT place project payloads in a mandatory central OMI service. An
implementation that claims direct-transfer behavior MUST send project payload
bytes between the client and selected storage provider without relaying them
through the application server. A control service MAY authorize access or
negotiate a short-lived transfer operation without receiving the payload.

**REQ-PRJ-013:** When a storage provider or platform cannot support the declared direct transfer
path, the application MUST disclose the limitation and preserve the existing
project. It MUST NOT silently substitute a server-side payload relay.

### 9.3 Conflicting updates

**REQ-PRJ-014:** A writer SHOULD bind an update to the last observed provider revision, ETag,
version token, or content digest. If the provider reports that the stored object
changed since it was read, the writer MUST surface a conflict and preserve both
the local and remote candidates. Last-write-wins replacement MUST NOT be the
implicit conflict policy.

### 9.4 Editing a selected inline resource

**REQ-PRJ-025:** A consumer editing one inline resource in place MUST resolve the
selected project ID and resource ID together and check the resource type, media
type and resource schema version against the proposed operation before editing.
An absent, ambiguous or unsupported target MUST stop the edit. A title, array
index, case name or last active module MUST NOT substitute for this identity.

**REQ-PRJ-026:** For an in-place payload edit the producer MUST preserve the
project identity, creation timestamp, target descriptor metadata and all other
resources, including opaque extensions. Only the selected inline payload and
the project modification time may change. The modification time MUST NOT
precede creation or move backwards. If preservation is impossible, the producer
MUST refuse the edit and retain the original. Copying, migrating or explicitly
removing a resource is a different operation.

**REQ-PRJ-027:** A consumer with an active project selector MUST verify that the
loaded project matches the selected identity within the current account and
workspace, where applicable. A missing, unreadable or mismatched entry MUST
produce a recovery indication without silently opening a different project.
A new selection MUST NOT become active before the corresponding validated
project has been stored successfully. A single imported case MUST NOT be
reported as a complete project restore.

## 10. Validation and error handling

**REQ-PRJ-015:** Validators SHOULD distinguish malformed envelopes, unsupported project
versions, unknown resource types, unsafe paths, invalid resource schemas,
checksum mismatches, oversized resources, and stale writes. Validation failure
MUST NOT cause an importer to silently discard the original project or an
unknown resource.

**REQ-PRJ-016:** Implementations SHOULD publish finite configurable limits for total package
size, member size, resource count, nesting depth, and compression ratio. Archive
extractors MUST reject traversal, duplicate or ambiguous paths, symbolic links,
and resource declarations that escape the package manifest.

### 10.1 Reference integrity review

The Node.js reference function `reviewResearchProject(envelopeBytes, members)` in
`scripts/review-research-project.mjs` accepts UTF-8 envelope bytes and a map from
exact package paths to already isolated byte arrays. It applies the 0.1.0 envelope
schema, checks resource IDs and compares the declared byte size and SHA-256 of
each supplied referenced member (REQ-PRJ-004 through REQ-PRJ-007). Different
resources may reference the same bytes. Inline values and unknown module payloads
remain opaque. The inputs are read only.

Missing member bytes and unsupported versions yield `indeterminate`. A duplicate
ID, ambiguous path, or observed integrity mismatch yields `invalid`, including
when other members are unavailable. The review accepts up to 8 MiB of envelope
JSON, 64 levels of nesting, 1,000 supplied members and 64 MiB of member bytes
hashed. It uses the repository's bounded unique-member JSON parser. The result
`valid-within-scope` describes envelope and supplied-member integrity only.
Archive extraction, module semantics, storage receipts and project publication
need separate evidence.

## 11. Extensibility

**REQ-PRJ-017:** Project and resource extensions MUST use stable namespace identifiers. A
consumer MUST preserve unknown extensions during an unrelated edit, consistent
with the applicable file-format and container specifications. Extensions MUST
NOT redefine core project identity, resource ownership, integrity, or version
fields.

## 12. Versioning and compatibility

**REQ-PRJ-018:** Project-envelope versioning, resource-schema versioning, container versioning,
manuscript format versioning, and application releases are independent. A
producer MUST emit the project and each resource version it actually writes.
An importer MUST reject an unsupported major version for editing while retaining
the original bytes for recovery or read-only inspection.

**REQ-PRJ-019:** Migration MUST be explicit, versioned, and preserve the source package until the
converted project has been written and integrity-checked. A migration MUST
report resource-level conversions, omissions, and warnings.

## 13. Interoperability

**REQ-PRJ-020:** Implementations SHOULD provide an editable project package independent of
provider APIs. A project MAY reference standalone OMI manuscripts and other
portable formats without changing their contents. A user MAY copy the package
to another supported provider or local device without changing its project ID or
resource IDs.

## 14. Security, privacy, and integrity considerations

**REQ-PRJ-021:** Provider OAuth tokens, passwords, API keys, device paths, and temporary transfer
URLs MUST NOT be stored in portable project resources. Access to a project
resource MUST follow the authority of its selected storage location. Public
publication MUST require an explicit projection and review of included fields.

**REQ-PRJ-022:** Raw imports, private notes, participant data, credentials, and unpublished
manuscript text SHOULD be excluded from public projections by default. A public
projection MUST be an independently materialized output; it MUST NOT expose the
private project package or a credential-bearing provider URL.

## 15. Accessibility considerations

**REQ-PRJ-023:** User interfaces SHOULD communicate project identity, current storage location,
save status, offline state, conflict state, and publication visibility through
accessible text and non-color cues. Searchable project views SHOULD provide
keyboard operation and semantic labels.

## 16. Internationalisation considerations

**REQ-PRJ-024:** Stable project and resource identifiers MUST be language-neutral. Human-readable
metadata MAY carry language tags. Implementations SHOULD preserve original
language and text rather than replacing it with a translated label.

## 17. Examples

### 17.1 Project with a family graph resource

```json
{
  "format": "omi-research-project",
  "version": "0.1.0",
  "projectId": "urn:uuid:4d4e9c3b-2fd9-4f38-9f1d-23fe8f1268c1",
  "title": "Patronage in Sárospatak",
  "createdAt": "2026-11-14T00:00:00Z",
  "updatedAt": "2026-11-14T00:00:00Z",
  "resources": [
    {
      "resourceId": "urn:uuid:db7e0cc1-dbd4-48e2-97c4-2193877fcb85",
      "resourceType": "org.omi.genealogy",
      "schemaVersion": "omi-research-graph/1",
      "mediaType": "application/json",
      "path": "resources/org.omi.genealogy/graph.json",
      "sizeBytes": 18342,
      "sha256": "<64 lowercase hexadecimal characters>"
    }
  ]
}
```

The digest placeholder is explanatory; a conforming package MUST contain the
actual digest.

### 17.2 Editing one study in a mixed project

The [synthetic project](https://openmanuscript.org/examples/research-project/mechanics-1.json) contains
a six-metre beam, a graph and an unknown resource. For a payload-only edit,
select the mechanics descriptor by project and resource ID, change the load
from −12 to −9 kN and reopen the saved file. The graph and unknown resource
must survive. Selecting the same resource ID in a different project must fail.

Run `node --test tests/project-edit.test.mjs`. The experimental
`reviewInlineEdit` function compares two independently supplied JSON snapshots
against a trusted selection. It compares parsed values including array order,
allows object key reordering and uses the limits in section 10.1. It accepts only
UTC timestamps with a trailing Z and at most three fractional digits. Other
representations yield an indeterminate
result. This test checks
structural preservation only. It cannot verify numeric lexemes, solver accuracy,
the user’s authorization, a durable write or the contents of an external member.
A producer that needs byte fidelity must retain original bytes or refuse.
Envelope `0.1.0` and existing resource versions stay unchanged. Older consumers
can read the envelope but need new evidence to claim these edit guarantees.

## 18. Normative references

- OMI-SPEC-120 Scholarly Object Model.
- OMI-SPEC-140 Metadata Model.
- OMI-SPEC-160 Versioning and Change Model.
- OMI-SPEC-180 Validation Model.
- OMI-SPEC-320 File Format.
- OMI-SPEC-330 Container Architecture.

## 19. Informative references

- Studio architecture decision ADR-036, project-owned research data and direct
  cloud storage.
- Studio research-module implementation status and provider compatibility notes.

## 20. Implementation status

### 20.1 Graph adapter

The coordinated Studio repair writes the canonical `omi-research-project` /
`0.1.0` envelope and supports one inline `org.omi.genealogy` resource with
`schemaVersion: "omi-research-graph/1"`, plus opaque inline resources retained
without interpretation. It preserves unknown envelope and descriptor members,
resource IDs, project identity and `createdAt` across supported graph edits.
The independent [golden example](https://openmanuscript.org/examples/research-project/0.1.json) is shared
with Studio and checked against the canonical schema. Validators are generated
at build time and the exact canonical schema/fixture bytes are commit/checksum-pinned.

The supported single-JSON consumer rejects unresolved `path` members, ambiguous
or unsupported graph resources and unsupported envelope versions before changing
the active project. The original selected file remains available for recovery.
Limits are 64 MiB UTF-8 per file/output, 1,000 descriptors, JSON depth 64 and
1,000,000 values, in addition to graph node/edge/import quotas. This subset is
not full container, storage-adapter or publication conformance.

**Open as project** preserves the imported identity and all supported/opaque
inline resources. **Add to this project** copies only graph records into the
destination identity and leaves other source resources in the source file.
The distinction is previewed and confirmed. Existing project caches remain
separately keyed and opening/editing can be undone. The original legacy
user/workspace record is never overwritten during reading or first cache migration.
A local binding selects a project-ID-scoped cache; a serialized successful package
write precedes changing that binding. Cache status is local only.

Bare graph JSON and the released prototype `org.omi.research-project`, numeric
version `1`, are migration inputs, never canonical output. The prototype's
`id/schema/data` graph and `projectId/title` are converted at explicit acceptance;
exact prototype input is retained in the namespaced
`https://openmanuscript.org/extensions/research-project-migration/1` extension.
The original file is not overwritten. Oversized/unsupported conversions fail
without replacing the active project. Do not interpret the prototype as a second
version of this Draft's envelope.

A local cache write or download does not establish a provider save. Assess each
storage adapter separately against its transfer, conflict and receipt evidence.

### 20.2 Mechanics adapter

The [Studio adapter at 82d41af](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/82d41af73c1a926bbbe94c3a36a5c58d708e93eb/src/modules/mechanics/project.ts)
accepts at most 2 MiB of UTF-8 JSON, exactly one `org.omi.mechanics` resource
with schema version `1` and media type `application/json`, and no path-based
members. The [workspace model](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/82d41af73c1a926bbbe94c3a36a5c58d708e93eb/src/modules/mechanics/model.ts)
requires unique case IDs and a selected case. The adapter retains the legacy
workspace on migration and stores the project before updating its selector.
Its single-resource restriction is narrower than the general model. The adapter
selects by resource type within that subset. Explicit operation binding and
durable recovery across independent consumers still require separate testing.

The subsequent [Studio #1590](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c10baa761c27b2e071c4d84434080a1c42ae47e4)
repair distinguishes resource v1/classic cases from v2 strength cases, checks
explicit project/resource/type/media/version bindings and preserves unknown peers.
The 0.1.0 envelope stays unchanged. Provider transfer, archive and independent
acceptance remain separate.

### 20.3 Linked graph conflict review, checkpoints and receipts (2026-12-22)

This is an informative implementation checkpoint, not a normative amendment
to Draft 0.3.0. [Studio graph review](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/32a30d18417408a3cac2c57ccf9b9ddb329cbd90)
adapts the [reference graph review](https://github.com/open-manuscript-initiative/omi/tree/6755afe3e3d05e7460464925f5f95f7222405a6c/tests/project-graph)
for one supported inline genealogy resource. It compares a verified common
base with device and selected-file versions; independent changes can combine,
disputed values require review, and a complete proposal must pass validation
before explicit application. It rereads file revisions before writing and
does not silently infer ancestry. Incompatible identity, opaque-peer changes
or absent common base require explicit whole-copy resolution.

The separate [graph review checkpoint 0.1.0](/schemas/graph-review-checkpoint-0.1.schema.json)
is experimental auxiliary JSON, pinned in Studio at
[184e2fa](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/184e2fabcd19e827056f54133e0b6e4225ae5de5).
It carries comparison/conflict fingerprints, choice slots and undo/redo history
(4,096 conflicts, 1,024 retained actions, 512 KiB). It is private, not a
project resource, signature or authorization. Import requires the same three
snapshots and source mode; only explicitly chosen unchanged answers can be
transferred to a refreshed comparison. A separately saved earlier remote
snapshot contains the full private project. [Device autosave](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7e19e75b50d5bcc076a148707b4409e2f16fd052)
uses account/workspace, panel, exact comparison and mode scope, revision-checked
transactions, seven-day retention with cleanup on eligible review, and
explicit resume/delete. It is not automatically applied or a durable copy.

[Linked-file readback](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f87112317400b19bef849db7e5939ff01214552f)
issues a separate [experimental receipt](/schemas/linked-project-readback-0.1.schema.json)
only after an exact-byte write/readback match. The receipt includes selected-file
placement, size and digest; it can be checked against an independently retained
copy without restoring anything. A cache write or read-only open is not a
receipt. It cannot certify provider upload, durability, freshness or
authorship. The browser/native OS-file adapter has no atomic provider
compare-and-swap; independent live-provider acceptance remains open. Parsed
JSON semantics, not original formatting or arbitrary decimal lexemes, are
supported by Studio. [Proposed Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) requires
canonical, unambiguous linked reads/writes, rejects duplicate members and
unsafe/non-finite numbers, permits explicit unlink recovery and preserves
the manual legacy migration path. This tests parts of REQ-PRJ-010, 011, 014,
015, 019 and 025–027 only; it creates no new requirement or capability claim.

### 20.4 Reviewed public projection (2026-12-22)

The experimental [metadata](https://github.com/open-manuscript-initiative/omi/commit/996ffffa4cfd13101a9afa6a508d2f2f12ae63d0)
and [graph/result-table](https://github.com/open-manuscript-initiative/omi/commit/ff4a8cd2c453963557ce81a54cdeb7e7d1fcff8f)
reference reviewers compare exact private source, review decision and public
artifact bytes. [Studio #1601](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1729138333566a06146d439180ebd09cf0796353)
implements local previews and separate explicit approvals. The public
`omi-public-project-metadata` and `omi-public-project-resource` JSON forms
are experimental 0.1.0 outputs, not changes to the envelope or general
import formats. The private decisions use the respective
`urn:omi:profile:project-metadata-publication-review:0.1.0` and
`urn:omi:profile:project-resource-publication-review:0.1.0` identifiers.

Selection is empty initially. Metadata is limited to title, description,
language and keywords; graph selection includes explicit records/labels and
edges with selected endpoints using local projection IDs; result tables
contain selected headings, units and cells with numeric tokens preserved
within the supported subset. The mechanics source adds a temporary
`org.example.result-table` snapshot for review only, not a durable resource.
The exact source and output SHA-256, project/resource selection and public
audience are bound to approval. Changing the source or selection invalidates
approval. The full source and decision may be saved separately as **private**
review evidence after warning; they are excluded from public artifacts.
Existing full exports and manuscript contributions require their own decisions.

The reference check supports a limited subset of REQ-PRJ-021/022/025 and
does not verify a reviewer's identity, disclosure authority, anonymization,
scientific validity, live hosting or external publication. Free text and graph
topology may still identify people; URL/secret heuristics are not comprehensive.
An independent review must use the exact three byte arrays, not reconstruct
them from reformatted JSON. The reference profile's identifier bounds are
narrower in some Unicode cases than the envelope; Studio #1604 aligns them
for resource projection only. Searchable publication bundle, hosting/index,
authority and update/withdrawal workflow remain separate work. See the
[experimental review documentation](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-publication)
and [Studio workflow](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/research-publication.md).
No normative format or version change, independent conformance or Stable
claim follows from these informative observations.

## 21. Unresolved issues

- Archive/container-member profile and independent cross-implementation acceptance beyond the inline golden.
- Whether project history is inline, append-only, or represented by provider
  revisions.
- Portable representation and identity for project contributors and linked
  manuscripts.
- Direct transfer capability matrix for OneDrive, Dropbox, Nextcloud/WebDAV,
  and native synchronized folders.
- General/versioned merge operations beyond the bounded experimental graph review; atomic provider writes and independent concurrent-client acceptance.
- Publication manifest, static/searchable bundle, search index, access controls, and update/withdrawal workflow beyond experimental reviewed JSON projection.
- Size and security limits based on representative research projects.

## 22. Change history

| Version | Date | Change |
|---|---|---|
| 0.3.0 | 2026-12-20 | Added REQ-PRJ-025–027 for scoped payload edits, preservation and selector recovery. No envelope migration. |
| 0.2.0 | 2026-12-08 | Assigned permanent IDs to 24 existing requirement groups and added a reference envelope and member-integrity review. The exchange envelope remains 0.1.0. |
| 0.1.0 | 2026-11-14 | Initial Draft covering portable project identity, versioned module resources, provider-neutral storage, direct payload transfer, conflict visibility, and explicit publication projection. |

## 23. Acknowledgements

This Draft was initiated from the Open Manuscript Initiative's research-module
and portable-project architecture work.
