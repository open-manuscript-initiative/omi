---
id: platform-api
title: OMI-SPEC-310 — Platform API
sidebar_label: Platform API
sidebar_position: 19
---

# OMI-SPEC-310 — Platform API

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-310` |
| Title | Platform API |
| Version | `0.2.0` |
| Status | Draft |
| Document type | Normative Draft with bounded review profile |
| Normative language | English |
| Editors | OMI maintainers |
| Last updated | 2026-11-29 |
| Replaces | 0.1.0 Draft |
| Depends on | OMI-SPEC-100, OMI-SPEC-150, OMI-SPEC-190, OMI-SPEC-350 |
| Related | OMI-SPEC-160, OMI-SPEC-180, OMI-SPEC-300 |
| Schema | [Bounded API operation review schema](https://openmanuscript.org/schemas/omi-api-operation-0.1.schema.json) |
| Profile | `urn:omi:profile:api-operation-review:0.1.0` (unapproved review profile) |
| Implementation status | Historical observations partial; new profile adoption unverified |

**Legacy identifier:** `OMI-SPEC-010`

## Normative requirements

BCP 14 capitalized terms apply. These requirements govern the earlier informative examples. Client, authentication service, authorization authority, operation coordinator, event producer and consumer are distinct roles.

**REQ-API-001:** An API MUST declare its version, supported representations and capability limits; a transport protocol alone MUST NOT establish semantic compatibility.

**REQ-API-002:** Resource identifiers MUST remain opaque and stable within their declared authority; client-supplied identifiers MUST NOT establish ownership or access.

**REQ-API-003:** Authentication, authorization, semantic validation and operation execution MUST remain separate checks.

**REQ-API-004:** Every protected operation MUST bind the authenticated principal, tenant, workspace, authority, resource, action and current policy epoch; an API token or role alone MUST NOT grant all operations.

**REQ-API-005:** Read and search operations MUST enforce object-level access and audience projections, including pagination counts and error responses.

**REQ-API-006:** Mutations MUST bind an expected source revision or explicit creation precondition. An absent or stale precondition MUST NOT silently overwrite current work.

**REQ-API-007:** A service MUST re-evaluate revision and authorization preconditions atomically with commitment; a reference preflight decision MUST NOT substitute for enforcement.

**REQ-API-008:** A mutation MUST preserve semantic object identity and validate the intended changes. Unsupported fields MUST NOT be silently discarded.

**REQ-API-009:** Mutation failures MUST NOT partially commit an operation declared atomic; partial batch execution MUST be explicitly negotiated and reported per item.

**REQ-API-010:** An idempotency scope MUST identify authority, tenant, workspace, principal and operation identity. The request fingerprint MUST bind the API version, resource, action, expected revision and exact payload representation.

**REQ-API-011:** Reusing an operation identity with a different fingerprint MUST yield a conflict; a matching completed request MUST NOT execute again.

**REQ-API-012:** An in-progress or uncertain prior operation MUST NOT be automatically executed again. Retry and recovery behavior MUST be explicitly defined.

**REQ-API-013:** An idempotency lookup MUST NOT bypass current authorization or reveal another principal's stored response. Missing authoritative history MUST NOT imply that an operation is new.

**REQ-API-014:** Operation results MUST distinguish accepted, pending, committed, failed and indeterminate execution; transport acknowledgement MUST NOT imply semantic commitment.

**REQ-API-015:** Errors MUST expose stable machine-readable codes and appropriate transport status while avoiding confidential manuscript data, credentials and cross-tenant existence disclosure.

**REQ-API-016:** Event identity, event schema version, source authority, resource scope and committed revision MUST be explicit; an event MUST NOT be treated as authorization.

**REQ-API-017:** Webhook subscriptions and delivery MUST enforce current scope, audience policy, authenticated destination, integrity and replay protection; retry delivery MUST NOT imply a new domain event.

**REQ-API-018:** Webhook consumers MUST treat inbound payloads as untrusted, verify applicable authenticity and replay controls, and MUST NOT dereference arbitrary supplied URLs.

**REQ-API-019:** Synchronization MUST preserve revision and change identity, explicitly report conflicts and reject replay with revoked permissions.

**REQ-API-020:** Pagination, rate limits, request bounds and cancellation MUST be documented; incomplete search or validation MUST NOT be presented as exhaustive.

**REQ-API-021:** API version changes and compatibility MUST be explicitly negotiated; unsupported semantics or lossy conversion MUST be reported.

**REQ-API-022:** An executable review profile MUST be deterministic, bounded and non-mutating; missing trusted evidence MUST fail closed.

**REQ-API-023:** Successful review MUST NOT be represented as actual authentication, authorization enforcement, atomic commitment, delivery, or independent conformance.

## Processor and publication operation examples (informative)

[Studio's negotiated PDF processor](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/e18ddd5df85357dfc3abd415a973ddd99058500c/docs/architecture/pdf-compute-provider.md) is an implementation example, not a normative OMI endpoint. Negotiated request digests, selected processor and cancellation policy belong to the same job. A legacy peer without per-job verification is distinct from a current peer with checked bytes. A transport acceptance, cancellation request or timeout does not establish completion, deletion or a safe repeat. Keep the browser/coordinator authorization, processing outcome and native publication receipts separate. Institutional native execution in the referenced build is simulated, not evidence of a live institution's service.

## Bounded API operation review profile

The unapproved profile `urn:omi:profile:api-operation-review:0.1.0` is a synthetic request and operation-ledger review, not a live API contract or authorization token. Its [JSON Schema](https://openmanuscript.org/schemas/omi-api-operation-0.1.schema.json) and [local Node.js evaluator](https://openmanuscript.org/tools/api-operation-review-0.1.mjs) inspect read, create, update and delete requests. Callers MUST enforce a 2 MiB UTF-8 byte limit and validate the envelope before invocation. No HTTP requests, payload execution, credential handling or persistence occur.

The request binds authority, tenant, workspace, principal, policy epoch, API version, resource and action. Read has no mutation fields; create requires an explicit absent precondition, update/delete require an exact expected revision. Every mutation carries an operation ID, representation and declared SHA-256 payload digest. The fingerprint is SHA-256 of UTF-8 JSON serialization of the fixed tuple [authorityId, tenantId, workspaceId, principalId, apiVersion, resourceId, action, precondition kind, expectedRevision-or-null, representation, payloadDigest]. Policy epoch is checked separately against current trusted authorization and is deliberately excluded from the fingerprint so a newly authorized retry can recover its prior result. The profile does not hash actual request bytes or verify semantic payload validity.

The supplied ledger is a detached snapshot for exactly one authority/tenant/workspace/principal scope. Entries contain operation ID, fingerprint, state pending, committed, failed or uncertain, and a committed revision only for committed records. Duplicate operation IDs or scope mismatches invalidate the snapshot. Trusted context independently supplies current scope, API version, epoch, exact resource/action authorization decision, current resource state and SHA-256 binding of the ledger. This binding hashes the sorted tuples [operationId, fingerprint, state, committedRevision-or-null] together with the ledger scope. The caller must independently establish authoritative current ledger evidence and completeness for the applicable idempotency retention window; a self-declared complete ledger is insufficient. Outside that window, recovery and retention policy must be handled externally. A matching digest alone is not proof of durable history.

Decision order is structural consistency, trusted context, current authorization, exact ledger binding/completeness, then retry lookup and revision preconditions. A matching committed request returns replay only, with no response payload or actual revision value; pending/failed/uncertain entries return hold and require separate recovery policy. A mismatched fingerprint returns conflict. Replays do not require the original precondition to still match current resource state, but always require current authorization. A new mutation receives proceed-within-scope only when current resource state satisfies the requested precondition. A read requires current authorization and present resource state. All results are preflight decisions, never execution permissions. Missing evidence returns indeterminate; denial and conflict do not authorize execution. A service must atomically reserve the operation key, revalidate policy and revision, perform the semantic mutation, and record the outcome. This is not a proof of race-free commitment.

Bounds: 256 ledger entries, 256 UTF-16 units per string; closed schemas and exact identifiers. Diagnostics use stable codes, not request data, principal IDs or revision values. Real HTTP mapping, OpenAPI descriptions, batch execution, search/pagination, webhook signing/delivery, synchronization, resource payloads, authentication, database transactions, durable retry recovery and independent interoperability remain outside the executable scope. Their requirements above are normative Draft obligations, not implemented features. Earlier endpoints are informative examples; they do not replace Studio or PKP interfaces.


---

# Purpose

The Platform API defines how external applications, plugins, automation tools, and publishing platforms interact with the Open Manuscript Initiative (OMI).

The API is designed around semantic scholarly objects rather than files.

---

# Design Principles

The Platform API follows these principles:

- API First
- Object Oriented
- Event Driven
- Platform Independent
- Versioned
- Secure
- Extensible

---

# API Layers

```
Applications

