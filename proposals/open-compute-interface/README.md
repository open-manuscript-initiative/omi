# LCC-13 Open Compute Interface — OMI-SPEC-311 reservation proposal

**2026-12-20 review.** Registry 0.17.0 reserved OMI-SPEC-311 on 14 December.
The identifier remains Reserved / Exploratory. The original 0.1.1 package
records the pre-merge proposal. For the proposed Draft 0.1.0 read the
[activation review](../../docs/specifications/open-compute-interface.md#activation-review)
together with the [technical text](draft.md) and [role map](../../static/examples/open-compute/role-map-1.json).
The original seven schemas and 39 clause labels keep their existing versions.
Package descriptions of the allocation as pending are historical.

## Start here

- [English normative proposal](draft.md): roles, exact-byte identity, four compatibility profiles, authorization, asynchronous lifecycle, budgets, verification, cleanup, errors, extension rules and adoption gates.
- [Magyar ismertető](ismerteto.hu.md): explanation, design decisions and limits.
- [Overlap analysis](overlap-analysis.md): boundaries with OMI-SPEC-230/240/310/350 and profile-versus-standalone options.
- [Implementation map](implementation-map.md): #1391 and #1482–1486, immutable merge/source references, observed behavior and evidence limits.
- [Conformance guide](conformance/README.md): install/run commands, schema and semantic validators, input observations and coverage limits.
- [Source inventory](sources.json): pinned provenance for the OMI baseline.
- [Reservation record](reservation.json): the separate OMI-SPEC-311 allocation request, editorial revision and collision-review evidence.

## Baselines

| Repository | Revision | Scope |
| --- | --- | --- |
| `open-manuscript-initiative/omi` | `d3cc789ecf760c1b6daa012057ee9bfde24e51dc` | Registry 0.16.0; SPEC-230/240 0.4.0, SPEC-310/350 0.2.0 |
| `open-manuscript-initiative/open-manuscript-studio` | `1ae90cc26017e20815b8438cc8308232bbc8cd68` | Merge of #1486; relevant December 13 changes #1482–1486 |

Issue #1391 is a mutable planning record. Later Studio/native work is not included in the baseline claim. This package was prepared from GitHub source reads; historical Studio test counts are not rerun results from the included suite.

## Run the checks

See the exact commands in [conformance/README.md](conformance/README.md). The suite uses local fixtures and does not send documents or credentials to a provider. The pinned Python requirements are included for reproducibility. Test keys in examples are synthetic public fixture values.

Schema identifiers under `https://example.invalid/omi-proposals/open-compute-interface/0.1.0/` are local offline identifiers, not published standards or fetch destinations. The artifact-metadata schema is a test observation projection; the test-report schema is a package run record, not a universal SPEC-350 claim.

## Historical proposal layout

Keep the whole directory at `proposals/open-compute-interface/` during review. The same change proposes one Reserved/Exploratory registry entry in registry 0.17.0 and an informative reservation landing page at `docs/specifications/open-compute-interface.md`. The four compatibility profiles and seven schemas remain within this one proposed specification lineage. The active normative requirement inventory, existing schema catalog, deployed routes and Studio application are not advanced by a reservation.

The reserved identifier is OMI-SPEC-311, adjacent to SPEC-310 in the platform/API family. Its common execution contract references SPEC-310/350 and composes the PDF operation with SPEC-240; publication authority remains with SPEC-230. Acceptance of the reservation is separate from formal Draft status and technical adoption. Implementations cannot claim conformance to a Reserved specification.

Revision 0.1.1 changes allocation metadata only. The earlier unnumbered 0.1.0 package remains historical. Requirement clauses and `OCI-*` labels, wire profiles/routes, schema identifiers, and the test contract remain unchanged. A regenerated report keeps `proposalVersion` and `suiteVersion` at 0.1.0 and binds this exact document through `draftSha256`.

## Meaning of a passing run

A passing run confirms the included offline cases and supplied observations at their declared scope. It does not certify an existing Studio build, a live institution, an independent provider, PDF/X, publication authority, physical erasure or actual provider billing/location. Missing operational and cross-implementation evidence remains explicit in the conformance guide and normative proposal.

## Publication state

The December 20 review updates the proposed dependency on SPEC-350 to Draft
0.3.0. No new transport token, normative version or conformance claim follows
from the reservation. Run `node --test tests/compute-review.test.mjs` at the
repository root to check the crosswalk and the detached retry examples.
