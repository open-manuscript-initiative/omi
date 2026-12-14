# Open Compute Interface — OMI-SPEC-311 reservation proposal

## Document metadata

| Field | Value |
| --- | --- |
| Identifier | **OMI-SPEC-311 — proposed reservation; not registered on main** |
| Working title | Open Compute Interface |
| Proposal slug | `open-compute-interface` |
| Package / editorial revision | `0.1.1` — allocation metadata only |
| Technical proposal / requirements version | `0.1.0` — unchanged |
| Schema / suite contract version | `0.1.0` — unchanged |
| Status | **Exploratory technical proposal supporting a Reserved allocation request** |
| Proposed registry change | Registry 0.17.0: OMI-SPEC-311, allocation Reserved, lifecycle Exploratory; pending review |
| Proposed reservation page | `docs/specifications/open-compute-interface.md` — informative landing page, not an adopted normative specification |
| Document type | Proposed normative core and compatibility profiles; explicitly marked informative evidence |
| Normative language | English; the Hungarian companion is informative |
| Editors | Prepared for review by the OMI maintainers; responsible human editor to be appointed on adoption |
| Date | 2026-12-14 |
| Replaces / replaced by | None / none |
| Proposed normative dependencies | OMI-SPEC-310 Draft 0.2.0; OMI-SPEC-350 Draft 0.2.0; OMI-SPEC-240 Draft 0.4.0 for rendering claims; OMI-SPEC-230 Draft 0.4.0 for publication handoff |
| Registry baseline | OMI main `d3cc789ecf760c1b6daa012057ee9bfde24e51dc`, registry 0.16.0 |
| Implementation baseline | Studio merge of #1486, `1ae90cc26017e20815b8438cc8308232bbc8cd68`; relevant changes #1482–1486 |
| Schemas | Proposal-local JSON Schema 2020-12 files in `schemas/` |
| Tests | Offline structural, cryptographic, artifact and trace checks in `conformance/` |
| Implementation status | Experimental source evidence; no blanket claim that Studio conforms to this new proposal |
| Discussion basis | [Studio issue #1391](https://github.com/open-manuscript-initiative/open-manuscript-studio/issues/1391) |

## 1. Abstract

This proposal specifies how a client delegates a bounded document-processing attempt to a selected computing provider, binds that attempt to exact input bytes, observes its outcome, verifies returned artifacts, and requests logical removal. The computation path runs directly between client and provider. A coordination service may authorize a narrowly scoped commitment without receiving the manuscript, its assets, the result, or a usable provider credential.

The core concerns operation identity and lifecycle rather than publication authority or rendering quality. Four compatibility profiles describe the evidence supplied by LCC-13: a paired local `render-pdf/1` adapter, an external fixed-specimen probe, a one-job institutional export, and a personal-provider export with agreed limits and price. The latter three use asynchronous receipts. The local adapter is a single synchronous attempt and does not promise a job ledger.

Provider independence means that an independent implementation can implement the documented contract. It does not mean that an arbitrary cloud service is compatible. The current PDF compatibility profiles pin Vivliostyle CLI 11.0.4. General renderer, font, ICC and operation negotiation requires a subsequent versioned profile.

## 2. Status of this document

This is the technical proposal supporting the requested reservation of **OMI-SPEC-311 — Open Compute Interface**, with allocation **Reserved** and lifecycle **Exploratory** in the proposed registry 0.17.0 update. The reservation is pending review on a branch/PR and is not yet registered on main. It is not an adopted OMI Draft, stable standard or certification program. Uppercase requirements below describe the unchanged technical contract 0.1.0; they do not retroactively impose requirements on existing releases.

The user has authorized the necessary identifier reservation. This package requests one core identifier in the platform/API family; the four compatibility profiles and seven schemas do not receive separate OMI-SPEC numbers. The complete technical proposal remains under `proposals/open-compute-interface/`. Its proposed page at `docs/specifications/open-compute-interface.md` is an informative reservation landing page. Registry acceptance is separate from formal Draft promotion, and implementations cannot claim conformance to a Reserved specification. No merge is performed by preparing this change.

Editorial package revision 0.1.1 supersedes the earlier unnumbered package for this allocation metadata only. The technical proposal/requirements and schema/suite contract remain 0.1.0. Wire tokens, routes and schema identifiers remain unchanged. Schema identifiers under `https://example.invalid/omi-proposals/` remain local document identifiers for offline resolution, not published OMI resources. `OCI-*` labels continue to identify requirement groups within this technical proposal.

The source baseline is the canonical English OMI repository at the commit in the metadata table. Website translations and cached rendered pages may lag that source. The specified Studio merge is used for implementation claims; later native or virtual-mode work is not silently included. Issue #1391 is a mutable planning issue, not a pull request or an immutable acceptance certificate.

Two levels are distinguished throughout:

- **Compatibility rules:** descriptions of intended interoperability of the supplied LCC wire profiles, checked against pinned source and tests.
- **Proposed hardening:** additional requirements, notably uniform duplicate-member rejection in JSON and strict local-provider request decoding/schema enforcement, which are not claimed to be universally implemented at the pinned baseline.

The [implementation map](implementation-map.md) records that distinction. Acceptance of the requested OMI-SPEC-311 reservation, promotion beyond Exploratory, technical adoption and any merge remain separate maintainer decisions. The earlier unnumbered 0.1.0 package remains a historical revision.

## 3. Conformance

### 3.1 Requirement language and authority

The uppercase terms MUST, MUST NOT, SHOULD, SHOULD NOT and MAY have the BCP 14 meanings. This applies only to uppercase uses and only within this proposed contract. Prose defines semantics; schemas define structural constraints. A discrepancy is a proposal defect to be corrected, not permission to infer different semantics from validator behavior.

**OCI-EVIDENCE.1:** An implementation claiming support MUST name the proposal version, exact compatibility profile, implementation revision, role, environment and known deviations. Passing a schema MUST NOT be presented as complete protocol, rendering or operational conformance.

### 3.2 Independently assessed roles

| Role | Applicable obligations |
| --- | --- |
| Local client/provider | Core identity, bounded request/artifact verification, explicit negotiation and the local profile; no asynchronous ledger claim |
| Remote client | Capability validation, destination and approval binding, profile authentication, one submission, receipt validation, verification, independent cleanup and delivery gating |
| Remote provider | Profile discovery, admission, scoped ownership, input verification, bounded execution, lifecycle, artifact retrieval and logical removal |
| Institutional issuer | Current policy decision, approved input commitment, correct signature, scoped expiry and documented revocation |
| Artifact verifier | Exact header/receipt/input/output binding, byte limits, framing and digest checks |
| Evidence producer/reviewer | Versioned scope, reproducible cases, explicit omissions and separation of declarations from observations |

Supporting one role does not imply supporting the others. A provider need not offer institutional and personal profiles simultaneously. A profile that is not implemented MUST be reported as unsupported rather than imitated with altered semantics.

### 3.3 Evidence levels

**OCI-EVIDENCE.2:** Evidence MUST distinguish structural schema checks, semantic/offline cases, actual client/provider execution, independent interoperability, and operational review. The supplied runner evaluates detached fixtures and traces. It does not contact a live provider, render a publication, validate PDF/X or certify physical erasure.

**OCI-EVIDENCE.3:** Untested, failed, skipped and unavailable evidence MUST remain visible. A self-assessment or passing aggregate test count MUST NOT be promoted to an independent OMI-SPEC-350 claim. No universal SPEC-350 claim schema is introduced here.

## 4. Scope

Included are closed, versioned discovery; one selected destination per attempt; explicit consent and authorization boundaries; input and output identity; fixed-path HTTP bindings; asynchronous status and bounded recovery where available; per-attempt price/resource limits; cancellation, deadlines and logical cleanup; and evidence needed to assess these behaviors.

The initial operation is self-contained HTML-to-regular-PDF rendering. Content is supplied as a JSON envelope; assets needed by rendering are included under the operation's offline-source policy. The job API is not a general command runner, URL fetcher or filesystem API.

Outside this version are arbitrary computation, new conversion operations, multi-artifact result bundles, cloud-vendor provisioning, automatic brokers, paid settlement, cumulative spending enforcement, confidential-document admission policy, durable multi-node job scheduling, generic font/ICC discovery, physical erasure certification, PDF/X certification and OJS/OMP publication. Native transport acceptance is not established by the specified December 13 baseline.

## 5. Terminology

| Term | Meaning |
| --- | --- |
| Attempt | One explicit processing action with a fresh job ID and at most one client submission |
| Job ID | Correlation token: 16 cryptographically random bytes represented by 32 lowercase hexadecimal characters |
| Input digest | SHA-256 of the entire transmitted UTF-8 request body; 64 lowercase hexadecimal characters |
| Snapshot | The captured document, export options and authority context approved by the user |
| Offer | A validated capability record and its processing terms |
| Receipt | Six-field remote job status record; it is neither an authorization nor a publication receipt |
| Artifact | Exact returned PDF bytes, before any subsequent slicing or transformation |
| Logical removal | Withdrawal of API access to source/result/job state; execution may still be draining |
| Tombstone | Minimal provider-side replay marker retained for the applicable replay window |
| Unknown outcome | Submission may have been accepted but no authoritative receipt was obtained |
| Coordination request | Authentication/policy/commitment traffic, distinct from a document-processing payload |
| Publication handoff | Separate authorized transfer/registration of an artifact under SPEC-230 and the destination workflow |

A source-HTML digest, request-envelope digest and output-PDF digest are distinct values. A job ID is not a scholarly identifier, work identifier, release identifier or authorization grant.

## 6. Design principles

Local processing is the default policy of LCC. Remote computation is an explicit, scoped choice. Discovery establishes declared capabilities, not trust or permission. Authorization establishes allowed action, not content fidelity. Byte verification establishes consistency of the transferred bytes, not that a dishonest provider rendered the intended source correctly.

Client, provider, policy issuer and publication destination retain separate responsibilities. An operation profile pins details necessary for reproducibility without turning one implementation's internal queue, framework or database into a standard requirement.

## 7. Model overview

The client captures a snapshot, discovers the selected profile, reviews the destination and terms, and obtains fresh approval. Institutional and personal profiles perform an admission check before upload. The provider verifies the exact input before execution. The client follows receipts, verifies the artifact and requests cleanup. Delivery remains subject to current snapshot/account validity.

The remote execution states are shown below. Removal is a separate access/retention action, not a sixth receipt status.

```mermaid
flowchart TD
  Q["queued"] --> R["running"]
  Q --> C["completed"]
  Q --> F["failed or cancelled"]
  R --> C
  R --> F
  C --> V["client verifies artifact"]
  V --> D["delivery gate and cleanup result"]
```

The client may first observe `running` or `completed`; missing intermediate observations are not failures. A `completed` receipt alone never authorizes use of the PDF. Failed/cancelled states terminate execution. A successful DELETE removes observable state without proving immediate process termination.

## 8. Data model

### 8.1 Exact request envelope

The wire request contains exactly `html` and `fileName`. Jobs, capabilities, credentials and output fields are not added to that envelope. The remote manuscript profiles require `fileName` to be `manuscript.pdf`; the fixed probe requires its exact specimen and `omi-probe.pdf`. The local compatibility profile preserves the existing filename parameter, as metadata only.

The transmitted manuscript representation is UTF-8 of compact ECMAScript `JSON.stringify({html,fileName})` in that property order, without a byte-order mark or trailing newline. A byte-equivalent implementation in another language is permitted. Hashing a parsed/reformatted object, normalized Unicode, only the HTML, or an archive containing the JSON is not equivalent.

The preceding envelope rule describes canonical client emission and the proposed closed request schema. The pinned private remote receivers enforce exact reconstruction and the probe enforces exact specimen bytes. The local receiver hashes raw bytes but only checks the parsed `html` string; it does not yet enforce every envelope property or strict UTF-8 decoding. Strict local receiving conformance is therefore proposed hardening, not a baseline implementation claim.

**OCI-INPUT.1:** A client MUST bind the job to the exact serialized body before approval/submission. A provider MUST hash the received body before execution and reject a mismatch. Neither side may normalize or reserialize bytes as a substitute for checking the approved digest.

**OCI-INPUT.2:** Both sides MUST enforce their applicable byte ceilings before execution; the client MUST enforce both its budget and the provider's limit. Unicode character counts are not UTF-8 byte counts. Output allocations and verification MUST remain bounded, and incomplete or oversized bodies MUST be rejected.

**OCI-INPUT.3:** The rendering profile MUST enforce its self-contained/offline input restrictions. A filename MUST NOT select a filesystem destination. General script execution, network resource fetching and arbitrary path access are not authorized by accepting an HTML string.

### 8.2 Capability records

Remote capability records share the fields below. Exact field sets are closed by profile, including the absence of fields not defined for that profile.

| Field | Meaning |
| --- | --- |
| `protocol` | `omi-pdf-probe/1`, `omi-institutional-pdf/1` or `omi-personal-pdf/1` |
| `operation` | Exactly `renderPdf` |
| `profile` | Exactly `render-pdf/1` |
| `input`, `output` | `application/json`, `application/pdf` |
| `renderer`, `rendererVersion` | `vivliostyle-cli`, `11.0.4` in these compatibility profiles |
| `specimenOnly` | `true` for the public fixed probe, otherwise `false` |
| `costMicros` | Declared per-attempt price; integer, not a floating-point amount |
| `retentionSeconds` | Profile-specific logical retention upper bound |
| `maxInputBytes`, `maxOutputBytes` | Request/result byte ceilings |
| `region` | Present only for institutional and personal profiles; one supported uppercase country code |
| `currency`, `maxRenderSeconds` | Present **only** for the personal profile; currency is `EUR` |

**OCI-CAPABILITY.1:** A client MUST reject unknown properties, missing properties, wrong types, unsupported protocol/profile versions, unsupported renderer identity/version, or invalid limits. It MUST NOT infer support from an omitted declaration. The capability response MUST NOT supply alternative polling, artifact, cleanup or authorization URLs.

**OCI-CAPABILITY.2:** Personal offers MUST use integer euro micros from 0 through 100000000, in multiples of 10000 (one cent); input 1–16777216 bytes; output 1–33554432 bytes; retention 180–300 seconds; and attempt/runtime term 15–120 seconds. Region MUST be one of the pinned profile's 27 codes, not a dynamically inferred geopolitical list.

The personal client compares actual input size against its cap and the provider input cap. It compares the provider's declared output ceiling, runtime, retention and price against the user's ceilings, even if a particular job is expected to need less. A free-only cap is zero. Actual location, retention practice and charges require operator review; capability syntax proves none of them.

### 8.3 Remote receipt

| Field | Constraint |
| --- | --- |
| `protocol` | Exact selected remote protocol |
| `job` | Original 32-character lowercase job ID |
| `input` | Original 64-character lowercase request digest |
| `status` | `queued`, `running`, `completed`, `failed` or `cancelled` |
| `progress` | Integer 0–99 except `completed`, which requires 100 |
| `output` | SHA-256 digest for `completed`; JSON `null` otherwise |

Only these six properties are permitted. Progress represents provider milestones; it need not estimate elapsed time or remaining work. `null`, absent and an empty string have different meanings.

### 8.4 Artifact observation and evidence

The HTTP response headers and actual body are the artifact contract. The artifact-metadata schema is a **local observation projection for testing**, not a new message or endpoint. The test-report schema likewise describes this package's run output; it is not an approved SPEC-350 manifest or claim.

**OCI-EVIDENCE.4:** Durable publication/build records MUST preserve their existing source and artifact identity semantics. Ephemeral job IDs, provider secrets, nonce values, permits and account IDs MUST NOT be inserted into a public build manifest by this profile. A separate restricted diagnostic observation may identify a job when needed, subject to access and retention controls.

## 9. Processing model

### 9.1 Negotiation and destination selection

**OCI-NEGOTIATE.1:** Remote discovery MUST be a credential-free GET to the profile's fixed capabilities path, without manuscript, job details, cookies or referrer. The client MUST use the selected origin and MUST reject redirects and provider-supplied alternate destinations.

**OCI-NEGOTIATE.2:** Remote profiles MUST use HTTPS and the compatibility profile's canonical ASCII DNS origin rules. User information, IP literals, local/reserved hostnames, IDNA labels, non-root paths, queries and fragments are not accepted provider configurations. A provider MUST be distinct from the coordinating frontend/API hosts. This syntax check does not establish a public DNS address or trusted operator; TLS, DNS and browser network policy remain separate checks.

**OCI-NEGOTIATE.3:** The client MUST fail closed on unsupported negotiated behavior. It MUST NOT downgrade an advertised unrecognized profile, change processor, relay through Studio or retry an upload automatically. An explicitly selected legacy local peer with no compute-profile header may use its old protocol, but MUST be identified as lacking per-job verification and MUST NOT be claimed as conforming to the verified profile.

### 9.2 Approval

**OCI-APPROVAL.1:** Before remote source transfer, the client MUST present the selected origin, operation, exact input digest and size, relevant region/retention/price/resource terms, and whether the operation is a fixed specimen or manuscript transfer. The user MUST explicitly approve one attempt. Discovery or a saved setting does not constitute that approval.

**OCI-APPROVAL.2:** Unused approval MUST expire after 120 seconds in these compatibility profiles. Changing the snapshot, export options, account/authority context, destination or relevant settings MUST invalidate the prepared approval. A consumed approval MUST NOT be reusable. A changed offer requires fresh review even when the new price is lower.

**OCI-APPROVAL.3:** The client MUST recheck current authorization and the agreed offer before personal upload; institutional issuance MUST recheck its authoritative policy and approved input. The private manuscript profiles are limited to reviewed, non-confidential material. A digest approval alone does not establish permission to disclose a manuscript.

**OCI-APPROVAL.4:** A client MUST recheck caller cancellation and captured source/authority identity before delivery, including after cleanup. A verified artifact from an obsolete snapshot MUST be withheld. Expiry of the processing deadline during independent cleanup alone MUST NOT discard an artifact that completed verification within that deadline.

### 9.3 Authentication and institutional authorization

**OCI-AUTH.1:** Credentials MUST be specific to the processing context. A workstation pairing code, Studio session credential, OJS/OMP publishing credential, probe key, institutional permit and personal-provider secret MUST NOT be substituted for each other. Provider requests MUST omit browser cookies and proxy authorization. Secret-bearing values MUST NOT enter URLs, logs, telemetry or public manifests.

For the local profile, the existing loopback pairing bearer and captured session remain authoritative. Replacement pairing invalidates the session even when the displayed pairing code is reused. The probe uses a dedicated `omipdf1_` key followed by 64 lowercase hex characters, for one authorized principal and only the exact synthetic specimen.

**OCI-AUTH.2:** An institutional issuer MUST authorize an active account and an approved active institutional membership under current deployment policy; an explicit service denial MUST veto issuance. It MUST require an operator-approved exact input commitment and fresh user approval. The issuer MUST NOT accept self-declared affiliation, invitation or subscription alone as authorization.

The compatibility permit signs UTF-8 of compact JSON:

```text
["omi-institutional-pdf/1",providerOrigin,region,job,input,proof,issued]
```

`proof` is SHA-256 of a fresh 32-byte client nonce. `issued` is integer Unix time in seconds whose wire spelling matches `[1-9][0-9]{9}` in the current private profiles. The 64-byte Ed25519 signature uses canonical unpadded base64url, exactly 86 characters; decoding and re-encoding must preserve that spelling, including unused padding bits. The permit is `issued.signature`; the provider bearer is `omipdf2_issued.signature.nonceHex`, where the nonce is exactly 64 lowercase hex characters. The client nonce is not sent to the issuer. The issuer can receive the input digest and policy metadata but receives neither source nor result nor the usable bearer.

**OCI-AUTH.3:** The institutional provider MUST verify the signature, nonce commitment, provider origin, region, job, input and timestamps before admission. Caller Origin is enforced by the provider's configured allowlist; it is **not a field of this existing signed array**. Future broader issuer federation requires a new profile, not extra fields added to this array.

### 9.4 Personal-provider proof

The personal shared secret is `omipdf3_` followed by 64 lowercase hex characters. Decode those hex characters to the 32-byte HMAC-SHA-256 key. The secret itself is never sent as the bearer.

**OCI-AUTH.4:** A personal proof MUST authenticate the compact JSON array below, using the exact canonical capability field order. The client sends the `job` proof; the provider answers the `admit` proof. A reflected job proof MUST fail admission verification.

```text
["omi-personal-pdf/1",direction,callerOrigin,providerOrigin,
 canonicalCapabilities,job,input,issued]
```

The canonical capability order is `protocol`, `operation`, `profile`, `input`, `output`, `renderer`, `rendererVersion`, `specimenOnly`, `region`, `currency`, `costMicros`, `maxInputBytes`, `maxOutputBytes`, `retentionSeconds`, `maxRenderSeconds`. A reordered valid offer is reconstructed in this order before computing a MAC. This is profile-specific serialization, not generic JSON canonicalization.

The bearer is `omipdf3_issued.hexMac`, with `issued` matching `[1-9][0-9]{9}` and the MAC exactly 64 lowercase hex characters. HEAD returns the hexadecimal `admit` MAC in `X-OMI-Compute-Admission`. Origins, terms, job, digest, direction and issuance time all participate in the MAC. The whole-second timestamp spelling must satisfy the current profile; changing its grammar requires a versioned compatibility decision.

**OCI-AUTH.5:** Both private profiles MUST obtain a successful 204 HEAD admission response before one PUT. HEAD reserves no capacity and does not replace authorization or limit checks on PUT. Admission and upload completion MUST fall within 30 seconds from issuance. Future-dated and expired authorizations MUST be rejected.

The personal Studio policy check is an authenticated bodyless GET. It carries no provider URL, input digest, terms or provider key. The provider independently trusts possession of its own secret, not the Studio permission response. Disabling Studio approval cannot revoke an already disclosed provider secret or recall transferred bytes. Institutional revocation blocks new permits; issued permits retain their limited independent lifetime unless the provider is stopped or its trust material is rotated.

### 9.5 Submission, ownership and recovery

**OCI-JOB.1:** A client MUST generate a fresh random job ID for each explicitly approved attempt and MUST send at most one POST (local) or PUT (remote) for that attempt. Client retries by re-upload, automatic destination failover and reuse of a consumed approval are prohibited. A deliberate new attempt needs a new ID and approval and can incur a new charge.

**OCI-JOB.2:** A remote provider MUST bind a job record and its artifact to the current authorized owner and input. Repeating the same valid remote request within its documented replay window MAY return the existing receipt but MUST NOT execute again. Reusing a retained ID with different input or ownership MUST be rejected without exposing another owner's record. This scoped rule does not imply a permanent registry of every historical ID.

**OCI-JOB.3:** After an ambiguous remote PUT, the client MAY perform one status lookup using the original ID, digest and authority. If a valid receipt is recovered, bounded normal polling may continue. Missing history, 404, a network error or an expired ledger MUST NOT be interpreted as permission to resend. The outcome remains unknown if authoritative recovery is unavailable.

**OCI-JOB.4:** The client MUST reject changed receipt identity, `running` to `queued`, active progress regression and invalid completion fields. Progress may regress on a terminal `failed` or `cancelled` receipt. Once a terminal outcome is observed, execution MUST NOT resume in that attempt; a completed result's digest cannot subsequently change. The client MUST NOT retrieve artifacts after failed/cancelled outcomes.

The remote client accepts initial status 200 or 202 and requires subsequent status GETs to return 200. It allows no more than 160 status polls and remains subject to the overall attempt deadline. The local adapter has no status path, replay ledger or recovery lookup. A lost local response therefore has an unknown outcome without automatic resend.

### 9.6 Artifact verification

**OCI-ARTIFACT.1:** A verifier MUST require status 200, no redirect, exact `application/pdf`, profile `render-pdf/1`, original job and input, a valid output digest, pinned renderer and renderer version, and a canonical decimal Content-Length within the effective output ceiling. Missing, duplicated, conflicting or malformed required headers MUST be rejected.

**OCI-ARTIFACT.2:** A verifier MUST read no more than the agreed bounded output, require the exact declared byte count, `%PDF-` at the beginning and the complete `%%EOF` marker within the final 1024 bytes. Only bytes `09`, `0A`, `0C`, `0D` and `20` (hexadecimal) may follow that marker. NUL and enough trailing whitespace to move the marker outside that window are rejected. The verifier MUST independently compute SHA-256 of the actual bytes. That digest MUST equal the output header and, for remote jobs, the completed receipt's output digest.

**OCI-ARTIFACT.3:** Partial content, truncation, appended content, digest mismatch, stale session, wrong renderer or cancellation before delivery MUST withhold the artifact from download, cache, range planning and publication workflows. A verifier MUST release reserved resources after success or failure.

These are transport checks. A small byte sequence can pass framing checks without being a valid printable PDF. A malicious provider can produce arbitrary bytes and the matching digest. Layout, semantics, fonts, notes, DOI annotations, page boxes and print compliance require operation-specific validation under SPEC-240 and, where applicable, SPEC-180.

### 9.7 Deadlines and logical removal

**OCI-CLEANUP.1:** When remote submission may have reached the provider, the client MUST attempt authenticated DELETE after success, cancellation, timeout or verification failure, using a separate five-second cleanup budget. Caller cancellation or expiry of the render budget MUST NOT prevent that bounded cleanup attempt. The client MUST report confirmed, unconfirmed or not-attempted cleanup accurately.

**OCI-CLEANUP.2:** A provider MUST remove public access to the receipt/artifact on successful DELETE or expiry and retain sufficient replay protection for its defined window. Repeated authorized DELETE is idempotent. Removal before or during upload MUST prevent a delayed upload from reviving that job. Authorization and ownership still apply to cleanup.

**OCI-CLEANUP.3:** A 204 deletion acknowledgement MUST be described as logical removal. A provider MUST discard late results and keep its active execution slot occupied until dispatched work drains safely. It MUST NOT claim physical erasure, backup removal or immediate process termination from that acknowledgement.

| Clock | Probe | Institutional | Personal |
| --- | --- | --- | --- |
| Discovery deadline | 10 seconds | 10 seconds | 10 seconds |
| Unused user approval | 120 seconds | 120 seconds | 120 seconds |
| Private authorization admission | Not applicable | Issuance + 30 seconds | Issuance + 30 seconds |
| Client attempt | 120 seconds | 120 seconds | Agreed `maxRenderSeconds`, 15–120 seconds |
| Logical retention | Admission + 300 seconds | Issuance + 300 seconds | Issuance + agreed 180–300 seconds |
| Client DELETE budget | Independent 5 seconds | Independent 5 seconds | Independent 5 seconds |

The local client has a 20-minute overall deadline. Server execution, client attempt and authorization/retention clocks are separate. The probe reference renderer has a 180-second ceiling; the institutional operator is instructed to bound its worker to 120 seconds even though the shared handler has a separate default ceiling. Personal worker timeout must be no greater than the negotiated runtime. These are deployment facts, not evidence that a timeout remotely terminates every process.

Private providers retain tombstones until the original issuance-plus-retention expiry and reject pre-restart proofs using their new admission epoch. An old expired bearer is rejected with 401; it does not continue to produce 410 indefinitely. Probe receipts/artifacts expire 300 seconds after admission; a probe DELETE retains the minimal marker for 300 seconds from that DELETE, and repeated DELETE refreshes that marker. Polling does not renew retention. The probe's process-local ledger does not survive restart. None of these mechanisms establishes durable global exactly-once execution. A multi-instance provider needs a new documented persistence/epoch design before claiming stronger replay guarantees.

## 10. Validation and error handling

**OCI-JSON.1:** Implementations MUST validate closed schemas, integral values, UTF-8 and bounds before using untrusted fields. Schema validation cannot establish authorization, digest agreement, approval freshness or state-transition validity; those semantic checks are separately required. Enforcing the full closed request schema and strict UTF-8 at the local provider is an additional hardening obligation; the pinned local worker's more permissive parser is not claimed to satisfy it.

**OCI-JSON.2 — proposed hardening:** JSON consumers MUST reject duplicate member names before ordinary object parsing, invalid UTF-8, BOM-prefixed input and non-finite numeric values. They MUST NOT silently apply last-member-wins interpretation. The baseline personal-offer parser performs a dedicated duplicate check; this rule is **not** claimed as universally implemented for all baseline receipts and discovery responses. Private request byte reconstruction already rejects noncanonical envelopes.

Remote discovery and receipt JSON are bounded to 4096 decoded bytes. Institutional coordination request/response data is separately bounded to 1024 bytes in the Studio adapter. Raw provider diagnostics MUST NOT be rendered as trusted UI or copied into user-visible errors or telemetry. Implementations map failures to stable local categories and bounded diagnostics.

| HTTP observation | Meaning/action in this profile |
| --- | --- |
| 400 / 405 / 422 | Invalid shape, method, profile or input; stop and withhold source/result as applicable |
| 401 / 403 | Denied authorization/origin; no automatic recovery upload |
| 404 | Unknown route/job; not proof that the original upload did not run |
| 409 | Artifact not ready or job/admission conflict; interpret only in the documented route |
| 410 | Removed job; never recreate by retrying the same attempt |
| 429 | Capacity/budget refusal; user may later approve a new attempt |
| 502 / 503 / 504, transport interruption | Unavailable/possibly unknown outcome; only bounded same-job status recovery where defined |

Local worker errors include `COMPUTE_REQUEST_INVALID`, `COMPUTE_PROFILE_UNSUPPORTED`, `COMPUTE_INPUT_MISMATCH` and `COMPUTE_OUTPUT_INVALID`. Remote implementations retain profile-specific stable codes such as `DENIED`, `INPUT_REJECTED`, `JOB_REMOVED` and `BUSY`. This proposal does not invent a single replacement error envelope for all existing profiles.

## 11. Extensibility

**OCI-EXTENSION.1:** The current wire records are closed. Implementations MUST NOT add fields to these profiles, reinterpret an existing token, weaken admission or silently ignore unknown properties to advertise new features. Additional operations, outputs, renderer versions, fonts, ICC profiles, regions or billing semantics require an explicitly versioned profile and capability contract.

The architectural extension point is an operation profile composed with the core lifecycle. A future profile must specify inputs/outputs, version negotiation, tools/resources, limits, authorization, receipts, transformations, artifact validation, retention and its test requirements. It must state whether it has a local synchronous binding, a remote asynchronous binding, or both. This version does not allocate an extension registry or a universal discovery document.

## 12. Versioning and compatibility

Editorial package revision, technical proposal version, schema/suite contract version, wire protocol token, rendering profile, renderer version and OMI specification version are separate dimensions. This package has editorial revision `0.1.1`; its unchanged technical proposal and requirement set remain `0.1.0`, as do the schema/suite contract and proposal-local schema identifiers. Test reports retain `proposalVersion: 0.1.0` and `suiteVersion: 0.1.0`, while `draftSha256` binds the exact revised document. The OMI-SPEC-311 reservation request changes allocation metadata only; it changes neither the Studio application nor any wire token or route.

**OCI-PROFILE.1:** A conformance statement MUST name the exact combination assessed. A new renderer version cannot be accepted by changing a schema constant while retaining an incompatible wire claim. Unknown versions fail before document transfer.

### 12.1 Compatibility profiles

| Profile | Fixed route/binding | Authentication | Limits and output |
| --- | --- | --- | --- |
| Paired local | Authenticated `GET /capability`; one `POST /render/pdf` | Per-process loopback pairing | 48 MiB HTML, 96 MiB request, 96 MiB PDF; synchronous response |
| Fixed specimen | `/omi/compute/v1` | Dedicated probe bearer for job routes | Exact supplied specimen; 4096-byte input ceiling, 4 MiB output; free; 300-second retention |
| Institutional | `/omi/institutional-pdf/v1` | Ed25519 permit plus nonce; HEAD then PUT | Approved non-confidential snapshot; 16 MiB input, 32 MiB output; free; one configured country |
| Personal | `/omi/personal-pdf/v1` | HMAC job/admit proofs; HEAD then PUT | Agreed bounded terms and per-attempt EUR price; regular PDF |

Local pairing returns status 200 with body `omi-workstation-pdf/1`, bounded to 64 bytes. An absent `X-OMI-Compute-Profile` means the old protocol; exact `render-pdf/1` selects verification; an empty, duplicated or other advertised value blocks PDF rendering before upload. The shared Studio API must not receive compute headers from the local adapter.

### 12.2 Remote route table

All paths below are relative to the selected profile root. Paths, methods and query-free job grammar are fixed; no response can replace them.

| Method/path | Success | Purpose |
| --- | --- | --- |
| GET `/capabilities` | 200 | Credential-free closed capability record |
| HEAD `/jobs/{job}` | 204 | Private profiles only: validate current admission; no reservation |
| PUT `/jobs/{job}` | 202 or 200 | One exact JSON request; admitted/new or existing receipt |
| GET `/jobs/{job}` | 200 | Authorized same-job receipt |
| GET `/jobs/{job}/artifact` | 200 | Verified-profile binary PDF after completion |
| DELETE `/jobs/{job}` | 204 | Logical removal and replay protection |

Job routes carry their explicit profile `Authorization: Bearer ...` and `X-OMI-Compute-Input`. PUT uses exact `application/json` and a canonical decimal Content-Length matching the entire body. Content-Encoding and Transfer-Encoding are not accepted by these reference HTTP bindings; streamed/chunked or compressed uploads require a new binding rather than assuming compatibility. Non-PUT requests have no body. A browser supplies its permitted framing headers; applications do not bypass forbidden-header restrictions to set them manually. Artifact GET requests PDF.

Remote fetches use browser `credentials: "omit"` (no ambient cookies), no proxy authorization, `cache: "no-store"` and `referrerPolicy: "no-referrer"`; this does **not** omit the required explicit profile bearer on job routes. Redirects are errors. Providers use exact Host/Origin checks and route-specific CORS; wildcard or opaque browser origins are not a substitute for an allowlist.

The PDF response requires `X-OMI-Compute-Profile`, `X-OMI-Compute-Job`, `X-OMI-Compute-Input`, `X-OMI-Compute-Output`, `X-OMI-PDF-Renderer`, `X-OMI-PDF-Renderer-Version`, Content-Type and Content-Length. Local POST additionally sends the first three binding headers. Remote JSON receipts provide the protocol/job association; remote requests do not acquire extra local-only compute headers.

## 13. Interoperability

The detailed [overlap analysis](overlap-analysis.md) is part of the review package.

| Existing specification | Retained authority | Contribution of this proposal |
| --- | --- | --- |
| 230, Publishing Model 0.4.0 | Release identity, publication state, artifact handoff, OJS/OMP delivery and authority | A verified compute artifact may be an input; a compute receipt cannot publish or commit a release |
| 240, Rendering and Publication Profile Model 0.4.0 | Layout/pagination, notes, links, fonts, print profiles and rendering evidence | Binds one invocation and its bytes to the selected operation/profile; does not redefine fidelity |
| 310, Platform API 0.2.0 | Scoped auth, idempotency, unknown outcomes, errors, transport/version rules | Supplies concrete compute paths, job transitions, exact-byte bindings and profile-specific auth/admission |
| 350, Capability and Conformance Model 0.2.0 | Capability versus evidence, scope, coverage, independence and claim validity | Supplies a bounded operation capability vocabulary and proposal-local test evidence, not a universal claim schema |

**OCI-PROFILE.2:** Completion of a compute job MUST NOT grant publication rights, substitute for review/approval, or imply OJS/OMP acceptance. A subsequent operation which slices a PDF changes artifact identity and requires new hashes and an explicit derivation mapping. Source and destination page/link fidelity remain SPEC-240 concerns.

PR #1483 repairs retention/rebasing of named footnote destinations in article extraction. It is relevant evidence that verification must bind the **final** output, and that digest success cannot prove navigation fidelity. It does not add a remote slicing operation to this proposal.

The allocation proposal reserves OMI-SPEC-311 for the common compute interface as a distinct platform/API lineage adjacent to SPEC-310. Its core specializes named 310/350 concerns, and its initial rendering operation composes with SPEC-240; the four compatibility profiles remain part of that one lineage. A reviewed mapping of parent roles and requirement applicability remains an adoption gate: REQ-CON-011 forbids silently removing mandatory parent requirements. The proposed Reserved/Exploratory allocation does not assert an adopted specification, a fully conforming parent profile or independent interoperability. Those claims still require review and implementation evidence.

## 14. Security, privacy and integrity considerations

**OCI-ISOLATION.1:** The client/provider data path MUST carry source, assets and artifacts directly. A coordination service MUST NOT proxy these payloads, execute the delegated task, or receive usable provider credentials. Institutional commitment metadata is explicitly allowed; ordinary authorized collaboration and subsequent deliberate publication are separate flows. A zero-processing-request claim must measure processing traffic, not incorrectly claim that all coordination traffic is absent.

**OCI-ISOLATION.2:** Providers MUST authenticate ownership on all job reads, artifact reads and removal. Discovery MUST reveal no manuscript or job history. CORS is not an authorization mechanism for non-browser callers. The single-principal/reference deployment model MUST NOT be represented as proven multi-tenant isolation.

**OCI-ISOLATION.3:** Providers MUST bound input, output, concurrency, retained records, execution time and temporary storage; enforce offline rendering; and isolate untrusted processing from issuer keys, user sessions, database access and unrelated files. Late results must not escape cancellation/expiry. Resource exhaustion must fail without automatic alternate execution.

The reference private services require a dedicated isolated socket worker and do not silently fall back to an in-process renderer. Exact sandbox technology is implementation-specific; equivalent observable isolation needs evidence. TLS and SHA-256 do not establish operator honesty. A signed permit establishes signature validity and context binding, not independent review of the rendered content. Personal HMAC proofs are not transferable proof of third-party correctness because both endpoints hold the key.

Browser CSP, TLS trust, CORS or private-network restrictions can block an otherwise syntactically valid provider. Implementations report that failure. They do not bypass it by relaying through Studio. Native bridges, local brokers, credential storage, key revocation across multiple providers and confidential-data processing require additional reviewed profiles and platform evidence.

## 15. Accessibility considerations

The client SHOULD expose progress, refusal reason, destination, agreed price and cleanup uncertainty in accessible text, with keyboard-operable approval and cancellation. A progress number is a milestone, not a time estimate. Color or an icon alone is insufficient to identify an unverified artifact or unsupported capability.

Transport success does not establish accessibility of the PDF. Tagged structure, reading order, navigation and assistive-technology behavior belong to the rendering/output profile and its evidence.

## 16. Internationalisation considerations

Machine tokens, property names, digests, timestamps and protocol names are locale-neutral. HTML and filenames are UTF-8; implementations MUST NOT normalize Unicode after approval. The fixed probe includes Hungarian accented text. The personal price UI may accept a decimal comma or point, but MUST convert exact cents to integer micros without rounding up the permitted amount.

Region codes in these compatibility profiles are an explicit fixed list. They are declarations, not proof of actual processing location. Human descriptions may be translated; the Hungarian companion identifies this English proposal version. Rendering multilingual text, bidirectional scripts and language-specific typography requires separate fidelity evidence.

## 17. Examples and reproducibility

Validated examples, negative fixtures and cryptographic known-answer vectors are included in `examples/` and `conformance/`. All sources and secrets used there are synthetic. Test keys are public fixture material and MUST NOT be used in a real deployment.

For example, `{"status":"completed","progress":100,"output":null}` cannot be a valid completed receipt even if the remaining identity fields are supplied: completion needs the actual artifact digest. An offer with `costMicros: 250001` is invalid because the personal profile admits whole cents only. Reformatting a valid request while retaining its old digest is invalid even when the parsed HTML is unchanged.

Use the commands and observation format documented in [README](README.md) and [the conformance guide](conformance/README.md). Offline fixture results and supplied trace checks are deliberately distinguishable from a live execution test. A real-provider assessment additionally needs a trusted capture, authorization setup, platform/network evidence and operation fidelity tests.

## 18. Normative references for proposed adoption

- [OMI specification registry, pinned 0.16.0 source](https://github.com/open-manuscript-initiative/omi/blob/d3cc789ecf760c1b6daa012057ee9bfde24e51dc/docs/governance/specification-registry.md).
- [OMI-SPEC-310, Platform API, Draft 0.2.0](https://github.com/open-manuscript-initiative/omi/blob/d3cc789ecf760c1b6daa012057ee9bfde24e51dc/docs/specifications/api.md).
- [OMI-SPEC-350, Capability and Conformance Model, Draft 0.2.0](https://github.com/open-manuscript-initiative/omi/blob/d3cc789ecf760c1b6daa012057ee9bfde24e51dc/docs/specifications/capability-conformance-model.md).
- [OMI-SPEC-240, Rendering and Publication Profile Model, Draft 0.4.0](https://github.com/open-manuscript-initiative/omi/blob/d3cc789ecf760c1b6daa012057ee9bfde24e51dc/docs/specifications/rendering-publication-profile-model.md), applicable to output semantics.
- [OMI-SPEC-230, Publishing Model, Draft 0.4.0](https://github.com/open-manuscript-initiative/omi/blob/d3cc789ecf760c1b6daa012057ee9bfde24e51dc/docs/specifications/publishing-model.md), applicable at publication handoff.
- [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119) and [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174), requirement terminology.
- [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259), JSON; [JSON Schema 2020-12](https://json-schema.org/draft/2020-12), schema dialect.
- [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104), HMAC; [RFC 8032](https://www.rfc-editor.org/rfc/rfc8032), Ed25519; [RFC 4648](https://www.rfc-editor.org/rfc/rfc4648), base64url encoding.
- [ECMAScript JSON.stringify](https://tc39.es/ecma262/multipage/structured-data.html#sec-json.stringify), used by the pinned compatibility serializations.

Dependencies are scoped: this proposal does not claim that a compute-only provider implements every publishing, rendering, general API or conformance-model requirement in those documents. Parent-profile applicability and full role-specific compliance require separate review and evidence.

## 19. Informative references

- [LCC plan, issue #1391](https://github.com/open-manuscript-initiative/open-manuscript-studio/issues/1391).
- [#1482, local verified jobs](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1482).
- [#1483, extracted article footnote links](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1483).
- [#1484, external probe lifecycle](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1484).
- [#1485, institutional authorization](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1485).
- [#1486, personal limits and proof](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1486).
- Pinned implementation paths, merge timestamps and limitations in [implementation-map.md](implementation-map.md).
- Governance scope and schema ownership in [overlap-analysis.md](overlap-analysis.md).

## 20. Implementation status

The December 13 implementation demonstrates experimental local and remote PDF paths and source-level tests. The PR descriptions also report real renderer, TLS and long-document experiments, with controlled identity/network environments and explicit limits. Those reported checks are provenance, not reruns performed by this package.

The package supplies structural and semantic conformance material plus a detached observation validator. Its own passing run demonstrates consistency of those cases and the proposal's verifier. It does not prove that the entire Studio baseline or any deployed provider satisfies every new requirement. Uniform duplicate-member handling, strict local request decoding/schema enforcement, live institutional deployment, native physical-device acceptance, durable multi-node recovery and independent PDF/X/fidelity assessment remain separate gaps.

## 21. Unresolved issues and adoption gates

1. Review and accept or revise the proposed OMI-SPEC-311 Reserved/Exploratory registry entry and the scope of its relationship to SPEC-310; formal Draft promotion requires a later explicit decision.
2. Confirm the proposed registered title, Open Compute Interface, and the responsible editorial group; the issue's `OCPI` acronym remains provisional and is not an assigned namespace.
3. Implement and verify uniform duplicate-member rejection without misrepresenting existing behavior or silently changing deployed contracts.
4. Define interoperable tool/font/ICC manifests and renderer compatibility under SPEC-240 before accepting multiple rendering environments.
5. Specify multi-principal/multi-instance ownership, durable replay retention, admission epochs and service restart recovery if stronger guarantees are claimed.
6. Design confidential-document eligibility, scoped revocation and secure native credential/transport profiles before widening that scope.
7. Define quote identity, billing/cancellation terms and cumulative budgets before claiming financial enforcement beyond the current per-attempt declaration.
8. Run independent client/provider interoperability and actual platform/operational review; publish scope and gaps under SPEC-350.

The identifier reservation is now explicitly requested, subject to acceptance of the registry change. These gates do not authorize a merge, formal Draft promotion, release, provider deployment or transfer of a real manuscript.

## 22. Change history

| Version | Date | Change |
| --- | --- | --- |
| 0.1.0 | 2026-12-14 | Initial unnumbered proposal based on #1391, #1482–1486 and registry 0.16.0; candidate normative clauses, four compatibility profiles, overlap analysis, schemas and offline conformance material |
| 0.1.1 (editorial package) | 2026-12-14 | Add the OMI-SPEC-311 Reserved/Exploratory reservation request for registry 0.17.0, pending review and not merged; technical proposal/requirements and schema/suite contract remain 0.1.0 with no wire changes |

## 23. Acknowledgements and review provenance

Prepared from the OMI and Studio sources with AI-assisted analysis, drafting and test construction. Human maintainer review is required for adoption and any claim of standard authority. This package does not assign authorship, editor appointment or approval to a person without their review.