↓

REST API

↓

Event API

↓

Plugin API

↓

OMI Core
```

---

# Core Resources

The API exposes scholarly objects.

Examples:

- Documents
- Sections
- Paragraphs
- Anchors
- Annotations
- Citations
- Metadata
- Reviews
- Datasets
- Authors
- Affiliations
- Publication Profiles

---

# REST API

Typical endpoints include:

```
GET    /documents

POST   /documents

GET    /documents/{id}

PATCH  /documents/{id}

DELETE /documents/{id}
```

Objects are exchanged as structured JSON.

---

# Object API

Every scholarly object follows a common interface.

Example:

```
GET /objects/{id}
```

Response:

```json
{
  "id": "omi:citation:8f5a21",
  "type": "Citation",
  "version": 4,
  "metadata": {},
  "relationships": {}
}
```

---

# Event API

OMI publishes events describing changes within the manuscript.

Examples:

- DocumentCreated
- DocumentOpened
- ObjectCreated
- ObjectUpdated
- AnchorCreated
- AnnotationAdded
- CitationValidated
- ReviewSubmitted
- PublicationStarted
- PublicationCompleted

Plugins subscribe to events rather than modifying the Core directly.

---

# Plugin API

Plugins interact with OMI through stable interfaces.

Examples:

```
register()

