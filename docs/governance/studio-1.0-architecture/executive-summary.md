---
title: Open Manuscript Studio 1.0 — Executive Summary
sidebar_label: Executive Summary
description: Executive summary of the Open Manuscript Studio 1.0 target architecture, principal risks, and controlled stabilization path.
---

# Open Manuscript Studio 1.0 — Executive Summary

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

Operational impact: one already-merged Identity schema migration; the repair itself adds no migration. Roll out API before clients and do not reuse stable 1.0.0 release evidence for the new features.

## LaTeX note compatibility, exchange review and candidate evidence — 2026-12-27

**ADR-001/004/005/006/008 — persisted Preview fields.** [Studio #1644](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9a130aec4c4c619aa8949dc21c180ce33b7bedd9), [#1645](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f890ed5653182b758ed1749610701e8f534280e3), [#1650](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/de3a741b62b933740797c6422c70428bd13e9725) introduce explicit and nested footnote numbering, note math/citation bindings, bibliography ownership and grouped references. Add an experimental [compatibility profile 2](https://openmanuscript.org/schemas/studio-latex-authoring-2.schema.json) while retaining profile 1 byte-for-byte. The Draft 0.3 annotation admits a nonnegative literal `noteExplicitNumber` (maximum 2147483647), mutually exclusive with the existing custom mark. Validate known fields in current and retained states, including rich note content; retain missing and stale references for manual correction. Nested notes belong to their enclosing annotation. Source intent is descriptive, not an identity claim or a second canonical AST. Authors retain full editing authority; validation does not require resolving every source binding.

**ADR-006/008/009 — exchange preflight.** The application exchange session owns the LaTeX coverage check and consent against the exact captured source sections. Destination-specific warnings apply to the known destination; an unspecified destination includes all relevant warnings. The UI presents findings and asks whether to proceed; stale snapshots or declined consent cancel that preparation. Generic export receipts retain warning codes and outcomes without private filenames or TeX fragments. No implicit compilation, publication authority transfer or new release gate.

**ADR-019/043 — evidence.** [RC15](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d4ede032105c1d35ba26713f304e474b64576296) has ordinary release evidence, but its [Readiness run](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52001377870) skipped strict readiness. Full exact-candidate E02 acceptance and manual Go/No-Go are not verified; distribution availability and the optional real Docker smoke are separate evidence. Keep the existing required seven workflow runs and 15 manual gates. Do not assign a later main revision's evidence to RC15. No core/container version bump, database migration, API-v1 or PKP connector change.

## Linked LaTeX authoring and private archive boundary — 2026-12-26

**ADR-001/004/005/006/008 — Preview authoring, not a second document authority.** [Studio #1638](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0aef9cbc1fae93fd70dcb9f488f0069f495dc5db), [#1639](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f25a5d6d422236996760287cb8be0c6fe99e0824), [#1642](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0be24cff6e83b342656db00f180a791edd20b57c) add linked LaTeX block editing, static macro interpretation, native footnotes, multi-file sources, checked writeback and attached binaries including PDF figures. The current opaque editor encoding retains source text in publication-hidden code blocks, JSON-string `omiLatexMap` (versions 1 and 2) and `omiLatexAssets` (original/replacement bytes, digests), and the `omiInlineMath` mark. Publish the separate experimental compatibility profile 1 ([schema](https://openmanuscript.org/schemas/studio-latex-authoring-1.schema.json), [synthetic example](https://openmanuscript.org/examples/studio-latex-authoring/1.json)); it describes decoded known fields, not the canonical OMI AST. Shape and size checks cover current and retained revisions. Stale or missing bindings do not invalidate authoring; only checked replay against the current source permits automatic writeback. Preserve unknown future map versions opaquely within the envelope budget and do not interpret them. Source paths are virtual, and size, hash, collision and reference checks apply before readback/export. The author can continue editing all manuscript content and source; failed regeneration is a diagnostic, not an editing lock. Loss reporting, canonical ContentCodec conversion, interoperable asset storage and independent round-trip evidence remain open. No OMI-SPEC-320, core/container version or database migration.

**ADR-006/008/009/017/042 — private delivery.** The opt-in `% OMI-ARCHIVE/1` `.omi.tex` wrapper embeds the entire unencrypted native OMI ZIP after the visible source, with separate SHA-256 bindings and exact byte length. It is a private recovery artifact, not a publication format, a new authoritative container, or a compiler input. Recover unchanged archives only through validated native import; source edits require review against the matching current snapshot. Use a `PRIVATE-` filename and explicit warning for full backup and original/updated linked source exports; metadata and unpublished attachments stay out of public projections even when a code block is made visible. Reject private wrapper markers/content and `.omi.tex` in generic source transfer or local compiler/LSP input, including a renamed archive; standard `.omi` backup retains the existing private-only GitHub policy. Ordinary LaTeX source and the visible-figure package remain separate; check fidelity before publication.

**ADR-016/017/019/043 — local adapter extension.** [Studio #1634](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43ec723089beb009dffff6bf5c9f317bfdfcab1) / [#1636](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ecd35173323641c33ee6c10f1e7412bc5fb6ef0a) add explicit import-request traces across 19 modes. The paired image also offers explicit pdfLaTeX, XeLaTeX and LuaLaTeX builds and selected macro observations. The same image ID, origin, session key, fresh non-root networkless container, quotas and no host mounts apply; LuaLaTeX can execute Lua inside the guest, so shell-escape disabled is not a sandbox substitute. Use fixed engines only. Retain the 6 MiB request, 256 files, 256 KiB/source, 4 MiB total source, 30 s run/observation and 45 s analysis/build; only the `latex` action admits up to 9 MiB response including at most 6 MiB PDF and 10,000 source locations, and up to 32 selected attachments / 3 MiB. Other responses remain 512 KiB. Measurements are advisory snapshots and require reviewed acceptance; compilation is opt-in. The local PDF is a preview, not the pinned publication build, PDF/X evidence or a PKP transfer authority. No API-v1, identity/review or connector change.

Keep the expanded authoring experience in Preview. Reconcile the profile and privacy boundaries now; independent artifact fidelity and real sandbox/device acceptance are still required.

## Paired local toolchain, runtime identity and release evidence — 2026-12-25

[Studio #1628](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5aa718e9b30855df33336cf99ffb681bceceffaa) · [Studio #1629](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c30bca50e0084eb46a016b443e1d52cb66a991f8) · [Studio #1630](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b5a4b49bb262f9a9aca0b12c5b9029d82e0fb087) · [Studio #1631](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/310be95ac8685da2f08a7a293d647b551be30abd) · [Studio #1632](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/59c7f6714328f6bef56911bf5d6dc451ba64aeac) expand optional local code authoring to 19 runnable modes (six browser, 13 paired Docker) and selected-source language analysis, explicit type observations and reviewed edits. No manuscript/core version or server execution change. The prior mutable Docker tag did not identify a run's actual environment; [Studio #1633](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1633) ([proposed commit](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/3baf232c63e7a0766e226e94de7e851f8ee1f39e)) proposes session pinning and local image identification in existing run records. Older records remain editable. This does not certify trust or reproducibility. The required Build now includes Java/.NET stdio analysis tests; actual Docker and platform acceptance remain separate Preview evidence. The new GitHub history read grants no manuscript authority.

## Private review-source exchange and independent publication diagnostics — 2026-12-24

[Studio #1621](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e41acaa468a739c4f8835bbe1af8d3a658113622) and [Studio #1626](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/bfc24f70d58cdedc834431e46c689dd80436f7cb) add separate private export of a full current review source and a compact 0.1.0 fingerprint. These artifacts may be saved before approval and must stay confidential: the source is unencrypted and includes omitted data; the fingerprint can link copies. [OMI #431](https://github.com/open-manuscript-initiative/omi/commit/dda455ac4b458da4d972cd87f81e1d40eab3ec9d), [OMI #432](https://github.com/open-manuscript-initiative/omi/commit/f3ff265f1bb2b0b19d99a3376944e1c71d2fd65b), [OMI #433](https://github.com/open-manuscript-initiative/omi/commit/25156081c2d2fd2ee85f19b76637d0a3b82a457d), [OMI #434](https://github.com/open-manuscript-initiative/omi/commit/740ce88335ac8112f773bab5b6bc93cb14d5099d) add separate offline checks of the historical pair, current source, pair/fingerprint and source alone. A match is an observation, not an identity, freshness or approval assertion. [Studio #1620](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6548b089f33e8c806d523d24c43de899c6c0934f) restores only editable selection. [Studio #1624](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/83c04321c6578cf9cdb121b08c056bdc8e86bd0c) / [OMI #435](https://github.com/open-manuscript-initiative/omi/commit/acb524b3f5eba7b0182c09f364a7f0290e494726), [Studio #1625](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5612cca0bab75bd4ff564954d28fc269b2b84a46) / [OMI #436](https://github.com/open-manuscript-initiative/omi/commit/8f0c7c93096c6fb3723291213bf37cd03abe0a1f), [Studio #1627](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/92eeef8ddafd6ec5cff397026ddac510c88e465b) / [OMI #439](https://github.com/open-manuscript-initiative/omi/commit/6abb472bf2be7408a66bdd999103fca43bbe4b49) diagnose graph, metadata and matrix/chart changes, including row order. No earlier decision is inherited after a source change, even when selected output is unchanged.

**ADR-019/021 — scoped evidence, not release promotion.** The [Studio main exchange job](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/51470316868/job/159057648439) passed 63 synthetic checks against OMI `c2f4d5c8263b6922d1434e56307a0b4050176b90`; its distinct row-order-v1 comparison was skipped because that reference did not contain the fixture. The [OMI reciprocal job](https://github.com/open-manuscript-initiative/omi/actions/runs/51510046102/job/159189011956) passed its producer/pair/reader cases against the newer OMI revision but did not yet exercise the Studio row-order comparison. The reciprocal OMI workflow now byte-compares `row-order-v1.json` and explicitly runs Studio's publication suite with `OMI_COMPARE_ROW_ORDER=1` against the adjacent OMI checkout. Require actual success on the same recorded revision pair; skipped/missing evidence is not a pass. The 63-check report count and row-order-v1 observation remain separate; this is bounded synthetic SPEC-350/360 evidence, not a production or independent provider assessment, a public hosting grant, Stable promotion or a change to the mandatory E02 release gate.

No change to the OMI core/container or research-project envelope version, Tiptap boundary, application-state ownership, API-v1, identity/review authority, database, PKP connector contracts or mandatory E02 release gates. The public projection remains experimental; public hosting, access control, revocation and independent provider/physical platform acceptance remain open.

## Public result diagnostics, project rescue and platform/compute evidence — 2026-12-23

Published experimental project projections now include selected code-run and stored-result charts ([Studio #1605](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/54a77b1c7549d5937ae2bd68a6f98365bf42189e), [Studio #1606](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e44ae26ac8594aebcfb427daed8d7e5809f56924), [OMI #425](https://github.com/open-manuscript-initiative/omi/commit/030252b4198ea630ca09c0a2314e133d591c88eb)). The Studio and independent reviewer showed a diagnostic mismatch ([Studio #1609](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ca487e410b45b36c90a69cbe13f0212570950d7) / [OMI #426](https://github.com/open-manuscript-initiative/omi/commit/58cd738fff9bb282182ee517b89958560b71da4b)); [Studio #1617](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1617) and the independent reviewer fix share synthetic cases for relative row order, exact numeric tokens and compatible chart type. No previous approval is reusable without fresh review; no authority, hosting/index or Stable status is implied.

Separate exact-byte canonical rescue is available in browsers and native desktop editions ([Studio #1613](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/138a5e103be1d095f6cb87744b72f79a0eea819e) / [Studio #1615](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/68a67fcc9760fdd3bb0de1f240dbf58e7ab3e537)); explicit new-file recovery does not alter a linked project or prove remote durability. Mobile rescue remains open. [Studio #1614](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0c62b6b276891d1bc95753cabd7f529b0e621162) changes PR/main iOS evidence to emulated WebKit, retaining the native simulator build before the signed IPA and separately scheduled/manual; actual branch protection must be checked and native device acceptance remains.

[Studio #1616](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/dd173b01d66d6cfe39ae6f422850abfd2a00ec16) strengthens strict Open Compute request/receipt boundaries for the documented subset; full independent SPEC-311 conformance is still open. No OMI core/container or research-project envelope version, Tiptap boundary, application-state ownership, API-v1, database migration, PKP connector contract, mandatory E02 gate or Stable promotion follows from this checkpoint.

## Linked research review and publication projections — 2026-12-22

[Studio graph review](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/32a30d18417408a3cac2c57ccf9b9ddb329cbd90), [checkpoint](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/184e2fabcd19e827056f54133e0b6e4225ae5de5), [autosave](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7e19e75b50d5bcc076a148707b4409e2f16fd052) and [readback](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f87112317400b19bef849db7e5939ff01214552f) implement a bounded linked-file conflict/recovery slice of ADR-036. Private decision checkpoints and seven-day device autosave do not own projects; explicit merge and byte-verified writes preserve the selected-file and cache distinction. Provider atomicity/durability remains unproven. [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) proposes blocking ambiguous/legacy automatic linked reads/writes, preserving editability and explicit import/recovery.

[Studio #1601](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1729138333566a06146d439180ebd09cf0796353) implements the experimental reviewed public JSON profiles ([OMI #421](https://github.com/open-manuscript-initiative/omi/commit/996ffffa4cfd13101a9afa6a508d2f2f12ae63d0), [OMI #422](https://github.com/open-manuscript-initiative/omi/commit/ff4a8cd2c453963557ce81a54cdeb7e7d1fcff8f)) for selected metadata, graph slices and result tables. Exact source/output approval and separate private evidence advance the projection target; they do not prove external publishing authority, anonymity, a searchable hosted site or scientific correctness. Hosting/index/access/update/withdrawal and independent/native/live-provider acceptance remain open. No core/container/project-envelope, API-v1, database, PKP or mandatory release-gate change.

## Mechanics compatibility, project operations and Open Compute — 2026-12-21

[Studio #1590](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c10baa761c27b2e071c4d84434080a1c42ae47e4) proposes a loss-preserving repair to the Mechanics v1/v2 compatibility boundary and explicit project/resource selection, completing the immediate code reconciliation with SPEC-360 Draft 0.3.0. Classic case files remain v1; the five expanded strength cases use v2. The portable research envelope remains 0.1.0. Preserve author editing, opaque peer resources, local recovery and original cached bytes. [SPEC-350 Draft 0.3.0](https://github.com/open-manuscript-initiative/omi/commit/4a648541679354b0a5a2eee377b8dc7cd20a1f44) scopes evidence by module, operation and build.

[SPEC-311 Draft 0.1.0](https://github.com/open-manuscript-initiative/omi/commit/33f5855637a1f5e546b092d088298b3538dabd2d) is active, but delegated PDF profiles remain experimental and do not authorize confidential transfers, general remote scientific execution, publication or automatic fallback. Reference provider and [isolated Nextcloud recovery](https://github.com/open-manuscript-initiative/omi/commit/26a6bbacb571f26ba1e986640bd6bb9d1dc37f62) results advance acceptance with explicit limits; no Stable, full project cloud-sync or archive-support claim follows. Parser hardening, independent/device/provider proof and exact-candidate CI remain open. No OMI core/container, API-v1, database or mandatory E02 gate change.

## Code authoring, local execution and research projects — 2026-12-20

[Studio #1572](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ac6728a57b743fa114fe7ae3dfb7161a2af8efb) · [#1574](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/4c5f0f5f53f532ea0c0aa998cbcfc3674c9b04fc) · [#1576](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f90f40a95f92f8115b967cefb3f2cc656d72806) · [#1585](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/401c9c248f913a685737056c7f56bb43e403898a) · [#1586](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/727016865c5c60bd612790e7b2288aac3eba2daf)

Preserve the newly merged scientific code editor, local runtime, GitHub workflow and Mechanics solver. A separate experimental code-authoring schema and runtime validation close the persistence ambiguity without changing canonical OMI 0.3 or restricting author editing. Treat local execution and GitHub as Preview pending platform/provider evidence; bound suspended guests, restrict full OMI uploads to private repositories/local projects and deny shared manuscript uploads without authority. Mechanics adopts the Draft 360 project envelope and project-specific local cache. No new mandatory release workflow or promotion claim.

Status: proposed companion Studio repair; verify merge, exact-candidate CI and deployment/device/provider evidence separately. No core schema or container version bump, database migration, new Studio API endpoint or change to mandatory E02 workflow classes. Preserve author editing.


## ReadCube personal library access — 2026-12-19

The new local ReadCube file exchange and optional Enterprise library pull ([Studio #1571](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f98d24957ad35df94eed6db962f63a7e88c0696)) can coexist with Studio's authoritative bibliographic model. The gap is API versioning and separately bounded integration authority. [Studio #1573](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1573) ([proposed source](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f95a043a8b434cb61d64105ccc13a25cde2f18b)) proposes additive v1, a one-use personal metadata grant, shared legacy admission, scoped encrypted credentials and content-free audit. Keep explicit local review and stable citation IDs; no manuscript/review disclosure or external writes. Enterprise is Preview until actual licensed-service and native-device acceptance. Merge and full candidate evidence remain outstanding; server and clients need coordinated deployment, but there is no core/container or database migration and no change to the mandatory release gate inventory.

## Image v3, local HTR and release handoff — 2026-12-17

The optional [v3](/schemas/studio-image-authoring-3.schema.json) authoring profile adds advanced raster tone while retaining v1/v2, original bytes and immutable history ([OMI #385](https://github.com/open-manuscript-initiative/omi/commit/399018ab2f7d42d2aa43c12c9d6e666aac6021c8) · [Studio #1542](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9e88a201160cf39eabe673211421e367dec2e485)). Older readers reject unsupported profiles for editing; public delivery uses only the rendition.

Palaeography now has a v7 local project and separately exportable, optionally remembered HTR models ([Studio #1543](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c23be9207b9af202dd8cbaa6884df9e542240e27) · [#1545](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7de7b092cc170255bf73cdd649052f38a1dbd32b) · [#1556](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/464f8007f944fe37a076adc7d7db7789d042cd0a)). Models are private local tools, independent of the manuscript and project export; source deletion cannot remove learned information. Keep separate backups and explicit forgetting. Canonical project-resource integration and independent HTR accuracy evidence remain open.

[Studio #1559](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/06506176da2120b10dd2ac807df8740ff5d3b9a9) replaces the required collaboration demo job with the production proxy checks; seven exact-candidate classes and other gates remain. Validate older Plesk hosts independently. [Studio #1554](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f339663210fa441539e39c16c2de29011d3ebdb1) makes review submission and Google Play availability separate from a successful signed upload; verify the selected track and version before announcing availability. Neither change weakens E02 or authorizes Stable release.

## Scan authoring v2 and exact-candidate Press evidence — 2026-12-16

The optional v2 authoring profile records perspective corrections without replacing original scan bytes or rewriting history; v1 remains unchanged. Older clients must not silently downgrade an unsupported profile. Only the derived artwork enters public output. The format/container and publishing authority are unchanged.

The existing mandatory Press E02 gate remains intact. Actual SVG/PDF vector-fidelity diagnostics have a separate manual workflow and evidence archive; they do not establish or change 1.0 release approval. Independent rendered-output checks remain necessary for fidelity and PDF/X claims.

## Editable images, JATS delivery and PDF evidence — 2026-12-15

An editable original belongs to the manuscript; the publisher receives only the selected rendition. The proposed image and JATS profiles (ADR-040/041) preserve existing files and raster delivery. Neither an upload receipt nor a passing E02 establishes publication, vector preservation or PDF/X compliance.

## External PDF processing and publication evidence — 2026-12-14

[ADR-039](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/47f30412f50c2707b8fb4ec91c49f04b6ae64004/docs/architecture/adr-039-open-compute.md) (proposed; experimental providers) · OMI-SPEC-311: Reserved / Exploratory · OMI-SPEC-230 `0.4.0` Draft · OMI-SPEC-240 `0.4.0` Draft

External PDF export is optional and limited to non-confidential work. Personal account eligibility and institutional job authorization are separate. The reserved interface has no normative version. The current drafts supersede earlier publication review references for new checks: verify illustrated JATS delivery per output and DOI labels separately from PDF links. These observations supplement E02 without changing Studio 1.0 release gates or granting Stable status.

## Processing permissions, reader exports and Windows installation — 2026-12-13

An institution can keep collaboration online while refusing standalone document processing. Studio must check permission before a shared upload. A working validator connection or a passing reference sample says nothing about whether the final print PDF passed. Deploy the [RC13 versioned API](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1478) before the new client. See the [target architecture](./target-architecture.md) for compatibility with older servers.

Offline printing can reopen a user-selected file after a browser restart. The collaborative reader can export a specific local revision with a verification file. Neither operation grants editing or publication authority. The Windows job now checks upgrades and retention on installed builds. These changes do not promote a platform or replace the [remaining acceptance work](./gap-analysis.md).

## Local publication processing and OJS delivery — 2026-12-12

Studio now has local preview and an explicitly selected publication workstation alongside hosted processing. Desktop package verification and add-on distribution are implemented paths; they do not establish production packaging, OS isolation or platform certification. Large exports can be refused locally while preserving the same publication build contract.

OJS can receive complete planned-issue PDF/HTML galleys and native article JATS with separately verified images. Keep these transfers distinct from editorial publication. The 1.0 release evidence and support tiers are unchanged by this checkpoint.

[Workstation](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e2bdf6f9461887c14fced8f7a843313a0fee6445) · [Job workspace](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/73a5e0ee9edac0a83a01dd4b8574b0dd0d301) · [Canonical bytes](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/639e4135b102a41ac932773a02ec199e1a72a4cf) · [Issue galley](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/da1569013f323dd6af451df11adf8f129409f0f8) · [JATS images](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/99b93f8bd92ee5d2ef5c7ce55fdcf5a0a78bd0b7)

## Translation and PKP PDF proof delivery — 2026-12-10

Studio can save and review ordered translation paragraphs under its experimental 0.2 profile. Old approvals remain visible in history without qualifying as new group reviews. The SPEC-170 Draft snapshot and Studio's manuscript extension are distinct.

The new SPEC-230 Draft checker and native OJS/OMP 3.5.0-6 cases distinguish receipt uncertainty, reported reuse and observed proof continuity. The OMP proof remains Preview and does not confer publication approval. No manuscript-format change, new mandatory release gate or Stable promotion follows from this checkpoint.

[Studio #1380](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/77298e83a400eb2ecc95e4f9e9b3ec9cb18d08b5) · [OMI #367](https://github.com/open-manuscript-initiative/omi/commit/7b3ab3cd274b63c057b873ec9324eaee324df2ab) · [OMI #370](https://github.com/open-manuscript-initiative/omi/commit/05a65bafdbf97133964402500fb76671f1f70b4b) · [OMP #39](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/e9f7133861fb5a20f0e099d68ba852c16e9355b5)

The proposed Studio correction for legacy review readiness and exact proof receipt checks is [Studio #1384](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1384). Treat those checks as implemented on main only after it merges; this documentation does not establish a deployed result.

## RC8 architecture checkpoint — 2026-12-08

RC8 adds shared layout export tied to an explicit source revision and OJS article EPUB transfer in Preview. Editable research figures are a distinct sharing choice from SVG snapshots because they can contain notes and raw sources. The new specification drafts expand the evidence to collect; they do not upgrade either feature to Stable or change the OMI-SPEC-320 container baseline.

## RC7 architecture checkpoint — 2026-12-02

RC7 strengthens native save and Office recovery without changing the manuscript format. Desktop safe-copy guarantees are filesystem-specific. Physical-provider acceptance and exact-candidate evidence remain separate from repository tests.

OMI-SPEC-340 Draft 0.8.0 adds exchange, independent validation and conformance-review contracts. Track Studio coverage and independent evidence per profile; the Draft is neither a Stable capability nor a new RC gate. RC7 retains OMI-SPEC-320@0.3.0.

[#1148](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/24b1dfd1c537343e8479b30b0edc5a9781b0ee04), [#1141](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/89a57c2a443e865ed955193cd51dab3f4fd981e9), [#1144](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9ed1fa7cc03372954cc9c06baca7938d308df19a), [#1146](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a50dd82d0a22a25b23312b235b0b6ad5e312270c), [OMI #344](https://github.com/open-manuscript-initiative/omi/commit/14501118cbba4e4dd12bc85f26944037b58fc686).

## Live publication editor → OJS — 2026-11-18

The selected HTML/PDF can be typeset in Studio and handed to an unpublished OJS Production article without an external desktop layout program. Authors remain free to edit. Changed content/style requires rebuilding; OJS alone makes the final publication decision. This is an implemented workflow proposal, not a claim of certified provider acceptance or 1.0 readiness.

Select HTML and/or one PDF mode, preview, then explicitly confirm. Native Production inspection and the existing workflow token are required. A changed local source/style/server invalidates the prepared group. Each native file transfer remains atomic independently; confirmed earlier files survive later failure. Reinspect before retrying, without automatic replay or publication. Existing schema/container/build/connector versions and database migrations remain unchanged.

Maintainer-approved direction; proposed implementation pending companion merge/CI, with deployment acceptance separate. [Studio ADR-038](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/426247b82fd5f3f25167aa020f4b655f155dae6a/docs/architecture/adr-038-live-publication-ojs-handoff.md). [Studio PR #933](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/933).


## Editorial production and connector reconciliation — 2026-11-18

Keep the new native copyediting/proof workflow and external OJS authority. Canonical production and connection editorial APIs use additive `/api/v1` mounts; old paths share the same handlers with deprecation links. Zod request/response DTOs generate checked OpenAPI and client types. A semantic production repository port keeps row locks, CAS, immutable files, source acceptance and the existing atomic delivery/outbox claim in the persistence adapter.

Native READY is an exact-source/exact-artifact delivery gate, not scientific acceptance or an editing lock. Authors may edit every document part; changed proofs need renewed approval. OJS workflow/metadata are versioned profile extensions behind `omi-publishing-editorial/1` capability discovery and native authorization. Current OMP explicitly reports these new operations unsupported; existing OMP flows remain. No complete connector freeze, new external review assurance, automatic metadata replay or distributed transaction is claimed.

Status: proposed coordinated repair pending merge/CI. Keep the existing reviewed production-table migration; this repair adds none. Production/OJS deployment and real workflow acceptance are separate from repository tests. New tests strengthen the existing gates, not a gate waiver. Existing OJS exact-candidate manual gates must include the new workflows and exact plugin/package identities; the six PKP E02 jobs and current receipt requirements remain mandatory. OJS 1.8.3 package/native-install checks do not by themselves certify live workflow operation.

[Studio ADR-037](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/7e79e002d1d06c46fef60e40c1dd09017d946d82/docs/architecture/adr-037-editorial-production-and-connector-contract.md) records contract, alternatives, rollback and revisit triggers. Refines ADR-005/006/009/010/014/015/017/019/021/032/033. Proposed implementation: [Studio PR #932](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/932).

The workflow additions are useful; the repaired drift is API/persistence/contract ownership plus evidence traceability. Retain the strengthened tests. This does not establish 1.0 readiness or certify a deployment.


## Research-project contract reconciliation — 2026-11-15

The research-project format drift is repaired through one canonical Draft envelope, compatibility migration and independent schema/golden tests. Project identity and opaque data survive graph edits, local reload and undo. This is a bounded local/manual-transfer slice of ADR-036; direct cloud synchronization, conflict receipts and searchable publication are still planned capabilities.

Status: proposed coordinated repair pending companion merges/CI; deployment and provider acceptance remain separate. No manuscript/container generation change or database migration.

[Contract, compatibility and current implementation](https://openmanuscript.org/docs/specifications/research-project-model/#20-implementation-status).


## Text-box and research provenance — 2026-11-13

The graphical-text and research-diagram additions need a coordinated contract repair. Canonical Draft schemas and an independent experimental text-box profile retain editability and recovery; reviewed graph snapshots carry visible/structured external provenance or a private author-declared own-work marker. This is not a stable-format promotion, review certification or completed release acceptance.

Status: proposed coordinated repair; merge/CI and deployment acceptance remain separate. No database migration, container-generation change or new review authority.

[Profile, decision and acceptance scope](https://openmanuscript.org/docs/governance/studio-1.0-architecture/text-box-and-research-provenance-2026-11-13/).


## Privacy/API boundary repair — 2026-11-08

The proposed privacy/account-copy repair keeps useful operator notices and downloads while restoring additive `/api/v1/privacy` and `/api/v1/account/data`. Legacy routes are shared-handler facades with deprecation signals and one shared quota. Strict Zod DTOs generate the checked OpenAPI contract; an injected application service owns scope/serialization and identity repository adapters own Prisma. The copy remains explicitly partial, never a complete rights response or manuscript backup.

The selected server operator owns reviewed controller facts; this does not confer account, editorial or review authority. Existing identity/API/privacy CI and exact-candidate release gates still apply. Deploy API before clients; no OMI change, new migration or authoring restriction is introduced. Source repair is proposed until the companion PR merges and passes CI; deployment and legal acceptance remain separate.

[Studio ADR-034](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/2f65195633542fe194c9dc37760fd47ecfb95a46/docs/architecture/adr-034-privacy-api-and-account-overview.md); [Studio PR #886](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/886).


## PKP support and release evidence — 2026-12-10

OJS 3.5.0-4 through 3.5.0-7 are in the Stable acceptance scope. OMP remains Preview for the same four versions. E02 requires eight version-specific results and archives. The v1 receipt requires 15 manual gates, including the new `ojs-3.5.0-7` gate.

This enables the new compatibility scope without promoting OMP to Stable or approving an RC/deployed upgrade. [Current support decision](https://openmanuscript.org/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/).


## Publication rendition boundary — 2026-11-04

Publication layout is a downstream editable version, not source processing. Separate frame text is legitimate; the earlier categorical drift finding is narrowed to unbound source lineage and unproved semantic fidelity/assurance. The author may edit every part. Name and ORCID can provide visible credit; internal source revision/digest and rendition identity carry provenance without printing technical identifiers. Existing RC and review gates remain unchanged.

[Inspected source, decision and acceptance work](https://openmanuscript.org/docs/governance/studio-1.0-architecture/publication-renditions-2026-11-04/).




## Outbound security and acceptance checkpoint — 2026-11-02

Keep the working security implementation. The change needed now is explicit compatibility documentation and traceable release evidence: closed security issues are recorded as closed, while actual host acceptance and exact-candidate receipts remain separately assessed. No schema/API freeze, release promotion, database migration or manuscript editing restriction follows from this reconciliation.

**Current evidence authority:** [reviewed security/acceptance checkpoint](https://openmanuscript.org/docs/governance/studio-1.0-architecture/security-acceptance-2026-11-02/). Its dated status supersedes older claims below that #765/#774 are open or that connection-time pinning has no implementation. Historical findings remain historical; closed issues do not supply missing RC receipts.

> Historical checkpoint: **2026-11-01**. Earlier checkpoints are historical where superseded. Proposed repairs require merge/CI; real acceptance remains separate.

## Session, integration and release evidence reconciliation — 2026-11-01

Reviewable repairs: [Studio #813](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/813) · [Studio #814](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/814) · [Studio #815](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/815) · [Studio #816](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/816) · [Studio #817](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/817). During the repair, [Studio #812](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/812) merged the E02 collector. #817 reuses that existing latest-attempt/same-SHA/job/archive gate (including OMI-SPEC-320 conformance), adds candidate-only build/review and binds actual publication bytes/manual receipt; it does not introduce a competing workflow inventory.

Keep the existing editor, immutable revisions, container parser and renderers. The repair is bounded and proposed until companion merge/CI; it does not establish 1.0 readiness.

The verified highest-risk defects are the API-origin Office sandbox privilege and the global native working-file path. Use an opaque-origin sandbox and per-manuscript save bindings. An application-owned document-session manager preserves pending batches, selection and recovery through multiple opens; checkpoint-on-switch already existed, so the earlier claim of automatic pending loss on that path is corrected.

A shared synthetic container fixture exposed a subtler integrity problem: deleting previews inside historical nested sections can change the existing v1 state digest. Preserve exact historical snapshots, declare the current-document serialization profile and verify the same golden in both repositories. Do not silently rewrite digest semantics or create a large migration framework.

The extension registry receives an additive `/api/v1` facade over a shared router/service/repository; it still grants no manuscript access. Production PDF requires the isolated worker; missing host configuration fails PDF only. For 1.0 publication, bind owner acceptance to the actual prior native artifacts and hashes plus same-SHA CI/CodeQL/PKP/readiness results and manual host/device evidence. Missing evidence blocks tagging, not authoring.

No app release bump, DB migration, new OMI schema generation or OJS/OMP protocol change. ContentCodec/portable AST, secure native storage, real provider/host/device acceptance and independent interoperability remain open. ADR-004/005/006/007/014/015/016/017/018/019/020 and R01–R07 in the PR plan carry the changes. The complete 54-unit implementation roadmap remains; passing this repair does not collapse the rest of the beta-to-RC work.


> Current reconciliation: **2026-10-31**, below. Earlier checkpoints remain historical where superseded. Proposed repairs require merge and CI; local evidence is not deployment acceptance.

## Draft translation, exchange and authority checkpoint — 2026-10-31

The new Draft implementations are worth keeping, with a targeted privacy repair and small ownership extractions. No editor, store, collaboration or history rewrite is justified.

The urgent defect is private annotation disclosure in both translation HTML proofs. The repair filters output and readiness through the existing public-note predicate, retaining all private authoring data. Translation review is not disclosure authority or scientific peer review. Private notes never become an authoring lock or an unrelated public-export prerequisite.

Translation commands move behind a synchronous application session port; Zustand/auth stays in a compatibility adapter. The current extension, history operation and Tiptap path locators remain explicitly experimental until a versioned editor-independent mapping is accepted. Standard export-report lifecycle moves into an application service while renderers and sidecars remain. Complete registry, streaming and target semantic validation are still follow-up work.

Reconcile the implemented single-node collaboration authority: current membership/ACTIVE account, per-message and 15 s idle checks, five-second authorization deadline, read-only downgrade and fail-closed disconnect/reconnect. Distinguish the new validation/exchange/self-assessment/core-review artifacts from publication evidence and exact-candidate RC approval. New core Drafts and a shared bounded validator do not silently change producer versions or supply independent conformance.

T01–T04 in the PR plan provide the immediate repair; T05/T06 retain the remaining freeze/acceptance obligations. Update ADR-001/004/005/007/008/009/011/012/017/019/023 as mapped in the register. No schema/container/DB migration or manuscript-editing restriction is introduced. The Studio companion must pass CI before these proposed repairs count as merged guarantees.

## Security boundary reconciliation — 2026-10-30

The new Studio security controls through [`540f67a`](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/540f67a018b200d21c5c74d98c3fe80ada8260c6) reinforce the target architecture and should be kept. The drift is an incomplete baseline/rollout contract, not a reason to replace identity, connectors or the PDF engine.

- Admin bootstrap now requires an ACTIVE allow-listed account and explicitly verified matching OIDC/SAML email. Review older grants privately; test a second owner and trusted-IdP recovery. Missing claims must not lead to verification bypass.
- Unsafe cookie writes require approved Origin. Native bearer and exact signed PKP-launch exceptions retain downstream authentication; invalid bearer must not fall back to a cookie. Document the 403 transition for older clients.
- PDF imports have process-local admission limits (user/process: 1/2 active, 12/100 retained), retryable 429/503 errors and volatile job state. Workers receive allow-listed environment variables. These controls do not establish cluster quotas, durable recovery or OS/network isolation.
- Repair the operator guides and add HTTP/provisioning regression coverage in both CI and readiness. The coordinated changes introduce no schema/container/DB migration and impose no restriction on manuscript editing.

The largest remaining security risk is operational: worker filesystem/resource isolation (#774), actual connection-time egress protection (#765) and candidate-specific deployment acceptance. They remain mandatory RC blockers; a green unit test cannot close them. Before freeze, record precise authority, Origin exceptions and PDF error/limit contracts in ADR-012/015/016/017/019. Before RC, aggregate deployed isolation, browser/native/PKP, recovery and other existing release gates for the same commit/artifact digest. See S01–S05 in the PR plan and the [rollout runbook](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/server/security-contract-rollout.md).


**Audit baseline:** 2026-09-19; Studio `main` @ `eca2cf45762116e1c00a89b3397840ed89109511`, OMI @ `e2f421707f1154c0ed30cb7750e0689a837e9b0a`, OJS plugin @ `6c0842fc1ce6c4a1ea75f7b27660af8011be303b`, OMP plugin @ `4f7a2c0a2f29f68e3ad05ac73ca7652bc6410ac7`.

> This document is an implementation-architecture baseline for Open Manuscript Studio. It does not redefine normative OMI specifications and does not make a formal conformance claim.

## Position

The current Open Manuscript Studio codebase is a viable foundation for 1.0. A full rewrite is neither necessary nor desirable. The product already contains substantial working implementation: a rich Tiptap editor, study-level progressive mounting, immutable revision semantics, multi-format import and export, publication-build and artifact provenance, OJS/OMP review and writeback flows, account and institutional identity, cloud storage, Tauri and Android layers, and broad CI/test infrastructure.

The 1.0 problem is therefore not primarily missing functionality. The central problem is that several critical contracts are not yet aligned with the implementation that already works.

The original audit identified a 0.1/0.2 format mismatch. That specific mismatch is historical: Studio now uses OMI-SPEC-320@0.3.0 Draft with an executable vendored schema. The current source-attribution model introduces new lifecycle and export-fidelity obligations; #674 proposes targeted repairs. Stable schema/AST freeze and independent release evidence remain pending.

The recommended strategy is **controlled refactoring**:

1. establish the contract or adapter in front of the current working implementation;
2. lock existing behaviour with characterization, golden-fixture, and conformance tests;
3. migrate call sites incrementally;
4. remove the legacy path only after consumers have moved and rollback evidence exists.

## How much of the implementation should remain?

The architecture audit indicates that roughly **75–85% of the current implementation and behaviour can be retained**.

The estimate is architectural rather than a formal line-of-code measurement:

- about **45–55%** belongs in KEEP/HARDEN;
- about **25–35%** can remain behind wrappers, ownership separation, or module relocation;
- only about **5–10%** appears to require genuine replacement or removal.

Refactoring effort may still be substantial because some consumers directly parse Tiptap JSON serialized into OMI block content and some application use cases currently mutate state directly through the Zustand store.

### Explicitly preserve

The 1.0 work should preserve and harden:

- the Tiptap editor, semantic extensions, and study-based progressive mounting;
- the current linear immutable revision and revert semantics;
- the strong ZIP/container security controls already present in OMI container import;
- the DOCX importer and the JATS, HTML, DOCX, PDF, and DTP exporters as implementation assets behind common contracts;
- publication-build manifests, hashing, and provenance foundations;
- the cloud-storage provider layer and SSRF protections;
- the Tauri shell, Android distribution/update work, and platform build workflows;
- the signed-launch, scope, and PKP object-authorization logic in the OJS/OMP integrations;
- the server-side review allowlist projection and visibility serialization as the basis of anonymous review.

### Replace or isolate narrowly

The following areas should not be preserved in their audited form:

- the empty Studio schema artifact;
- native JSON open/save paths that rely on parsing and casting without exact schema/version validation;
- native bearer-token storage in `localStorage`;
- publication signatures injected into manuscript roots from local storage;
- client-controlled authority for review-confidential integration access;
- empty domain placeholder modules and demonstrably orphaned alpha workspace state;
- the concrete MIDI import routing defect in which the parser exists but `.mid` and `.midi` fail the outer extension route.

## Principal 1.0 architecture risks

### 1. Portable format and data integrity

The original OMI-SPEC-320 0.2 versus Studio 0.1 mismatch is resolved by current 0.3 Draft adoption; stable format and portable AST conformance remain blockers. Open/save/export must share one exact schema plus semantic-invariant validation path. A newer unsupported document must never be silently opened, edited, and overwritten. Unknown extension data also needs demonstrated lossless preservation.

### 2. Tiptap JSON as portable domain data

The audited `OmiBlock.content` can hold serialized Tiptap JSON or legacy text. Citations, notes, cross-references, search, proofing, clipboard, and exporters know this representation in multiple places. That turns editor-runtime representation into a file-format dependency.

The solution is **not** replacing Tiptap. The solution is freezing the required OMI-SPEC-100 portable content grammar and introducing one versioned, loss-reporting Tiptap ↔ OMI codec.

### 3. State and use-case ownership

The audited `useStudioStore.ts` mixes portable manuscript state, history, selection/focus, UI panels, persistence operations, and timers. Core use cases should be callable and testable without React or Zustand. Zustand should remain as a UI/session projection while mutations flow through an application facade.

### 4. Identity, credentials, and review security

The two Prisma schemas partially duplicate account/session/identity concepts. The identity database should be formalized as the authority for account/authentication/membership, while the main database keeps a `StudioPrincipal` projection for workflow references.

Native credentials must move to platform secure storage. Double-anonymous review must remain a server-side security boundary and must cover asset metadata, filenames, EXIF/SVG content, and provenance as well as visible text. Confidential integration and AI access must be authorized by server-issued grants, never a client boolean.

### 5. External writeback and release evidence

OJS/OMP remain authoritative for their own workflow state. A local Studio database and an external publishing system cannot be updated in one ACID transaction. Writeback therefore requires durable outbox semantics, idempotency keys, and receipts.

At the same time, a generally green CI run is not sufficient 1.0 evidence when some workflows are path-filtered. Release-candidate evidence must be aggregated on one exact commit without path filtering.

## Required work before schema/API freeze

The following items are architecture-freeze prerequisites:

1. **Freeze the portable content contract.** OMI-SPEC-100 must identify the block/inline AST, stable object and anchor semantics, and extension points required by Studio 1.0. Golden round-trip fixtures must prove the Tiptap mapping.
2. **Align OMI-SPEC-320 and Studio.** Use a released canonical schema, pinned by checksum, with generated wire types or codecs, validation on open/save/export, future-version quarantine, and unknown-extension round trip.
3. **Freeze the OMI-SPEC-330 container contract.** Derive a normative manifest/path/checksum/security profile and cross-repository golden fixtures from the already working secure container implementation.
4. **Define history and identity wire boundaries.** Internal revision-storage algorithms may evolve, but the portable/exported history boundary and the meaning of agent, contribution, and evidence data must not remain implicit.
5. **Introduce additive `/api/v1`.** Shared Zod/OpenAPI DTOs, standard errors, idempotency, and optimistic concurrency should sit in front of shared handlers. Existing routes remain compatibility facades during migration.
6. **Freeze a common Publishing System Connector contract.** OJS and OMP should share capability, launch, submission, file, review, writeback, and receipt vocabulary. Journal/monograph differences become profile extensions.
7. **Accept review and integration security boundaries.** Anonymous projection is server-side; integration execution uses server-issued scoped grants.
8. **Enforce dependency direction.** Core modules must not import React, Tiptap, Zustand, Tauri APIs, Prisma clients, or provider-specific DTOs.

## What should not be rewritten now?

The 1.0 programme should not replace Tiptap merely to obtain a cleaner conceptual model. It should not introduce a new history product or a CRDT requirement when the present immutable revision model already satisfies the current product semantics. It should not rewrite the ZIP parser, nor reimplement the DOCX/JATS/HTML/PDF/DTP processors, nor replace the OJS/OMP plugins with a generic plugin runtime.

Likewise, the entire backend route tree should not be renamed in one migration.

The following can be deferred from the stable 1.0 guarantee while preserving existing code as preview or experimental capability:

- arbitrary executable third-party plugin runtime;
- CRDT/branching collaboration;
- a dedicated SharePoint provider beyond the existing storage direction;
- stable iOS promotion until platform acceptance evidence is complete;
- stable fidelity claims for every DTP format.

## Recommended path from beta to 1.0

### Phase A — Architecture freeze

Accept or explicitly defer the ADRs, freeze stable/preview scope and compatibility policy, make OMI conformance CI mandatory, vendor the released schema, introduce shadow envelope validation and future-version quarantine, freeze content/container/API/connector candidate contracts, and enforce dependency boundaries.

This phase should not rewrite the working UI.

### Phase B — Core refactoring

Introduce the application facade and migrate create/open/save first. Narrow Zustand to UI/session projection. Put every portable-content consumer behind the codec before changing the stable writer. Place revision semantics behind a repository port. Make save atomic and recoverable. Formalize identity authority and move native tokens to secure storage.

### Phase C — Interoperability hardening

Wrap existing importers and exporters in shared contracts with diagnostics, fidelity, validation, and provenance. Separate artifact generation from delivery. Make publication profiles explicit versioned inputs. Require OJS and OMP to satisfy the same connector contract suite. Route writeback through an outbox. Make review projection and integration grants release-gated security behaviour.

### Phase D — Platform hardening

Implement common file, secure-storage, authentication, updater, font, and share ports across declared platforms. Use evidence to determine which platforms are stable versus preview. Add 10k, 120k, and 500k-word synthetic performance tests, bundle budgets, and accessibility journeys.

### Phase E — Release Candidate

One exact-commit RC aggregator runs format, data-integrity, import, publication, review, connector, identity/API, platform, security, accessibility, performance, and recovery gates without path filters. Private real-document acceptance remains local; only content-free results and synthetic minimal reproducers enter Git or CI.

### Phase F — 1.0

Promote the proven RC commit to `1.0.0` without functional change. Any code change after the RC evidence set requires a new RC. From 1.0 onward, file-format, API, and connector compatibility can change only under the published compatibility policy.

## Final recommendation

The highest-value work before 1.0 is not another wave of features. It is closing the format/content boundary, application-state ownership, security authority, and exact-RC evidence model.

The valuable implementation already exists. By adding explicit contracts around it, proving current behaviour, migrating incrementally, and deleting only obsolete paths after evidence exists, Studio can move from beta to a maintainable 1.0 without a disruptive rewrite.

## Website publication supplement — 2026-09-23

Supporting journals and presses without OJS/OMP is part of the 1.0 direction, not a weakening of scholarly editing. Studio-native review can supply a completed scientific round plus a separate editor acceptance bound to the exact revision/state digest. Website connectors only deliver artifacts; external publishing systems retain their own workflow authority.

Public-interest and popular-science publishing may proceed without review, with explicit disclosure. The language-independent seal is `OMI · PEER REVIEW · VERIFIED` or `NOT VERIFIED`, accompanied by localized explanation. It reports recorded workflow evidence, not scientific quality or truth; confidential reviewer data stays private.

Keep the current HTML renderer, publication build and connector foundations. Before freeze, settle the assurance contract and native-vs-external authority (ADR-021). Harden implementation under C15, with website delivery **Preview** until real database/receiver, recovery, privacy and accessibility tests pass. False assurance, reviewer leakage and missing required disclosure remain mandatory release blockers. Public verification portals, expanded review taxonomies and new workflow dashboards are not prerequisites for base 1.0.

## 2026-10-09 update

The Studio's OMI-SPEC-320@0.2.0 runtime validator, vendored Draft schema and
round-trip fixture now provide stronger implementation evidence than the
original audit baseline. They do not freeze the format as stable or close the
remaining future-version and independent-conformance gates.

The most urgent newly observed boundary was the research module insertion UI:
it could flatten locally saved module records, including sensitive interview
material, straight into portable manuscript content. [Studio PR #630](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/630)
contains that transfer while retaining section insertion. Keep discipline
workspaces separate from OMI and follow with versioned project storage and an
explicit, source-attributed and previewed contribution flow. These are targeted changes; the editor,
module calculators, and publication pipeline do not need a rewrite.

**External object source policy (ADR-023).** File and clipboard visual objects
now have a proposed per-object source confirmation gate in Studio PR #632,
with automatic filename/part prefill. The current module excerpt PR #631
requires a selected excerpt and visible source. This is partial coverage:
DOCX/PDF, PKP intake, reference-manager and other paths remain tracked in
[Studio issue #633](https://github.com/open-manuscript-initiative/open-manuscript-studio/issues/633).
Do not claim universal enforcement: structured derivation linkage now exists under OMI-SPEC-225, but it is distinct from a citation occurrence and still needs lifecycle/export/privacy coverage.

**Source attribution rollout.** Studio PRs [#634](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/634), [#635](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/635), [#636](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/636) and [#637](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/637) extend the earlier visual/module source gate. The rule is implemented by ingress owner, preserving PKP review anonymity and canonical OMI open behavior. The source is presently visible text or the bibliography record itself; semantic object linkage and renderer conformance remain open in [#633](https://github.com/open-manuscript-initiative/open-manuscript-studio/issues/633).

## 2026-10-10 drift checkpoint

Current Studio main exposes four notable 1.0 gaps: an IDML hidden annotation
projection leak, a DOCX source-font hint carried by transitional Tiptap JSON,
native server selection coupled to Tauri/localStorage, and main container
images labeled `latest` without the complete RC gate. Proposed, independent
repairs are [#654](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/654),
[#657](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/657),
[#656](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/656), and
[#655](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/655).
They are open proposals until merged and verified. Preserve the working DOCX
font fidelity path during codec migration; block any public artifact that leaks
hidden provenance. A merged beta image change is still not an RC approval:
portable AST round trips, native secure storage and exact-commit release
aggregation remain mandatory before the 1.0 freeze.

## 2026-10-11 merged-state reconciliation and remaining gates

Studio main now includes #654–#657: the previous IDML leak, readiness path filtering, native server-selection placement and uncharacterized source-font decoding have targeted repairs. Keep these tested implementations.

The next verified risk is cross-format annotation disclosure. #662 proposes a shared public manuscript projection for eight formats, with synthetic fixtures retaining public notes and excluding private bodies/anchors without modifying the source document. It remains subject to CI and merge. EPUB note-body fidelity and PDF binary/editorial acceptance are explicitly separate.

The remaining pre-RC work is still substantial: native secure storage and origin-scoped cache/account ownership, versioned ContentCodec/portable AST decisions and E02 exact-commit artifact/evidence aggregation. The merged containment work improves the beta but does not establish a stable schema/API freeze or 1.0 readiness. No full rewrite is justified by these findings.

## 2026-10-12 current implementation checkpoint

This checkpoint supersedes earlier dated **implementation-state** descriptions; it does not retrospectively change their audit evidence or declare architecture freeze. Studio main was verified at `6242dbae4e6e7be3f9bff9470f64647554f363d8`; OMI at `bc932272d0cbe18b8e45f758fbdb0d6076344bbf`.

- Studio now writes/validates OMI-SPEC-320@0.3.0 **Draft** with `schema` and `omi.version`, and retains the separately versioned container/history layers. Do not add a redundant schemaVersion field or promise pre-stable 0.2 migration. Stable compatibility obligations still begin with the first frozen stable generation.
- OMI-SPEC-225@0.1.0 defines `sourceAttributions`: independently identified `prov:wasDerivedFrom` links to bibliographic records with explicit machine-inferred / author-declared / author-confirmed status. These are distinct from citation occurrences, technical import provenance, rights and authorship evidence. The model exists; universal ingress/export coverage does not.
- [Studio PR #674](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/674) proposes atomic source-relationship cleanup on block-subtree deletion, retaining unrelated relationships, bibliography records and prior revision snapshots. It also proposes explicit HTML/JATS `source-attribution-not-preserved` warnings. Until merged and verified, these are repairs under review, not main guarantees. The warnings disclose loss; they do not establish a lossless mapping or generate a citation/licence claim.
- Mandatory regression evidence for this repair is actual insertion → checkpoint → subtree deletion → checkpoint → OMI save/reopen → historical revert, plus HTML/JATS per-relationship loss diagnostics and non-mutation. Fixtures must be synthetic/public. Broader deletion/merge paths, additional exporters, anonymous projection and OMI-container source-graph round trips remain separately assessed gates.
- Preserve the working editor, snapshot history and renderers. Portable AST/ContentCodec, immutable schema provenance, unknown-field/future-version handling, secure native storage and exact-commit RC evidence remain prerequisites; 0.3 adoption is not 1.0 readiness.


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


## External integration stabilization — 2026-10-18

Keep the functioning EuroOffice embedding, Transkribus client, model picker, source attribution and OMI editor. The required changes are bounded: safe callback persistence, validated streamed DOCX reception, v1 adapters/shared transport and a durable paid-execution intent. Ordinary DOCX remains outside OMI; no format rewrite is needed.

Force saves must not be invalidated after the first save. They become recoverable snapshots; final close commits the canonical revision with a precondition and prior-head backup. A late callback cannot replace newer canonical content. Owners can download recovery snapshots without implicitly restoring them.

Recognition submissions persist the exact image digest/model/connection/grant and request identity before spending credits. Accepted retries return the existing job; ambiguous submissions stay unknown and are not automatically reissued. This reduces duplicate spending but cannot guarantee exactly-once billing at an external provider. Confidential review export is not authorized by this uploaded-image capability.

Before deployment, drain existing EuroOffice sessions, back up the database and apply the additive migration; old unbound sessions must reopen. Merge requires synthetic regression and PostgreSQL migration/concurrency evidence. Real-provider and native-device acceptance remains necessary before Stable promotion. ADR-024/025 record these boundaries. This checkpoint describes proposed repairs pending merge/CI, not a completed release freeze.


## 2026-10-21 — Federated discovery repair checkpoint (ADR-026)

The new server directory is an operational discovery authority, separate from account, manuscript, review and publication authorities. DNS proves domain control only. Heartbeat `online` denotes a recent authenticated heartbeat, not service health, compatibility, capacity or trustworthiness. Browser selection opens the chosen origin; native selection retains the existing origin/token boundary. Discovery never proxies application traffic or transfers accounts/documents automatically.

The repair introduces `/api/v1/server-registry`; the old `/api/server-registry` is a shared-handler facade. The route delegates to application service, repository and GitHub audit adapters. Registration needs a private claimant capability distinct from public DNS data, expires in 24 hours, and uses database CAS for PENDING → VERIFYING → ACTIVE. Unknown audit outcomes stay quarantined without automatic issue resubmission. ACTIVE credentials survive the additive migration; old PENDING entries must re-register. Rotation/revocation/heartbeat updates compare current state and token atomically.

This is a proposed repair checkpoint, not a completed 1.0 freeze. Mandatory evidence includes synthetic negative/dual-mount tests, actual PostgreSQL migration/concurrency/lifecycle tests, plus controlled external DNS/GitHub acceptance and operational recovery. Deploy migration → API → clients/CLI/website; keep discovery Preview until acceptance evidence exists. Origin-scoped account/cache ownership and native SecureStorage remain separate open work.


## 2026-10-22 — Document import origin clarification (ADR-023)

This checkpoint supersedes the requirement to anchor whole-manuscript own-work declarations to imported content. OMI-SPEC-225@0.2.0 permits own-work imports without bibliographic attribution. An explicit own-work choice for DOCX, ODT or PDF stores the version-1 `https://openmanuscript.org/extensions/manuscript-import-origin/1` document extension: `sourceFormat`, `importedAt`, and `assertion: author-declared:self-authored-outside-omi`. It is self-attestation, separate from a citation and verified authorship. No filename, path, URL, account identity, section ID, block ID or anchor is stored. Other import paths retain their existing per-object policy.

Every document part remains editable, replaceable, movable and deletable. The declaration is document metadata and creates no content relationship; replacing all imported content does not produce dangling anchors. It records a historical import declaration, not authorship of later edits. Working OMI, history snapshots and core-snapshot interchange preserve it via the existing namespaced extension contract, without a schema-version change. Public publication projections omit the extension without mutating the working document; anonymous server review projections remain allow-listed and exclude it.

Validation for the repair: DOCX/ODT/PDF own-work intake, deletion/replacement of imported content and titles, save/reopen, history-free core-snapshot round-trip, revision snapshot retention, public export omission and anonymous review filtering. Keep the existing editor, import parsers and revision engine. No database migration or legacy-marker conversion is required. Deployment status remains proposed until the coordinated Studio repair is merged and CI passes.

## 2026-10-25 — Publisher profile import repair (ADR-009)

External file, URL and catalog profiles must pass a shared nested contract validator before activation. Validate required rule groups, enums, finite bounded layout values, citation style identifiers, protection shape, attached style structure and JSON complexity; reject prototype keys. Invalid input must not enter storage or change the active profile. The import boundary records SHA-256 over the exact received bytes for all three paths; catalog imports additionally compare the independently supplied catalog digest. A digest identifies content, not publisher identity. Imported protection metadata remains an unverified read-only declaration, never an authorization credential.

Generic scholarly and humanities profiles with independent note/bibliography defaults advance to 0.2.0. Retain explicit 0.1.0 definitions; resolve known versions exactly and reject unavailable versions instead of silently selecting newer behavior. Existing publication-build manifests already hash the resolved profile; retain that digest independently from local download provenance. Changes to render-affecting profile defaults require a new profile version. No application release bump or OMI-schema migration is needed for this repair.

Release evidence: negative nested-input fixtures, checksum mismatch and malformed UTF-8 rejection, deterministic byte hashes, old/new profile resolution, existing publication-build and renderer regression suites. The validator remains an application contract for the alpha profile model, not a newly frozen normative OMI schema. Further limits for streamed network reads and independently authenticated publisher signatures remain hardening work; checksum comparison alone does not establish trust. This checkpoint is proposed until the coordinated Studio PR is merged and CI passes.
