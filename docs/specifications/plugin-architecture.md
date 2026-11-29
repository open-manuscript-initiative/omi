---
id: plugin-architecture
title: OMI-SPEC-300 — Plugin Architecture
sidebar_label: Plugin Architecture
sidebar_position: 17
---

# OMI-SPEC-300 — Plugin Architecture

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-300` |
| Title | Plugin Architecture |
| Version | `0.2.0` |
| Status | Draft |
| Document type | Normative Draft with bounded review profile |
| Normative language | English |
| Editors | OMI maintainers |
| Last updated | 2026-11-29 |
| Replaces | 0.1.0 Draft |
| Depends on | OMI-SPEC-000, OMI-SPEC-350 |
| Related | OMI-SPEC-190, OMI-SPEC-310, OMI-SPEC-320 |
| Schema | [Bounded plugin activation review schema](https://openmanuscript.org/schemas/omi-plugin-activation-0.1.schema.json) |
| Profile | `urn:omi:profile:plugin-activation-review:0.1.0` (unapproved review profile) |
| Implementation status | Historical implementation observations; new profile adoption unverified |

**Legacy identifier:** `OMI-SPEC-008`

## Normative requirements

BCP 14 capitalized terms apply. These requirements govern the earlier informative examples. Package producer, host, authorization authority, validator and execution environment are distinct roles.

**REQ-PLG-001:** A plugin MUST have a stable namespaced identity, version, immutable package identity and versioned manifest; a display name MUST NOT establish trust.

**REQ-PLG-002:** A manifest MUST declare supported Core and API versions, dependencies, extension points, requested permissions and execution environment before activation.

**REQ-PLG-003:** Capability declarations MUST NOT themselves grant permissions or establish conformance under OMI-SPEC-350.

**REQ-PLG-004:** Compatibility MUST be checked against the actual host and dependency versions. Unsupported or unknown compatibility MUST NOT silently permit activation.

**REQ-PLG-005:** Dependencies MUST resolve to declared compatible identities; cyclic dependencies MUST be rejected before execution.

**REQ-PLG-006:** Activation MUST respect dependency order and MUST NOT enable unrelated plugins without explicit authorization.

**REQ-PLG-007:** Installation, registration, initialization, activation, deactivation, removal and failure MUST remain distinct lifecycle states or transitions. Installed MUST NOT imply active.

**REQ-PLG-008:** Each protected operation MUST be mediated by host authority and the current scoped permission grant, not by plugin-supplied identity or role.

**REQ-PLG-009:** Permissions MUST follow least privilege and distinguish read, write, export, network, storage and event access; a capability or installation decision MUST NOT implicitly grant all of these.

**REQ-PLG-010:** An authorization decision MUST bind the exact plugin version, package and requested manifest; material changes MUST trigger renewed assessment.

**REQ-PLG-011:** Plugins MUST NOT acquire permissions transitively from dependencies; each invocation MUST be authorized at the relevant boundary.

**REQ-PLG-012:** Revocation, suspension and deactivation MUST prevent further protected actions, including queued or replayed operations, subject to documented cancellation and rollback behavior.

**REQ-PLG-013:** Untrusted plugins MUST NOT execute in the host trust domain merely because a manifest validates. Isolation and resource limits MUST be enforced separately.

**REQ-PLG-014:** Package integrity, publisher identity, provenance and trust MUST remain separate evidence. A checksum declaration alone MUST NOT establish authenticity.

**REQ-PLG-015:** External integration credentials MUST be managed outside portable manifests and MUST NOT be exposed through plugin events, error messages or exported manuscripts.

**REQ-PLG-016:** Event subscriptions MUST identify the event scope, permitted audience and version. A plugin MUST NOT receive unrelated confidential data or bypass authorization through events.

**REQ-PLG-017:** Plugin-generated document changes MUST use supported semantic operations and revision/transaction boundaries; failure MUST NOT silently corrupt the source.

**REQ-PLG-018:** Removal or unavailability of an extension MUST preserve supported opaque scholarly data or explicitly report loss. A host MUST NOT silently delete unknown objects.

**REQ-PLG-019:** Updates and migrations MUST preserve prior state or provide an explicit recovery path, including dependencies and grants; rollback MUST NOT reactivate revoked authority.

**REQ-PLG-020:** A review evaluator MUST distinguish malformed configuration, incompatible prerequisites and unavailable trusted evidence; no such condition MAY authorize execution.

**REQ-PLG-021:** Diagnostics MUST be deterministic, bounded and avoid credentials, confidential content and private scope values.

**REQ-PLG-022:** Successful manifest review MUST NOT be represented as package execution, verified sandboxing, actual permission enforcement, marketplace certification or independent conformance.

## Bounded plugin activation review profile

The unapproved profile `urn:omi:profile:plugin-activation-review:0.1.0` is a closed offline synthetic inventory and activation request, not a marketplace package format, installer, sandbox or authorization token. The [JSON Schema](https://openmanuscript.org/schemas/omi-plugin-activation-0.1.schema.json) and [local Node.js evaluator](https://openmanuscript.org/tools/plugin-activation-review-0.1.mjs) examine prerequisites only. The caller MUST enforce a 2 MiB UTF-8 input limit and structural schema validation. No plugin code, dynamic import, executable path, credentials, URL or event payload is processed.

A snapshot declares the host identity, Core version, API version, inventory and requested plugin. Each plugin has a namespace-qualified identifier (lowercase reverse-domain-style dotted name, a lexical convention, not ownership proof), exact version, SHA-256 package digest declaration, explicit lists of supported Core/API versions, dependencies pinned to exact identity/version, extension points, scoped permissions, isolation intent and lifecycle state. The bounded profile allows one installed version per identity; ranges, optional dependencies, version solving and multi-version hosting are outside scope. Dependency references must resolve, versions must match and the entire supplied graph must be acyclic. Lifecycle states are installed, registered, initialized, active, inactive, failed and removed. Only initialized, inactive and active packages qualify for an activation proposal. The evaluator does not prove transition history.

Permissions are exact pairs of a closed action vocabulary and opaque scope ID. No wildcard, prefix or implicit descendant matching is implemented. Scope IDs are equality tokens, not URLs or paths and not proof of real resource access. Extensions are capability declarations, never grants. Every plugin in the requested dependency closure is evaluated separately. A request proposes only the explicitly identified closure in dependency-first order, excluding already active nodes. It cannot activate unrelated packages or borrow dependency grants.

The caller supplies independent trusted host evidence: matching host, Core and API versions; allowed extension points and isolation modes; and per-plugin records binding identity, version, verified-package digest declaration, manifest binding digest, explicit allowActivation decision and granted action/scope pairs. The manifest binding is SHA-256 of UTF-8 JSON serialization of a fixed tuple containing id, version, package digest, sorted compatibility lists, sorted dependency pairs, sorted extensions, sorted permission pairs and isolation intent. Sorting uses lexicographic UTF-16 code-unit order; lifecycle is deliberately outside this manifest binding and is evaluated from the supplied current snapshot. No hash of the actual package bytes or signature is verified here. The host must independently obtain the manifest/package evidence and current lifecycle and permission state; an imported matching declaration is not trusted merely because it matches itself.

Missing trusted host evidence yields indeterminate inspection; missing or mismatched per-plugin evidence, insufficient grants, unsupported extensions/isolation or noneligible lifecycle prevents a ready proposal. A grant for another scope/version/digest cannot substitute. Invalid or incomplete configuration yields no plan. A ready proposal is not permission to execute: actual activation requires independently authenticated authority, atomic revalidation against current policy, sandbox enforcement, resource controls and cancellation/rollback handling. No installation, network request, credential access, state mutation or execution occurs.

Bounds: 128 plugins, 32 dependencies/permissions/extensions/compatibility entries per plugin, 128 trusted plugin records, 256 UTF-16 units per string; the graph walk is bounded. Diagnostics contain stable codes and structural paths only. The returned activation order is an internal list of local identities, not a public projection. This profile does not implement event delivery, scope expansion, package signatures, actual isolation, migration, marketplace trust or independent interoperability. OJS/OMP integration plugins remain implementation-specific; their external API contracts are not replaced by this review format. Draft status is unchanged.


---

# Purpose

The Plugin Architecture defines how the Open Manuscript Initiative (OMI) can be extended without modifying the Core platform.

Every feature that is not part of the universal scholarly workflow should be implemented as a plugin.

This ensures modularity, interoperability, maintainability, and long-term sustainability.

---

# Design Principles

The Plugin Architecture follows these principles:

- Core first
- Modular by design
- Stable interfaces
- Loose coupling
- Extensible
- Platform independent
- Backward compatible

---

# Architecture Overview

```
                OMI Core
                    │
    ┌───────────────┼────────────────┐
    │               │                │
    ▼               ▼                ▼
 Discipline     Renderer         Integration
  Plugins        Plugins           Plugins
    │               │                │
    ▼               ▼                ▼
 Annotation      HTML            OJS
 Metadata        PDF             Crossref
 Citation        EPUB            ORCID
 Review          JATS            Zenodo
