---
id: open-compute-interface
title: OMI-SPEC-311 — Open Compute Interface
sidebar_label: Open Compute Interface
description: Informative reservation for a bounded, provider-independent compute interface and its operation profiles.
---

# OMI-SPEC-311 — Open Compute Interface

## Reserved scope

The [Specification Registry](/docs/governance/specification-registry/) reserves **OMI-SPEC-311** for the **Open Compute Interface**. Its lifecycle is **Exploratory**. The allocation protects the identifier; the technical proposal is not normative.

The complete [proposal package](https://github.com/open-manuscript-initiative/omi/tree/b83ece27428e6d42798ccc9a3607ea85babd076b/proposals/open-compute-interface) supplies candidate normative text, a Hungarian explanation, overlap and implementation analyses, schemas, fixtures and executable checks. The package revision is **0.1.1**. The technical proposal, schema and test-profile versions remain **0.1.0**; this reservation does not change the existing wire protocol tokens.

## Document metadata

| Field | Value |
|---|---|
| Identifier | `OMI-SPEC-311` |
| Proposed title | Open Compute Interface |
| Allocation | Reserved |
| Lifecycle | Exploratory |
| Accepted normative specification version | —; none |
| Document type | Informative reservation and scope record |
| Language | English; the proposal package contains an informative Hungarian companion |
| Proposed maintainer | OMI maintainers; a responsible editor is to be appointed before activation |
| Proposal package revision | `0.1.1` |
| Schema and test-profile revision | `0.1.0`, unchanged |
| Canonical source path | `docs/specifications/open-compute-interface.md` |
| Allocation family | `300–399`: platform, extensibility, API, packaging, exchange and conformance |
| Registry baseline reviewed | Version `0.16.0`, OMI commit `d3cc789ecf760c1b6daa012057ee9bfde24e51dc` |
| Implementation baseline reviewed | Studio merge of #1486, commit `1ae90cc26017e20815b8438cc8308232bbc8cd68` |
| Date | 2026-12-14 |
| Replaces / replaced by | None / none |

The package revision identifies the review material. It is not an accepted `OMI-SPEC-311` specification version. Under the registry's reservation rules, an implementation cannot claim conformance to a Reserved specification.

## Draft 0.1.0 activation review, 2026-12-20 {/* #activation-review */}

**Decision requested.** Review the [39 proposed clauses](https://github.com/open-manuscript-initiative/omi/blob/b83ece27428e6d42798ccc9a3607ea85babd076b/proposals/open-compute-interface/draft.md)
with the role assignments below. Registry 0.17.0 accepted the reservation on
14 December. The proposal's earlier references to pending registration describe
that historical submission. The candidate retains the existing four bindings,
seven schemas and technical version 0.1.0. It updates the proposed assessment
dependency to SPEC-350 Draft 0.3.0. No implementation may claim conformance
to this Reserved identifier.

### Role and applicability map

The [machine-readable review map](https://openmanuscript.org/examples/open-compute/role-map-1.json)
assigns every proposal clause to review roles and related parent requirements.
The map identifies review duties. It grants no waiver and does not imply full
coverage of a parent model. Apply the clause's own profile conditions first.

| Role | Review question | Required counterexample before activation |
|---|---|---|
| Client | Does a single approval bind one source, destination and operation? | A timeout followed by an absent receipt cannot cause another upload. |
| Provider | Is one job bound to its owner and input through cancellation and cleanup? | A delayed upload after logical deletion cannot restore the job. |
| Issuer | Are scope and authority current at commitment? | A revoked membership blocks an institutional commitment. |
| Verifier | Are received bytes bound to the reviewed attempt? | A valid artifact for an earlier source is withheld. |
| Reviewer | Is evidence scoped to the exact profile, role, environment and build? | A synthetic run cannot replace provider or physical-device evidence. |
| Publisher | Has a separate authorized handoff occurred? | Successful rendering alone cannot mark an issue published. |

### Candidate processing rules

For an asynchronous remote attempt, use the following interpretation of
`OCI-JOB.1–4` and `OCI-CLEANUP.1–3`. These are review scenarios for the
existing clauses. They add no wire fields.

1. After an ambiguous submission, use at most one recovery lookup for the
   original attempt. Keep the outcome unknown if no authoritative state is
   available. Stop automatic transfer, including transfer to another provider.
2. A recovered active receipt permits bounded polling. Reject a return from
   running to queued, a changed identity or execution after a terminal state.
   Never fetch an artifact from a failed or cancelled attempt.
3. Before delivery, verify the artifact and recheck cancellation and current
   source authority. Attempt cleanup even after failure. Record logical removal
   separately from the execution outcome. An unconfirmed cleanup stays visible.

Run `node --test tests/compute-review.test.mjs` from the repository root.
The detached trace checker exercises a subset of client transitions, including
an unavailable lookup and cancellation. The role-map test checks all 39 labels
against the proposal and its coverage file. Neither test sends input to a
provider, assesses live authorization or verifies a PDF. The original offline
suite identifies 26 partially covered clauses and 13 requiring review.

### Relationship to recent Studio work

[Studio 82d41af](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/82d41af73c1a926bbbe94c3a36a5c58d708e93eb)
runs user-selected project code locally (ADR-043). A local calculation,
a mechanics study and a GitHub backup are outside the delegated PDF profiles.
A future scientific execution operation would need a separate capability,
input closure, isolation rules, resource ceilings and result acceptance tests.
A local run supplies no authority to transfer the project.

## Problem and proposed scope

Document processing can run on a paired workstation, an institutional service or a separately selected provider. A client needs to know which operation and renderer it is using, what input and resource limits apply, what it has authorized, whether an uncertain submission executed, and whether returned bytes belong to that attempt. These questions remain distinct from the manuscript's scholarly meaning, the quality of its rendering and the authority to publish it.

The proposed interface addresses that execution boundary:

- explicit provider selection, capability discovery and version negotiation;
- a reviewed snapshot and per-attempt authorization before source transfer;
- exact input-byte binding, scoped job identity and bounded submission;
- observable execution states, uncertainty and recovery without silent re-upload;
- verification of returned artifact identity, size and digest;
- bounded cancellation, deadlines, logical removal and accurate cleanup reporting;
- role-specific evidence for clients, providers, authorization issuers and verifiers.

The common lifecycle is composed with explicitly versioned operation profiles. The initial operation is self-contained HTML-to-PDF rendering. The reviewed implementation supplies four compatibility bindings: paired local rendering, a remote fixed-specimen probe, an institutional export, and a personal-provider export with agreed resource and price limits. The local adapter is synchronous; the three remote profiles use asynchronous job receipts. A shared conceptual lifecycle does not imply identical transport behavior.

Additional operations require their own inputs, outputs, capabilities, authorization, limits, retention and acceptance criteria. The reservation does not imply that arbitrary cloud services, renderers or compute workloads are already compatible.

### Outside the initial scope

The initial proposal does not define arbitrary remote command execution, a universal cloud broker, multi-node scheduling, payment settlement, cumulative spending enforcement, physical erasure certification, confidential-document admission policy or general native-platform transport. It also does not replace publication approval, OJS/OMP delivery, rendering fidelity checks or independent PDF/X validation.

Provider declarations of price, processing location and retention remain distinguishable from independently observed operational behavior. A matching digest binds bytes; it does not prove that the rendered content is correct or that a provider honored every operational declaration.

## Relationship to existing specifications

| Existing specification and reviewed version | Retained authority | Relationship proposed for 311 |
|---|---|---|
| [OMI-SPEC-310 — Platform API](/docs/specifications/platform-api/), Draft `0.2.0` | Authentication and authorization separation, scoped operations, idempotency, uncertain outcomes, bounded errors and version negotiation | Expected core dependency. The compute interface specializes selected API obligations into execution messages and lifecycle rules. It does not create a replacement general API model. |
| [OMI-SPEC-350 — Capability and Conformance Model](/docs/specifications/capability-conformance-model/), Draft `0.3.0` | Capability declarations, claim scope, requirement coverage, evidence provenance and independence | Expected core dependency. Compute discovery and test records remain scoped declarations and observations. No universal capability, claim or certification schema is introduced by this reservation. |
| [OMI-SPEC-240 — Rendering and Publication Profile Model](/docs/specifications/rendering-publication-profile-model/), Draft `0.4.0` | Profile/style semantics, rendering resources, notes and links, layout and output-quality evidence | Operation-specific dependency for rendering claims. A compute receipt may bind an invocation and its artifact, but cannot establish full fidelity, accessibility or PDF/X conformance. |
| [OMI-SPEC-230 — Publishing Model](/docs/specifications/publishing-model/), Draft `0.4.0` | Release identity, accepted source revisions, build provenance, publication authority and delivery evidence | Handoff-specific dependency. A verified artifact can become input to a separately authorized publication workflow; compute completion does not publish it. |

The proposed core dependencies are therefore 310 and 350. The rendering operation applies 240, while a publication handoff applies 230. The complete package documents the exact requirement relationships and the remaining applicability decisions. This is a candidate specialization, not a claim that the package is an approved profile of its parent specifications or that a compute-only provider implements every requirement of all four models.

Before activation, the maintainer must review a role and requirement applicability map. A profile cannot silently remove mandatory obligations from a parent specification. Existing publication, rendering and capability schemas retain their own authority and versions.

## Why reserve one distinct identity

The execution boundary is cohesive enough to reference independently: provider negotiation, per-job terms and authorization, exact-byte binding, outcome recovery and cleanup evolve together. It can support more than one operation while retaining the general API principles of 310. Giving that subject one reserved identity allows parallel schema, adapter and conformance work to refer to the same intended scope without treating Studio's current implementation details as an adopted standard.

The adjacent **311** identifier places the proposal beside the Platform API in the platform/API family. The registry permits related specifications to use adjacent numbers. This adjacency does not create automatic inheritance or determine maturity.

Only **one OMI-SPEC identifier** is requested. The reservation does not allocate 370, another numeric range, or separate specification identities for the local, probe, institutional and personal bindings. Whether the eventual specification retains the current decomposition or becomes a narrower API profile remains an architectural adoption question; activation must preserve the reviewed conceptual scope of the reserved lineage.

Specification identity is separate from schema, profile, suite and software identity. Existing compatibility tokens such as `render-pdf/1`, `omi-pdf-probe/1`, `omi-institutional-pdf/1` and `omi-personal-pdf/1` are not renamed by this reservation. Proposal-local schema identifiers and test-profile revision `0.1.0` remain experimental until separately reviewed for canonical publication.

## Expected artifacts and evidence

The [review package](https://github.com/open-manuscript-initiative/omi/tree/b83ece27428e6d42798ccc9a3607ea85babd076b/proposals/open-compute-interface) includes or specifies:

- candidate English normative clauses and an informative Hungarian explanation;
- a comparison with 230, 240, 310 and 350, with pinned source provenance;
- a mapping from Studio issue [#1391](https://github.com/open-manuscript-initiative/open-manuscript-studio/issues/1391) and the December 13 merges [#1482](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1482), [#1483](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1483), [#1484](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1484), [#1485](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1485) and [#1486](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1486);
- proposal-local JSON Schema 2020-12 definitions, positive and negative fixtures, and cryptographic known-answer cases;
- reproducible offline checks and detached execution-observation review, with explicit requirement coverage and evidence limits;
- future independent client/provider and operational acceptance criteria.

The extracted-article link preservation in #1483 is relevant to artifact identity and fidelity assessment. It does not add a remote PDF-slicing operation to the compute interface.

The supplied checks do not attest a deployed institutional service, physical-device behavior, durable multi-instance replay protection or independently certified PDF output. Reserving an identifier does not promote any reported implementation evidence to those levels.

## Maintainer and adoption gates

The proposed maintainer is **OMI maintainers**. No named person's editor appointment or technical approval is inferred from this reservation.

The next review decisions are:

1. Keep the allocation Reserved and the lifecycle Exploratory until a separate activation decision.
2. Appoint the responsible editor and confirm the execution boundary, title and relationship to the Platform API.
3. Review the proposed clauses, parent-requirement applicability, role boundaries and differences from the pinned implementation.
4. Review canonical schema/profile naming, cryptographic bindings, replay and restart behavior, resource limits and evidence requirements.
5. Account for all applicable requirements and unresolved implementation gaps; conduct independent interoperability and operational review before making corresponding claims.
6. When the [Specification Lifecycle](/docs/governance/specification-lifecycle/) Draft criteria are met, approve a separate activation change with an explicit normative version and matching registry metadata.

An accepted reservation protects the subject's identity; it does not itself activate a Draft, approve a conformance suite, publish a release or authorize provider deployment. This reservation does not control the versions of 230, 240, 310 or 350.

## Change record

2026-12-20 — Added an activation review and clause-to-role crosswalk for the
proposed Draft 0.1.0. The package revision below identifies the historical submission.

| Package revision | Date | Change |
|---|---|---|
| `0.1.1` | 2026-12-14 | Add the proposed reservation of OMI-SPEC-311 and its informative scope record; retain schema and test-profile revision 0.1.0 and existing wire tokens |

## Governing references

- [Specification Registry](/docs/governance/specification-registry/), especially allocation categories, reservation and allocation procedures, artifact identity and change control; [reviewed baseline source](https://github.com/open-manuscript-initiative/omi/blob/d3cc789ecf760c1b6daa012057ee9bfde24e51dc/docs/governance/specification-registry.md).
- [Specification Lifecycle](/docs/governance/specification-lifecycle/), Exploratory and Draft stages.
- [Versioning Policy](/docs/governance/versioning-policy/), independent specification, schema, API and profile versions.