activate()

deactivate()

dispose()
```

Plugins never access internal implementation details.

---

# Rendering API

Publication renderers implement a common interface.

Example:

```
render(document, profile)
```

Possible outputs:

- HTML
- PDF
- EPUB
- DOCX
- JATS XML
- Markdown

---

# Validation API

Validation services may inspect scholarly objects.

Examples:

- Metadata validation
- Citation validation
- Accessibility validation
- Discipline-specific validation

Validation produces structured reports.

---

# Authentication

Possible authentication methods include:

- OAuth 2.1
- OpenID Connect
- API Tokens
- Service Accounts

Authentication methods are implementation-dependent.

---

# Authorization

Permissions may be granted at different levels.

Examples:

- Read Document
- Edit Metadata
- Create Annotation
- Submit Review
- Publish
- Manage Plugins

Authorization should support role-based and object-level access control.

---

# Versioning

The API is versioned.

Example:

```
/api/v1/
/api/v2/
```

Breaking changes require a new API version.

---

# Webhooks

External systems may subscribe to events.

Examples:

```
POST

DocumentPublished

↓

https://journal.example/webhook
```

Supported events may include:

- publication completed
- review submitted
- manuscript accepted
- metadata updated

---

# Batch Operations

The API should support batch processing.

Examples:

- validate all citations
- regenerate metadata
- export all publication formats
- import object collections

---

# Search API

Search is semantic rather than textual.

Examples:

```
author = "Smith"

↓

all manuscripts
```

```
citation DOI = ...

↓

all references
```

```
object type = Figure

↓

all figures
```

---

# Interoperability

Future integrations include:

- OJS
- OMP
- OPS
- Crossref
- DataCite
- ORCID
- Zenodo
- GitHub
- n8n
- Zotero

---

# Future Work

Future specifications will define:

- Graph API
- Query Language
- Object API
- Synchronisation API
- AI Extension API

---

# Change history

- **0.2.0** — Added 23 permanent requirements and bounded API operation review with revision preconditions, scoped retry ledger and trusted context; Draft retained.
- **0.1.0** — Migrated from provisional `OMI-SPEC-010` to canonical `OMI-SPEC-310`.

---

# Summary

The OMI Platform API provides a stable, versioned, and object-oriented interface for scholarly communication.

Rather than exposing files, the API exposes semantic scholarly objects, enabling interoperability across publishing systems, repositories, automation platforms, and future scholarly infrastructures.