```

The Core defines interfaces.

Plugins implement functionality.

---

# OMI Core

The Core provides only universal functionality.

Examples include:

- Document Model
- Anchor Model
- Annotation Model
- Metadata Model
- Citation Model
- Review Model
- Plugin API
- Event System

Everything else belongs in plugins.

---

# Plugin Categories

## Discipline Plugins

Provide discipline-specific scholarly objects.

Examples:

- History
- Theology
- Mathematics
- Physics
- Chemistry
- Biology
- Medicine
- Law

---

## Renderer Plugins

Generate publication formats.

Examples:

- HTML
- PDF
- EPUB
- DOCX
- JATS XML
- Markdown

---

## Integration Plugins

Connect OMI with external services.

Examples:

- OJS
- OMP
- OPS
- Crossref
- DataCite
- ORCID
- ROR
- Zenodo
- GitHub

---

## Workflow Plugins

Extend editorial workflows.

Examples:

- Double Blind Review
- Open Review
- Editorial Approval
- AI Assistant
- Publishing Pipeline

---

## UI Plugins

Extend the user interface.

Examples:

- Panels
- Editors
- Dashboards
- Toolbars
- Inspectors

---

## Import Plugins

Import external document formats.

Examples:

- DOCX
- Markdown
- LaTeX
- JATS XML
- HTML

---

## Export Plugins

Export semantic manuscripts.

Examples:

- PDF
- EPUB
- DOCX
- XML
- JSON

---

# Plugin Manifest

Every plugin contains a manifest.

Example:

```yaml
id: omi-history
name: History Profile
version: 1.0.0
author: Open Manuscript Initiative
apiVersion: 1
license: MIT
```

---

# Plugin Lifecycle

Plugins follow a defined lifecycle.

```
Install

