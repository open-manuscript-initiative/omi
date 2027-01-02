---
title: Open Manuscript Studio 1.0 — Refactoring and PR Plan
sidebar_label: Refactoring and PR Plan
description: Dependency-aware plan of small, testable, reversible pull requests for moving the current Studio implementation to 1.0.
---

# OMI Studio 1.0 Refactoring and PR Plan

The [stable 1.0.1 release](https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/tag/v1.0.1) uses [commit 4e5c8b7](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/4e5c8b76fc08cb9ebc9d06218574094c49c10833). [Strict readiness](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52817062851/job/163498276730) and [E02](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52901985219) passed before manual approval. See the [current roadmap](../../roadmap-to-omi-1.0/). The dated checkpoints below preserve earlier findings.

## Post-1.0.1 reviewed batch terminal exchange — 2027-01-02

**ADR-005/006/016/017/019/043 — explicit batch review (Preview).** The December 31 one-file transfer checkpoint remains the fallback; [Studio #1692](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/97c5264e80dee9d879a50c44515e67def2d4ff7a), [#1693](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/82467442dda90b2d12cbda38f7d975661240a36a), [#1701](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/01acde18ef12ae30ef35379dab7e75b4f45e3427) and [#1704](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1a605fd270c59394c90296b448ad3edbe21b758c) extend it to selected existing files, with line differences and explicit incoming, outgoing or three-way merge review. Compare the project draft and terminal copy against their remembered common ancestor; require a verified ancestor and explicit resolutions for every selected conflict. Missing or evicted ancestor text and exceeded preview budgets cannot authorize a batch merge; use individual review instead. Never infer creation or deletion from a one-sided listing; an empty merged source is an edit. Enforce unique paths and source identities, valid UTF-8, the existing 256 KiB per-file and 256-file limits, and 4 MiB bounds for each direction's retained preview text and separately for merged outputs. Neither the review nor the terminal becomes the owner of the saved manuscript.

**Apply and undo boundary.** Freeze reviewed conflict plans and capture the approved output before asynchronous I/O. Re-read all selected terminal files, including their raw SHA-256 digests and normalized text, and recheck the active workspace, exact draft identities/content and ancestor fingerprints before applying any editor changes. A failed preflight leaves every selected draft untouched. Successful application changes editor drafts only, with independent undo histories in active, split and parked tabs; saving remains a separate explicit action. Record the reviewed terminal snapshot as the next common ancestor, including an explicit keep-project decision; undo changes the draft and does not restore the synchronization baseline or write to the terminal. Rescan before a subsequent send. Outgoing batches validate the selection first, then perform sequential digest-checked writes; failure or lost acknowledgement may leave sent or unconfirmed files changed. Report per-file outcomes and rescan; never automatically roll back or retry. Sequential reads are not a simultaneous cross-file snapshot and guest writes are not a cross-file transaction. Stop concurrent guest writers before review. The pinned non-root, networkless local guest under `/work`, path/private-data restrictions and explicit user authorization remain; there is no background synchronization, publication authority or host filesystem access.

**Acceptance and release.** Retain unit coverage of all-selected preflight, raw-digest changes, missing ancestors, duplicate/invalid/oversized selections and empty results, plus browser regression coverage of reviewed line differences, automatic and manual conflict resolution, stale-file refusal, dismissal and independent undo. [Studio main CI/CD](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/53244173592) and [Docker acceptance](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/53244173749) passed for #1704; synthetic browser evidence and real runtime acceptance are distinct. Require end-to-end batch review with real guest files, interrupted sends and relevant native/device acceptance before promoting this Preview. No OMI schema/container change, API-v1 or PKP capability change, new identity/review authority, or change to mandatory release gates is introduced by this batch feature. The January 1 signature ownership and API repair ([Studio #1702](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/413ed709f3df3e1355d539fca343a84d280a28e3)) has since merged; its previous proposed status is historical, and the deployment and acceptance requirements recorded there remain. These main commits postdate the accepted 1.0.1 release.

## Post-1.0.1 author evidence, publication lifecycle and PKP images — 2027-01-01

**ADR-007/009/012/015/017/018/019 — separate author and publication evidence (Preview).** [Studio #1695](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/15748b3178965f77494622003bf3b3966efc172e) introduces author proof `OMI-PUBLICATION-SIGNATURE` 0.3.0 (WebAuthn ES256 plus ML-DSA-65), with a hybrid Ed25519/ML-DSA-65 issuer attestation. Bind to the exact committed manuscript revision state digest and ORCID identity verified by the issuing server; signing creates no review, account or publication rights. Preserve older verifiable proofs and distinguish cryptographic validity, configured issuer trust, retirement and revocation. This is author-revision evidence, distinct from the artifact manifest signature required by ADR-009/018. It travels as an optional Studio evidence collection in `manuscript/history.json` in a checked `.omi` container and the legacy JSON envelope's `publicationSignatures` field, outside semantic revision snapshots and state digests. Neither form proves authenticity merely by passing package validation. No OMI core/container version bump; this is a Studio compatibility extension, not a normative OMI-SPEC-320/330 signature model. Formalize a separately versioned evidence profile and cross-producer fixtures before Stable interoperability claims. Imported proof may be untrusted; never let it select the trust endpoint. Authors retain full editing authority: a new edit changes the revision, not the historical proof.

**ADR-005/006/013/015/017/018 — ownership and API repair proposed.** [Studio #1702](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1702) ([proposed commit](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/22bd8014f8051a81ab68cfdc9d44c73db21cf365)) removes automatic attachment from the unowned browser signature cache. A working document exports only its own evidence; keep the old cache untouched, and permit explicit recovery only with the current server-authenticated ORCID issuer/subject, trusted configured issuer and cryptographically verified exact revision. Retain unmatched/unsupported bytes for isolated recovery. Reject stale account/document completions; preserve existing file evidence and previously signed revisions. The canonical `/api/v1/signatures` and `/api/signatures` compatibility facade use the same handlers and authorization/rate limits. Update the server before/with the clients; no new DB migration in this repair. Test portable JSON/container round trips on another device, altered revision, account switch, legacy recovery, both API routes and refusal paths. Do not claim this proposed repair is merged.

**ADR-012/017/018/019 — optional evidence preservation.** [Studio #1696](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/8f1c060f1431ef8970643b1958e15d7735feb2f7) adds independently verified RFC 3161 chains and detached CAdES qualification; [Studio #1697](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/837dfe69528e9fc9bf1a45642d8beb10cc44afd6) adds separately consented scheduled renewal, bounded claims/retries, and per-proof scheduling; [Studio #1698](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c860a821bdb1bdc6ce96a0597555816672afd324) verifies an extending chain before syncing and never replaces an original proof with a detached update. Trust roots and provider configuration stay on the server; no portable credential, schedule, pending request or private key. Initial TSA, archive renewal and qualified validation are opt-in/configured; a configured initial TSA is required for new signatures. [Studio #1699](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/835f72b5c66c29d91fbce29d02959d873e98ebed) adds explicit bounded TSA and DSS acceptance commands: configuration-only output is not acceptance, test requests may incur fees, and a synthetic fixture does not establish real qualified status. The four reviewed SQL migrations in #1695/#1696/#1697/#1700 require verified Studio/Identity database backups and runtime snapshot before rollout; the hybrid migration retires old issuer keys without deleting public evidence. Preserve the master key separately, provision new hybrid author keys, and remember runtime rollback does not reverse database changes or key retirement. Require real provider acceptance before enabling paid production services; do not make those optional-service tests a new universal E02 gate.

**ADR-009/010/011/012/014/015/017/018 — PKP observation and publisher attestation.** [Studio #1700](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b69993fcb28d597ea1452c24932dd3f4ed04c16f) adds a local operator CLI to explicitly bind a signature reference, exact revision and signing-document hashes to a verified final PDF and/or HTML, publisher-confirmed contributors/identifiers and a specific HTTPS OJS/OMP installation, saved personal connection, submission/publication IDs and locale. PKP remains the sole editorial/publication authority. Read only through `editor.workflow.read`, using the actual saved connection; receipt issuance requires matching provider and both identifiers, submission and publication status 3, a nonfuture publication date and localized title. The operator checks DOI/ARK, contributors, public URL and final artifact bytes; these facts are not asserted by the workflow API. Optional background observation is off by default; confirmation is a historical observation, not monitoring withdrawal or an instruction to publish. Confirmation stops ordinary auto-renewal and new manual server renewals, fences late responses, and leaves personal external file exchange available. Institutional continuation requires institutional deployment, operator opt-in and separate per-signature author consent. Archive acknowledgment is an operator-verified matching artifact digest and date, not remote deposit; preserve the original acknowledgment. The independently sealed `OMI-PUBLICATION-RECEIPT` 1.0 and optional `.publication.json` export are separate from editorial state and contain no connection credentials. No additional PKP write capability, publishing permission, OMI model promotion or Tiptap mapping change.

**ADR-009/010/014/017/019/033/038/041 — negotiated native JATS images.** [OJS #67](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/2b77c4bc3a1b0de1acdf232ee1e820add5904735) and [OMP #42](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/a7a8e52b7abba61e3c9bce9a2a6412e106371541) implement the ADR-041 negotiation in the newer plugin sources; [OJS #70](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/60829584b9f5ae917e46a0a0edc3ee78930e15a7) (`1.16.1.0`) and [OMP #45](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/2f648e9927f45171323bd04dabb8d6beea893b78) (`1.9.1.0`) include the already recorded 30 December Gallery hardening. The two PHP profile files are byte-identical to [OMI static SVG v1](https://openmanuscript.org/profiles/omi-svg-static-v1.json). Accept exact safe SVG only for the negotiated profile and scope; disclose safe PNG conversion when compatible raster-only support is advertised; reject unsafe/oversized inputs even before rasterization and do not silently drop figures on an older receiver without image transport. Verify proof and image digests on delivery and readback. OJS keeps private dependent files behind native article download authorization; OMP binds the private image set to context, submission, publication, chapter, format and exact parent proof and redirects through native catalog authorization including price/purchase/registration checks, published/viewable approved format, with raw-file bypass denied. Both revalidate scope and bytes and return restricted MIME/CSP/no-store responses. Wrong or corrupted bindings fail closed; an image digest is not a credential. Exact main CI and compatibility workflows for both plugins are green. Live subscription/embargo/proxy and catalog purchase acceptance, actual upgrade/Gallery approval, third-party viewer support and PDF vector fidelity remain separate. Keep OJS Stable only within its declared support and OMP Preview; do not treat native image support as promotion. Retain seven E02 workflow classes, eight PKP targets and 15 manual gates; the stable 1.0.1 evidence is bound to the released SHA.

## Post-1.0.1 local tools, recovery, review and release — 2026-12-31

**ADR-005/006/016/017/019/043 — explicit local project exchange (Preview).** [Studio #1687](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d0706a4cca4786c0fdb0dda267faf93e208cb80a) extends isolated local PTY sessions to reviewed one-file UTF-8 transfer in both directions. The project remains the source authority: compare both copies with their common ancestor, confirm conflicts, recheck digests, update an undoable editor draft or explicitly add a publication-hidden project source; save drafts separately. The helper is fixed, non-root, in the same pinned networkless guest under `/work`, with no host mount or background upload/deletion; reject hidden/special/linked paths and private recovery archives. Limit each file to 256 KiB and list to 256 candidates/2,048 directory entries. Exclusive creation and digest rechecks precede atomic guest replacement, but arbitrary simultaneous guest writers are not covered by an atomic compare-and-swap; stop them first. Untransferred guest data expires with the session. The separate debugger supports 19 runnable modes: Python uses debugpy, SQL uses statement steps and the other 17 use cooperative instrumentation. Checkpoints, reconstructed stacks and simple values can be incomplete or alter execution; normal runs produce results, debugger output is not attested evidence. Existing local-only pairing, image identity, quotas, non-root isolation, watchdogs and SSH denial remain. Real Docker/device tests are separate from synthetic tests and E02. This merged main commit postdates the accepted 1.0.1 release.

**ADR-001/002/007/008/010/011/015/017 — review import and JATS delivery.** [Studio #1679](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d0abb79bdb67ff9b5f055274ed81877726fc5c22) uses an optional source `paragraphIndex` only when DOCX paragraph flow is verified, resolves exact current block IDs after structured import, and keeps ambiguous or missing comments in private `proofing.pendingComments`. Keep the initial and retained snapshots; assign a live selection explicitly, never guess a first block. The [experimental pending-proofing profile 1](https://openmanuscript.org/schemas/studio-pending-proofing-1.schema.json) ([synthetic example](https://openmanuscript.org/examples/studio-pending-proofing/1.json)) describes that existing array without altering OMI-SPEC-320. Validate known shape, private visibility, absent live anchors and distinct IDs in current and retained states. Source/reply IDs may be stale; they confer no authority. Public renditions exclude pending comment bodies; the author retains editing authority over all authorized content. This additive Studio launch payload does not change PKP signing, capabilities, editorial or anonymity authority. The same change walks nested JATS images and rejects incomplete or ambiguous media packages. [Studio #1683](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/394433bcbd478690ff2c66b2956e87270def9ef7) selects DOCX monograph import by package size or expanded XML size (4 MiB package or 8 MiB XML), and records the actual route; retain semantic round-trip evidence.

**ADR-005/006/013/018/022/030 — persistence and recovery.** [Studio #1681](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c0d2a4d0beb86cced8f49b7716aaec5ecb0f159f) retains unreadable/unsupported local research records and unsaved drafts, checks the prior stored value and exposes explicit recovery instead of replacing with defaults. [Studio #1682](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f522cad4ed4d297089570899ca5f8dc081eb80c6) waits for IndexedDB commit, distinguishes memory-only and unreadable bytes, includes all declared attachments in inspection and recovers only matching asset bytes from a verified same-manuscript package. Compare the observed repository bytes and write in the same transaction before replacing missing/corrupt attachment data; skip a concurrent change, inspect again, and preserve manuscript text, metadata and history. No automatic transfer of a legacy unowned cache. Account generation still scopes the operation. Verify actual interrupted saves and recovery, account switches and retained media on target devices. No container or core version change.

**ADR-019/033 — patch release evidence.** [Studio #1678](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/3b3e6d43e57ddd39a58ed8f41d67116863baea56) implements bounded exact-SHA manifest-read retries without waiving architecture verification. [Studio #1685](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/4e5c8b76fc08cb9ebc9d06218574094c49c10833) extends strict main readiness, explicit dispatch with reviewed SHA/tag and manual Go/No-Go to every 1.0.x patch and prerelease. The separate synthetic DOCX/publication typing regression workflow provides additional candidate evidence, not an eighth E02 workflow class or a machine-independent timing threshold. Retain all seven E02 workflow classes, eight PKP targets and 15 manual gates. The 1.0.1 release evidence applies only to `4e5c8b7`, not subsequent main; no new Stable claim for local tools. No database or OJS/OMP plugin contract change.

## Personal identity, account-owned recovery and PKP gallery — 2026-12-30

**ADR-012/015/016/017/019/034 — personal sign-in.** [Studio #1670](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b2076f2ee6caded3128e0adc51081f576310c77f) implements the GitHub v1 aliases and [Studio #1671](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ec6e2d7975ee6af73810a4772ac7774ec308520c) pins its migration. [Studio #1673](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0ab4fe797327e9e991cd3e916faf9fa74a2975f8) adds Apple, Facebook, LinkedIn, Discord, GitLab and X, independently opt-in, via the additive `SOCIAL` Identity enum. External identity uses `(provider, issuer, subject)`, fixed endpoints; Apple, LinkedIn and GitLab validate signed issuer/audience/expiry/nonce and matching UserInfo subject; Facebook, Discord and X use the provider's stable account ID. New accounts require verified unused email in both account stores (Facebook/X link first); never auto-merge by email. The new `/api/v1/auth/social/{provider}/start`, callback and native exchange use single-use ten-minute state, browser binding or two-minute proof-bound native ticket, and originating session for linking. Apple's exact form POST callback relays to same-site GET; no general Origin exception. No persistent login access/refresh tokens, repository rights, scholarly attribution, institutional or review authority from a personal credential. Both enum migrations require verified Studio and Identity backups plus runtime snapshot before deployment; runtime rollback retains new enum/identity rows. API before clients; operators verify each enabled provider's real consent, cancellation, link/unlink, native handoff and PostgreSQL state, alternative sign-in for rollback, and reviewed privacy notice.

**ADR-005/006/013/016/017/030 — account-owned working state.** [Studio #1672](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e31d444b96abf820731f0150ae96dc59aba846aa) selects recovery, closed markers and assets by API server and immutable authenticated user ID before mounting the editor. Generation checks invalidate late operations and account changes clear native locations and drain prior writes. The old unowned stores remain retained and must never be attributed to the next login; save portable files before upgrading, preserve old profiles, and recover only from isolated copies with independently verified ownership. [Studio #1677](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/fa289b23f360c25dd7e326bb13125ab5ca7c34e9) requires the exact workspace checkpoint before voluntary logout (retry/copy/explicit discard on failure); an unconfirmed server logout locks local access and is retried. Peer messages can lock, not authenticate. All tabs including the last use the save-decision lifecycle. The author can still edit and save every authorized manuscript section; portable OMI has no owner-cache or native-path fields. Browser regression results at the observed main are green; same-device account/server switches, failed writes, native reopen and actual legacy recovery remain deployment/device evidence.

**ADR-010/014/017/019/033 — connector trust.** [OJS #70](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/60829584b9f5ae917e46a0a0edc3ee78930e15a7) (source `1.16.1.0`) and [OMP #45](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/2f648e9927f45171323bd04dabb8d6beea893b78) (source `1.9.1.0`) require HTTPS for Studio base URLs, except HTTP on localhost, 127.0.0.1 and `[::1]`; valid path prefixes remain supported, embedded credentials, query, fragment and backslashes are rejected. An invalid existing URL blocks launch. New shared secrets require at least 32 bytes; blank input preserves an existing nonempty secret, including legacy weak values, and neither stored nor rejected submitted secrets are rendered. Rotate legacy weak secrets explicitly in coordination with Studio. Native settings writes retain PKP administrator authorization and POST handling. The package builders verify actual gallery ZIP/tar archives and SHA-256/MD5 checksums, exclude test/development files and exercise upgrades from checksum-pinned published artifacts; OJS release tags must point at the checked-out commit and existing assets are not overwritten. The signed launch, capabilities and editorial/private-file authority remain unchanged. Exact-source CI and compatibility runs are green; publication, Gallery approval and live upgrade acceptance remain separate. OJS stays Stable in the declared scope, OMP Preview; all eight matrix targets and 15 manual gates remain required. [Support decision](https://openmanuscript.org/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/).

**ADR-019 — release evidence.** The observed main [Studio #1677](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/fa289b23f360c25dd7e326bb13125ab5ca7c34e9) passed Build, browser regressions and Plesk deployment; [CI/CD #5729](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52691926639/job/163081623503) failed when GHCR did not yet expose the just-pushed API manifest and [Tauri #2924](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52691926525) has a cancelled macOS ARM64 build. The proposed manifest-read repair keeps exact-SHA images and both architecture checks before beta promotion; no fallback to older tags or waiver. The stable 1.0.0 acceptance stays bound to its released commit; no new Stable claim for main. Seven E02 workflow classes and the 15 manual gates remain unchanged. No OMI core/container version, Tiptap mapping or connector protocol change.

Retain the 54 planned units: apply identity work to B10/D01 and security evidence, session recovery to ADR-030 persistence and D01, connector settings/package testing to C06–C09/D08 and E02–E05. Check both database backups and reviewed migrations first; do not mark live/provider checks complete.

## Personal GitHub identity, isolated workspace and documentation release — 2026-12-29

**ADR-012/015/016/017/042 — personal GitHub sign-in.** [Studio #1669](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9334be11d077bd9348cb8f38a0654c588e8a142d) adds an optional dedicated GitHub.com OAuth App. The Identity database owns the `GITHUB` identity (additive enum migration), keyed by numeric provider user ID, not mutable handle or email. New accounts require a verified primary email; collisions with existing accounts require explicit authenticated linking. The server uses fixed provider endpoints, the `user:email` scope, PKCE S256, ten-minute single-use state, browser binding cookie or two-minute native proof-bound ticket, and the original session for linking. Discard the access token; sign-in confers neither institutional/review authority, scholarly authorship nor repository permissions. The [proposed repair in Studio #1670](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1670) adds `/api/v1/auth/github/start` and `/api/v1/auth/github/native/exchange` with the same legacy handlers, state and quotas. Existing `/api/auth/github/callback` registration remains supported; a configured v1 callback is also valid. Deploy the Identity migration from #1669 before the API, then updated clients; real OAuth consent, web/native handoff, unlinking and PostgreSQL evidence remain required before promoting this provider. No credentials in manuscript or portable state.

**ADR-016/017/019/043 — isolated development workspace (Preview).** [Studio #1666](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43eac98ac3cfdc49670af9bb1f2349c5ab32ef0) adds reviewed offline source-only npm dependencies, disposable tasks and declarative extension manifests v1 (no arbitrary editor plugins, install hooks or network), plus lossy Jupyter format-4 import/export and bounded Python kernel runs. A user-operated SSH tunnel may send only selected buffers to a trusted remote workstation for explicit preview-only tasks, one-shot commands, snapshots, notebooks and diagnostics. SSH mode denies published-result runs, LaTeX builds and stateful terminal/debugger sessions; the Studio server is not a remote execution authority. No SSH credentials in Studio. [Studio #1667](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/fa0a79f918e695d29b37fe826e45bd19378ef056) and [Studio #1668](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/39823fac6c62a5309c69a1a37ffeef04ffeaca0c) add local-only persistent PTY and Python DAP sessions in separate pinned-image networkless non-root containers, no host mounts or writeback; two sessions of each kind, 20-minute inactivity, four-hour total and 90-second lost-contact reaping. Session outputs are previews, not attested scientific evidence. Existing browser worker limits remain unchanged; ordinary disposable jobs keep their own budgets. Real container isolation and device acceptance remain distinct from unit tests. Do not equate this with SPEC-311 server execution or ADR-020 general plugins.

**ADR-004/008/017/019/023/042 — reviewed documentation exchange (Preview).** [Studio #1666](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43eac98ac3cfdc49670af9bb1f2349c5ab32ef0) links native paragraphs by unique OMI block ID and inline-content SHA-256, with a source hash in the existing hidden project manifest. `omi-native-documentation/1` is a bounded selected rich-inline projection in `omi-manuscript-paragraphs.json`, not a canonical AST, full manuscript or recovery archive. Stale/missing/ambiguous links require review, never prevent author editing. The optional GitHub release uses a separate transient user PAT, exact file review, standalone root commit/tree verification, draft then separate confirmation for the exact tag and publication; no branch changes or overwrites. Native paragraph bundles are private-repository only and leave the device already during draft preparation. Partial remote objects may remain on errors; inspect before retry. The proposed repair resets target, credential and remote approval on each new snapshot and aborts the prior request. The no-retry documentation browser check is added inside the existing mandatory editor regression job; no new E02 workflow class or manual gate. The stable 1.0.0 acceptance remains bound to its released commit; these later main capabilities have no implied stable acceptance. Core/container versions, PKP connector contracts and existing release gates remain unchanged.

Merge the Studio companion repair after HTTP and no-retry browser regressions pass. On deployment, apply the existing Identity migration, deploy API, then clients; exercise both callback configurations and cross-route replay, existing-account collision and native proof. Verify PTY/DAP watchdog cleanup, SSH denial and notebook/task isolation in the real Docker workflow. Verify new snapshot review reset and private bundle denial in the existing editor gate. Update this baseline after implementation CI; do not promote Preview or waive exact-candidate evidence.

## LaTeX note compatibility, exchange review and candidate evidence — 2026-12-27

**ADR-001/004/005/006/008 — persisted Preview fields.** [Studio #1644](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9a130aec4c4c619aa8949dc21c180ce33b7bedd9), [#1645](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f890ed5653182b758ed1749610701e8f534280e3), [#1650](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/de3a741b62b933740797c6422c70428bd13e9725) introduce explicit and nested footnote numbering, note math/citation bindings, bibliography ownership and grouped references. Add an experimental [compatibility profile 2](https://openmanuscript.org/schemas/studio-latex-authoring-2.schema.json) while retaining profile 1 byte-for-byte. The Draft 0.3 annotation admits a nonnegative literal `noteExplicitNumber` (maximum 2147483647), mutually exclusive with the existing custom mark. Validate known fields in current and retained states, including rich note content; retain missing and stale references for manual correction. Nested notes belong to their enclosing annotation. Source intent is descriptive, not an identity claim or a second canonical AST. Authors retain full editing authority; validation does not require resolving every source binding.

**ADR-006/008/009 — exchange preflight.** The application exchange session owns the LaTeX coverage check and consent against the exact captured source sections. Destination-specific warnings apply to the known destination; an unspecified destination includes all relevant warnings. The UI presents findings and asks whether to proceed; stale snapshots or declined consent cancel that preparation. Generic export receipts retain warning codes and outcomes without private filenames or TeX fragments. No implicit compilation, publication authority transfer or new release gate.

**ADR-019/043 — evidence.** [RC15](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d4ede032105c1d35ba26713f304e474b64576296) has ordinary release evidence, but its [Readiness run](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52001377870) skipped strict readiness. Full exact-candidate E02 acceptance and manual Go/No-Go are not verified; distribution availability and the optional real Docker smoke are separate evidence. Keep the existing required seven workflow runs and 15 manual gates. Do not assign a later main revision's evidence to RC15. No core/container version bump, database migration, API-v1 or PKP connector change.

## Linked LaTeX authoring and private archive boundary — 2026-12-26

**ADR-001/004/005/006/008 — Preview authoring, not a second document authority.** [Studio #1638](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0aef9cbc1fae93fd70dcb9f488f0069f495dc5db), [#1639](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f25a5d6d422236996760287cb8be0c6fe99e0824), [#1642](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0be24cff6e83b342656db00f180a791edd20b57c) add linked LaTeX block editing, static macro interpretation, native footnotes, multi-file sources, checked writeback and attached binaries including PDF figures. The current opaque editor encoding retains source text in publication-hidden code blocks, JSON-string `omiLatexMap` (versions 1 and 2) and `omiLatexAssets` (original/replacement bytes, digests), and the `omiInlineMath` mark. Publish the separate experimental compatibility profile 1 ([schema](https://openmanuscript.org/schemas/studio-latex-authoring-1.schema.json), [synthetic example](https://openmanuscript.org/examples/studio-latex-authoring/1.json)); it describes decoded known fields, not the canonical OMI AST. Shape and size checks cover current and retained revisions. Stale or missing bindings do not invalidate authoring; only checked replay against the current source permits automatic writeback. Preserve unknown future map versions opaquely within the envelope budget and do not interpret them. Source paths are virtual, and size, hash, collision and reference checks apply before readback/export. The author can continue editing all manuscript content and source; failed regeneration is a diagnostic, not an editing lock. Loss reporting, canonical ContentCodec conversion, interoperable asset storage and independent round-trip evidence remain open. No OMI-SPEC-320, core/container version or database migration.

**ADR-006/008/009/017/042 — private delivery.** The opt-in `% OMI-ARCHIVE/1` `.omi.tex` wrapper embeds the entire unencrypted native OMI ZIP after the visible source, with separate SHA-256 bindings and exact byte length. It is a private recovery artifact, not a publication format, a new authoritative container, or a compiler input. Recover unchanged archives only through validated native import; source edits require review against the matching current snapshot. Use a `PRIVATE-` filename and explicit warning for full backup and original/updated linked source exports; metadata and unpublished attachments stay out of public projections even when a code block is made visible. Reject private wrapper markers/content and `.omi.tex` in generic source transfer or local compiler/LSP input, including a renamed archive; standard `.omi` backup retains the existing private-only GitHub policy. Ordinary LaTeX source and the visible-figure package remain separate; check fidelity before publication.

**ADR-016/017/019/043 — local adapter extension.** [Studio #1634](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43ec723089beb009dffff6bf5c9f317bfdfcab1) / [#1636](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ecd35173323641c33ee6c10f1e7412bc5fb6ef0a) add explicit import-request traces across 19 modes. The paired image also offers explicit pdfLaTeX, XeLaTeX and LuaLaTeX builds and selected macro observations. The same image ID, origin, session key, fresh non-root networkless container, quotas and no host mounts apply; LuaLaTeX can execute Lua inside the guest, so shell-escape disabled is not a sandbox substitute. Use fixed engines only. Retain the 6 MiB request, 256 files, 256 KiB/source, 4 MiB total source, 30 s run/observation and 45 s analysis/build; only the `latex` action admits up to 9 MiB response including at most 6 MiB PDF and 10,000 source locations, and up to 32 selected attachments / 3 MiB. Other responses remain 512 KiB. Measurements are advisory snapshots and require reviewed acceptance; compilation is opt-in. The local PDF is a preview, not the pinned publication build, PDF/X evidence or a PKP transfer authority. No API-v1, identity/review or connector change.

Merge the profile/schema PR before its Studio byte pin. Retain the existing aggregate Build and all release evidence gates. Require bounded shape/negative privacy tests, then separately run all three real Docker engines, malformed asset/response and target-platform pairing acceptance before promotion.

## Paired local toolchain, runtime identity and release evidence — 2026-12-25

1. **ADR-043/016/017:** reconcile [Studio #1628](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5aa718e9b30855df33336cf99ffb681bceceffaa)–[Studio #1632](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/59c7f6714328f6bef56911bf5d6dc451ba64aeac) as optional local Preview capabilities. Merge [Studio #1633](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1633) ([proposed commit](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/3baf232c63e7a0766e226e94de7e851f8ee1f39e)) after CI. Pin the local image ID per bridge session, reject different/missing response identity, record the ID in the existing runtime string, retain old records and author editing. Test tag replacement, missing image, guest spoofing, legacy pairing/records, browser engine independence, cancellation, selected files and stale edit rejection.

2. **ADR-019:** retain the existing required Build aggregate and its new Java/.NET stdio step; separately run the real Docker smoke using one fixed image ID and record native/browser pairing, isolation, resource limits and failure recovery before any Stable promotion. No new required workflow class or downgrade of current release gates.

3. **ADR-042:** retain read-only history/branch distance with fixed API and transient user token. Maintain explicit source exchange/authorization boundaries.

## Private review-source exchange and independent publication diagnostics — 2026-12-24

1. **ADR-008/009/022/036:** keep [Studio #1621](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e41acaa468a739c4f8835bbe1af8d3a658113622) / [Studio #1626](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/bfc24f70d58cdedc834431e46c689dd80436f7cb) as distinct explicit private deliveries, with no selection or approval prerequisite and no transfer to a public repository or service. Test source/fingerprint limits, warning/cancellation, destination guard and stale bound-source rejection. Keep code-run replay scoped to the same binding and recorded time.

2. **ADR-019/021/022/036:** retain independent bounded historical/current/source-only checks ([OMI #431](https://github.com/open-manuscript-initiative/omi/commit/dda455ac4b458da4d972cd87f81e1d40eab3ec9d), [OMI #432](https://github.com/open-manuscript-initiative/omi/commit/f3ff265f1bb2b0b19d99a3376944e1c71d2fd65b), [OMI #433](https://github.com/open-manuscript-initiative/omi/commit/25156081c2d2fd2ee85f19b76637d0a3b82a457d), [OMI #434](https://github.com/open-manuscript-initiative/omi/commit/740ce88335ac8112f773bab5b6bc93cb14d5099d)); [Studio #1620](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6548b089f33e8c806d523d24c43de899c6c0934f) may reopen only an editable selection with cleared graph-label consent. Test [Studio #1624](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/83c04321c6578cf9cdb121b08c056bdc8e86bd0c) / [OMI #435](https://github.com/open-manuscript-initiative/omi/commit/acb524b3f5eba7b0182c09f364a7f0290e494726), [Studio #1625](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5612cca0bab75bd4ff564954d28fc269b2b84a46) / [OMI #436](https://github.com/open-manuscript-initiative/omi/commit/8f0c7c93096c6fb3723291213bf37cd03abe0a1f), [Studio #1627](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/92eeef8ddafd6ec5cff397026ddac510c88e465b) / [OMI #439](https://github.com/open-manuscript-initiative/omi/commit/6abb472bf2be7408a66bdd999103fca43bbe4b49) as diagnostics, not approval reuse; require a fresh exact source/decision/output review after any source change, even omitted edits.

3. **ADR-019/021:** retain the existing reciprocal OMI workflow, add byte equality of the row-order fixture and run the actual Studio/OMI row-order comparison with `OMI_COMPARE_ROW_ORDER=1`. Record both revisions, do not report skipped checks as successful, keep 63 checks and row-order observation separate. Keep existing E02 and production/platform acceptance unchanged.

No change to the OMI core/container or research-project envelope version, Tiptap boundary, application-state ownership, API-v1, identity/review authority, database, PKP connector contracts or mandatory E02 release gates. The public projection remains experimental; public hosting, access control, revocation and independent provider/physical platform acceptance remain open.

## Public result diagnostics, project rescue and platform/compute evidence — 2026-12-23

1. **ADR-008/019/022/036:** merge [Studio #1617](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1617) and the companion independent CLI correction after CI; preserve exact source/decision/output approval, chart type/column compatibility and identical synthetic key comparison cases (insertion/removal, relative reorder, numeric lexeme, types). Keep [Studio #1605](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/54a77b1c7549d5937ae2bd68a6f98365bf42189e), [Studio #1606](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e44ae26ac8594aebcfb427daed8d7e5809f56924), [OMI #425](https://github.com/open-manuscript-initiative/omi/commit/030252b4198ea630ca09c0a2314e133d591c88eb) experimental; [Studio #1607](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/921973edb82098148862ce63d223d8919042e9d8), [Studio #1610](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e9f70f0e509b123ad73b40729f550c67d45aa7ac), [Studio #1612](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c0d0aca0cdbbe689b1d9ee3453e3653a44de4430) are editable selection and preview operations, not public hosting or authorization.

2. **ADR-006/013/036:** [Studio #1613](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/138a5e103be1d095f6cb87744b72f79a0eea819e) / [Studio #1615](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/68a67fcc9760fdd3bb0de1f240dbf58e7ab3e537) implement separate verified new-copy delivery on browser/desktop. Exercise exact receipt, malformed backup, no-overwrite, cancellation, location/durability warnings and unsupported filesystems; retain mobile/provider/physical device gates.

3. **ADR-016/019 (D05):** [Studio #1614](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0c62b6b276891d1bc95753cabd7f529b0e621162) run emulated WebKit PR/main smoke and retain exact-commit native simulator build before signed IPA. Check actual required-check settings; migrate the old required check only if present and after new check verification. Keep native/physical acceptance and E02 separate.

4. **ADR-039/019:** [Studio #1616](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/dd173b01d66d6cfe39ae6f422850abfd2a00ec16) close the identified strict bounded request/record reader paths without changing legacy, authorization or direct-payload rules. Test independent interoperability and remaining REQ-OCI scope before promotion.

No OMI core/container or research-project envelope version, Tiptap boundary, application-state ownership, API-v1, database migration, PKP connector contract, mandatory E02 gate or Stable promotion follows from this checkpoint.

## Linked research review and publication projections — 2026-12-22

1. **ADR-005/006/008/013/036:** consolidate linked graph review, 0.1.0 decision checkpoint and local autosave ([Studio graph review](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/32a30d18417408a3cac2c57ccf9b9ddb329cbd90), [checkpoint](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/184e2fabcd19e827056f54133e0b6e4225ae5de5), [autosave](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7e19e75b50d5bcc076a148707b4409e2f16fd052)); merge [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) after CI. Separate explicit legacy import from canonical linked read/write. Require duplicate/unsafe-number rejection before writes, retained original and local edits, explicit disconnect, wrong comparison/scope/mode, expiry, CAS of autosave and stale refresh. Retain the immutable checkpoint schema pin; compare Studio and OMI offline checkpoints with exact base/device/file order and serialization. Reject incompatible merge inputs and require explicit application. Do not equate selected-file review with provider CAS.
2. **ADR-006/013/019/036:** test [readback](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f87112317400b19bef849db7e5939ff01214552f) byte preconditions/readback, failure and recovery with a retained independent copy; distinguish local cache, selected-file receipt and provider-confirmed revisions. Require separate browser/native, archive and live provider tests before broadening storage claims.
3. **ADR-008/009/017/019/021/022/036:** reconcile [Studio #1601](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1729138333566a06146d439180ebd09cf0796353), [OMI #421](https://github.com/open-manuscript-initiative/omi/commit/996ffffa4cfd13101a9afa6a508d2f2f12ae63d0) and [OMI #422](https://github.com/open-manuscript-initiative/omi/commit/ff4a8cd2c453963557ce81a54cdeb7e7d1fcff8f). Check exact current source/decision/output bytes with independent reviewers, privacy-negative/stale cases, identifier/selection/byte bounds and native destination guards. Keep private evidence opt-in and separate; validate supported metadata/graph/table subsets and keep result snapshots temporary. Decide public host/index, access authority/update/withdrawal and evidence before promoting or adding profiles. Preserve author editing.
4. **ADR-019:** [SPEC observation workflow](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/204fe28b3c59f4ec3306cb6a3c2e4cfcea6d4ea1) and synthetic reference checks are additional scoped evidence; retain the exact-candidate mandatory release inventory. No schema/container or API-v1 migration, new PKP support or gate waiver.

## Mechanics compatibility, project operations and Open Compute — 2026-12-21

1. **ADR-008/022/036:** merge [Studio #1590](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c10baa761c27b2e071c4d84434080a1c42ae47e4) once CI succeeds. Test classic v1 round-trip, v2 mixed export and restore, known mislabeled v1 migration with raw backup, future-version rejection, scope changes, wrong project/resource/type/media/version, failed durable write/selector and opaque peer retention. Keep case import distinct from project restore; retain author editing.
2. **ADR-036/019:** track SPEC-360 Draft 0.3.0 REQ-PRJ-025–027 and SPEC-350 Draft 0.3.0 REQ-CON-039–041 ([revision](https://github.com/open-manuscript-initiative/omi/commit/4a648541679354b0a5a2eee377b8dc7cd20a1f44)). Use independent expected scope/plan/build/placement, no historical evidence upgrade by filename. Bind the new adapter revision to separate browser, native and provider tests. [Nextcloud evidence](https://github.com/open-manuscript-initiative/omi/commit/26a6bbacb571f26ba1e986640bd6bb9d1dc37f62) is isolated and source-pinned; external accounts, Studio direct transfer and archive-member support remain separate acceptance work.
3. **ADR-039/017/043/019:** [SPEC-311 Draft 0.1.0](https://github.com/open-manuscript-initiative/omi/commit/33f5855637a1f5e546b092d088298b3538dabd2d) is now active. Map each profile to its authorization, strict wire/parser, ownership/replay, deadline, digest, cleanup and isolation tests; pursue REQ-OCI-032–033 parser gaps, independent interoperability, sustained admission/load, revocation/restart, native device and operational isolation. Keep local scientific execution out of these PDF profiles. No automatic fallback or confidential input; do not make Draft evidence an E02 workflow substitute or required gate without a separate decision.

Status: proposed companion repair; current targeted Studio unit/type checks passed. Browser CI, exact-candidate and live acceptance remain separate.

## Code authoring, local execution and research projects — 2026-12-20

[Studio #1572](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ac6728a57b743fa114fe7ae3dfb7161a2af8efb) · [#1574](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/4c5f0f5f53f532ea0c0aa998cbcfc3674c9b04fc) · [#1576](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f90f40a95f92f8115b967cefb3f2cc656d72806) · [#1585](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/401c9c248f913a685737056c7f56bb43e403898a) · [#1586](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/727016865c5c60bd612790e7b2288aac3eba2daf)

1. Publish the separate experimental code-authoring profile and pin its bytes in Studio; validate working and historical snapshots with synthetic negative and compatibility tests. Do not rewrite retained revisions.
2. Bound paused execution and prove cancellation, memory, input and output limits; keep local runtimes Preview across native/web until actual hostile-corpus and device evidence.
3. Contain GitHub package admission at the transport and UI boundaries, preserve explicit source review and Git head preconditions, and reject shared manuscript uploads pending a reviewed disclosure grant.
4. Adopt Draft 360 for Mechanics project JSON and project-ID cache selection while retaining case-file exchange and legacy recovery. Test project switching, malformed pointers, opaque resources and exact reviewed contribution.
5. Run exact-candidate CI, retain every existing mandatory workflow/archive, and review public/anonymous projections and live provider acceptance independently.

Status: proposed companion Studio repair; verify merge, exact-candidate CI and deployment/device/provider evidence separately. No core schema or container version bump, database migration, new Studio API endpoint or change to mandatory E02 workflow classes. Preserve author editing.


## ReadCube integration boundary — 2026-12-19

- **ADR-008/014/015/017/019:** review [Studio #1573](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1573) ([proposed source](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f95a043a8b434cb61d64105ccc13a25cde2f18b)) against the drift introduced by [Studio #1571](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f98d24957ad35df94eed6db962f63a7e88c0696). Keep file exchange and reviewed citation updates. Require identical admission on both API mounts, exact Zod/OpenAPI regeneration, negative missing/replayed/expired/cross-account/destination/connection-changed grant tests, allow-listed response and credential/audit privacy tests. A grant is limited to one personal library pull and never authorizes manuscript or confidential disclosure.
- Deploy server and updated clients together; old unversioned sync clients lacking a grant fail closed. No DB migration. Check live licensed endpoint and native file exchange/connection/disconnect before any Enterprise Stable promotion. Revisit before a multi-instance deployment (shared atomic grant storage required), new scopes, remote write or background sync. Keep exact-candidate mandatory release gates intact.

## Image v3, local HTR and release handoff — 2026-12-17

1. **A02–A06, B01/B05, C14 / ADR-040:** register [v3](/schemas/studio-image-authoring-3.schema.json), keep v1/v2 immutable and pin the canonical OMI commit ([OMI #385](https://github.com/open-manuscript-initiative/omi/commit/399018ab2f7d42d2aa43c12c9d6e666aac6021c8) · [Studio #1542](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9e88a201160cf39eabe673211421e367dec2e485)). Retain mixed-version/history, unsupported-profile rejection, geometry/asset, neutral reset and raster-only tone/trace tests. Run conformance without changing the container.
2. **ADR-008/013/022/036:** document the v6/v7 local project and independent model export/cache contracts ([Studio #1543](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c23be9207b9af202dd8cbaa6884df9e542240e27) · [#1545](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7de7b092cc170255bf73cdd649052f38a1dbd32b) · [#1556](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/464f8007f944fe37a076adc7d7db7789d042cd0a)). Keep the private tool scope and explicit opt-in, warn before source removal and model transfer, verify local deletion/concurrency and cross-scope isolation. Before integrating HTR into SPEC-360, decide project ownership/reuse/retention, migration of old model files and independent accuracy evidence; no new mandatory 1.0 gate or silent migration.
3. **E02 / ADR-019:** [Studio #1559](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/06506176da2120b10dd2ac807df8740ff5d3b9a9) replaces the required demo job with the proxy job. Keep all seven classes and every other required job/archive; use exact-candidate evidence, including actual host migration/rollback and production WebSocket acceptance separately.
4. **ADR-016/019:** [Studio #1554](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f339663210fa441539e39c16c2de29011d3ebdb1) formalizes Play review handoff. Retain the signed build and all E02 requirements; distinguish review requested, edit accepted and available on the selected track. Do not use CI success as a device or Play availability receipt.

## Scan authoring v2 and exact-candidate Press evidence — 2026-12-16

1. **A02–A06, B01/B05, C14:** register the [v2 image profile](/schemas/studio-image-authoring-2.schema.json), retain v1 unchanged, and pin the exact bytes of both in Studio. Add schema-positive/negative fixtures and retain the existing semantic geometry, assets, mixed-revision and public-projection tests. Reject unsupported versions without input mutation. No automatic migration or container change.
2. **E02 / ADR-019:** retain all seven mandatory workflow classes, including `press-production.yml` and its long-issue delivery archive. Separate the strict real SVG/PDF diagnostic into `press-vector-fidelity.yml`; it is not an E02 workflow class. Match its archived report and output digests to the reviewed SHA before making fidelity claims. This restores the intended distinction without adding or removing a mandatory gate or promoting any support tier.

## Editable images, JATS delivery and PDF evidence — 2026-12-15

1. **A02–A06, B01/B05, C14:** pin and compile the optional image schema; test original, derivative, trace, history, rejection of unknown edits and public projection.
2. **C03–C11, C14, E01/E04:** pin identical policy, capability example and SVG cases in all three consumers. Exercise both API paths with the same guards, old raster peers, target changes, digest order and OMP set mismatches.
3. **E02:** record the limit of workflow evidence. Archive strict PDF results against the tested revision separately. No new required workflow or support promotion.

## External PDF processing and publication evidence — 2026-12-14

[ADR-039](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/47f30412f50c2707b8fb4ec91c49f04b6ae64004/docs/architecture/adr-039-open-compute.md) (proposed; experimental providers) · OMI-SPEC-311: Reserved / Exploratory · OMI-SPEC-230 `0.4.0` Draft · OMI-SPEC-240 `0.4.0` Draft

- C03–C05: compare v1 schemas with runtime denials. Test disabled personal access, membership changes, wrong digest, stale selection and revocation. Repeat across restart and on devices. Never replay an uncertain POST automatically.
- C06–C09/D08: test same-name figures across articles, reordered dependencies and partial delivery. Retain confirmed receipts separately from unconfirmed and unattempted outputs. Inspect the destination before retry.
- E02: record PDF digest, inspection plan, physical page and independent DOI label/target results for each artifact. Keep these checks supplemental. Retain eight mandatory PKP results and archives and 15 manual gates.

## Processing permissions, reader exports and Windows installation — 2026-12-13

**A09, C03–C05.** Deploy both API aliases before switching clients to v1. Compare OpenAPI with the runtime schemas and test both routes for equal permissions and denial before parsing. Count both validator POSTs as processing and the policy GET as control traffic. Keep older single-GET receipts readable; reject duplicate probes in a shared measurement. Require independent qualification of the licensed engine and profiles before relying on final-file validation.

**B07, D02–D05.** Test the [collaborative reader](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5fecb6d297747f8da34b2cd6040bd52a77a7e38b) with a peer edit between capture and download, then verify a fresh export. Check [offline restart](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/8ef4963c9762ab40f7139e9f9a19aa772cc8454a) with a missing or damaged program, unrelated routes and explicit file reopening on each supported browser. Retain the Windows upgrade matrix, installed WebView2 checks and Program Files permissions guard.

**E02.** Keep the Windows evidence on the exact candidate. The collaborative experiment remains supplemental. Retain eight mandatory PKP results and archives and 15 manual gates.

## Local publication processing and OJS delivery — 2026-12-12

Extend the existing renderer and native adapter work with platform-specific start/stop, interrupted install and explicit recovery, local cancellation and no implicit remote resend. Keep the existing per-tab resource and exact-byte parity regressions in CI; run representative long-issue memory and timing acceptance separately.

For C06–C09/D08, test whole-issue versus article targets, installation and scope changes, separately confirmed partial results, and image readback/replacement on supported OJS versions. Record exact Studio/plugin/PKP identities. E02 keeps eight PKP results/archives and 15 manual gates. Candidate labs and synthetic checks neither waive those gates nor add a new mandatory gate by themselves.

[Workstation](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e2bdf6f9461887c14fced8f7a843313a0fee6445) · [Job workspace](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/73a5e0ee9edac0a83a01dd4b8574b0dd0d301) · [Canonical bytes](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/639e4135b102a41ac932773a02ec199e1a72a4cf) · [Issue galley](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/da1569013f323dd6af451df11adf8f129409f0f8) · [JATS images](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/99b93f8bd92ee5d2ef5c7ce55fdcf5a0a78bd0b7)

## Translation and PKP PDF proof delivery — 2026-12-10

T02/T05 and A06/B06: retain the session-owned migration event, 0.1 legacy read, 0.2 history and exact ordered-group review checks. Add explicit editor-independent anchor mapping and round-trip evidence before promising interchange or stable conformance. Keep the public-note projection and ordinary source editing intact.

C06–C09/D08: validate each proof receipt against the inspected receiver and exact artifact; retain earlier confirmed receipts, stop on uncertainty, and require native inspection before explicit retry. A durable delivery-intent and recovery ledger is follow-up work for SPEC-230 conformance, not implied by receiver reuse. In E02–E05, keep the eight mandatory PKP jobs/archives and 15 manual receipts. Track the pinned two-platform SPEC-230 run as supplemental evidence; promotion to a mandatory gate needs its own decision and exact-candidate integration.

[Studio #1380](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/77298e83a400eb2ecc95e4f9e9b3ec9cb18d08b5) · [OMI #367](https://github.com/open-manuscript-initiative/omi/commit/7b3ab3cd274b63c057b873ec9324eaee324df2ab) · [OMI #370](https://github.com/open-manuscript-initiative/omi/commit/05a65bafdbf97133964402500fb76671f1f70b4b) · [OMP #39](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/e9f7133861fb5a20f0e099d68ba852c16e9355b5)

The proposed Studio correction for legacy review readiness and exact proof receipt checks is [Studio #1384](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1384). Treat those checks as implemented on main only after it merges; this documentation does not establish a deployed result.

## RC8 architecture checkpoint — 2026-12-08

Extend collaboration acceptance with both route families, current-role checks, stale writes and download of the exact source revision plus saved layout. Add portable research checks for snapshot exclusion, explicit editable-data inclusion and behavior in other readers. Record OJS EPUB evidence against exact Studio/plugin/PKP versions. Track SPEC-360 0.2.0 and SPEC-240 0.3.0 separately from E02: draft conformance evidence is not a new mandatory release gate.

## RC7 architecture checkpoint — 2026-12-02

Keep the no-retry Office recovery transaction/process-termination CI step. Before native promotion, test saves, collisions, external modifications, interruption and restart on supported desktop filesystems and mobile providers. Measure memory on representative manuscripts, then record evidence against the exact release SHA without waiving existing gates.

OMI-SPEC-340 Draft 0.8.0 adds exchange, independent validation and conformance-review contracts. Track Studio coverage and independent evidence per profile; the Draft is neither a Stable capability nor a new RC gate. RC7 retains OMI-SPEC-320@0.3.0.

[#1148](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/24b1dfd1c537343e8479b30b0edc5a9781b0ee04), [#1141](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/89a57c2a443e865ed955193cd51dab3f4fd981e9), [#1144](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9ed1fa7cc03372954cc9c06baca7938d308df19a), [#1146](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a50dd82d0a22a25b23312b235b0b6ad5e312270c), [OMI #344](https://github.com/open-manuscript-initiative/omi/commit/14501118cbba4e4dd12bc85f26944037b58fc686).

## Live publication editor → OJS — 2026-11-18

Extend C03–C06 using the existing renderers and OJS artifact adapter. Characterize exact style/output binding and stale source/style/server denial; preserve partial receipts with no automatic replay. Run existing publication-artifact unit and desktop/mobile browser gates, then E02/E03 real-provider acceptance. No new receipt version or gate waiver.

Select HTML and/or one PDF mode, preview, then explicitly confirm. Native Production inspection and the existing workflow token are required. A changed local source/style/server invalidates the prepared group. Each native file transfer remains atomic independently; confirmed earlier files survive later failure. Reinspect before retrying, without automatic replay or publication. Existing schema/container/build/connector versions and database migrations remain unchanged.

Maintainer-approved direction; proposed implementation pending companion merge/CI, with deployment acceptance separate. [Studio ADR-038](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/426247b82fd5f3f25167aa020f4b655f155dae6a/docs/architecture/adr-038-live-publication-ojs-handoff.md). [Studio PR #933](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/933).


## Editorial production and connector reconciliation — 2026-11-18

Keep the new native copyediting/proof workflow and external OJS authority. Canonical production and connection editorial APIs use additive `/api/v1` mounts; old paths share the same handlers with deprecation links. Zod request/response DTOs generate checked OpenAPI and client types. A semantic production repository port keeps row locks, CAS, immutable files, source acceptance and the existing atomic delivery/outbox claim in the persistence adapter.

Native READY is an exact-source/exact-artifact delivery gate, not scientific acceptance or an editing lock. Authors may edit every document part; changed proofs need renewed approval. OJS workflow/metadata are versioned profile extensions behind `omi-publishing-editorial/1` capability discovery and native authorization. Current OMP explicitly reports these new operations unsupported; existing OMP flows remain. No complete connector freeze, new external review assurance, automatic metadata replay or distributed transaction is claimed.

Status: proposed coordinated repair pending merge/CI. Keep the existing reviewed production-table migration; this repair adds none. Production/OJS deployment and real workflow acceptance are separate from repository tests. New tests strengthen the existing gates, not a gate waiver. Existing OJS exact-candidate manual gates must include the new workflows and exact plugin/package identities; the six PKP E02 jobs and current receipt requirements remain mandatory. OJS 1.8.3 package/native-install checks do not by themselves certify live workflow operation.

[Studio ADR-037](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/7e79e002d1d06c46fef60e40c1dd09017d946d82/docs/architecture/adr-037-editorial-production-and-connector-contract.md) records contract, alternatives, rollback and revisit triggers. Refines ADR-005/006/009/010/014/015/017/019/021/032/033. Proposed implementation: [Studio PR #932](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/932).

Implement this bounded repair under B/C API-persistence work, then run existing E02 and native production acceptance before promotion. Future OMP parity and metadata outbox each require their own adapter, negative/concurrency tests and real provider evidence.


## Research-project contract reconciliation — 2026-11-15

Extend A02/A04/A06/B06 and ADR-008/022/036 work: pin the canonical project envelope/schema/golden, generate native-CSP-safe validation, and test independent JSON consumption plus legacy migration and metadata retention. First implement project cache ownership and explicit open/add operations; only then add direct-transfer/provider conflict adapters and reviewed public projection with separate capability evidence. No Stable promotion or existing release-gate waiver.

Status: proposed coordinated repair pending companion merges/CI; deployment and provider acceptance remain separate. No manuscript/container generation change or database migration.

[Contract, compatibility and current implementation](https://openmanuscript.org/docs/specifications/research-project-model/#20-implementation-status).


## Text-box and research provenance — 2026-11-13

A02–A06/B06: reconcile canonical Draft schema, pin bytes/checksums, generate profile validation and verify legacy/future recovery plus DOCX/JSON/container round-trips. C11/ADR-022/023: use reviewed snapshot contribution with atomic provenance/history and privacy filtering. Keep the existing OMI-SPEC-320 exact-candidate gate mandatory; coordinate OMI and Studio changes before rollout.

Status: proposed coordinated repair; merge/CI and deployment acceptance remain separate. No database migration, container-generation change or new review authority.

[Profile, decision and acceptance scope](https://openmanuscript.org/docs/governance/studio-1.0-architecture/text-box-and-research-provenance-2026-11-13/).


## Privacy/API boundary repair — 2026-11-08

Apply A09/A10 to the new privacy/account-copy surface: introduce additive v1 and shared legacy mounts, derive OpenAPI/client types from strict Zod DTOs, standardize read errors/correlation, and inject a repository port between application export scope and identity Prisma. Preserve session admission, explicit selection, collection caps, optional-role migration compatibility and the partial-export disclosure.

Required checks: `npm run test:privacy`, server/frontend builds, optional-role authentication/projection regression and privacy browser tests. The existing CI privacy step includes DTO/OpenAPI parity, alias quota/isolation/error coverage and native-origin checks; it does not create a weaker parallel release path. Keep exact-candidate and manual operator acceptance gates. Deploy API → web/native clients; compatibility paths stay until a reviewed removal policy. No new migration or authoring lock is needed.

Companion source and this reconciliation remain proposed until merged and verified. Do not replace missing operator facts with invented data or call the partial account overview a complete rights export.

[Studio ADR-034](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/2f65195633542fe194c9dc37760fd47ecfb95a46/docs/architecture/adr-034-privacy-api-and-account-overview.md); [Studio PR #886](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/886).


## PKP support and release evidence — 2026-12-10

OJS 3.5.0-4 through 3.5.0-7 are in the Stable acceptance scope. OMP remains Preview for the same four versions. E02 requires eight version-specific results and archives. The v1 receipt requires 15 manual gates, including the new `ojs-3.5.0-7` gate.

Apply this evidence scope to C06–C09, D08 and E02–E05. Keep the original 54 units and dependency order. [Current support decision](https://openmanuscript.org/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/).


## Publication rendition boundary — 2026-11-04

Keep the original 54 units. B01/B03/B07 cover application/session/history integration; B05/B06 still address the source ContentCodec, not removal of editable publication renditions. C03–C05 specify and test source-to-rendition mapping, immutable build inputs and loss reporting. C15/E03 cover exact-content assurance, privacy, explicit refresh/conflicts, recovery and performance. Documentation does not implement those behaviors or relax E02–E05.

[Inspected source, decision and acceptance work](https://openmanuscript.org/docs/governance/studio-1.0-architecture/publication-renditions-2026-11-04/).




## Outbound security and acceptance checkpoint — 2026-11-02

Retain the existing 54 A01–F03 units and dependencies. C12/C13 now characterize and harden the merged pinned transport rather than introduce a replacement. D-phase acceptance records the service-cgroup/shared-UID topology and separate PDF worker. E02 still requires exact-candidate workflow/artifact and owner/manual receipts; issue closure cannot replace them.

**Current evidence authority:** [reviewed security/acceptance checkpoint](https://openmanuscript.org/docs/governance/studio-1.0-architecture/security-acceptance-2026-11-02/). Its dated status supersedes older claims below that #765/#774 are open or that connection-time pinning has no implementation. Historical findings remain historical; closed issues do not supply missing RC receipts.

> Historical checkpoint: **2026-11-01**. Earlier checkpoints are historical where superseded. Proposed repairs require merge/CI; real acceptance remains separate.

## Session, integration and release evidence reconciliation — 2026-11-01

Reviewable repairs: [Studio #813](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/813) · [Studio #814](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/814) · [Studio #815](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/815) · [Studio #816](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/816) · [Studio #817](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/817). During the repair, [Studio #812](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/812) merged the E02 collector. #817 reuses that existing latest-attempt/same-SHA/job/archive gate (including OMI-SPEC-320 conformance), adds candidate-only build/review and binds actual publication bytes/manual receipt; it does not introduce a competing workflow inventory.

These bounded repairs supplement the existing 54-unit A–F plan without renumbering it. Preserve the editor, Yjs, immutable checkpoints and renderers.

| Repair / phase | Goal / expected files | Dependency | Blocking regression | Breaking / technical risk |
|---|---|---|---|---|
| R01 / D | Opaque Office sandbox in `EuroOfficeIsolatedFrame.tsx`, server embed host and CSP | Existing owner-scoped Office launch | Real host/browser parent/storage/API denial and handshake; Windows/Android provider save/reopen | API/native must roll out as a matching pair; medium technical / high unpatched security risk |
| R02 / B | `documentSessionManager.ts`, Zustand session adapter, `App.tsx`, recovery; per-ID native locations | Existing store/history; independent from R01 | Two pending manuscripts, batched open, selection, checkpoint, recovery; actual mocked native A/B writes | No portable change; medium |
| R03 / C | Shared extension router, `extensionRegistryService` + repository, client v1 URLs | Existing manifest schema | v1/legacy validation, 401 and per-owner parity | Additive endpoint; low–medium |
| R04 / A+C | Manifest serialization profile; preserve exact historic snapshots; shared golden and spec implementation note | Existing 320/330 reader and v1 digest evidence | Actual Studio reader + independent ZIP/CRC/SHA processing, historical digest preservation and unknown profile denial | Experimental additive profile; medium; never silently migrate historical evidence |
| R05 / D | Production socket requirement; dedicated worker local executor and rollout guide | Existing systemd socket implementation | Missing/false opt-out production failure; no dispatch fallback; real host resource/secret/network acceptance | PDF unavailable until service configured; medium |
| R06 / E | `rc-evidence.mjs`, workflow dispatch evidence/prior-build inputs, exact artifact reuse | Existing strict issue gate, all real acceptance | Missing/foreign SHA/run/gate/hash denial; exact prior platform build jobs and CI/CodeQL/PKP/readiness results | Beta flow retained; high promotion-safety importance / medium technical |
| R07 / A | Five EN/HU baselines, Studio ADR-030 and non-normative 330 profile | R01–R06 concrete code and fixtures | EN/HU docs, 54-unit roadmap contract and cross-repo fixture equality | No schema/DB/release bump; low |

Roll back ownership/API adapters independently; keep user files/recovery and exact history. Office rollback must use a matched secure API/native pair. Never restore remote main-WebView code, global save paths, production PDF fallback or a release bypass. Actual physical/provider/host evidence remains an owner acceptance step, not fabricated automation output.


> Current reconciliation: **2026-11-01** — [evidence-based implementation review](./implementation-review-2026-11-01.md). Earlier dated checkpoints remain historical where superseded. Proposed repairs require merge and CI; local evidence is not deployment acceptance.


## 2026-11-01 implementation plan reconciliation

The [dated cross-repository audit](./implementation-review-2026-11-01.md) now distinguishes implemented, partially verified, staged and externally blocked work. The 54 planned unit identifiers are checked by the documentation CI, while Studio [PR #811](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/811) adds the **first** A10 semantic-model dependency boundary only. [#810](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/810) is merged, providing a strict manual RC red-gate and SHA publication approval; it does not deliver the full E02 same-SHA cross-workflow aggregator. Host deployment evidence for #765/#774, Linux GTK/glib #271, portable ContentCodec/AST, native SecureStorage, independent normative conformance and RC physical-device sign-off remain explicitly open. The original tables below are the planning baseline, not a declaration of current completion.

## Draft translation, exchange and authority checkpoint — 2026-10-31

These dependency-ordered units supplement B06/B07/C01–C05/C11/E02. Keep existing model functions, renderers, Yjs and revision history.

| Unit / phase | Goal and files | Prerequisite | Tests | Breaking / technical risk |
|---|---|---|---|---|
| T01 — immediate security | Public-note filtering before translation HTML units/readiness in `translationExport.ts`; new privacy fixture, release-security import. | Existing public-note predicate | Both HTML modes; hidden/editor/workflow/origin notes; late visibility edits; stale/new public notes; private edits do not block; original unchanged | Intentional removal of private output; low technical / high unpatched privacy risk |
| T02 — B application | `translationCommands.ts` port; keep `app/translationActions.ts` facade. | Existing translation model/checkpoint ledger; can be reviewed after T01 | Plain session and actual store, pending events, source basis, save/reopen/revert and invalid command atomicity | No API/schema change; medium refactor risk |
| T03 — C exchange | Application-owned `ExportExchangeSession`; migrate standard export panel's report lifecycle. | Existing report/byte inspection service | Warning preservation, actual digest, no completion before inspection, failure, cancellation; existing format/sidecar tests and build | Local report contract unchanged; medium refactor risk |
| T04 — A documentation | Five EN/HU baselines and Studio ADR-029; reconcile existing ADR-028 and new core-review evidence. | T01–T03 concrete reviewable implementation | EN/HU documentation builds; code/fixture/version traceability | No compatibility change; low risk |
| T05 — B/C later contract | Introduce registry/ports before migrating remaining importer/exporter callers; editor-independent translation anchors via explicitly versioned codec mapping. | T02/T03; A06/B06 and normative profile decisions | Adapter parity, byte/fidelity diagnostics, unknown fields, shifted text paths, cross-editor round trips; separate migration PR | Potential profile compatibility change; high risk; no silent locator reinterpretation |
| T06 — E acceptance | Existing collaboration reauthorization/reconnect and privacy gates, external interoperability and exact-candidate evidence. | T01–T04 and other RC prerequisites | Real transport downgrade/revocation/unavailable authority, offline denial, anonymous cross-surface fixtures, approved profile/independent evidence | High promotion risk if missing; beta/local self-assessment is not certification |

T01–T03 can be delivered as one bounded repair with separate commits, or independently in this order. Roll back adapter extraction independently; never restore private HTML leakage. Private-note review cannot become a condition for public proof output or an editor lock. No schema/container/DB migration is required. The current session-local receipts, complete target semantics/streaming and uninstrumented export routes remain declared follow-up scope.

## Security boundary reconciliation — 2026-10-30

This is a small extension to B09–B11/C12 and D/E security evidence, not a new prerequisite to rewrite authentication or PDF processing. Existing Studio security changes through [`540f67a`](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/540f67a018b200d21c5c74d98c3fe80ada8260c6) are retained.

| Unit / phase | Goal, modules and expected files | Prerequisite | Evidence | Change / rollback risk |
|---|---|---|---|---|
| S01 — A/B reconciliation | Correct verified-email and central-auth descriptions; add `docs/server/security-contract-rollout.md`; two server contract test files, package script and CI/readiness invocation. | Merged bootstrap, Origin and PDF hardening through #775 | Existing release-security suite; real HTTP Origin/session/parser tests and mocked-repository provisioning tests; server compile | Low; no runtime contract/DB change. Roll back docs/tests independently without removing security controls |
| S02 — A freeze checkpoint | Reconcile five baseline documents in EN/HU, ADR-012/015/016/017/019; distinguish implemented environment filtering from deployment sandbox guarantees. | S01 reviewed; implementation facts independently verified on main | Documentation/MDX link build; trace contracts to code and test names | Low; document repair, no compatibility promise for all legacy endpoints |
| S03 — D worker/egress hardening | Separate PDF worker identity/container; credential-free mounts, CPU/RAM/pid/temp limits, network deny; connection-time destination controls (#774/#765). Expected deployment manifests plus existing PDF/network adapters and ops docs; select packaging for actual supported installations. | S01 policy and operator deployment inventory | Host canary: deny credential-file/private/metadata access, cap resource abuse; permit approved integrations; fonts/media/rendering recovery on supported platforms | High; can disrupt fonts/network/renderer availability. Controlled canary and reviewed secure artifact rollback; never restore blanket network/environment access |
| S04 — D capacity acceptance | Shared atomic admission/lifecycle only if multi-instance PDF import is supported; otherwise explicitly scope deployment limitation. Expected PDF admission/job repository port and deployment configuration. | S01; supported deployment topology decision | Simultaneous multi-process quota, release/expiry/restart and ownership tests | Medium; contract/adapter first, migrate separately; do not imply current process map is distributed |
| S05 — E02 RC evidence | Attach security unit/HTTP, private grant review/recovery, browser/native/PKP and deployed isolation/egress results to candidate commit and artifact digest. | S01–S03; S04 when applicable; existing E02 prerequisites | Mandatory negative and positive acceptance, no private manuscript or credential data in Git/CI | High promotion risk if missing; block promotion while retaining authoring and explicit beta status |

S01's HTTP/provisioning suite is `npm run test:security-boundary-contracts`, run after backend dependencies and Prisma generation in CI/readiness; `npm run test:release-security` remains the fast unit gate. Actual host/IdP/database tests are not replaced by mocks. None of S01/S02 requires database migrations. Existing-grant review changes operational authorization only under existing admin safeguards; it must not restrict authors' manuscript editing.

Freeze requires documented cookie compatibility, exact native/PKP exceptions, matching verified-email authority, PDF status/limit semantics and an agreed deployment evidence owner. RC additionally requires successful security evidence; updating a baseline alone cannot satisfy E02.


**Baseline:** Studio `eca2cf45762116e1c00a89b3397840ed89109511` and the audited 2026-09-19 OMI/PKP commits  
**Goal:** reach `1.0.0-rc.1` and then `1.0.0` through small, independently testable, reversible pull requests.

> The identifiers A01–F03 define **54 planned PR units**. They are planning identifiers, not existing GitHub pull-request numbers.

## 1. Execution principles

1. Contract or adapter first, call-site migration second, legacy removal last.
2. Each PR has one primary architectural change. Mechanical moves and semantic changes should not be mixed.
3. High-risk refactoring begins with characterization or golden fixtures.
4. During format migration, use dual-read/new-write or shadow validation; never silently convert in place.
5. Legacy route/store facades remain until all known consumers have moved.
6. A rollout flag is not a compatibility strategy. Format, identity, and security changes require explicit forward and rollback behaviour.
7. Test data is synthetic, public, or explicitly created for testing. Private manuscript titles, author data, filenames, content, and local paths do not enter Git or CI logs.

## 2. Dependency overview

```mermaid
flowchart TB
  A["A: contracts and freeze"] --> B["B: core boundaries"]
  A --> C["C: interoperability"]
  B --> C
  B --> D["D: platform hardening"]
  C --> E["E: release candidate"]
  D --> E
  E --> F["F: 1.0 release"]
```

Within a phase, PR identifiers are arranged in dependency order. The register later in this document identifies work that can proceed in parallel.

## 3. Phase A — Architecture freeze

**Exit condition:** accepted compatibility policy; candidate normative schema/container/content contracts; agreed direction for `/api/v1` and connector contracts; dependency-boundary lint; stable/preview/deferred support matrix.

| PR | Goal | Prerequisite | Required evidence | Risk |
|---|---|---|---|---|
| A01 | Freeze stable/preview/deferred 1.0 scope and the independent version axes. | — | documentation links and support-matrix completeness | low |
| A02 | Harden current OMI 0.3 Draft conformance and pin the later immutable stable schema/release artifact. | A01 | current fixtures plus negative/future fixtures and schema checksum | medium |
| A03 | Vendor the released schema into Studio and introduce `OmiEnvelopeClassifier`/validator in shadow mode. | A02 | checksum-drift, valid/invalid/future classification | medium |
| A04 | Introduce explicit open policy and future-schema quarantine/read-only handling. | A03 | major/minor/invalid/oversize fixtures; no overwrite; raw recovery | high |
| A05 | Add pre-save/export validation and unknown-extension preservation. | A03, A04 | open→save semantic equality; invalid save blocked; unknown payload preserved | high |
| A06 | Freeze the required OMI-SPEC-100 portable-content AST candidate and add `ContentCodec`. | A01 | legacy text/current PM JSON → AST → PM golden fixtures; unknown-node diagnostics | high |
| A07 | Freeze an OMI-SPEC-330 container manifest/path/checksum/security candidate derived from the working parser. | A02, A03 | cross-repo golden containers and hostile/corrupt package fixtures | high |
| A08 | Define common diagnostics, fidelity, validation, and provenance base contracts. | A01 | serialization, stable codes, redaction | low |
| A09 | Create additive `/api/v1` transport foundations with error/idempotency/correlation contracts. | A01 | contract tests and middleware ordering | medium |
| A10 | Enforce dependency direction and compatibility re-export patterns. | A03, A06, A09 | forbidden core→UI/editor/Prisma/network import fixtures | low |

**Phase blockers:** no owner for the OMI schema release process; insufficiently concrete OMI-SPEC-100 content grammar; unresolved SPEC-330/implementation differences; undefined stable platform/export scope.

### Drift repair sequence recorded 2026-10-10

These are independent, reviewable changes against the current Studio main;
their PR numbers are evidence of proposed work, not completion:

1. [#654](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/654): block IDML hidden/restricted annotation disclosure and verify public notes survive. Privacy gate for any IDML preview.
2. [#657](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/657): characterize the existing DOCX source-font mark through the inline adapter. Follow A06/B06 for a spec-approved AST field/extension and lossless corpus; do not freeze the mark as wire format.
3. [#656](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/656): move native detection/storage access behind a platform adapter. Follow B10 and D01 for secure native token storage and account/cache partition by origin.
4. [#655](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/655): run readiness on every main commit, publish main images in beta and commit channels. Follow E02 with the exact-commit cross-workflow aggregator before RC/stable image promotion. Existing `latest` install configurations need explicit migration.

The four PRs do not depend on one another. Merge only after each focused CI
suite is green; verify #654's privacy regression before exporting synthetic
self-origin documents. The content codec, secure storage, and exact-commit
aggregator remain release blockers even if all four land.

## 4. Phase B — Core refactoring

**Exit condition:** create/open/save and primary editing/history flows are behind the application facade; Tiptap boundary is explicit; portable/persistence/UI ownership is separated; native credentials are not stored in localStorage.

| PR | Goal | Prerequisite | Required evidence | Risk |
|---|---|---|---|---|
| B01 | Introduce application ports and a `StudioApplication` facade without changing current model behaviour. | A10 | fake repository/clock/ID-generator tests | medium |
| B02 | Move document create/open/save/close/recover behind the facade. | A04, A05, B01 | create/open/save/reopen; invalid/future; dirty-close matrix | high |
| B03 | Split Zustand ownership into document projection, UI state, editor session, and persistence projection. | B01, B02 | current suite plus selector/action characterization | high |
| B04 | Consolidate automatic checkpoint timers into one document-scoped scheduler. | B03 | fake-clock close/switch/reopen; no duplicate commit | medium |
| B05 | Route every Tiptap-content reader/writer through `ContentCodec`. | A06, B01 | existing editor/export golden diffs and corrupt-node diagnostics | high |
| B06 | Make new saves use the portable OMI AST; treat the pre-stable Tiptap-string form only as explicit import. | A05, B05 | AST round-trip; experimental legacy import; future-major quarantine | high |
| B07 | Add `RevisionRepository` using the current full-snapshot algorithm as the first adapter. | B01, B06 | history/revert/integrity across adapters | medium |
| B08 | Add crash-safe atomic save/recovery journal and opaque `DocumentLocation`. | B02, B07 | fault injection at write stages; backup restore; digest conflict | high |
| B09 | Formalize identity DB authority and the main-DB `StudioPrincipal` projection. | A09 | migration rollback, idempotent ensure, drift/reconcile, auth flows | high |
| B10 | Add platform `SecureStorage` and migrate native bearer tokens. | B01 | upgrade migration, logout/revoke, absence from localStorage | high |
| B11 | Separate account, auth identity, scholarly agent, contribution, and evidence mapping. | B09 | no implicit email/ORCID merge; verified link/revoke | high |
| B12 | Replace string-offset proofing/tracked changes with stable-anchor/semantic-operation representation behind an adapter. | B05, B06 | concurrent edits, Unicode/graphemes, accept/reject round trip | high |
| B13 | Remove or isolate orphaned alpha workspace state and empty domain placeholders. | A10, B03, usage audit | build/tests and no active references | low |

B03, B05, B06, B08, and B09 deliberately remain separate rollback domains. Store ownership, file-format writing, persistence safety, and identity authority must not be changed in one PR.

## 5. Phase C — Interoperability hardening

**Exit condition:** common importer, renderer, connector, and review contracts; OJS and OMP satisfy one connector suite; publication artifacts are reproducible and validated; schema/container conformance is mandatory.

| PR | Goal | Prerequisite | Required evidence | Risk |
|---|---|---|---|---|
| C01 | Introduce an `Importer` registry with source/probe/progress/abort/diagnostics/fidelity contracts. | A08, B01, B06 | fake importer, ambiguity/probe, abort, redaction, no mutation before commit | medium |
| C02 | Wrap OMI/DOCX/PDF/HTML/table/image/music/reference importers and fix MIDI routing. | C01 | per-format golden fixtures, `.mid/.midi`, quotas/cancel/hostile corpus | high |
| C03 | Introduce `Renderer` registry and separate `ArtifactDeliveryPort`. | A08, B05, B06 | every exporter through wrapper; delivery fake; no picker in renderer | high |
| C04 | Remove publication-profile module augmentation from the manuscript model and build immutable `RenderingContext`. | C03 | embedded-profile dual read, profile version, context golden | high |
| C05 | Pin renderer/validator/font/resource versions and distinguish semantic from byte reproducibility. | C04 | repeated-build hashes, font substitution, locale/timezone, signature cross-runtime | high |
| C06 | Create common Publishing System Connector schemas for capability/launch/submission/review/writeback receipts. | A08, A09 | shared JSON contract fixtures across Studio/OJS/OMP | high |
| C07 | Adapt the OJS client and plugin to the common connector API while retaining compatibility routes. | C06 | supported OJS Docker E2E; replay/scope/files/forms/recommendations/artifacts | high |
| C08 | Adapt the OMP client and plugin to the common API with monograph/chapter extensions. | C06 | OMP Docker E2E; assigned-chapter confinement; rounds/stage files | high |
| C09 | Introduce durable outbox/idempotent saga for submission, revision, review, and artifact writeback. | C07, C08, B09 | timeout/duplicate/retry/crash, receipt reconciliation, no false rollback | high |
| C10 | Extract publishing-system-neutral review domain and harden anonymous projection. | B11, C06 | role transition matrix, identity-leak corpus, EXIF/SVG, cache/log redaction | high |
| C11 | Introduce server-issued `ExecutionGrant` for integrations, AI, translation, and reference managers. | B09, B11, A09 | denied scope, selection-only payload, confidential review, expiry/replay, audit digests | high |
| C12 | Consolidate credential storage and wrap Zotero/Mendeley/ORCID/OIDC/provider secrets consistently. | B09, C11 | dual-read migration, encryption/key rotation, revoke, no secret logs | high |
| C13 | Adapt cloud storage to one remote object-store contract with ETag/conflict receipts. | B08, C11 | SSRF redirects, ETag conflict, checksums, refresh, large/resumable behaviour | medium |
| C14 | Promote only proven export formats to stable; expose other formats as preview capabilities. | C03–C05 | JATS/HTML/DOCX/PDF gates; preview-format smoke; runtime capability UI | low |
| C15 | Harden native editorial acceptance and reviewed/unreviewed web artifacts without giving websites workflow authority; add DNS-verified publication-venue authority with separate domain-admin and editor roles. Files: web artifact service/UI, editorial decision and venue-authority services, identity/application Prisma migrations, `/api/v1/publications/web`, venue authority API, WordPress/generic adapter, docs. | C03–C05, C09–C11 | exact-revision/content evidence, DNS challenge/revalidation, domain-admin delegation/last-admin protection, editor grant/revoke/concurrency, hidden/false/missing seal, privacy, scoped grants, idempotency, target-version changes, dual transport digests, both PostgreSQL migrations, receiver E2E, timeout/crash/retry/reconcile, accessibility | high |

C15 is a Preview API/DB extension (ADR-021), not a stable-delivery promotion. Scope delivery to existing renderers/adapters. Keep source-state updates synchronous and bind evidence before computing the approved artifact hash. Split contract/characterization, native acceptance, outbox/delivery and receiver/recovery gates into separately reviewable commits or follow-up PRs. A feature flag may disable new delivery while preserving workflow records; do not drop decision/outbox tables during rollback. False assurance, reviewer leaks and data loss remain blockers even for Preview.

**Phase blockers:** unavailable test images for supported PKP versions; font licensing that prevents reproducible resource bundling; no selected JATS/profile requirement; no clear owner of the common connector DTO.

## 6. Phase D — Platform hardening

**Exit condition:** every stable platform uses the same core/application suites; platform-port contracts pass; performance and accessibility budgets are agreed.

| PR | Goal | Prerequisite | Required evidence | Risk |
|---|---|---|---|---|
| D01 | Introduce complete platform port set: picker/filesystem/secure storage/auth handoff/updater/fonts/share/notifications. | B08, B10, C03 | contract fakes, web/Tauri adapter tests, forbidden direct-import lint | high |
| D02 | Harden web file/session/recovery and PWA/browser fallbacks. | D01 | Chrome/Firefox/WebKit open/edit/save/reopen, quota, denied permission, offline | medium |
| D03 | Harden Windows/Linux/macOS Tauri artifacts and update flow. | D01 | install, open-with, atomic save, update/rollback, signed artifact | high |
| D04 | Harden Android SAF/auth/update/process-death behaviour. | D01 | Android 10+ persisted permissions, large files, process death, update | high |
| D05 | Complete iOS/iPadOS preview adapters without stable promotion. | D01 | simulator/device smoke, Files permission, background/resume, privacy | medium |
| D06 | Set performance budgets and improve main-chunk/editor/renderer lazy loading. | B03, B05, C03 | 10k/120k/500k benchmarks, heap/editor count, bundle budget | medium |
| D07 | Make critical accessibility journeys release-blocking. | B03, D02 | keyboard-only create/edit/review/export, axe, screen-reader smoke, zoom/contrast | medium |
| D08 | Publish stable/preview platform capability manifest and runtime display. | D02–D07 | artifact capability snapshot and documentation/runtime equality | low |

## 7. Phase E — Release Candidate

**Exit condition:** `1.0.0-rc.1` artifacts produced from one commit; every mandatory gate green; no P0/P1 data-loss/security/anonymity blocker; acceptance report completed.

| PR | Goal | Prerequisite | Required evidence | Risk |
|---|---|---|---|---|
| E01 | Build common hostile-input/security corpus and fuzz harness. | A04, A07, C02, C10 | ZIP bombs/traversal, XXE/entities, SVG/script, SSRF, malformed JSON, log redaction | high |
| E02 | Create exact-commit RC aggregator workflow with no path filters. | all A–D gates | full matrix and artifact/SBOM/provenance hashes | medium |
| E03 | Run synthetic/public acceptance corpus and local-only private acceptance protocol. | C14, D08, E01 | format/platform journeys; only content-free private metrics/results leave the device | medium |
| E04 | Freeze API/schema/container/connector compatibility baseline and generate release documentation. | E02, E03 | breaking-diff detector, documentation links, fixture checksums | high |
| E05 | Build and test `1.0.0-rc.1` artifacts. | E02–E04 | exact-tag mandatory gates, install/update/rollback, signatures | high |

### RC soak and exit

- Use a predetermined soak period on every stable platform.
- Any P0/P1 defect requires a new RC.
- No waiver is permitted for data loss, credential leakage, anonymity breach, schema corruption, or signature mismatch.
- P2 may remain only with an owner and documented workaround when it does not violate a stable contract.
- Private acceptance manuscripts remain local. CI/Git receives only content-free metrics and synthetic minimal reproducers.

## 8. Phase F — 1.0 release

| PR | Goal | Prerequisite | Required evidence | Risk |
|---|---|---|---|---|
| F01 | Promote the last unchanged RC commit to `1.0.0`. | signed RC exit | artifact identity or justified reproducible rebuild | low |
| F02 | Publish support/deprecation/security-response channels and compatibility fixture package. | F01 | public links/checksums/install smoke | low |
| F03 | Open the 1.0.x hardening milestone for compatible changes only. | F01 | issue-template policy | low |

`1.0.0` must not contain a functional fix that was not in the final RC. Any code change requires another RC.

## 9. Dependency register

| PR | Direct dependency | Useful parallelism |
|---|---|---|
| A01 | — | — |
| A02 | A01 | A08, A09 |
| A03 | A02 | A06, A08, A09 |
| A04 | A03 | A06, A07 |
| A05 | A03, A04 | A07–A10 |
| A06 | A01 | A02–A05, A08–A10 |
| A07 | A02, A03 | A04–A06, A08–A10 |
| A08 | A01 | A02–A07, A09–A10 |
| A09 | A01 | A02–A08 |
| A10 | A03, A06, A09 | — |
| B01 | A10 | — |
| B02 | A04, A05, B01 | B09 |
| B03 | B01, B02 | B09, B10 |
| B04 | B03 | B05, B09–B11 |
| B05 | A06, B01 | B09–B11 |
| B06 | A05, B05 | B09–B11 |
| B07 | B01, B06 | B09–B11 |
| B08 | B02, B07 | B09–B12 |
| B09 | A09 | B02–B08 |
| B10 | B01 | B03–B09 |
| B11 | B09 | B03–B08, B10 |
| B12 | B05, B06 | B07–B11 |
| B13 | A10, B03 | B04–B12 |
| C01 | A08, B01, B06 | C06 |
| C02 | C01 | C03, C06 |
| C03 | A08, B05, B06 | C01, C06 |
| C04 | C03 | C01–C02, C06 |
| C05 | C04 | C06–C08 |
| C06 | A08, A09 | C01–C05 |
| C07 | C06 | C08, C10 |
| C08 | C06 | C07, C10 |
| C09 | C07, C08, B09 | C10–C14 |
| C10 | B11, C06 | C07–C09 |
| C11 | B09, B11, A09 | C07–C10 |
| C12 | B09, C11 | C09–C10, C13–C14 |
| C13 | B08, C11 | C09–C12, C14 |
| C14 | C03–C05 | C09–C13 |
| C15 | C03–C05, C09–C11 | C12–C14 |
| D01 | B08, B10, C03 | — |
| D02–D05 | D01 | one another |
| D06 | B03, B05, C03 | D02–D05, D07 |
| D07 | B03, D02 | D03–D06 |
| D08 | D02–D07 | — |
| E01 | A04, A07, C02, C10 | Phase D |
| E02 | all A–D gates | E01 and E03 preparation |
| E03 | C14, D08, E01 | E02 |
| E04 | E02, E03 | — |
| E05 | E02–E04 | — |
| F01 | RC exit | — |
| F02 | F01 | F03 preparation |
| F03 | F01 | — |

## 10. Why the larger refactors are justified

| Refactor | Why a small patch is insufficient | Why a rewrite is unnecessary |
|---|---|---|
| Tiptap ↔ OMI content boundary | independent consumers parse the same serialized representation | keep editor/extensions/parsers, place them behind one codec |
| Zustand/application split | global store ownership prevents platform-independent testing and mixes timers/persistence/UI | characterize actions, then delegate incrementally; selectors remain |
| history repository | full snapshots scale poorly and history is duplicated | keep revision IDs, semantics, revert, integrity; change storage behind port later |
| identity authority | two schemas contain overlapping user/session/identity concepts | keep working identity DB and bridge; add projection/reconciliation |
| common connector API | parallel OJS/OMP DTOs multiply with every new publishing system | keep both clients/plugins as adapters |
| review projection | anonymity is a security boundary, not a UI preference | keep server allowlist/sanitizer and strengthen it with contracts/corpus |

## 11. Rollback strategy

- **Schema/open:** A03 shadow validation is independently reversible. After A04, the old parser is only an explicit legacy-import path. Newer saved formats are never silently downgraded.
- **Content AST:** B05 keeps the wire representation unchanged while consumers move behind the codec. B06 changes the writer generation. Rollback treats new files as read-only/recovery input rather than overwriting them with an older writer.
- **Store:** compatibility selectors/actions preserve UI while slices delegate to application services.
- **Database/identity:** expand → migrate → contract. Additive/nullable fields first, dual-read and reconciliation second, destructive cleanup last. Every migration requires tested restore/down procedure.
- **Connector/outbox:** adapters may be selected by controlled rollout, but queued outbox intent must never be lost. Rollback workers must understand both active payload generations during transition.
- **Platform:** adapter selection occurs at composition roots. A legacy adapter remains only while it still satisfies the current security policy.

## 12. Milestones

| Milestone | Includes | Exit artifact |
|---|---|---|
| `1.0-architecture-freeze` | A01–A10 | accepted/deferred ADRs and pinned schema/container/content/API candidates |
| `1.0-core-boundaries` | B01–B13 | application facade, portable content, persistence/history/identity boundaries |
| `1.0-interoperability` | C01–C15 | common import/render/connector/review/web-assurance contracts and evidence |
| `1.0-platform-hardening` | D01–D08 | stable platform matrix and budgets |
| `1.0-rc.1` | E01–E05 | signed exact-commit RC plus evidence manifest |
| `1.0.0` | F01–F03 | unchanged promoted RC plus public compatibility/support policy |

## 13. Minimum issue/PR template

Each architecture migration PR should state:

- contract/ADR reference;
- dependency boundary before and after;
- preserved current behaviour and intentional behaviour change;
- affected stable/preview capability;
- synthetic/public fixture reference;
- rollback trigger and data-compatibility note;
- test evidence plus performance/security impact;
- documentation/specification mismatch closed or intentionally left open.

This decomposition is intentionally conservative. The 1.0 programme should optimize for reversible convergence on explicit contracts, not for the visual neatness of one large refactor.

## 2026-10-09 dependency update

1. **Privacy containment — [Studio PR #630](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/630).** Remove implicit module workspace reads from the manuscript insertion panel; retain title/description insertion. Gate on a regression check and build. Roll back only if an explicit, reviewed alternative protects the confidentiality boundary.
2. **Module project contract (new PR, after containment).** Inventory localStorage/IndexedDB keys and import/export consumers; characterize synthetic private-record and quota-failure fixtures. Define versioned project JSON distinct from OMI-SPEC-320. No old project data is silently rewritten.
3. **Workspace repository port (small PRs, after contract).** Expose load/save/export and recoverable error states; migrate statistical IndexedDB and then other modules without changing manuscript semantics. Verify reload, quota/unavailable-storage, import validation, and native/browser delivery.
4. **Opt-in manuscript projection (after repository contract and ADR-022).** Define typed allow-listed output and diagnostics, require a source record/citation or declared researcher-authored source, show the exact selected content **and visible source** and obtain explicit confirmation before a command inserts validated OMI blocks. Test missing-source rejection, source integrity, confidential transcript/participant fields excluded by default, plus undo/revision and export round-trip.
5. **Draft conformance to stable freeze (existing A02–A06 gates).** Retain current 0.3 Draft validator and fixtures, pin source checksum, close requirement coverage and future-version behavior. Do not reintroduce experimental pre-stable migration work solely for compatibility.

The first item is an immediate security boundary correction. Items 2–4 are
incremental follow-up PRs and must not be folded into a broad module rewrite.

### Source attribution PR dependency (ADR-023)

- **Visual imports:** [Studio PR #632](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/632) pairs each selected file/clipboard visual object with a reviewed visible source; test missing-source rejection and prefills. Independent of the module PR stack.
- **Bibliographic linkage:** after ADR-001/004 schema decisions, add structured object→source links and renderer fidelity fixtures without recoding existing files silently.
- **Remaining ingress:** characterize DOCX/PDF and HTML/JATS conversions, PKP intake, reference managers and asset transfer in separate PRs; decide source granularity per path before enforcing. Test metadata prefill, correction, anonymity, undo/round-trip and export formats. Keep OMI open semantics separate from external insertion.
- **Release gate:** no universal-source claim until all supported external insertion paths have proven behavior and synthetic confidentiality fixtures. A successful visual-only PR is partial coverage.

### Dependency update for external source rollout

- #632 (visual source pairing) and #635 (bibliographic review) are independent PRs.
- #634 (DOCX/PDF source review) introduces a reusable document source notice; #636 (PKP source notice) depends on it and must pass OJS/OMP anonymity and real connector E2E.
- #637 extends #631's researched, opt-in module projection to named safe fields; no automatic transcript or participant projection.
- Follow-up: semantic OMI object/source link, renderer export fidelity, statistical IndexedDB adapter with privacy limits, and exact-commit gate evidence. Track in [#633](https://github.com/open-manuscript-initiative/open-manuscript-studio/issues/633). Do not mark ADR-023 fully implemented from UI-only source text.

## 2026-10-11 merged-state reconciliation and remaining gates

1. **Merged containment:** retain #654–#657; their merged-commit checks passed. Do not reopen these fixes as absent implementation.
2. **Cross-format publication privacy — #662:** depends on current main, modifies only a pure publication projection, eight renderer entry points and synthetic export fixtures. No portable schema/API change. Require existing unit/export, type/build and security checks. Rollback must preserve the privacy boundary rather than restore leaking output. Technical risk: medium; security impact: high.
3. **B10/D01 secure storage and origin isolation:** separate platform PRs after a platform credential contract; characterize sign-out, origin change, restart, denied keystore, migration and cache ownership. Do not relabel localStorage as secure storage.
4. **E02 RC evidence aggregation:** separate PR after gate inventory; require same-commit completed successful readiness, PKP, platform/installer and security evidence, artifact digests and receiver/recovery acceptance. Missing/skipped/stale evidence fails closed. Do not block ordinary beta publication by pretending it is RC promotion.
5. **A06/B05/B06 ContentCodec:** keep existing source-font adapter while introducing characterization and a wire-preserving codec contract; only a later, explicitly reviewed writer-generation PR changes portable AST.

#662 and this documentation checkpoint are proposed until merged. Native secure storage, cache isolation, PDF binary acceptance and E02 remain release blockers, not completed work.

## 2026-10-12 current implementation checkpoint

This checkpoint supersedes earlier dated **implementation-state** descriptions; it does not retrospectively change their audit evidence or declare architecture freeze. Studio main was verified at `6242dbae4e6e7be3f9bff9470f64647554f363d8`; OMI at `bc932272d0cbe18b8e45f758fbdb0d6076344bbf`.

- Studio now writes/validates OMI-SPEC-320@0.3.0 **Draft** with `schema` and `omi.version`, and retains the separately versioned container/history layers. Do not add a redundant schemaVersion field or promise pre-stable 0.2 migration. Stable compatibility obligations still begin with the first frozen stable generation.
- OMI-SPEC-225@0.1.0 defines `sourceAttributions`: independently identified `prov:wasDerivedFrom` links to bibliographic records with explicit machine-inferred / author-declared / author-confirmed status. These are distinct from citation occurrences, technical import provenance, rights and authorship evidence. The model exists; universal ingress/export coverage does not.
- [Studio PR #674](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/674) proposes atomic source-relationship cleanup on block-subtree deletion, retaining unrelated relationships, bibliography records and prior revision snapshots. It also proposes explicit HTML/JATS `source-attribution-not-preserved` warnings. Until merged and verified, these are repairs under review, not main guarantees. The warnings disclose loss; they do not establish a lossless mapping or generate a citation/licence claim.
- Mandatory regression evidence for this repair is actual insertion → checkpoint → subtree deletion → checkpoint → OMI save/reopen → historical revert, plus HTML/JATS per-relationship loss diagnostics and non-mutation. Fixtures must be synthetic/public. Broader deletion/merge paths, additional exporters, anonymous projection and OMI-container source-graph round trips remain separately assessed gates.
- Preserve the working editor, snapshot history and renderers. Portable AST/ContentCodec, immutable schema provenance, unknown-field/future-version handling, secure native storage and exact-commit RC evidence remain prerequisites; 0.3 adoption is not 1.0 readiness.

### Immediate dependency-aware repair sequence

1. **R01 / Phase B — source graph lifecycle:** #674; visual application action, source relationships, historical snapshots and lifecycle regression. Depends on merged #670 model; no schema change. Rollback is the repair commit; risk medium.
2. **R02 / Phase C — explicit HTML/JATS loss:** #674 also contains the small shared diagnostic and renderer version increments. Depends on #670; tests cover per-relation warnings, clean documents and no portable-state mutation. Mapping is intentionally deferred; risk low.
3. **R03 / Phase A reconciliation — these five baseline documents:** reference #674 as proposed until it merges; update current format to 0.3 Draft and close only the implemented portion of ADR-023. Documentation-only rollback; risk low.
4. **R04 / before RC:** extend dependency lifecycle to other deletion/merge paths; add container and anonymous-projection source-graph cases and per-exporter mapping/loss gates. Preserve existing A02–A08/B05–B07/C03–C05/E02 prerequisites rather than reopening beta compatibility migrations.

R01/R02 are one reviewable targeted repair PR with separately tested concerns, not a broad architectural rewrite. No schema/API freeze or RC milestone is completed by their merge alone.


## 2026-10-13 — ODT Preview trust and fidelity checkpoint

The earlier #674 source-lifecycle repair is merged at `5825c15a1bc3860a3371eaa1c20111bfe4b74ea5`; its prior proposal checkpoint is historical.

ODT import/export entered Studio main in #675 (commit `5417e19cb26550508b66c780107eea87382b5f2f`). It adds an interoperability format, not a new OMI schema, account authority or durable working-state format. ODT is **Preview**, pending independent ODF/office fidelity and real-document acceptance; it must not be promoted merely because the ZIP can be opened.

[Studio #678](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/678) proposes targeted containment of two reproduced gaps. The import reader had trusted declared ZIP sizes and fully materialized DEFLATE output before checking it. The exporter omitted sourceAttributions without loss reporting. Treat #678 as a proposal until merge and verification, not a main guarantee.

The proposed boundary retains the 200 MiB input-package limit and enforces 25 MiB per expanded part, 100 MiB aggregate expanded data, and 4096 entries. Actual streamed bytes trigger cancellation before complete output materialization. Local/central headers, bounds, CRC32 and duplicate/unsafe/overlapping entries are checked; encryption, symlinks, ZIP64 and multidisk are explicitly unsupported. Successful repeated reads share the cached budget. CRC is integrity checking, not authenticity.

ODT uses the shared source-attribution-not-preserved diagnostic per unsupported relationship, alongside existing visible delivery warnings. A source label is not a semantic derivation link; no citation, licence or authorship claim is fabricated. Portable OMI retains the authoritative graph/history.

| Area | Decision / release gate |
|---|---|
| ADR-008 / ADR-017 — import | HARDEN the existing ODT adapter with real output-byte limits and ZIP integrity. Forged STORE/DEFLATE lengths, aggregate/entry quotas, CRC/header corruption, duplicate paths, truncation and ordinary data-descriptor compatibility are mandatory synthetic regression cases. Preview does not waive security gates. |
| ADR-008 / ADR-009 / ADR-023 — export | Report loss of every unsupported source relationship, with stable code and object target; preserve original portable state and keep diagnostic messages content-free. A later target mapping needs independent export/reimport proof. |
| ADR-019 — capability | ODT remains Preview with documented supported subset and losses. ODF schema/independent office acceptance and real-document fidelity gate Stable promotion. |
| PR plan | Merge/review #678 as the bounded incremental repair after #675; retain the working import projection and delivery paths. Then prove independent ODF validity and cross-office fidelity before any Stable claim. No beta-format migration or renderer rewrite is justified. |

This checkpoint supplements the earlier format matrix and source-graph gates. The original schema/API/ContentCodec/native security/exact-commit RC prerequisites remain in force.


## Architecture repair checkpoint — 2026-10-15: workspace mode and passkeys

ADR-001/002/005: simple writing is a Studio workspace preference keyed by manuscript ID, persisted locally outside portable manuscript state and revision snapshots. New documents do not write `editorMode`; the Studio vendored 0.3 schema must match the OMI source artifact. Existing unknown fields remain preserved under the general round-trip policy; this repair does not silently delete an imported extension or reinterpret it as authorization. Moving a file to another installation does not transfer local writing-mode preferences. The simple visual editor remains available.

ADR-012/015/016/017: passkeys authenticate the existing local account; they do not establish scholarly identity or publication evidence. `/api/v1/auth/passkeys` is the client contract. `/api/auth/passkeys` remains a compatibility facade over the same handlers and rate limits. HTTP routes own transport/status/cookies, the passkey service owns WebAuthn use cases, and the repository adapter owns identity-database access. Challenges remain expiring and single-use; verification still binds RP, web origin, user handle and user verification. Credential material never enters OMI.

Support is web-origin only: platform-authenticator availability is checked behind a capability adapter. Tauri origins do not advertise this flow. Native promotion requires a verified browser/native handoff and contract tests; do not widen accepted origins to make native UI appear supported. PostgreSQL migration, real authenticator registration/login/revocation, negative origin/RP/signature cases and native handoff evidence remain release requirements, not claims established by mocked route tests.

Validation for the repair includes per-document workspace isolation, unchanged portable bytes/history, schema parity, native-origin capability rejection and v1/legacy route equivalence with replay rejection. This checkpoint records a proposed repair pending merge and CI, not a completed 1.0 freeze.


## Dependency-aware external-integration repair — 2026-10-18

1. **C16a — persistence safety (high technical risk):** add EuroOffice receipt/recovery storage, session base revision and RecognitionExecution ledger in an additive migration; expire old unbound editor sessions. Drain active editors before deployment. Test migration on synthetic pre-change tables, row-lock/CAS races, duplicate receipts and user-deletion cleanup with PostgreSQL.
2. **C16b — service and parser boundaries (medium):** retain the working editor configuration and recognition client; extract EuroOffice HTTP use cases into service/repository modules. Enforce streamed DOCX/ZIP/XML quotas before storing. Preserve force saves for recovery and commit only final saves against their original revision. Requires C16a; hostile-input and owner-only recovery tests block merge.
3. **C16c — contract adapters and paid intents (medium):** introduce v1 mounts before moving clients, keep legacy facades, share platform transport; reserve paid recognition intent before provider POST and preserve unknown outcomes. Requires C16a/b; accepted retry, digest/model conflict, expired grant, cross-account status and native-origin-switch tests block merge.
4. **C16d — acceptance and promotion (high):** real EuroOffice repeated force-save/close/reopen/crash tests, real Transkribus interrupted submission/reconciliation, owner recovery and Android/web transport acceptance. Requires C16a–c. Keep Preview until demonstrated; do not claim exactly-once upstream billing.

These can be reviewed as separate commits within a coordinated repair PR because the schema and service switch must ship together. Before application rollback disable EuroOffice and paid Transkribus execution and drain editors: old code neither writes bound-session fields nor honors the intent ledger. Retain recovery/ledger tables; do not drop captured saves or unknown paid intents. Re-enable only a schema-aware safe API. No OMI/schema migration is required. Full RC aggregation remains E02.


## 2026-10-21 — Federated discovery repair checkpoint (ADR-026)

The new server directory is an operational discovery authority, separate from account, manuscript, review and publication authorities. DNS proves domain control only. Heartbeat `online` denotes a recent authenticated heartbeat, not service health, compatibility, capacity or trustworthiness. Browser selection opens the chosen origin; native selection retains the existing origin/token boundary. Discovery never proxies application traffic or transfers accounts/documents automatically.

The repair introduces `/api/v1/server-registry`; the old `/api/server-registry` is a shared-handler facade. The route delegates to application service, repository and GitHub audit adapters. Registration needs a private claimant capability distinct from public DNS data, expires in 24 hours, and uses database CAS for PENDING → VERIFYING → ACTIVE. Unknown audit outcomes stay quarantined without automatic issue resubmission. ACTIVE credentials survive the additive migration; old PENDING entries must re-register. Rotation/revocation/heartbeat updates compare current state and token atomically.

This is a proposed repair checkpoint, not a completed 1.0 freeze. Mandatory evidence includes synthetic negative/dual-mount tests, actual PostgreSQL migration/concurrency/lifecycle tests, plus controlled external DNS/GitHub acceptance and operational recovery. Deploy migration → API → clients/CLI/website; keep discovery Preview until acceptance evidence exists. Origin-scoped account/cache ownership and native SecureStorage remain separate open work.

| PR | Goal / files | Dependency | Tests | Phase / risk |
|---|---|---|---|---|
| C17a | Add registry proof/expiry migration, conditional repository and service; shared v1/legacy routes; CLI/client update | A09, existing registry | negative proof, replay, concurrency, PostgreSQL migration/lifecycle | C / high |
| C17b | ADR-026 and five baseline documents; website v1 read and heartbeat wording | C17a API deployed before website | EN/HU docs and site builds; operator acceptance | C / medium |
| C17c | Controlled DNS/GitHub acceptance and quarantine/lost-response recovery rehearsal | C17a–b | recorded synthetic instance, revoke, audit timeout and outage | E blocker before Stable / medium |


## 2026-10-22 — Document import origin clarification (ADR-023)

This checkpoint supersedes the requirement to anchor whole-manuscript own-work declarations to imported content. OMI-SPEC-225@0.2.0 permits own-work imports without bibliographic attribution. An explicit own-work choice for DOCX, ODT or PDF stores the version-1 `https://openmanuscript.org/extensions/manuscript-import-origin/1` document extension: `sourceFormat`, `importedAt`, and `assertion: author-declared:self-authored-outside-omi`. It is self-attestation, separate from a citation and verified authorship. No filename, path, URL, account identity, section ID, block ID or anchor is stored. Other import paths retain their existing per-object policy.

Every document part remains editable, replaceable, movable and deletable. The declaration is document metadata and creates no content relationship; replacing all imported content does not produce dangling anchors. It records a historical import declaration, not authorship of later edits. Working OMI, history snapshots and core-snapshot interchange preserve it via the existing namespaced extension contract, without a schema-version change. Public publication projections omit the extension without mutating the working document; anonymous server review projections remain allow-listed and exclude it.

Validation for the repair: DOCX/ODT/PDF own-work intake, deletion/replacement of imported content and titles, save/reopen, history-free core-snapshot round-trip, revision snapshot retention, public export omission and anonymous review filtering. Keep the existing editor, import parsers and revision engine. No database migration or legacy-marker conversion is required. Deployment status remains proposed until the coordinated Studio repair is merged and CI passes.

## 2026-10-25 — Publisher profile import repair (ADR-009)

External file, URL and catalog profiles must pass a shared nested contract validator before activation. Validate required rule groups, enums, finite bounded layout values, citation style identifiers, protection shape, attached style structure and JSON complexity; reject prototype keys. Invalid input must not enter storage or change the active profile. The import boundary records SHA-256 over the exact received bytes for all three paths; catalog imports additionally compare the independently supplied catalog digest. A digest identifies content, not publisher identity. Imported protection metadata remains an unverified read-only declaration, never an authorization credential.

Generic scholarly and humanities profiles with independent note/bibliography defaults advance to 0.2.0. Retain explicit 0.1.0 definitions; resolve known versions exactly and reject unavailable versions instead of silently selecting newer behavior. Existing publication-build manifests already hash the resolved profile; retain that digest independently from local download provenance. Changes to render-affecting profile defaults require a new profile version. No application release bump or OMI-schema migration is needed for this repair.

Release evidence: negative nested-input fixtures, checksum mismatch and malformed UTF-8 rejection, deterministic byte hashes, old/new profile resolution, existing publication-build and renderer regression suites. The validator remains an application contract for the alpha profile model, not a newly frozen normative OMI schema. Further limits for streamed network reads and independently authenticated publisher signatures remain hardening work; checksum comparison alone does not establish trust. This checkpoint is proposed until the coordinated Studio PR is merged and CI passes.
