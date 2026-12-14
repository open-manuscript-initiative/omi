# Open Compute Interface — overlap analysis

Status: informative analysis, editorial package revision 0.1.1, dated 2026-12-14, supporting the proposed OMI-SPEC-311 reservation. The technical proposal/requirements and schema/suite contract remain 0.1.0. The proposed registry 0.17.0 change uses allocation Reserved and lifecycle Exploratory; it is pending branch/PR review and is not yet registered on main.

The authoritative baseline is the English source in `open-manuscript-initiative/omi` at commit `d3cc789ecf760c1b6daa012057ee9bfde24e51dc`, merged through [PR #379](https://github.com/open-manuscript-initiative/omi/pull/379) at 2026-12-14T05:30:40Z. Exact source-file SHA-256 digests appear below. This analysis does not treat the December 13 versions as the current registry.

## Current versions, not the December 13 versions

| Document | Current version/status | Relevant canonical source |
|---|---|---|
| Specification Registry | 0.16.0, Draft | `docs/governance/specification-registry.md` |
| OMI-SPEC-230 — Publishing Model | 0.4.0, Active/Draft | `docs/specifications/publishing-model.md` |
| OMI-SPEC-240 — Rendering and Publication Profile Model | 0.4.0, Active/Draft | `docs/specifications/rendering-publication-profile-model.md` |
| OMI-SPEC-310 — Platform API | 0.2.0, Active/Draft | `docs/specifications/api.md` |
| OMI-SPEC-350 — Capability and Conformance Model | 0.2.0, Active/Draft | `docs/specifications/capability-conformance-model.md` |

During preparation, the rendered Hungarian registry still displayed version 0.15.0 and the December 9 update. The proposal therefore pins the current English Git source, registry 0.16.0, rather than silently mixing the lagging localized page with current English requirements. This records the original source-selection decision. The separate registry 0.17.0 reservation proposal does not retroactively change that pinned evidence baseline.

The December 14 changes already reconcile LCC-01–13 against Studio `e18ddd5df85357dfc3abd415a973ddd99058500c`. This is informative implementation evidence, not a normative compute interface or conformance claim. SPEC-230/240 advanced to 0.4.0; their existing bounded profile/schema identifiers remain 0.1.0. Do not equate specification version with protocol/profile/schema version.

## Recommended architectural boundary

The new subject is a provider-independent **execution contract**, specializing the API rules of SPEC-310: discovery and version negotiation, explicit choice of executor, reviewed per-job terms and authorization, exact input binding before transfer, scoped operation identity, asynchronous state and recovery, verified output binding, and bounded cancellation/deletion. The initial operation can be PDF rendering without claiming support for arbitrary remote execution or every future compute class.

**Allocation recommendation:** reserve OMI-SPEC-311 — Open Compute Interface for the common job lifecycle and its explicit operation profiles, with Reserved allocation and Exploratory lifecycle. Resource/fee/retention negotiation, local versus external execution, loss-of-response reconciliation and cleanup form a coherent subject that can apply to future operations. The first operation profile is PDF rendering. All four compatibility profiles and the seven schemas belong to this one proposed lineage. Additional operations still require their own payload, result, limits and conformance definitions; they are not implicitly implemented by a generic operation name.

| Allocation option | Advantages | Limits / review gate |
|---|---|---|
| A specialized profile under SPEC-310 | Keeps general API obligations and transport specialization together; suitable if the accepted scope remains one PDF workflow. | The API Draft does not yet publish a normative compute endpoint or registered profile framework. A profile still needs explicit versioned messages, semantics, test applicability and approval; it cannot replace or contradict parent obligations. |
| A separate specification lineage in the platform/API family | Gives a shared lifecycle and future operation profiles independent maintenance, while referencing 310 rather than copying all API rules. Local adapters and external providers can share job semantics without sharing a runtime or renderer. | OMI-SPEC-311 is the requested reservation, pending registry review; scope, editors and dependencies remain subject to acceptance. At least one additional independently implemented provider and agreed conformance evidence are needed before broad interoperability claims. Reservation does not promote the text to Draft. |

The 0.1.1 editorial revision selects the separate-lineage reservation for review while preserving the original technical contract. Keeping the full text under `proposals/` separates the proposed Reserved/Exploratory allocation from later Draft acceptance. The alternative SPEC-310-profile packaging is recorded above as design history, not as the current allocation request.

The working file slug remains `open-compute-interface`. The requested OMI-SPEC-311 identifier is adjacent to SPEC-310 within the platform/API family established by registry §4. It is not yet an official main-registry allocation. The four compatibility profiles and schemas receive no separate specification numbers. The proposed `docs/specifications/open-compute-interface.md` page is an informative reservation landing page; the detailed technical material remains under `proposals/open-compute-interface/`.

## Overlap and ownership matrix

| Existing specification | Existing ownership and controlling requirements | What the compute candidate adds | Boundary to preserve |
|---|---|---|---|
| 230, Draft 0.4.0 | Publication identity and accepted source; build binding to source/profile/renderer/artifact (REQ-PUB-001–008); independent acceptance/build/validation/release/publication/deposit states (009–013); delivery idempotency and receipt reconciliation (014, 023–026). | Executor/job/input/output receipt fields and exact-byte verification before a computed artifact can become one input to publication provenance. | A render receipt is not release authorization, public availability, OJS/OMP galley receipt or DOI registration. Build provenance and editorial authority stay in 230. A compute job and publication-delivery operation need separate IDs and scopes. |
| 240, Draft 0.4.0 | Semantic source/profile/style/target separation (REQ-RPP-001–005); immutable render context (§8.8); resources and loss reporting; note relationships (061); exact renderer/profile versions (232, 244); PDF/X and PDF/A require actual independent artifact checks (243); configured versus observed evidence (246); exact geometry/DOI observations (248–252). | Advertised and accepted execution capabilities, resource limits, renderer/profile pins and transport receipts. It can carry references/digests to the existing render context. | Do not redefine profile/style schema, target semantics, fonts, note placement, page geometry or fidelity. PDF framing plus SHA-256 checks show artifact binding, not rendering fidelity or PDF/X. Footnote preservation from [Studio #1483](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1483) belongs to renderer/extraction fidelity acceptance; it is not proof of the transport protocol. |
| 310, Draft 0.2.0 | Explicit API/representation/capability versions (REQ-API-001, 021); separate authentication/authorization/semantic validation/execution (003); principal/tenant/workspace/authority/resource/action/policy binding (004); atomic precondition enforcement (006–007); scoped idempotency and uncertain recovery (010–014); machine-safe errors (015); bounded requests/cancellation (020). | Concrete compute messages, execution lifecycle, identity/fingerprint scope, offer/review authorization before bytes, cancellation and retention acknowledgements, explicit no-fallback policy, local and HTTPS bindings. | Reuse/reference generic API semantics; do not create a parallel API model. The bounded `api-operation-review:0.1.0` profile is a synthetic detached-ledger reviewer, not a live compute API, bearer credential or atomic execution service. |
| 350, Draft 0.2.0 | Versioned scoped capabilities and claim levels (REQ-CON-001–009, 021); versioned requirement/case manifests and build/environment evidence (010–017, 032–033); complete coverage and failure/unknown handling (018, 022–025); independent verification distinction (019–020); protected evidence (035–036). | Concrete compute discovery fields and an experimental requirement-mapped test package for clients/providers/adapters. | Discovery is self-declaration, not authorization or conformance. Schema acceptance, reference tests, controlled HTTPS simulations, physical-device runs and independent provider runs must be reported separately. A new suite may demonstrate its own bounded proposal clauses only; it cannot grant an OMI-SPEC-350 certificate. |

## Normative composition to make explicit

1. The candidate core specializes SPEC-310 0.2.0 and uses SPEC-350 0.2.0's capability/evidence distinctions. Its initial PDF operation relates to SPEC-240 0.4.0 and emits evidence usable by SPEC-230 0.4.0. It should enumerate exact imported clauses/roles rather than claim conformance to the entirety of all four specifications.
2. Proposal-specific binding fields must not overwrite publication or source identities. A source digest, exact serialized request digest, output digest, compute job ID, provider identifier, renderer version, build ID and publication delivery ID have distinct meanings.
3. Offer limits/region/retention/price are declarations or accepted contractual terms. Cryptographic integrity does not prove physical processing location, billing enforcement, erasure or output correctness. An `acknowledged` cleanup response must not be relabeled `physically erased`.
4. `queued`, `running`, succeeded/failed/cancelled, client uncertainty, cancellation requested and deletion acknowledgement are different facts. A timeout/lost response cannot become failure or permission to submit another paid render. A matching recovery lookup must retain current authorization and original scope.
5. Unknown required features or an unrecognized profile must fail before manuscript transfer. An absent discovery field is unknown, not supported. Explicit reapproval is needed for a materially changed job/offer/document, consistent with the permission and API separation.
6. Testing should cover behavior and actual byte digests, including mismatch/replay/changed terms/unknown outcome/late result/deletion states, rather than only schema validity. Protocol tests do not establish renderer fidelity, live institutional deployment or independent interoperability.

## Existing schemas and what they do not supply

All three relevant bounded schema families use JSON Schema Draft 2020-12 and closed object shapes, but they are **review projections**, not canonical full transport contracts:

- `omi-api-operation-0.1.schema.json`: one request plus a detached operation ledger. The API profile hashes a fixed tuple of scope/version/resource/action/precondition/representation/declared payload digest. It does not hash request bytes, execute the operation or authenticate authorization. Policy epoch is checked separately and excluded from its fingerprint to allow an authorized retry to recover a prior outcome.
- `omi-publication-release-0.1.schema.json`: release/component/artifact/evidence/delivery snapshot. It binds ordered component state, publication/profile/renderer/target and declared digests. The evaluator does not prove actual publication, artifact bytes or authorization.
- `omi-rendering-profile-0.1.schema.json`: narrow profile/style/resource/geometry review envelope. Its existing profile ID is `urn:omi:profile:rendering-profile-review:0.1.0`; SPEC-240 explicitly says this is not canonical serialization or a renderer.
- SPEC-350 explicitly has **no approved canonical capability statement, claim, suite-manifest or results schema**. The files named `omi-conformance-review-plan-0.1.schema.json` and `omi-conformance-review-result-0.1.schema.json` are part of the SPEC-340 exchange review family (their `specVersion` is `0.7.0`). Do not reuse them as a universal SPEC-350 claim format.
- SPEC-350's experimental `urn:omi:profile:case-coverage-review:0.1.0` can account for tests against *registered* models using the current source inventory. It records missing as not-run and proven mandatory failure before incomplete coverage. This pending Reserved/Exploratory proposal still needs its own local requirement inventory/manifest. Reserving OMI-SPEC-311 does not add it to the active normative model inventory or authorize a conformance claim.

The schema `$id` values remain proposal-local under the existing 0.1.0 identifiers. The allocation-only editorial revision does not publish or adopt those schemas. Test evidence retains technical `proposalVersion` and `suiteVersion` 0.1.0 and binds the exact revised text with `draftSha256`. Do not replace an existing canonical `$id` or silently modify the referenced 0.1 profiles.

## Lifecycle and authorized reservation

Registry §§14–15 require an accepted registration process; a number in a filename does not allocate it. Lifecycle §6.2 requires an allocated or provisionally reserved identifier before official Draft status. Lifecycle §5 says an Exploratory document is not an OMI specification and must not be represented as implementation requirements.

The user has now authorized the necessary reservation, so the current label is: **OMI-SPEC-311 reservation proposal; proposed allocation Reserved and lifecycle Exploratory; editorial package revision 0.1.1; technical proposal/requirements and schema/suite contract 0.1.0.** The requested registry 0.17.0 entry awaits acceptance and is not yet official on main. Candidate normative clauses remain proposals for voluntary experimental review, not adopted OMI obligations or a basis for claiming conformance to a Reserved specification. The registry amendment records the requested identity and subject; formal Draft promotion and any merge remain separate decisions.

The template's metadata, section structure, testable requirement guidance, unresolved-issue section and separate English normative/Hungarian informative text remain useful. These conventions support the requested reservation without advancing the lifecycle or changing the versions of any existing specification. The original unnumbered package 0.1.0 remains historical.

## Useful current source links

- Registry: https://github.com/open-manuscript-initiative/omi/blob/d3cc789ecf760c1b6daa012057ee9bfde24e51dc/docs/governance/specification-registry.md
- Publishing 0.4.0: https://github.com/open-manuscript-initiative/omi/blob/d3cc789ecf760c1b6daa012057ee9bfde24e51dc/docs/specifications/publishing-model.md
- Rendering 0.4.0: https://github.com/open-manuscript-initiative/omi/blob/d3cc789ecf760c1b6daa012057ee9bfde24e51dc/docs/specifications/rendering-publication-profile-model.md
- API 0.2.0: https://github.com/open-manuscript-initiative/omi/blob/d3cc789ecf760c1b6daa012057ee9bfde24e51dc/docs/specifications/api.md
- Capability/conformance 0.2.0: https://github.com/open-manuscript-initiative/omi/blob/d3cc789ecf760c1b6daa012057ee9bfde24e51dc/docs/specifications/capability-conformance-model.md
- Lifecycle: https://github.com/open-manuscript-initiative/omi/blob/d3cc789ecf760c1b6daa012057ee9bfde24e51dc/docs/governance/specification-lifecycle.md
- Current implementation matrix: https://github.com/open-manuscript-initiative/omi/blob/d3cc789ecf760c1b6daa012057ee9bfde24e51dc/docs/governance/implementation-status-matrix.md



## Exact source bindings

These hashes cover the raw UTF-8 repository files at the pinned OMI commit, including their original final newline. They identify the evidence reviewed here; they are not signatures or proof of conformance.

| Source | SHA-256 |
|---|---|
| `docs/governance/specification-registry.md` | `bb646feead27dd1874c919d1daede333aa10aa385f97e72cc07c782f69c5c5c6` |
| `docs/specifications/publishing-model.md` | `63fe9468fb3397960268f257f11c1a9a6748b276da676bdb2184563d6f8bf580` |
| `docs/specifications/rendering-publication-profile-model.md` | `37111ea32e3c9ed9e137a09a7a5831eebcd6d591e211e869d2d74271c327122d` |
| `docs/specifications/api.md` | `43e0541d6c82f8092ee97de24f04444a865300c19503a2312f56d889b55b128c` |
| `docs/specifications/capability-conformance-model.md` | `adedbb7e1f75d419fbcc81819dcdc7047e76ad3395c6204ae8132c95efc562b7` |
| `docs/governance/specification-lifecycle.md` | `4da71bf730f3a820ad93ef83ea0db7f5ce65ad4c893bde2c172395890f3d8891` |

## Consequences for acceptance testing

The proposal's suite should map every proposed requirement to applicable client, provider and adapter cases, distinguishing structural checks from state/byte behavior and from live observations. Missing required cases must remain `not-run` or otherwise incomplete. A reported failure must remain visible even if other evidence is unavailable. These are conservative applications of SPEC-350's reporting rules, not an approved suite-wide conformance system.

The following proof boundaries are particularly important for LCC-13:

| Observation | Supported conclusion | Separate evidence still needed |
|---|---|---|
| Matching request and output SHA-256, byte count and job identity | The received artifact matches the advertised receipt for the bound request under the verifier's trust assumptions. | Correct execution, complete scholarly content, trusted remote runtime and output-format conformance. |
| One source submission followed by bounded lookup in a controlled trace | The observed client trace did not resubmit those bytes after an ambiguous response. | Durable idempotency across provider restart, policy changes and expired job storage. |
| A provider returns a deletion acknowledgement | The provider acknowledges the defined logical deletion state. | Actual worker termination, backup disposal and physical erasure. |
| A user accepted a declared fee and region within local limits | The reviewed terms met that client's stated budget/policy and were bound to that attempt. | Provider billing behavior and actual processing geography. |
| Mock/loopback HTTPS tests pass | The exercised protocol cases passed in that controlled environment. | A live institutional deployment, native physical-device acceptance and independent cross-provider interoperability. |
| Footnotes, DOI labels/links and pages pass an artifact checker | Those exact observed artifact properties match the declared baseline and inspection scope. | Other properties, uninspected documents and independent PDF/X preflight. |

## Magyar következtetés

A javaslat legjobb határa a számítási feladat egyeztetett, engedélyezett és ellenőrizhető végrehajtása. A 310 adja az API és az ismétlési szabályok alapját; a 240 őrzi a tördelési és kimeneti szemantikát; a 230 kezeli a kiadási és publikálási bizonyítékokat; a 350 határozza meg, hogyan különül el a képességígéret a ténylegesen ellenőrzött megfeleléstől. A közös életciklus első műveleti profilja lehet a PDF-előállítás. A jelenlegi allokációs javaslat egyetlen OMI-SPEC-311 azonosítót kér a közös interfésznek, Reserved / Exploratory állapotban. Ez az ág/PR felülvizsgálatáig nem hivatalos main-regiszterbeli foglalás, és nem emeli a dokumentumot Draft állapotba. A 0.1.1 szerkesztési csomagrevízió mellett a műszaki javaslat/követelménykészlet és a séma-/tesztszerződés 0.1.0 marad; a hálózati profilok verziójelölései és útvonalai változatlanok.