↓

Register

↓

Initialize

↓

Activate

↓

Execute

↓

Deactivate

↓

Remove
```

---

# Plugin Capabilities

Plugins declare their capabilities explicitly.

Examples:

- adds semantic objects
- provides renderer
- imports documents
- exports publications
- validates metadata
- extends UI
- listens to events

---

# Event System

Plugins communicate through events.

Examples:

```
DocumentOpened

↓

AnnotationCreated

↓

CitationAdded

↓

ReviewSubmitted

↓

ExportStarted

↓

PublicationCompleted
```

Plugins should avoid direct dependencies whenever possible.

---

# Extension Points

The Core exposes stable extension points.

Examples:

- Document Objects
- Metadata
- Anchors
- Citations
- Review
- Rendering
- Import
- Export
- User Interface

---

# Dependencies

Plugins may depend on other plugins.

Example:

```
History Plugin

↓

Citation Plugin

↓

Metadata Plugin
```

Circular dependencies are not permitted.

---

# Version Compatibility

Each plugin declares:

- minimum Core version
- maximum supported Core version
- API version

This allows safe upgrades.

---

# Security

Plugins execute within defined permissions.

Possible permissions include:

- read manuscript
- modify manuscript
- export data
- access network
- write files
- access external APIs

Users should be able to review requested permissions before installation; grants and activation require separate host decisions.

---

# Plugin Repository

OMI may provide a public plugin repository.

Possible categories:

- Official
- Community
- Experimental
- Certified

---

# Testing

Plugins should provide automated tests where appropriate.

Recommended testing includes:

- unit tests
- integration tests
- compatibility tests

---

# Documentation

Each plugin should include:

- README
- License
- Changelog
- Installation Guide
- Usage Guide

---

# Future Work

Future specifications will define:

- Plugin API
- Event API
- UI Extension API
- Renderer API
- Repository Protocol

---

# Change history

- **0.2.0** — Added 22 permanent requirements, a bounded plugin activation review schema, manifest binding and dependency/permission evaluator; Draft retained.
- **0.1.0** — Migrated from provisional `OMI-SPEC-008` to canonical `OMI-SPEC-300`.

---

# Summary

The OMI Plugin Architecture ensures that the platform remains lightweight, stable, and extensible.

By defining clear interfaces and extension points, OMI enables communities to develop discipline-specific features, publishing formats, integrations, and workflows without modifying the Core platform.
