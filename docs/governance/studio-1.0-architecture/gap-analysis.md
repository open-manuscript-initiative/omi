---
title: Open Manuscript Studio — Current to 1.0 Gap Analysis
sidebar_label: Current to 1.0 Gap Analysis
description: Evidence-based gap analysis between the audited Open Manuscript Studio implementation and the proposed 1.0 target architecture.
---

# Current → 1.0 Gap Analysis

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

## Personal GitHub identity, isolated workspace and documentation release — 2026-12-29

**ADR-012/015/016/017/042 — personal GitHub sign-in.** [Studio #1669](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9334be11d077bd9348cb8f38a0654c588e8a142d) adds an optional dedicated GitHub.com OAuth App. The Identity database owns the `GITHUB` identity (additive enum migration), keyed by numeric provider user ID, not mutable handle or email. New accounts require a verified primary email; collisions with existing accounts require explicit authenticated linking. The server uses fixed provider endpoints, the `user:email` scope, PKCE S256, ten-minute single-use state, browser binding cookie or two-minute native proof-bound ticket, and the original session for linking. Discard the access token; sign-in confers neither institutional/review authority, scholarly authorship nor repository permissions. The [proposed repair in Studio #1670](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1670) adds `/api/v1/auth/github/start` and `/api/v1/auth/github/native/exchange` with the same legacy handlers, state and quotas. Existing `/api/auth/github/callback` registration remains supported; a configured v1 callback is also valid. Deploy the Identity migration from #1669 before the API, then updated clients; real OAuth consent, web/native handoff, unlinking and PostgreSQL evidence remain required before promoting this provider. No credentials in manuscript or portable state.

**ADR-016/017/019/043 — isolated development workspace (Preview).** [Studio #1666](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43eac98ac3cfdc49670af9bb1f2349c5ab32ef0) adds reviewed offline source-only npm dependencies, disposable tasks and declarative extension manifests v1 (no arbitrary editor plugins, install hooks or network), plus lossy Jupyter format-4 import/export and bounded Python kernel runs. A user-operated SSH tunnel may send only selected buffers to a trusted remote workstation for explicit preview-only tasks, one-shot commands, snapshots, notebooks and diagnostics. SSH mode denies published-result runs, LaTeX builds and stateful terminal/debugger sessions; the Studio server is not a remote execution authority. No SSH credentials in Studio. [Studio #1667](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/fa0a79f918e695d29b37fe826e45bd19378ef056) and [Studio #1668](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/39823fac6c62a5309c69a1a37ffeef04ffeaca0c) add local-only persistent PTY and Python DAP sessions in separate pinned-image networkless non-root containers, no host mounts or writeback; two sessions of each kind, 20-minute inactivity, four-hour total and 90-second lost-contact reaping. Session outputs are previews, not attested scientific evidence. Existing browser worker limits remain unchanged; ordinary disposable jobs keep their own budgets. Real container isolation and device acceptance remain distinct from unit tests. Do not equate this with SPEC-311 server execution or ADR-020 general plugins.

**ADR-004/008/017/019/023/042 — reviewed documentation exchange (Preview).** [Studio #1666](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43eac98ac3cfdc49670af9bb1f2349c5ab32ef0) links native paragraphs by unique OMI block ID and inline-content SHA-256, with a source hash in the existing hidden project manifest. `omi-native-documentation/1` is a bounded selected rich-inline projection in `omi-manuscript-paragraphs.json`, not a canonical AST, full manuscript or recovery archive. Stale/missing/ambiguous links require review, never prevent author editing. The optional GitHub release uses a separate transient user PAT, exact file review, standalone root commit/tree verification, draft then separate confirmation for the exact tag and publication; no branch changes or overwrites. Native paragraph bundles are private-repository only and leave the device already during draft preparation. Partial remote objects may remain on errors; inspect before retry. The proposed repair resets target, credential and remote approval on each new snapshot and aborts the prior request. The no-retry documentation browser check is added inside the existing mandatory editor regression job; no new E02 workflow class or manual gate. The stable 1.0.0 acceptance remains bound to its released commit; these later main capabilities have no implied stable acceptance. Core/container versions, PKP connector contracts and existing release gates remain unchanged.

Remaining gaps: **HARDEN** identity migration, actual web/native OAuth and cross-route replay rejection; **PARTIAL** real isolation, remote trust and session cleanup; **HARDEN** disclosure consent and exact snapshot/destination binding. No missing capability is classified Stable solely because it is available on main.

## LaTeX note compatibility, exchange review and candidate evidence — 2026-12-27

**ADR-001/004/005/006/008 — persisted Preview fields.** [Studio #1644](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9a130aec4c4c619aa8949dc21c180ce33b7bedd9), [#1645](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f890ed5653182b758ed1749610701e8f534280e3), [#1650](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/de3a741b62b933740797c6422c70428bd13e9725) introduce explicit and nested footnote numbering, note math/citation bindings, bibliography ownership and grouped references. Add an experimental [compatibility profile 2](https://openmanuscript.org/schemas/studio-latex-authoring-2.schema.json) while retaining profile 1 byte-for-byte. The Draft 0.3 annotation admits a nonnegative literal `noteExplicitNumber` (maximum 2147483647), mutually exclusive with the existing custom mark. Validate known fields in current and retained states, including rich note content; retain missing and stale references for manual correction. Nested notes belong to their enclosing annotation. Source intent is descriptive, not an identity claim or a second canonical AST. Authors retain full editing authority; validation does not require resolving every source binding.

**ADR-006/008/009 — exchange preflight.** The application exchange session owns the LaTeX coverage check and consent against the exact captured source sections. Destination-specific warnings apply to the known destination; an unspecified destination includes all relevant warnings. The UI presents findings and asks whether to proceed; stale snapshots or declined consent cancel that preparation. Generic export receipts retain warning codes and outcomes without private filenames or TeX fragments. No implicit compilation, publication authority transfer or new release gate.

**ADR-019/043 — evidence.** [RC15](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d4ede032105c1d35ba26713f304e474b64576296) has ordinary release evidence, but its [Readiness run](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52001377870) skipped strict readiness. Full exact-candidate E02 acceptance and manual Go/No-Go are not verified; distribution availability and the optional real Docker smoke are separate evidence. Keep the existing required seven workflow runs and 15 manual gates. Do not assign a later main revision's evidence to RC15. No core/container version bump, database migration, API-v1 or PKP connector change.

## Linked LaTeX authoring and private archive boundary — 2026-12-26

**ADR-001/004/005/006/008 — Preview authoring, not a second document authority.** [Studio #1638](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0aef9cbc1fae93fd70dcb9f488f0069f495dc5db), [#1639](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f25a5d6d422236996760287cb8be0c6fe99e0824), [#1642](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0be24cff6e83b342656db00f180a791edd20b57c) add linked LaTeX block editing, static macro interpretation, native footnotes, multi-file sources, checked writeback and attached binaries including PDF figures. The current opaque editor encoding retains source text in publication-hidden code blocks, JSON-string `omiLatexMap` (versions 1 and 2) and `omiLatexAssets` (original/replacement bytes, digests), and the `omiInlineMath` mark. Publish the separate experimental compatibility profile 1 ([schema](https://openmanuscript.org/schemas/studio-latex-authoring-1.schema.json), [synthetic example](https://openmanuscript.org/examples/studio-latex-authoring/1.json)); it describes decoded known fields, not the canonical OMI AST. Shape and size checks cover current and retained revisions. Stale or missing bindings do not invalidate authoring; only checked replay against the current source permits automatic writeback. Preserve unknown future map versions opaquely within the envelope budget and do not interpret them. Source paths are virtual, and size, hash, collision and reference checks apply before readback/export. The author can continue editing all manuscript content and source; failed regeneration is a diagnostic, not an editing lock. Loss reporting, canonical ContentCodec conversion, interoperable asset storage and independent round-trip evidence remain open. No OMI-SPEC-320, core/container version or database migration.

**ADR-006/008/009/017/042 — private delivery.** The opt-in `% OMI-ARCHIVE/1` `.omi.tex` wrapper embeds the entire unencrypted native OMI ZIP after the visible source, with separate SHA-256 bindings and exact byte length. It is a private recovery artifact, not a publication format, a new authoritative container, or a compiler input. Recover unchanged archives only through validated native import; source edits require review against the matching current snapshot. Use a `PRIVATE-` filename and explicit warning for full backup and original/updated linked source exports; metadata and unpublished attachments stay out of public projections even when a code block is made visible. Reject private wrapper markers/content and `.omi.tex` in generic source transfer or local compiler/LSP input, including a renamed archive; standard `.omi` backup retains the existing private-only GitHub policy. Ordinary LaTeX source and the visible-figure package remain separate; check fidelity before publication.

**ADR-016/017/019/043 — local adapter extension.** [Studio #1634](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43ec723089beb009dffff6bf5c9f317bfdfcab1) / [#1636](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ecd35173323641c33ee6c10f1e7412bc5fb6ef0a) add explicit import-request traces across 19 modes. The paired image also offers explicit pdfLaTeX, XeLaTeX and LuaLaTeX builds and selected macro observations. The same image ID, origin, session key, fresh non-root networkless container, quotas and no host mounts apply; LuaLaTeX can execute Lua inside the guest, so shell-escape disabled is not a sandbox substitute. Use fixed engines only. Retain the 6 MiB request, 256 files, 256 KiB/source, 4 MiB total source, 30 s run/observation and 45 s analysis/build; only the `latex` action admits up to 9 MiB response including at most 6 MiB PDF and 10,000 source locations, and up to 32 selected attachments / 3 MiB. Other responses remain 512 KiB. Measurements are advisory snapshots and require reviewed acceptance; compilation is opt-in. The local PDF is a preview, not the pinned publication build, PDF/X evidence or a PKP transfer authority. No API-v1, identity/review or connector change.

Status: Preview implemented; contract pin and negative privacy/storage tests proposed. Independent format fidelity, native/WebView pairing and real Docker isolation remain open; do not promote to Stable.

## Paired local toolchain, runtime identity and release evidence — 2026-12-25

**Local code and adapter — PARTIAL.** [Studio #1628](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5aa718e9b30855df33336cf99ffb681bceceffaa) · [Studio #1629](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c30bca50e0084eb46a016b443e1d52cb66a991f8) · [Studio #1630](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b5a4b49bb262f9a9aca0b12c5b9029d82e0fb087) · [Studio #1631](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/310be95ac8685da2f08a7a293d647b551be30abd) · [Studio #1632](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/59c7f6714328f6bef56911bf5d6dc451ba64aeac) extend the previous ADR-043 browser/local boundary with paired Docker execution for 13 modes, selected-source analysis for all 19 runnable modes, explicit observations and reviewed project edits. The principal residual risks are mutable runtime identity, local daemon/kernel trust, platform pairing/loopback access, selected-draft exposure and incomplete language analysis. A mutable local tag cannot identify the runtime behind a persisted scientific result. [Studio #1633](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1633) ([proposed commit](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/3baf232c63e7a0766e226e94de7e851f8ee1f39e)) resolves the fixed tag to the local Docker configuration image ID on first use, pins that exact ID for the bridge session and launches by ID with no pull or fallback. Only a source-free probe may establish the paired identity; the client checks later replies against it. Persist the host-derived ID in the existing bounded `runtime` string for linked visual results, without a profile/schema change. Legacy tag-only records remain readable/editable but outdated; the image ID is local identification, not a signature, registry digest, proof of trust, or reproducible-build certification. Rebuilding requires restarting the bridge and pairing again. Require rejection of older/mismatched brokers and stale or unselected edits; preserve local-only result and type observation boundaries.

**ADR-019 — evidence.** The mandatory aggregate `Build` still depends on `Compile and test Studio` and the existing seven other jobs; [Studio #1630](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b5a4b49bb262f9a9aca0b12c5b9029d82e0fb087) adds Java 17/.NET 10 setup and the project LSP stdio tests to the compile job. Those tests are required as part of Build; the separate real Docker smoke exercises the actual 13-mode container and seven observations and remains operator/development evidence. Do not equate stdio/mock results with target-device Docker/browser-webview isolation, or make a failed/missing required run advisory. Exact-candidate CI, real Docker and native/browser pairing acceptance remain separate. No OMI core/container version, database migration, API-v1, identity/review authority or PKP connector modification.

## Private review-source exchange and independent publication diagnostics — 2026-12-24

**Private source export — PARTIAL.** [Studio #1621](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e41acaa468a739c4f8835bbe1af8d3a658113622) / [Studio #1626](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/bfc24f70d58cdedc834431e46c689dd80436f7cb) implement separate source-only and compact fingerprint exports, including explicit warning, bound-source replay and current-revision checks through delivery. The principal residual risk is operator disclosure of the unencrypted entire source or a linkable digest; exercise cancellation, destination races, omitted private values, canonical bytes and rejection of malformed, oversized or stale input. Neither artifact is publication authorization.

**Independent review — PARTIAL.** [OMI #431](https://github.com/open-manuscript-initiative/omi/commit/dda455ac4b458da4d972cd87f81e1d40eab3ec9d), [OMI #432](https://github.com/open-manuscript-initiative/omi/commit/f3ff265f1bb2b0b19d99a3376944e1c71d2fd65b), [OMI #433](https://github.com/open-manuscript-initiative/omi/commit/25156081c2d2fd2ee85f19b76637d0a3b82a457d), [OMI #434](https://github.com/open-manuscript-initiative/omi/commit/740ce88335ac8112f773bab5b6bc93cb14d5099d) and [Studio #1620](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6548b089f33e8c806d523d24c43de899c6c0934f) add current-source, fingerprint and source-only checks and start a fresh editable selection after an exact match. [Studio #1624](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/83c04321c6578cf9cdb121b08c056bdc8e86bd0c) / [OMI #435](https://github.com/open-manuscript-initiative/omi/commit/acb524b3f5eba7b0182c09f364a7f0290e494726), [Studio #1625](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5612cca0bab75bd4ff564954d28fc269b2b84a46) / [OMI #436](https://github.com/open-manuscript-initiative/omi/commit/8f0c7c93096c6fb3723291213bf37cd03abe0a1f), [Studio #1627](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/92eeef8ddafd6ec5cff397026ddac510c88e465b) / [OMI #439](https://github.com/open-manuscript-initiative/omi/commit/6abb472bf2be7408a66bdd999103fca43bbe4b49) add graph/metadata/matrix impact (including selected tuple order only). Test byte mismatch for omitted edits, graph label opt-ins reset, no reused approval, exact token/type and multiset parity, no private-value diagnostics and unchanged inputs. A diagnostic does not establish live freshness or grant authority.

**ADR-019/021 — scoped evidence, not release promotion.** The [Studio main exchange job](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/51470316868/job/159057648439) passed 63 synthetic checks against OMI `c2f4d5c8263b6922d1434e56307a0b4050176b90`; its distinct row-order-v1 comparison was skipped because that reference did not contain the fixture. The [OMI reciprocal job](https://github.com/open-manuscript-initiative/omi/actions/runs/51510046102/job/159189011956) passed its producer/pair/reader cases against the newer OMI revision but did not yet exercise the Studio row-order comparison. The reciprocal OMI workflow now byte-compares `row-order-v1.json` and explicitly runs Studio's publication suite with `OMI_COMPARE_ROW_ORDER=1` against the adjacent OMI checkout. Require actual success on the same recorded revision pair; skipped/missing evidence is not a pass. The 63-check report count and row-order-v1 observation remain separate; this is bounded synthetic SPEC-350/360 evidence, not a production or independent provider assessment, a public hosting grant, Stable promotion or a change to the mandatory E02 release gate.

No change to the OMI core/container or research-project envelope version, Tiptap boundary, application-state ownership, API-v1, identity/review authority, database, PKP connector contracts or mandatory E02 release gates. The public projection remains experimental; public hosting, access control, revocation and independent provider/physical platform acceptance remain open.

## Public result diagnostics, project rescue and platform/compute evidence — 2026-12-23

**Publication profile — PARTIAL / PARITY CORRECTION PROPOSED.** [Studio #1605](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/54a77b1c7549d5937ae2bd68a6f98365bf42189e), [Studio #1606](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e44ae26ac8594aebcfb427daed8d7e5809f56924), [OMI #425](https://github.com/open-manuscript-initiative/omi/commit/030252b4198ea630ca09c0a2314e133d591c88eb) adds code-run and stored manuscript result charts to the experimental 0.1.0 public projection. [Studio #1609](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ca487e410b45b36c90a69cbe13f0212570950d7) / [OMI #426](https://github.com/open-manuscript-initiative/omi/commit/58cd738fff9bb282182ee517b89958560b71da4b) differ on common-key reordering, exact number spellings and chart-type compatibility. [Studio #1617](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1617) plus the independent CLI correction use identical synthetic cases; run both suites and verify no stale selection/approval, private-cell disclosure or native dialog race. Old readers may refuse the new chart kind; hosting, search/index, revocation and public authority are open.

**Rescue and platform evidence — PARTIAL.** [Studio #1613](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/138a5e103be1d095f6cb87744b72f79a0eea819e) / [Studio #1615](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/68a67fcc9760fdd3bb0de1f240dbf58e7ab3e537) add exact-byte canonical browser and native desktop new-copy recovery; file receipt alone is not freshness/durability. Physical native picker, unsupported-filesystem no-clobber, independent provider CAS/mobile and receipt readback acceptance remain. [Studio #1614](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0c62b6b276891d1bc95753cabd7f529b0e621162) shifts PR/main evidence to WebKit emulation; exact-commit native simulator build remains before IPA, scheduled/manual native build separately. Verify whether branch protection references the old check; native and physical device acceptance remain open.

**Compute — PARTIAL.** [Studio #1616](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/dd173b01d66d6cfe39ae6f422850abfd2a00ec16) hardens bound workstation requests and remote scalar records for REQ-OCI-032–033. The bound request parser and remote record readers are distinct scopes; test exact profile, independent providers, launchers, authorization, six ceilings, isolation and cleanup before claiming full Draft 0.1.0 conformance.

No OMI core/container or research-project envelope version, Tiptap boundary, application-state ownership, API-v1, database migration, PKP connector contract, mandatory E02 gate or Stable promotion follows from this checkpoint.

## Linked research review and publication projections — 2026-12-22

**Graph merge and recovery — PARTIAL / HARDEN.** [Studio graph review](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/32a30d18417408a3cac2c57ccf9b9ddb329cbd90), [checkpoint](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/184e2fabcd19e827056f54133e0b6e4225ae5de5), [autosave](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7e19e75b50d5bcc076a148707b4409e2f16fd052) and [readback](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f87112317400b19bef849db7e5939ff01214552f) implement conflict previews, explicit graph decisions, portable private checkpoint 0.1.0, device recovery and selected-file byte-readback receipts. This closes part of the former conflict/receipt gap for the bounded OS-file adapter only. Risks: stale/ambiguous inputs, accidental legacy migration and duplicate/unsafe numeric values in write targets, local recovery scope/expiry, fingerprint linkability and the remaining non-atomic provider race. [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) proposes refusing unsafe or noncanonical linked writes/reads and allowing explicit unlink without loss; ordinary imports stay available. Require invalid-file, wrong scope, stale decision, partial write, retained edits, cross-reader and restart tests. Archive member resolution, exact original lexical fidelity and provider CAS/durability remain open.

**Public projection — PARTIAL / VERIFY.** [Studio #1601](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1729138333566a06146d439180ebd09cf0796353) adds explicit local review of metadata, graph slices and mechanics result tables using the experimental reference profiles ([OMI #421](https://github.com/open-manuscript-initiative/omi/commit/996ffffa4cfd13101a9afa6a508d2f2f12ae63d0), [OMI #422](https://github.com/open-manuscript-initiative/omi/commit/ff4a8cd2c453963557ce81a54cdeb7e7d1fcff8f)). The public artifacts and private decision/evidence are independent of project persistence and manuscript contribution. [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) aligns resource identifier bounds. Approval binds the exact bytes; change invalidates it. No implied authority, anonymity or external publishing. Check independent source/output/decision compatibility, privacy exclusions, stale native saves and exact bytes; graph topology and selected text can disclose identities, and URL heuristics cannot detect all secrets. Search index, hosting, controlled updates/withdrawal and actual external authorization remain open. No Stable promotion or E02 change.

## Mechanics compatibility, project operations and Open Compute — 2026-12-21

**Mechanics — HARDEN.** [#1588](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0d9586f982f969b7f5fe8ed235840e292962ac06) enlarged the closed v1 case vocabulary without changing its resource version. Older clients could not open a mixed project. [Proposed #1590](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c10baa761c27b2e071c4d84434080a1c42ae47e4) separates classic v1 and strength v2, migrates the known transitional data, retains original cached bytes and opaque resources, and offers raw recovery export. It also checks the explicit project/resource/type/media/version binding for SPEC-360 Draft 0.3.0 REQ-PRJ-025–027, including delayed import, and persists before changing selection. Keep the 0.1.0 envelope. Cross-version browser/device and independent-consumer acceptance remain open.

**Open Compute — RECONCILE/HARDEN.** [SPEC-311 Draft 0.1.0](https://github.com/open-manuscript-initiative/omi/commit/33f5855637a1f5e546b092d088298b3538dabd2d) has 39 requirement groups; this is a Draft activation, not Stable or a change to the authorized operations. The 187 supplemental synthetic cases and [local reference HTTPS/Unix-socket run](https://github.com/open-manuscript-initiative/omi/actions/runs/50692343308) complement earlier evidence. Strict request closure, UTF-8 and duplicate-name handling (032–033), sustained capacity, independent interoperability, physical erasure, deployment/device isolation and multi-tenant authority are not established by that run. Keep the non-confidential and no-fallback boundary.

**Storage/evidence — PARTIAL.** [SPEC-350/360 Draft 0.3.0](https://github.com/open-manuscript-initiative/omi/commit/4a648541679354b0a5a2eee377b8dc7cd20a1f44) requires scoped results and explicit identity/preservation. [Nextcloud restart](https://github.com/open-manuscript-initiative/omi/commit/26a6bbacb571f26ba1e986640bd6bb9d1dc37f62) passed eight isolated adapter checks and ten offline OAuth/configuration cases cover other adapters; neither establishes full Studio project cloud transfer or external account acceptance. Current archive/receipt tests are reference-reader evidence only. No implicit E02 change.

## Code authoring, local execution and research projects — 2026-12-20

[Studio #1572](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ac6728a57b743fa114fe7ae3dfb7161a2af8efb) · [#1574](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/4c5f0f5f53f532ea0c0aa998cbcfc3674c9b04fc) · [#1576](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f90f40a95f92f8115b967cefb3f2cc656d72806) · [#1585](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/401c9c248f913a685737056c7f56bb43e403898a) · [#1586](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/727016865c5c60bd612790e7b2288aac3eba2daf)

The merged Studio source introduced persisted code-project fields and a new local execution boundary, direct GitHub read/write and a separate Mechanics case cache. The existing OMI core schema permits additive properties but did not define their semantics. This is a contract/evidence gap, not permission to discard author data.

The optional [Studio code-authoring compatibility profile 1](/schemas/studio-code-authoring-1.schema.json) describes the existing persisted project document structure, source-node attributes, linked table/chart metadata and prior result snapshots. The schema validates a subject `{ kind, value }` extracted from the existing fields; the wrapper is not a new manuscript member. Keep OMI-SPEC-320 0.3 and container bytes/version unchanged. Validate supported shapes in working state and retained revisions, with additional bounds, rectangular cells, plot sample/range consistency and timestamps. Unknown additive data remains opaque; an absent or stale source link is an author-repairable state. Results and displayed actor labels are not verified execution, identity, code-signing or publication receipts. CodeBlock Tiptap attributes are interim adapter fields pending ADR-004 AST mapping; publish saved text/data only, never execute a manuscript on open/render. Hidden source, run metadata, private parameter text, input paths and result history are removed from public projection; public function-plot expressions and saved samples are intentional scholarly content.

The user-initiated local scientific runtime is a separate Preview workbench, not ADR-020's deferred third-party plugin runtime. Guest input is a selected source/dependency closure; no ambient access to the manuscript, host paths, provider tokens or network bridge. Use pinned bundled guest engines, fresh disposable workers, bounded source/output/memory/active execution, abort on session changes, and bounded suspended-debug/interactive lifetime (proposed five-minute idle and thirty-minute job ceilings). No automatic execution on opening, import or publication; explicit reviewed insertion only. Actual device isolation and hostile input tests remain necessary before any promotion.

GitHub is an external destination even when the adapter runs on-device. Document the narrow local-only permission exception to ADR-014 as Preview: user-supplied token stays in the dialog and only the fixed GitHub API origin receives selected bytes; approval binds the actor/session, reviewed repository/branch/head/path and exact changes. Full .omi package upload needs separate consent, a private repository and a local non-shared project; deny manuscript source uploads from shared replicas pending server-derived disclosure authority. A private repository remains accessible to its authorized members; no automatic retry after uncertain writes. Preserve selected public source exchange and local editing. Remote GitHub commits are not OMI revision, review or identity authority. Live provider acceptance, confidentiality negative cases and source attribution/own-work provenance remain separate evidence requirements.

Mechanics uses the OMI-SPEC-360 Draft envelope with an inline `org.omi.mechanics` resource schema version 1. Keep project identity, timestamps and opaque inline resources across edits and project JSON round-trip. The account/workspace selects one project-ID-keyed local cache; legacy case-list bytes remain available for recovery, and a broken active pointer fails closed rather than falling back to another project. Recompute case reports before source-visible, explicitly approved manuscript contribution. The per-case JSON import/export remains a separate input-only exchange. Cloud sync and interoperability with other module adapters remain unproven.

Status: proposed companion Studio repair; verify merge, exact-candidate CI and deployment/device/provider evidence separately. No core schema or container version bump, database migration, new Studio API endpoint or change to mandatory E02 workflow classes. Preserve author editing.


## ReadCube integration boundary — 2026-12-19

**API / integration authority — REPAIR PROPOSED.** [Studio #1571](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f98d24957ad35df94eed6db962f63a7e88c0696) introduced unversioned personal library routes and session-only admission; [Studio #1573](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1573) ([proposed source](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f95a043a8b434cb61d64105ccc13a25cde2f18b)) provides additive v1, shared legacy handlers, Zod/OpenAPI DTOs and one-use actor/endpoint/connection/operation grants. Local file exchange and citation identity stay independent of the Enterprise connector. No manuscript data is disclosed, no remote writes or automatic deletions are authorized. The scoped grant storage currently covers a single process only; multi-instance shared atomic consumption, live licensed-provider and native-device evidence are outstanding. Seven isolated mocked route/contract tests and strict contract type checks passed; merge, full CI and deployment acceptance remain separate. The Enterprise support tier is Preview, and existing security/privacy/data-loss gates apply.

## Image v3, local HTR and release handoff — 2026-12-17

**Image portability — ALIGNED IN SOURCE / VERIFY.** The [v3](/schemas/studio-image-authoring-3.schema.json) schema and Studio pin are merged ([OMI #385](https://github.com/open-manuscript-initiative/omi/commit/399018ab2f7d42d2aa43c12c9d6e666aac6021c8) · [Studio #1542](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9e88a201160cf39eabe673211421e367dec2e485)). V1/v2 are retained byte-for-byte; an older editor must reject unsupported current or historical v3 rather than erase tone or rewrite history. Validate all three versions, invalid tone ordering and vector/tone conflicts; verify original identity, neutral reset, preview/worker/fallback rendition and public projection. Do not equate schema checks with visual or colour fidelity.

**Palaeography and HTR — HARDEN.** [Studio #1543](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c23be9207b9af202dd8cbaa6884df9e542240e27) · [#1545](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7de7b092cc170255bf73cdd649052f38a1dbd32b) · [#1556](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/464f8007f944fe37a076adc7d7db7789d042cd0a). V7 local project JSON supports line strips and parts; model checkpoints live separately in account/workspace/module-scoped opt-in IndexedDB with explicit model backup. This differs from the ADR-036 canonical project-owned resource target; it is an intentional local tool boundary pending integration. Confirm version compatibility, cross-account/workspace separation, stale writer/forget behavior, and disclosure that deleting source records cannot untrain models or erase exported files. Retain the independent test-page warning and manual verification; no Stable recognition claim.

**Release — KEEP/HARDEN.** [Studio #1559](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/06506176da2120b10dd2ac807df8740ff5d3b9a9): require the replacement proxy job on the exact candidate; old demo evidence cannot satisfy it. Verify actual host migration and collaboration separately. [Studio #1554](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f339663210fa441539e39c16c2de29011d3ebdb1): signed Android upload, review submission and availability are separate states; manual Play Console handoff is default after an automated version upload. Record acceptance against the exact track/version and verify availability; keep existing E02 inventory except the collaboration job replacement.

## Scan authoring v2 and exact-candidate Press evidence — 2026-12-16

**Image portability — HARDEN.** [IMG-04](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ffd5523dd737fe8d4cc0f4da81a085319383da3) introduced a persisted v2 profile; the registry now supplies the exact schema alongside v1. Pin both schemas and compile both validators in Studio. Verify mixed v1/v2 current and historical snapshots, unsupported-version rejection without source mutation, immutable original bytes, convexity and source-bound geometry, archive/JSON recovery, and rendition-only public projection. V2 is not readable as v1; older editors must retain the input rather than silently downgrade it. This supplies a proposed profile, not independent conformance or a migration of stored files.

**Release evidence — KEEP/HARDEN.** The ordinary press workflow has been mandatory since [7 December](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a88824bec947fb8b962ecff2030921cbf88a25ca); the optional strict vector diagnostic must have a separate workflow identity so a failing diagnostic cannot replace the latest required Press attempt. Missing or failed ordinary press evidence continues to block E02. Rendered object/visual evidence and independent final PDF/X validation remain separate.

## Editable images, JATS delivery and PDF evidence — 2026-12-15

The v1 authoring schema cannot prove binary identity, safe XML or history recovery. Exercise those at the portable boundary (ADR-040). Identical SVG examples do not prove that the correct article or proof received the bytes: check both adapters and stale or reordered receipts (ADR-041). A green E02 leaves vector fidelity unverified: the December 14 sample rasterized luminance masks and flattened some press gradients. Retain the per-renderer results and require a fresh strict run before claiming preservation.

## External PDF processing and publication evidence — 2026-12-14

[ADR-039](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/47f30412f50c2707b8fb4ec91c49f04b6ae64004/docs/architecture/adr-039-open-compute.md) (proposed; experimental providers) · OMI-SPEC-311: Reserved / Exploratory · OMI-SPEC-230 `0.4.0` Draft · OMI-SPEC-240 `0.4.0` Draft

The proposed Studio fix rejects cross-member approvals and implicit personal access. Deployment still needs configuration and restart. Disabling issuance does not cancel outstanding permits. A volatile ledger cannot guarantee exactly-once execution across restarts. Independent provider interoperability, device tests and assignment-specific authority remain open; exclude confidential work.

A matching filename cannot identify an article asset. Missing receipts stay unconfirmed; public harvesting needs a scoped read. A correct PDF link alone leaves the visible DOI unverified. Neither observation establishes registry resolution.

## Processing permissions, reader exports and Windows installation — 2026-12-13

**Compute and validation — HARDEN.** RC13 includes both v1 and legacy routes. Verify on each installation that the aliases introduced in [Studio #1478](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1478) enforce the same policy, including denial before parsing. Check unavailable discovery, session and destination changes, and no automatic replay of a probe. Qualify the actual licensed validator with independent positive and negative samples. A successful connection or pinned sample cannot satisfy required final-file validation.

**Reader exports — HARDEN.** Test offline restart after cache eviction or corruption and verify pagination with device fonts. The 8 MiB program limit is separate from the 64 MiB `.omi` and 16 MiB `.omi.json` limits. Preserve cancellation on peer edits and verify the PDF and sidecar together. Two Chromium contexts and a PostgreSQL restore exercise a synthetic collaboration case, not physical-device acceptance or a new E02 gate.

**Windows — HARDEN.** The existing Windows job now requires upgrades from pinned `v0.3.0-beta.13`, including both EXE/MSI directions, installed WebView2 checks, retained preferences, session and manuscript bytes, and access-control checks for default MSI installs. The native uninstaller probe changes test reliability, not the retention requirement. Custom directories need separate evidence.

[Studio #1470](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/29169d5792839bd8ef0658a862f9c7c4f2e7049d) · [Studio #1476](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/937de69f0c34e4b748ee221ed97babec7d7648e1) · [Studio #1460](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/8ef4963c9762ab40f7139e9f9a19aa772cc8454a) · [Studio #1475](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5fecb6d297747f8da34b2cd6040bd52a77a7e38b) · [Studio #1469](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f8378fc5ead6dc0dbdc69f010c10d1e89b25aebd) · [Studio #1474](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/777af33ca31c9c7692c1b0c7f43dff0d22a0360e) · [Studio #1477](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ac0866ea5071b09f70a1f268e3435f39110ce4dd)

## Local publication processing and OJS delivery — 2026-12-12

**Local processing — HARDEN.** The desktop adapter supports operator configuration and independently verified signed packages; a private workspace and an owned process lifecycle are implemented. Verify recovery, process and egress containment on each claimed platform. Production trust keys, approved packages and physical-device acceptance need separate evidence.

**Provenance and OJS — HARDEN.** Keep exact-byte parity (including legacy state projections), saturation recovery and stale completion tests. Admission limits count verification inputs per tab, not total browser memory. Verify partial article/issue delivery, image digest mismatches, replacement, stale URLs and unpublished access on native OJS. The XML digest alone does not cover the image bytes.

[Workstation](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e2bdf6f9461887c14fced8f7a843313a0fee6445) · [Job workspace](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/73a5e0ee9edac0a83a01dd4b8574b0dd0d301) · [Canonical bytes](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/639e4135b102a41ac932773a02ec199e1a72a4cf) · [Issue galley](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/da1569013f323dd6af451df11adf8f129409f0f8) · [JATS images](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/99b93f8bd92ee5d2ef5c7ce55fdcf5a0a78bd0b7)

## Translation and PKP PDF proof delivery — 2026-12-10

**Translation — KEEP + HARDEN.** The 0.2 writer preserves target IDs, order and review history on reopen. Group readiness excludes unbound legacy approvals; opening 0.1 remains read-compatible. Cross-editor anchors, lossless exchange between the Studio extension and the bounded SPEC-170 snapshot, and independent interoperability are still unverified.

**PKP proof delivery — HARDEN.** Native 3.5.0-6 fixtures exercise each PDF mode and distinguish receiver-reported reuse from matching native IDs across observations. They call the receivers directly; they do not prove deployed Studio-to-PKP behavior, durable intent/recovery, renderer fidelity or editorial publication. Keep the existing E02 matrix and receipts.

[Studio #1380](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/77298e83a400eb2ecc95e4f9e9b3ec9cb18d08b5) · [OMI #367](https://github.com/open-manuscript-initiative/omi/commit/7b3ab3cd274b63c057b873ec9324eaee324df2ab) · [OMI #370](https://github.com/open-manuscript-initiative/omi/commit/05a65bafdbf97133964402500fb76671f1f70b4b) · [OMP #39](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/e9f7133861fb5a20f0e099d68ba852c16e9355b5)

The proposed Studio correction for legacy review readiness and exact proof receipt checks is [Studio #1384](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1384). Treat those checks as implemented on main only after it merges; this documentation does not establish a deployed result.

## RC8 architecture checkpoint — 2026-12-08

RC8 has shared layout persistence and a source-package export. Versioned route parity, revocation during export and recovery across a baseline change are separate acceptance cases. Editable research figures can carry the full graph, notes and original import files in an optional Studio image field; the default SVG snapshot leaves those data in the workspace. Require explicit sharing acknowledgement and test cross-reader retention before claiming interoperability. SPEC-360 Draft 0.2.0 and SPEC-240 Draft 0.3.0 require per-profile evidence; the older implementation and partial PDF geometry checks do not establish coverage.

## RC7 architecture checkpoint — 2026-12-02

Open gaps: existing-file atomic replacement, full ACL preservation, physical-device and provider behavior, and peak memory on representative manuscripts. Cross-context Office recovery and corrupt-data discard have source coverage; browser process termination does not establish native or power-loss durability.

OMI-SPEC-340 Draft 0.8.0 adds exchange, independent validation and conformance-review contracts. Track Studio coverage and independent evidence per profile; the Draft is neither a Stable capability nor a new RC gate. RC7 retains OMI-SPEC-320@0.3.0.

[#1148](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/24b1dfd1c537343e8479b30b0edc5a9781b0ee04), [#1141](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/89a57c2a443e865ed955193cd51dab3f4fd981e9), [#1144](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9ed1fa7cc03372954cc9c06baca7938d308df19a), [#1146](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a50dd82d0a22a25b23312b235b0b6ad5e312270c), [OMI #344](https://github.com/open-manuscript-initiative/omi/commit/14501118cbba4e4dd12bc85f26944037b58fc686).

## Live publication editor → OJS — 2026-11-18

This closes the missing live-editor-to-artifact link for the continuous scholarly editor. Remaining acceptance: real OJS Production permissions/stale state, actual PDF fonts/pages, partial second-file outcome, HTML reader and native final publication. No complete frame-story mapping, OMP parity or external review assurance is claimed.

Select HTML and/or one PDF mode, preview, then explicitly confirm. Native Production inspection and the existing workflow token are required. A changed local source/style/server invalidates the prepared group. Each native file transfer remains atomic independently; confirmed earlier files survive later failure. Reinspect before retrying, without automatic replay or publication. Existing schema/container/build/connector versions and database migrations remain unchanged.

Maintainer-approved direction; proposed implementation pending companion merge/CI, with deployment acceptance separate. [Studio ADR-038](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/426247b82fd5f3f25167aa020f4b655f155dae6a/docs/architecture/adr-038-live-publication-ojs-handoff.md). [Studio PR #933](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/933).


## Editorial production and connector reconciliation — 2026-11-18

Keep the new native copyediting/proof workflow and external OJS authority. Canonical production and connection editorial APIs use additive `/api/v1` mounts; old paths share the same handlers with deprecation links. Zod request/response DTOs generate checked OpenAPI and client types. A semantic production repository port keeps row locks, CAS, immutable files, source acceptance and the existing atomic delivery/outbox claim in the persistence adapter.

Native READY is an exact-source/exact-artifact delivery gate, not scientific acceptance or an editing lock. Authors may edit every document part; changed proofs need renewed approval. OJS workflow/metadata are versioned profile extensions behind `omi-publishing-editorial/1` capability discovery and native authorization. Current OMP explicitly reports these new operations unsupported; existing OMP flows remain. No complete connector freeze, new external review assurance, automatic metadata replay or distributed transaction is claimed.

Status: proposed coordinated repair pending merge/CI. Keep the existing reviewed production-table migration; this repair adds none. Production/OJS deployment and real workflow acceptance are separate from repository tests. New tests strengthen the existing gates, not a gate waiver. Existing OJS exact-candidate manual gates must include the new workflows and exact plugin/package identities; the six PKP E02 jobs and current receipt requirements remain mandatory. OJS 1.8.3 package/native-install checks do not by themselves certify live workflow operation.

[Studio ADR-037](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/7e79e002d1d06c46fef60e40c1dd09017d946d82/docs/architecture/adr-037-editorial-production-and-connector-contract.md) records contract, alternatives, rollback and revisit triggers. Refines ADR-005/006/009/010/014/015/017/019/021/032/033. Proposed implementation: [Studio PR #932](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/932).

Remaining gaps: full shared connector freeze, OMP editorial adapters, real author/editor/task acceptance, native OJS task writeback and external editorial assurance receipts. Do not mark these closed on the strength of this bounded API/repository repair.


## Research-project contract reconciliation — 2026-11-15

Reconcile the prototype org.omi.research-project/1 writer with the canonical omi-research-project/0.1.0 schema. Cover source-preserving legacy conversion, unknown-resource retention, open-versus-add identity, project-scoped cache reload/undo, and failed-write binding safety. Direct cloud transfer, provider integrity/conflict receipts, archive resolution and public projection remain open gaps.

Status: proposed coordinated repair pending companion merges/CI; deployment and provider acceptance remain separate. No manuscript/container generation change or database migration.

[Contract, compatibility and current implementation](https://openmanuscript.org/docs/specifications/research-project-model/#20-implementation-status).


## Text-box and research provenance — 2026-11-13

Close the Studio-only schema divergence and unversioned text-box payload gap through canonical Draft definitions, an independent schema-generated profile validator, immutable source pin and shared golden. Close diagram provenance bypass through exact preview/confirmation, source/bibliography/derivation lifecycle and internal own-work declarations. This does not close full ContentCodec, export-fidelity or real release-acceptance gaps.

Status: proposed coordinated repair; merge/CI and deployment acceptance remain separate. No database migration, container-generation change or new review authority.

[Profile, decision and acceptance scope](https://openmanuscript.org/docs/governance/studio-1.0-architecture/text-box-and-research-provenance-2026-11-13/).


## Privacy/API boundary repair — 2026-11-08

New unversioned privacy/account-copy routes and direct application→Prisma coupling were found in Studio `a829afba6eb6e9a68da34a9bc21d0315101c7536`; OMI `2491bc0f54b0a02cea6bcf5d1dcb98b969d7ac18` documented those URLs. Keep the features; apply targeted containment.

| Boundary | Proposed repair | Required evidence |
|---|---|---|
| Public transport | Additive v1, common legacy handlers/quota, deprecation signals, strict DTO/OpenAPI/error schemas | Dual-mount isolation, errors, quota bypass negatives and generated-spec parity |
| Identity persistence | Inject account-data repository; keep explicit selected fields and optional-role fallback in adapters | Secret rejection, truncation, absent account, DB failure and login/projection regression |
| Authority and export scope | Operator-reviewed notice separate from identity/review authority; copy explicitly partial | Anonymous notice, private download, selected native origin; deployment/operator acceptance |

`npm run test:privacy` remains mandatory CI evidence under the existing release gates. Mocked persistence is not production/PostgreSQL or legal acceptance. This repair is proposed until merged and verified; other 1.0 blockers remain open.

[Studio ADR-034](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/2f65195633542fe194c9dc37760fd47ecfb95a46/docs/architecture/adr-034-privacy-api-and-account-overview.md); [Studio PR #886](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/886).


## PKP support and release evidence — 2026-12-10

OJS 3.5.0-4 through 3.5.0-7 are in the Stable acceptance scope. OMP remains Preview for the same four versions. E02 requires eight version-specific results and archives. The v1 receipt requires 15 manual gates, including the new `ojs-3.5.0-7` gate.

The release-policy mismatch is reconciled; current-candidate CI and real manual acceptance remain required, not inferred from earlier green runs. [Current support decision](https://openmanuscript.org/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/).


## Publication rendition boundary — 2026-11-04

Correct the earlier frame-layout drift diagnosis: separate editable publication text is not inherently duplicate source authority. Inspected gaps are missing starting-revision/rendition binding, flattening and repeat append during text import, and incomplete rich-content export mapping. Existing history, overflow guards and extension round trips do not close those gaps. Visible author name/ORCID does not identify a document revision.

[Inspected source, decision and acceptance work](https://openmanuscript.org/docs/governance/studio-1.0-architecture/publication-renditions-2026-11-04/).




## Outbound security and acceptance checkpoint — 2026-11-02

Reclassify connection-time outbound transport from missing implementation to HARDEN: merged for WebDAV, PKP, configured publishing/AI, OIDC/ORCID/JWKS and Office callback paths. The host filter is partial and does not cover every outbound helper. Keep the remaining transport inventory, controlled-host negative tests and evidence reconciliation explicit.

**Current evidence authority:** [reviewed security/acceptance checkpoint](https://openmanuscript.org/docs/governance/studio-1.0-architecture/security-acceptance-2026-11-02/). Its dated status supersedes older claims below that #765/#774 are open or that connection-time pinning has no implementation. Historical findings remain historical; closed issues do not supply missing RC receipts.

> Historical checkpoint: **2026-11-01**. Earlier checkpoints are historical where superseded. Proposed repairs require merge/CI; real acceptance remains separate.

## Session, integration and release evidence reconciliation — 2026-11-01

Reviewable repairs: [Studio #813](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/813) · [Studio #814](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/814) · [Studio #815](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/815) · [Studio #816](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/816) · [Studio #817](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/817). During the repair, [Studio #812](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/812) merged the E02 collector. #817 reuses that existing latest-attempt/same-SHA/job/archive gate (including OMI-SPEC-320 conformance), adds candidate-only build/review and binds actual publication bytes/manual receipt; it does not introduce a competing workflow inventory.

| Current component | Status | Verified problem → proposed repair | Residual risk / evidence |
|---|---|---|---|
| `EuroOfficeIsolatedFrame`, embed host | HARDEN | API-origin remote code with same-origin sandbox → opaque origin plus HTTP CSP sandbox, exact window/channel checks, no API self network | High until matched API/native rollout and actual Office acceptance; real browser negative parent/storage/API access test |
| `App.tsx`, working store, recovery | REFACTOR | React-owned tab manuscripts → application session manager, active-store adapter and runtime recovery fields | Medium; switch already checkpointed. New external-open pending/selection/history regression, real store + memory ports, mobile E2E |
| `nativeManuscriptFile.ts` | HARDEN | Global last-open path could overwrite another manuscript → per-manuscript runtime bindings | High data-integrity risk repaired; mocked native IO proves A/B output routing. Scoped-handle persistence remains separate |
| Extension routes | SPLIT | Versioned payload on unversioned URL + route SQL → additive v1/legacy shared router, application service and repository | Medium; HTTP tests for 401, strict manifest, owner isolation and parity; real PostgreSQL acceptance still separate |
| Container history serializer | HARDEN | Nested historical preview stripping changes legacy v1 digest subjects → preserve exact historical snapshots; declare implementation profile | High integrity risk; actual-reader golden + independent ZIP/CRC/hash fixture. History may be larger; no silent v1 algorithm rewrite |
| PDF worker configuration | HARDEN | Production could silently execute locally → required socket and separate explicit local worker executor | High until actual systemd/ACL/resource/egress evidence; renderer failure does not lock manuscripts |
| Release publication guard | HARDEN | Issues/local markers alone insufficient → exact reviewed prior artifacts, hashes, same-SHA workflow evidence and mandatory manual receipt | High promotion risk; foreign/missing/gate/hash negative fixtures. Actual host/device findings cannot be closed by CI |

The companion repair is proposed pending merge/CI; this is not a declaration of deployment or 1.0 completion. OJS/OMP protocol and normative OMI schema stay unchanged. See ADR-004/005/006/007/014/015/016/017/018/019 and Studio ADR-030.


> Current reconciliation: **2026-10-31**, below. Earlier checkpoints remain historical where superseded. Proposed repairs require merge and CI; local evidence is not deployment acceptance.

## Draft translation, exchange and authority checkpoint — 2026-10-31

Audited Studio [f41dadf](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f41dadf07f566ea782e9eaf3193271ff9def8e12). Proposed repair evidence is not merged/deployed acceptance.

| Component | Status | Verified gap | Target / migration / risk |
|---|---|---|---|
| `translationExport.ts` → `buildStructuredTranslationPlan` | HARDEN | Hidden/editor-only annotation bodies could appear in both HTML proofs after review. | Apply the shared public-note predicate before output/readiness; retain private state; negative tests in release-security. High privacy risk until merged. |
| `translationActions.ts` | REFACTOR | New use cases directly own Zustand mutation and auth-store lookup. | Extract `translationCommands.ts` with synchronous atomic session port; retain the old action API as composition adapter. Plain-session and existing save/history/revert tests. Medium coupling risk; no history rewrite. |
| `translation.ts` local extension/path anchors | KEEP + HARDEN | Tiptap paths/fingerprints are useful transitional locators, not stable cross-editor anchors. | Declare experimental profile and operation; retain unknown-profile preservation; version any later semantic locator conversion. Medium compatibility risk. |
| `ExportFormatsPanel.tsx` report lifecycle | REFACTOR | Byte/report/failure/cancellation orchestration lived in React. | `ExportExchangeSession` owns that lifecycle; preserve renderers/sidecars/delivery. Complete registry, streaming and uninstrumented flows remain open. Medium evidence inconsistency risk. |
| `collaborationPolicy.ts`, ticket/live service | KEEP + HARDEN | New per-message/15 s idle checks and 5 s deadline are absent from central baseline. | Record role authority, read-only downgrade, disconnect/reconnect and single-node whole-manuscript scope. Preserve denial behavior and tests. Medium availability/authority risk. |
| 180/340/350/core-review reports and CI | KEEP + HARDEN | Multiple evidence types may be mistaken for interchangeable certification or RC approval. | Explicit scope/version/subject/freshness and incomplete/indeterminate distinctions. Core shared code is not independent evidence; exact-artifact release gates remain. Medium governance risk. |

No OJS/OMP protocol or DB migration is needed for this repair. Ordinary authoring remains unrestricted. See [Studio ADR-029](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-029-translation-export-and-application-boundaries.md). The new core Drafts are review targets, not a silent change to the main writer's specification versions.

## Security boundary reconciliation — 2026-10-30

Implementation audited at Studio [`540f67a`](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/540f67a018b200d21c5c74d98c3fe80ada8260c6). Earlier rows are historical where this checkpoint is more specific.

| Current component | Status | Current issue / remaining gap | 1.0 target and next action | Risk |
|---|---|---|---|---|
| `verifiedFederatedIdentity.ts`, central/institutionAccess services | KEEP + HARDEN | Verified matching OIDC/SAML email now gates ACTIVE allow-listed bootstrap; older grants are not retroactively checked. Operator guide still described any linked federation. | Correct guide; private grant review, trusted-IdP reauthentication and tested second-owner recovery; service-level negative tests. Do not forge profile evidence or revoke last owner. ADR-012/017. | Medium: provisioning lockout / retained historical grants |
| `cookieOriginGuard.ts`, `requireSession.ts`, `app.ts` | KEEP + HARDEN | Strict Origin policy is implemented; older scripts may omit Origin. Existing unit tests mostly exercise a helper/static mount order. | Retain exact PKP/native exceptions and independent downstream validation. Add real HTTP invalid-bearer/no-cookie/parser-order regressions; document approved browser/native/server-script rollout. ADR-015/017. | Medium: client 403, widened exception risk |
| `pdfImportAdmission.ts`, `pdfImportRoutes.ts` | KEEP + HARDEN | User/process active and retained caps, 429/503 and retry header implemented. No upload reservation or distributed quota; registry lost on restart. | Document user 1/process 2 active, user 12/process 100 retained, lazy 30-minute retention. Require coordinated admission before multi-instance support. ADR-017. | Medium: aggregate memory/load and recovery |
| `pdfWorkerEnvironment.ts`, Poppler/Vivliostyle callsites | KEEP + HARDEN | Allowlist excludes inherited API secrets; still same OS user, HOME/file access and networking remain possible. | Keep minimization and synthetic subprocess tests; deploy independent least-privilege worker/filesystem/resource limits (#774), verify connection-time egress (#765). No claim of sandbox completion. ADR-016/017. | High until deployment isolation/egress evidence |
| `ci.yml`, `1.0-readiness.yml`, security tests | HARDEN | Security unit gate grew; no unit test proves real IdP, database concurrency or host isolation. | Add server HTTP/bootstrap contract suite after server setup; E02 aggregates same candidate commit/digest plus actual host/PKP/native acceptance. ADR-019. | High for unsupported RC promotion |

The targeted repair is documentation and test coverage, not a schema/API mass migration. No database migration is added. [Rollout/recovery runbook](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/server/security-contract-rollout.md). OMI/PKP plugins need no matching protocol change for these contracts.


**Baseline:** Studio `eca2cf45762116e1c00a89b3397840ed89109511`; OMI `e2f421707f1154c0ed30cb7750e0689a837e9b0a`; OJS plugin `6c0842fc1ce6c4a1ea75f7b27660af8011be303b`; OMP plugin `4f7a2c0a2f29f68e3ad05ac73ca7652bc6410ac7`  
**Date:** 2026-09-19

> This is an implementation gap analysis. KEEP/HARDEN/REFACTOR classifications describe the migration strategy for the audited codebase; they do not change the lifecycle or conformance status of an OMI specification.

## 2026-10-10 implementation delta (conditional on PR review)

The original audited baseline above remains dated 2026-09-19. The following
newer paths were checked against Studio main `bb6cca95ed54615879cc6e6cc58a706425cd4e16`;
linked fixes are open PRs, not merged evidence.

| Component | Status | Verified drift | Target and next gate |
|---|---|---|---|
| `src/services/exportIdml.ts` annotation projection | HARDEN, privacy blocker | The appendix included hidden semantic origin and editor-only annotations; anchored private markers could be rendered. | [Studio #654](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/654) limits public notes and adds a synthetic negative fixture. Audit other public/anonymous renderers before RC. |
| DOCX `omiSourceFont` mark → `extractOmiInlineRuns` → IDML | REFACTOR | Import fidelity currently rides in Tiptap JSON; IDML does consume the shared inline adapter, so a claim that the renderer independently parses the mark would be inaccurate. | [Studio #657](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/657) pins the transitional behavior. A06/B06 still require a portable AST mapping, explicit loss diagnostics and save/reopen fixtures. |
| `src/services/studioServer.ts` native selection | REFACTOR | Shared service imports Tauri and owns localStorage plus token invalidation. | [Studio #656](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/656) isolates platform access. B10 secure storage and origin-scoped cache/auth tests remain. |
| main image publish and `1.0-readiness.yml` | HARDEN | `latest` is published after build/collaboration while readiness only runs for selected paths. | [Studio #655](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/655) uses explicit beta/commit tags and full-commit readiness trigger. E02 exact-commit RC aggregation, PKP and installer gates remain open. |

## 1. Classification key

| Status | Meaning |
|---|---|
| KEEP | Responsibility and implementation are fundamentally correct; normal maintenance is sufficient. |
| HARDEN | Good 1.0 foundation, but conformance, error handling, security, performance, or fixture coverage must improve. |
| REFACTOR | Behaviour should remain, but module ownership or dependency direction must change. |
| SPLIT | One current unit mixes multiple owners, lifecycles, or responsibilities. |
| MERGE | One concept/contract is implemented in unnecessarily parallel forms. |
| REPLACE | A narrow implementation choice cannot become the 1.0 contract. This does not imply rewriting the whole subsystem. |
| REMOVE | Empty, unused, or misleading code has no 1.0 role. |
| DEFER | Code may remain experimental/preview but is outside the base stable 1.0 guarantee. |

## 2. Aggregate assessment

The estimate is based on files, call paths, tests, and contracts rather than a formal LOC measurement.

- approximately **75–85%** of working implementation and behaviour can remain;
- approximately **45–55%** is KEEP/HARDEN without major structural change;
- approximately **25–35%** remains after wrapping, relocation, or ownership separation;
- genuine REPLACE/REMOVE work is approximately **5–10%**.

Refactoring effort will be larger than the replacement percentage because many consumers currently know the serialized Tiptap content representation or mutate application state through the Zustand store.

## 3. OMI format and domain

| Current component | Status | Main gap | 1.0 target |
|---|---|---|---|
| OMI `omi-manuscript-0.3.schema.json` and fixtures | HARDEN | Draft schema and mandatory conformance checks now exist; stable immutable release/provenance remains pending | immutable released schema with checksum and independent evidence |
| Studio vendored 0.3 schema | HARDEN | executable Draft validator exists; no stable release pin claim | exact frozen schema with checksum and generated-contract review |
| Studio OMI envelope | HARDEN | schema and omi.version now declare 0.3; portable ContentCodec/future policy remains incomplete | generated wire codec with explicit classification and stable compatibility policy |
| `src/types/omi.ts` aggregate | SPLIT | structure, identity, notes, references, assets, history, and app concerns share one unit | acyclic `core/omi/*` modules |
| empty domain placeholders | REMOVE | files imply ownership without implementation | real canonical modules or no files |
| `OmiBlock.content: string` | REFACTOR | serialized Tiptap JSON/legacy text acts as portable domain data | versioned OMI content AST behind a Tiptap codec |
| inline semantics | HARDEN | good semantics but partly tied to PM node/mark vocabulary | core semantic vocabulary plus adapter mapping |
| section/study/front-matter helpers | KEEP | pure and tested | move only when useful, preserve behaviour |
| identity/contributor models | HARDEN | scholarly semantics usable; account/evidence link not consistently explicit | account-independent agent/contribution domain |
| metadata/localized text/keywords | KEEP | pure domain logic | core metadata module |
| citations/clusters | HARDEN | good model, but content lookup depends on editor representation | editor-neutral references and anchors |
| CSL rendering | REFACTOR | output policy mixed with citation domain | renderer/application service |
| notes/note citations/rich text | HARDEN | inherits portable-content codec problem | portable note content through common codec |
| named anchors/xrefs | HARDEN | stable IDs exist; editor positions must not become authority | stable semantic targets and deletion/tombstone rules |
| assets | HARDEN/SPLIT | asset metadata can be domain data; byte/path/storage concerns appear in import code | asset identity/role/digest in core; byte store port |
| tombstones | KEEP | suitable deletion/history primitive | history and anchor integrity |
| proofing | REFACTOR | full before/after strings and UTF-16 offsets are fragile under structural edits | semantic operations plus stable anchors |
| publication correction | REFACTOR | implicit across proofing/history/build | explicit correction event linked to revision/artifact |
| unknown extensions | REPLACE | no demonstrated lossless forward policy | namespaced raw extension bag plus quarantine rules |

### Required migration pattern

The format/content migration must happen in this order:

1. establish the codec and validation facade around current data;
2. migrate readers/consumers behind the facade;
3. add shadow validation and future-version classification;
4. only then change the stable writer to the frozen OMI representation;
5. preserve or explicitly report unknown/unsupported data.

## 4. Editor engine and application core

| Current component | Status | Main gap | 1.0 target |
|---|---|---|---|
| `BlockEditor.tsx` | SPLIT | editor config, serialization, dispatch, and React UI are mixed | Tiptap session/codec plus thin React host |
| OMI Tiptap extensions | HARDEN | rich semantic implementation; mapping is not a frozen contract | adapter extensions with documented mapping fixtures |
| continuous manuscript projection | HARDEN | good study projection but knows current content encoding | codec-injected OMI↔PM projection |
| progressive study mounting | KEEP | correct large-document direction with tests | runtime service with performance budget |
| focus registry | KEEP | clear runtime ownership | editor-session service |
| selection helpers | HARDEN | useful cross-section behaviour; sensitive to remount/browser/IME | runtime selection with stable OMI projection |
| clipboard/paste | HARDEN | sanitizer/structured copy useful; content contract coupled | importer-like adapter with diagnostics |
| `useStudioStore.ts` | SPLIT | portable domain, revision, selection, UI, timers, persistence, and use cases coexist | UI/session projection only |
| app action modules | REFACTOR | direct Zustand state mutations and type escapes | platform-independent command handlers |
| multiple checkpoint timers | MERGE | possible parallel scheduling/lifecycle races | one `CheckpointScheduler` per document session |
| alpha workspace state | REMOVE/DEFER | active production use not demonstrated | isolate post-1.0 experiment or remove after usage proof |

Create/open/save should migrate first because they define the format and persistence safety boundary.

## 5. History and persistence

| Current component | Status | Main gap | 1.0 target |
|---|---|---|---|
| versioning model | HARDEN | strong immutable linear revision semantics; storage assumptions leak in | core history semantics behind repository port |
| working state | KEEP | useful distinction from durable revision | application history session |
| revision integrity/digest | HARDEN | needs canonical serialization and algorithm/version metadata | cross-runtime reproducible digests |
| full snapshot per revision | REFACTOR | O(revisions × document size), duplicated history stores | `RevisionRepository`, with future content-addressed/delta optimization |
| last-session IndexedDB persistence | REFACTOR | manuscript/history/UI/session authority mixed | versioned recovery cache validated by canonical gate |
| native manuscript file service | REPLACE | module-global path and parse/cast without schema/version gate | session-owned opaque location, validated open, atomic save |
| OMI export serializer | REFACTOR | spread/stringify without canonical validation; localStorage signature injection | canonical serializer and separate evidence bundle |
| asset repository | HARDEN | useful IndexedDB/memory seed | quota/integrity-aware byte-store port |
| secure OMI container reader | KEEP | strong ZIP size/path/CRC/SHA/symlink/encryption/ambiguity controls | preserve parser; separate semantic decoding and add fuzz |
| container writer | REFACTOR | useful package exists but contract is pre-stable and mixes concerns | OMI-SPEC-330 versioned writer |
| publication signature in localStorage | REPLACE | not a safe evidence authority | secure evidence repository bound to manifest/artifact digests |

## 6. Import, export, and publication

| Area | Status | Direction |
|---|---|---|
| importer actions overall | MERGE | common Importer registry, diagnostics, fidelity, provenance |
| DOCX import | HARDEN | wrap the existing substantial implementation; add synthetic corpus, cancellation, memory/loss fixtures |
| DOCX app actions | REFACTOR | importer returns draft; application command commits it |
| PDF import | HARDEN | keep as explicit best-effort/loss-reporting importer |
| Office/HTML/table/image import | HARDEN | retain parser/sanitizer; unify quotas, externalize assets, add hostile corpus |
| MusicXML/MIDI | REFACTOR | fix outer routing defect for MIDI, then place both behind capability probe |
| RIS/BibTeX/CSL-JSON | HARDEN | preserve reference interchange, add conflict/encoding/provenance coverage |
| Zotero/Mendeley | HARDEN | provider clients become scoped `ReferenceManagerConnector` adapters |
| export services overall | MERGE | common renderer result; delivery separated |
| file delivery | KEEP | becomes `ArtifactDeliveryPort` |
| JATS renderer/validators | HARDEN | strong candidate; pin validator/profile receipts and canonical XML fixtures |
| HTML renderer | HARDEN | explicit active-content/remote-resource policy, CSP/a11y, deterministic package |
| DOCX renderer | HARDEN | wrap existing logic and test structural XML |
| print PDF/Vivliostyle | HARDEN | pin renderer/font/resource environment; visual regression and timeout/sandbox |
| EPUB/LaTeX | DEFER | preview until fidelity evidence is sufficient |
| IDML/XPress/MIF/Scribus | DEFER | preview; do not block base 1.0 |
| publication profile module augmentation | REFACTOR | move presentation policy out of manuscript domain |
| paragraph/publisher styles | HARDEN | preserve rich system behind renderer-neutral intent/mapping |
| publication build/manifests/hashes | KEEP | strong 1.0 evidence pipeline seed |
| signature verification | HARDEN | clarify evidence placement, key versioning/rotation, cross-runtime fixtures |

The key principle is **wrap, do not rewrite**. Stable support is earned by fixture, fidelity, security, and acceptance evidence.

## 7. OJS, OMP, and peer review

| Current component | Status | Direction |
|---|---|---|
| parallel OJS/OMP clients/routes | MERGE | one Publishing System Connector contract plus profiles |
| Studio OJS integration | HARDEN | preserve signed launch/scope/review/writeback implementation |
| Studio OMP integration | HARDEN | preserve chapter confinement/native context; map to common contract |
| OJS PKP plugin | HARDEN | shared fixtures plus supported-version Docker E2E |
| OMP PKP plugin | HARDEN | same common contract plus monograph-specific extensions |
| direct submission/writeback | REFACTOR | transactional outbox, idempotency, durable receipts, explicit failure UI |
| peer-review service | SPLIT | domain transitions, persistence, projection/visibility separated |
| anonymous manuscript projection | HARDEN | retain server allowlist; extend to asset metadata/SVG/provenance leak corpus |
| reviewer/author visibility | HARDEN | one common policy and negative-access matrix |
| review forms/attachments/recommendations | HARDEN | assignment-scoped identifiers and auditable transitions |
| PKP workflow authority | KEEP | OJS/OMP remain authoritative for their own external workflow state |

Anonymous/restricted views are server-generated projections. The client must never receive confidential data and then hide it.

## 8. Identity, backend, and API

| Current component | Status | Direction |
|---|---|---|
| identity Prisma schema | HARDEN | formalize as account/auth/institution authority |
| duplicate main-DB user/session/identity concepts | SPLIT | reduce to `StudioPrincipal` projection/workflow references |
| principal bridge | HARDEN | add idempotent reconcile/outbox/repair evidence |
| local password auth | HARDEN | versioned password-hash policy and rehash-on-login; document actual implementation |
| ORCID/Google/Microsoft/OIDC | HARDEN | common provider state/nonce/PKCE/redirect/linking policy |
| institution/admin | HARDEN | policy service backed by identity authority and versioned API |
| author/publication signature | REFACTOR | separate evidence from portable manuscript/account state |
| duplicated provider credential locations | MERGE | one encrypted `CredentialRepository` with provider metadata |
| native bearer token in localStorage | REPLACE | OS-backed `SecureStorage`; browser uses HttpOnly session |
| mixed `/api` and `/integrations` routes | REFACTOR | additive versioned `/api/v1`, legacy facades during migration |
| direct route→Prisma business mutations | SPLIT | route → auth/policy → application use case → repository |
| Zod request validation | HARDEN | make Zod/OpenAPI schemas one transport contract source |
| shutdown lifecycle | HARDEN | close both DB clients, workers, and renderers deterministically |

## 9. Integrations, storage, and platforms

| Current component | Status | Direction |
|---|---|---|
| client integration contracts/registry | HARDEN | one shared capability schema; eliminate naming drift |
| server integration execution | REFACTOR | server-issued scoped `ExecutionGrant`, minimized payload |
| DeepL/AI | HARDEN | explicit purpose, retention, consent/audit; suggestion by default |
| arbitrary extension runtime | DEFER | stable 1.0 supports reviewed built-in connectors, not a general executable sandbox |
| cloud-storage provider abstraction | KEEP | remote object-storage port |
| WebDAV/Nextcloud | HARDEN | redirect-aware SSRF, ETag conflict, recovery corpus |
| Google Drive/OneDrive/Dropbox | HARDEN | common receipts, scope inventory, refresh/revoke/retry |
| SharePoint-specific provider | DEFER | not a base 1.0 blocker |
| synchronized local cloud folder | KEEP | `SyncFolderAdapter` with atomic/conflict semantics |
| device/platform detection | HARDEN | capability-driven composition instead of scattered detection |
| Tauri capabilities/config | KEEP | desktop adapter; add secure-storage/share/open-with ports |
| Android SAF/update/distribution | HARDEN | persisted URI permission, process death, save/reopen/update evidence |
| iOS/iPadOS | DEFER | shared core with Apple adapters; stable only after evidence |
| system font discovery | REFACTOR | platform resolver produces versioned resource manifest for renderer |

## 10. CI, testing, and documentation

| Current evidence | Status | 1.0 action |
|---|---|---|
| Studio unit/pretest suite | KEEP | preserve as fast characterization gate; add boundary tests |
| frontend lint/build | HARDEN | add bundle/performance budget and real lazy loading |
| server typecheck/build | KEEP | add both-schema migration checks |
| publication release suites | KEEP | make exact tool/artifact versions part of evidence |
| Playwright E2E | HARDEN | expand runtime critical journeys, recovery, accessibility |
| PKP Docker workflow | HARDEN | reusable exact OJS/OMP matrix; no RC path filtering |
| desktop/Android workflows | HARDEN | signed artifact install/open/save/update smoke |
| iOS workflow | DEFER | preview evidence; security/privacy/data-loss remain blocking defect classes |
| 1.0 readiness workflow | HARDEN | one exact-commit aggregate release-candidate workflow |
| OMI website CI | REFACTOR | make file-format conformance mandatory where schema/spec changes |
| parser security tests | HARDEN | shared hostile-input corpus and fuzz budget |
| accessibility | REFACTOR | release-blocking critical WCAG 2.2 AA journeys |
| recovery | REFACTOR | kill-during-save, corrupt file, recovery, outbox retry, updater rollback |
| governance/status pages | HARDEN | evidence-linked status to prevent prose drifting behind implementation |
| private manuscript policy | KEEP | only synthetic/public/test data in Git/CI; content-free logs |

## 11. Important documented mismatches

1. **OMI-SPEC-320 0.2 vs Studio 0.1.** The specification expresses the intended interoperable direction and Studio expresses current behaviour. Missing 0.2 integration is a blocker; neither side should be silently treated as already converged.
2. **Container status.** Some governance/status prose trails the working Studio container implementation. Derive and test the stable contract from proven behaviour rather than inventing another container.
3. **Identity documentation.** Some prose describes future or different identity/password assumptions while the audited code already has a two-database identity system. The actual authority and hash policy must be formalized.
4. **Review status.** Server-side anonymous projection, visibility serialization, and PKP writeback are ahead of some status documents. The remaining gap is common contracts and adversarial/leak evidence, not a missing subsystem.
5. **Meaning of green CI.** Normal green CI is useful health evidence but not full 1.0 release evidence because of path filters and incomplete conformance aggregation.

## 12. Explicit non-rewrite list

Do not rewrite:

- Tiptap and the current semantic editor extensions;
- linear immutable revision semantics;
- the secure OMI container ZIP parser;
- DOCX/JATS/HTML processors;
- publication-build manifest/hash foundations;
- cloud provider and SSRF helpers;
- Tauri/Android shells and release workflows;
- OJS/OMP authorization and object-scope controls.

Place these behind stable boundaries and strengthen their evidence.

## 13. P0/P1 gaps before architecture freeze

| Priority | Gap | Freeze condition |
|---|---|---|
| P0 | empty Studio schema plus 0.1/0.2 mismatch | canonical schema pinned; open/save validation and quarantine operate |
| P0 | Tiptap JSON is the portable content contract | OMI-SPEC-100 content grammar plus codec migration plan/fixtures accepted |
| P0 | container contract not aligned with OMI-SPEC-330 | manifest/path/security/version profile frozen |
| P0 | review/AI confidential scope partly client-controlled | server-issued grants plus leak/negative tests |
| P0 | native token in localStorage | secure-storage migration complete on stable native platforms |
| P1 | Zustand/application ownership mixed | application facade and create/open/save use cases active |
| P1 | apparent dual identity authority | identity DB authority plus `StudioPrincipal` projection/reconciliation established |
| P1 | parallel OJS/OMP contracts/writeback | common connector DTO plus outbox/idempotency implemented |
| P1 | path-filtered release evidence | exact-RC aggregate workflow available |

These gaps define the minimum architecture work that should precede a stable schema/API freeze.

## 14. Website assurance supplement — 2026-09-23

The following rows describe the proposed implementation supplement, not the original 2026-09-19 audit snapshot.

| Current component | Status | Problem | 1.0 target | Transition | Risk |
|---|---|---|---|---|---|
| `webPublicationArtifact.ts`, `NewsletterPublishingPanel.tsx` | REFACTOR | Committed artifact/hash and visible assurance exist; checkpoint/evidence/build orchestration still starts in React/Zustand. | `PrepareWebPublication` application use case. | Preserve renderer/UI, add facade and characterization tests before moving callers. | medium |
| `editorialDecisionService.ts`, `peerReviewRoutes.ts`, Prisma editorial decisions | HARDEN | Native review acceptance adds an independent security authority requiring lifecycle/transaction proof. | Immutable editor acceptance bound to exact revision/state digest; exclude OJS/OMP assignments. | Role matrix, changed-revision, race/revocation and confidential-data tests. | high |
| `publishing/webPublication.ts`, web routes, outbox migration | HARDEN | Grant, idempotency and transport receipts need real database/receiver recovery evidence. | `ArtifactDeliveryPort` with target-version binding and exact payload receipts. | PostgreSQL migration, WordPress/generic receiver, timeout/crash/reconcile and tamper corpus; retain Preview. | high |

The required visual seal is fixed across languages (`OMI · PEER REVIEW · VERIFIED / NOT VERIFIED`); explanation remains localized. Existing renderer logic is retained. No new general publishing platform or rewrite is required.

## 2026-10-09 evidence delta

| Current component | Status | Problem / evidence | 1.0 target | Next step | Risk |
|---|---|---|---|---|---|
| Studio `omiPortableFormat.ts`, vendored 0.2 schema and fixtures | HARDEN | Draft schema validation and an edit/save extension fixture now exist; the original empty-schema gap is closed. The specification is still Draft and the observed round trip covers a finite corpus. | Freeze only after normative requirement mapping, compatibility decision and independent evidence. | Pin immutable schema provenance/checksum in CI; broaden lossless/future-version gates. | high |
| `ResearchModuleInsertPanel.tsx` | REFACTOR | Main previously read local module JSON and recursively flattened arbitrary fields into a Tiptap block without preview or consent. | Section scaffold only until typed, authorized contribution exists. | Review [Studio PR #630](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/630); add a separate allow-listed, source-attributed projection with exact-content/source preview, consent, privacy fixtures and missing-source rejection. | high |
| Module `disciplineWorkspace.ts` / statistical IndexedDB workspaces | SPLIT | Module state is stored in browser storage; availability/retention and JSON export semantics differ from a portable OMI manuscript. | Versioned module project records behind a workspace repository with explicit save/recovery outcomes and retention policy. | Characterize existing imports/exports first, then introduce a port and migrate one module at a time. | medium-high |

These deltas update the 2026-09-19 snapshot; they do not retrospectively
change the original classifications for that baseline.

### External source attribution delta

| Component | Status | Problem | 1.0 target | Step | Risk |
|---|---|---|---|---|---|
| `VisualInsertPanel` / `officeImport` provenance | HARDEN | Machine filename/part metadata existed, but a file/clipboard object could be inserted without a reviewed visible source. | Per-object source prefill, edit, confirm and portable rendering. | Review [Studio PR #632](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/632); verify export fidelity. | medium |
| DOCX/PDF, OJS/OMP, HTML/JATS, reference-manager and asset ingress | SPLIT | Different owners and source granularity; no proven universal object-source gate. | Explicit source per document/record/object as appropriate, without rewriting valid OMI imports. | Characterize each path, add missing-source and privacy fixtures, migrate incrementally. | high |

### Source rule coverage (2026-10-09)

| Ingress | Current PR | Remaining 1.0 risk |
|---|---|---|
| File/clipboard visual, including HTML visual elements | [#632](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/632) | Adjacency alone does not create a semantic bibliographic link; test every renderer. |
| DOCX/PDF conversion | [#634](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/634) | One document-level source is not a substitute for distinct citations inside the manuscript; avoid private file paths. |
| OJS/OMP editable intake | [#636](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/636) after #634 | PKP E2E and anonymity evidence; no reviewer/file identity leak. |
| RIS/BibTeX/CSL JSON | [#635](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/635) | Bibliographic record is itself the source; file lineage is not a work identifier. |
| Research workspaces | [#637](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/637) after #631 | Statistical IndexedDB, confidentiality, source validation and structured link remain. |
| JATS manuscript import | no implementation | Do not claim support; adopt gate if implemented later. |

The coverage tracker is [Studio #633](https://github.com/open-manuscript-initiative/open-manuscript-studio/issues/633).

## 2026-10-11 merged-state reconciliation and remaining gates

| Component | Status | Observed gap | Target and transition | Risk |
|---|---|---|---|---|
| IDML annotation appendix | HARDEN | #654 merged; format-specific guard is present | Keep implementation and privacy regression; do not infer other formats from it | medium |
| HTML/JATS/DOCX and LaTeX/MIF/SLA/XTG annotations | REFACTOR | Public output can disclose hidden or workflow notes | #662 adds one non-mutating publication view and eight-format synthetic fixture; merge only after CI | high |
| EPUB | HARDEN | Inline private markers can leak; note-body fidelity remains limited | #662 filters anchors; explicit fidelity limitation remains | medium |
| Readiness and main image channels | HARDEN | #655 merged; per-commit readiness is no RC promotion aggregate | Retain continuous beta builds; E02 must bind evidence and artifacts to one commit/digest | high |
| Native origin-selection adapter | HARDEN | #656 merged; token invalidation alone is not secure storage/cache isolation | B10/D01 secure storage and origin-scoped account/cache acceptance remain open | high |
| DOCX source-font adapter | KEEP / HARDEN | #657 characterizes interim compatibility behavior | Keep tested code; ADR-004 codec/AST freeze still pending | medium |

## 2026-10-12 current implementation checkpoint

This checkpoint supersedes earlier dated **implementation-state** descriptions; it does not retrospectively change their audit evidence or declare architecture freeze. Studio main was verified at `6242dbae4e6e7be3f9bff9470f64647554f363d8`; OMI at `bc932272d0cbe18b8e45f758fbdb0d6076344bbf`.

- Studio now writes/validates OMI-SPEC-320@0.3.0 **Draft** with `schema` and `omi.version`, and retains the separately versioned container/history layers. Do not add a redundant schemaVersion field or promise pre-stable 0.2 migration. Stable compatibility obligations still begin with the first frozen stable generation.
- OMI-SPEC-225@0.1.0 defines `sourceAttributions`: independently identified `prov:wasDerivedFrom` links to bibliographic records with explicit machine-inferred / author-declared / author-confirmed status. These are distinct from citation occurrences, technical import provenance, rights and authorship evidence. The model exists; universal ingress/export coverage does not.
- [Studio PR #674](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/674) proposes atomic source-relationship cleanup on block-subtree deletion, retaining unrelated relationships, bibliography records and prior revision snapshots. It also proposes explicit HTML/JATS `source-attribution-not-preserved` warnings. Until merged and verified, these are repairs under review, not main guarantees. The warnings disclose loss; they do not establish a lossless mapping or generate a citation/licence claim.
- Mandatory regression evidence for this repair is actual insertion → checkpoint → subtree deletion → checkpoint → OMI save/reopen → historical revert, plus HTML/JATS per-relationship loss diagnostics and non-mutation. Fixtures must be synthetic/public. Broader deletion/merge paths, additional exporters, anonymous projection and OMI-container source-graph round trips remain separately assessed gates.
- Preserve the working editor, snapshot history and renderers. Portable AST/ContentCodec, immutable schema provenance, unknown-field/future-version handling, secure native storage and exact-commit RC evidence remain prerequisites; 0.3 adoption is not 1.0 readiness.

| Current component | Status | Problem | Target / action | Risk |
|---|---|---|---|---|
| sourceAttributions + visual insertion | HARDEN | structured relationship exists; not every ingress is covered | preserve OMI-SPEC-225 status and explicit source identity; extend coverage only with fixtures | medium |
| stageRemoveBlock | HARDEN | current main leaves a dangling relationship after deletion | #674 atomic cleanup, retain prior history; gate delete/save/revert lifecycle | high |
| HTML/JATS source graph | HARDEN | main silently omits unsupported relationships | #674 per-relation warning; future documented mapping and reimport tests | medium–high |
| Original 0.1/0.2 mismatch observations | KEEP as history | obsolete if read as current state | use this checkpoint and revised format rows for current planning | medium |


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


## External integration repair checkpoint — 2026-10-18

| Component | Classification | Gap and target | Change/evidence | Remaining risk |
|---|---|---|---|---|
| EuroOffice callback | HARDEN / SPLIT | Unconditional updates and route-owned use cases → revision CAS, receipt and service/repository ownership | Immutable force/conflict recovery, prior-head backup, row lock; duplicate/stale/concurrent tests | Real provider force-save/final lifecycle and PostgreSQL gate must pass |
| DOCX download | HARDEN | Full arrayBuffer plus magic-only check → actual streamed quota and bounded ZIP/OPC/XML integrity | Missing/forged-length, malformed/CRC/expanded-quota fixtures | Not full OOXML schema or rendering conformance |
| Integration API/platform | REFACTOR | New unversioned surfaces and duplicated native token reads → additive v1 plus shared transport | Legacy facades retained; origin-switch token test | Existing general native secure-storage work remains open |
| Paid recognition | HARDEN | Module toggle/consent alone → expiring grant and durable digest-bound intent | Unique request key, ACCEPTED/UNKNOWN status, no automatic paid retry | Provider cannot guarantee exactly-once billing; unknown outcomes require external reconciliation |

The separate ordinary-DOCX storage is intentional and does not change OMI schema/container semantics. Historical simple-writing-mode checkpoint text is superseded by its subsequent removal; no portable editorMode field is reintroduced. Repairs are proposed until merged and migration/CI evidence is available.


## 2026-10-21 — Federated discovery repair checkpoint (ADR-026)

The new server directory is an operational discovery authority, separate from account, manuscript, review and publication authorities. DNS proves domain control only. Heartbeat `online` denotes a recent authenticated heartbeat, not service health, compatibility, capacity or trustworthiness. Browser selection opens the chosen origin; native selection retains the existing origin/token boundary. Discovery never proxies application traffic or transfers accounts/documents automatically.

The repair introduces `/api/v1/server-registry`; the old `/api/server-registry` is a shared-handler facade. The route delegates to application service, repository and GitHub audit adapters. Registration needs a private claimant capability distinct from public DNS data, expires in 24 hours, and uses database CAS for PENDING → VERIFYING → ACTIVE. Unknown audit outcomes stay quarantined without automatic issue resubmission. ACTIVE credentials survive the additive migration; old PENDING entries must re-register. Rotation/revocation/heartbeat updates compare current state and token atomically.

This is a proposed repair checkpoint, not a completed 1.0 freeze. Mandatory evidence includes synthetic negative/dual-mount tests, actual PostgreSQL migration/concurrency/lifecycle tests, plus controlled external DNS/GitHub acceptance and operational recovery. Deploy migration → API → clients/CLI/website; keep discovery Preview until acceptance evidence exists. Origin-scoped account/cache ownership and native SecureStorage remain separate open work.

| Component | Status | Gap / target | Next step | Risk |
|---|---|---|---|---|
| Registry routes / service / repository | SPLIT / HARDEN | Private proof, v1 and CAS replace route-owned verification | Merge repair, migration and dual-mount tests | high |
| Registry audit and operational recovery | HARDEN | Quarantine unknown side effects; no blind replay | Operator DNS/GitHub/recovery acceptance; future durable audit tooling | medium |


## 2026-10-22 — Document import origin clarification (ADR-023)

This checkpoint supersedes the requirement to anchor whole-manuscript own-work declarations to imported content. OMI-SPEC-225@0.2.0 permits own-work imports without bibliographic attribution. An explicit own-work choice for DOCX, ODT or PDF stores the version-1 `https://openmanuscript.org/extensions/manuscript-import-origin/1` document extension: `sourceFormat`, `importedAt`, and `assertion: author-declared:self-authored-outside-omi`. It is self-attestation, separate from a citation and verified authorship. No filename, path, URL, account identity, section ID, block ID or anchor is stored. Other import paths retain their existing per-object policy.

Every document part remains editable, replaceable, movable and deletable. The declaration is document metadata and creates no content relationship; replacing all imported content does not produce dangling anchors. It records a historical import declaration, not authorship of later edits. Working OMI, history snapshots and core-snapshot interchange preserve it via the existing namespaced extension contract, without a schema-version change. Public publication projections omit the extension without mutating the working document; anonymous server review projections remain allow-listed and exclude it.

Validation for the repair: DOCX/ODT/PDF own-work intake, deletion/replacement of imported content and titles, save/reopen, history-free core-snapshot round-trip, revision snapshot retention, public export omission and anonymous review filtering. Keep the existing editor, import parsers and revision engine. No database migration or legacy-marker conversion is required. Deployment status remains proposed until the coordinated Studio repair is merged and CI passes.

## 2026-10-25 — Publisher profile import repair (ADR-009)

External file, URL and catalog profiles must pass a shared nested contract validator before activation. Validate required rule groups, enums, finite bounded layout values, citation style identifiers, protection shape, attached style structure and JSON complexity; reject prototype keys. Invalid input must not enter storage or change the active profile. The import boundary records SHA-256 over the exact received bytes for all three paths; catalog imports additionally compare the independently supplied catalog digest. A digest identifies content, not publisher identity. Imported protection metadata remains an unverified read-only declaration, never an authorization credential.

Generic scholarly and humanities profiles with independent note/bibliography defaults advance to 0.2.0. Retain explicit 0.1.0 definitions; resolve known versions exactly and reject unavailable versions instead of silently selecting newer behavior. Existing publication-build manifests already hash the resolved profile; retain that digest independently from local download provenance. Changes to render-affecting profile defaults require a new profile version. No application release bump or OMI-schema migration is needed for this repair.

Release evidence: negative nested-input fixtures, checksum mismatch and malformed UTF-8 rejection, deterministic byte hashes, old/new profile resolution, existing publication-build and renderer regression suites. The validator remains an application contract for the alpha profile model, not a newly frozen normative OMI schema. Further limits for streamed network reads and independently authenticated publisher signatures remain hardening work; checksum comparison alone does not establish trust. This checkpoint is proposed until the coordinated Studio PR is merged and CI passes.
