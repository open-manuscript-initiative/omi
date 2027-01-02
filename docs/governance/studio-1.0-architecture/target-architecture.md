---
title: Open Manuscript Studio 1.0 — Target Architecture
sidebar_label: Target Architecture
description: Proposed target architecture for stabilizing the working Open Manuscript Studio implementation into a maintainable 1.0 release.
---

# Open Manuscript Studio 1.0 Target Architecture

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

## LaTeX note compatibility, exchange review and candidate evidence — 2026-12-27

**ADR-001/004/005/006/008 — persisted Preview fields.** [Studio #1644](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9a130aec4c4c619aa8949dc21c180ce33b7bedd9), [#1645](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f890ed5653182b758ed1749610701e8f534280e3), [#1650](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/de3a741b62b933740797c6422c70428bd13e9725) introduce explicit and nested footnote numbering, note math/citation bindings, bibliography ownership and grouped references. Add an experimental [compatibility profile 2](https://openmanuscript.org/schemas/studio-latex-authoring-2.schema.json) while retaining profile 1 byte-for-byte. The Draft 0.3 annotation admits a nonnegative literal `noteExplicitNumber` (maximum 2147483647), mutually exclusive with the existing custom mark. Validate known fields in current and retained states, including rich note content; retain missing and stale references for manual correction. Nested notes belong to their enclosing annotation. Source intent is descriptive, not an identity claim or a second canonical AST. Authors retain full editing authority; validation does not require resolving every source binding.

**ADR-006/008/009 — exchange preflight.** The application exchange session owns the LaTeX coverage check and consent against the exact captured source sections. Destination-specific warnings apply to the known destination; an unspecified destination includes all relevant warnings. The UI presents findings and asks whether to proceed; stale snapshots or declined consent cancel that preparation. Generic export receipts retain warning codes and outcomes without private filenames or TeX fragments. No implicit compilation, publication authority transfer or new release gate.

**ADR-019/043 — evidence.** [RC15](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d4ede032105c1d35ba26713f304e474b64576296) has ordinary release evidence, but its [Readiness run](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52001377870) skipped strict readiness. Full exact-candidate E02 acceptance and manual Go/No-Go are not verified; distribution availability and the optional real Docker smoke are separate evidence. Keep the existing required seven workflow runs and 15 manual gates. Do not assign a later main revision's evidence to RC15. No core/container version bump, database migration, API-v1 or PKP connector change.

## Linked LaTeX authoring and private archive boundary — 2026-12-26

**ADR-001/004/005/006/008 — Preview authoring, not a second document authority.** [Studio #1638](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0aef9cbc1fae93fd70dcb9f488f0069f495dc5db), [#1639](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f25a5d6d422236996760287cb8be0c6fe99e0824), [#1642](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0be24cff6e83b342656db00f180a791edd20b57c) add linked LaTeX block editing, static macro interpretation, native footnotes, multi-file sources, checked writeback and attached binaries including PDF figures. The current opaque editor encoding retains source text in publication-hidden code blocks, JSON-string `omiLatexMap` (versions 1 and 2) and `omiLatexAssets` (original/replacement bytes, digests), and the `omiInlineMath` mark. Publish the separate experimental compatibility profile 1 ([schema](https://openmanuscript.org/schemas/studio-latex-authoring-1.schema.json), [synthetic example](https://openmanuscript.org/examples/studio-latex-authoring/1.json)); it describes decoded known fields, not the canonical OMI AST. Shape and size checks cover current and retained revisions. Stale or missing bindings do not invalidate authoring; only checked replay against the current source permits automatic writeback. Preserve unknown future map versions opaquely within the envelope budget and do not interpret them. Source paths are virtual, and size, hash, collision and reference checks apply before readback/export. The author can continue editing all manuscript content and source; failed regeneration is a diagnostic, not an editing lock. Loss reporting, canonical ContentCodec conversion, interoperable asset storage and independent round-trip evidence remain open. No OMI-SPEC-320, core/container version or database migration.

**ADR-006/008/009/017/042 — private delivery.** The opt-in `% OMI-ARCHIVE/1` `.omi.tex` wrapper embeds the entire unencrypted native OMI ZIP after the visible source, with separate SHA-256 bindings and exact byte length. It is a private recovery artifact, not a publication format, a new authoritative container, or a compiler input. Recover unchanged archives only through validated native import; source edits require review against the matching current snapshot. Use a `PRIVATE-` filename and explicit warning for full backup and original/updated linked source exports; metadata and unpublished attachments stay out of public projections even when a code block is made visible. Reject private wrapper markers/content and `.omi.tex` in generic source transfer or local compiler/LSP input, including a renamed archive; standard `.omi` backup retains the existing private-only GitHub policy. Ordinary LaTeX source and the visible-figure package remain separate; check fidelity before publication.

**ADR-016/017/019/043 — local adapter extension.** [Studio #1634](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43ec723089beb009dffff6bf5c9f317bfdfcab1) / [#1636](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ecd35173323641c33ee6c10f1e7412bc5fb6ef0a) add explicit import-request traces across 19 modes. The paired image also offers explicit pdfLaTeX, XeLaTeX and LuaLaTeX builds and selected macro observations. The same image ID, origin, session key, fresh non-root networkless container, quotas and no host mounts apply; LuaLaTeX can execute Lua inside the guest, so shell-escape disabled is not a sandbox substitute. Use fixed engines only. Retain the 6 MiB request, 256 files, 256 KiB/source, 4 MiB total source, 30 s run/observation and 45 s analysis/build; only the `latex` action admits up to 9 MiB response including at most 6 MiB PDF and 10,000 source locations, and up to 32 selected attachments / 3 MiB. Other responses remain 512 KiB. Measurements are advisory snapshots and require reviewed acceptance; compilation is opt-in. The local PDF is a preview, not the pinned publication build, PDF/X evidence or a PKP transfer authority. No API-v1, identity/review or connector change.

Keep the private editor compatibility adapter separate from the published AST and publication renderer.

## Paired local toolchain, runtime identity and release evidence — 2026-12-25

**ADR-043/016/017/019 — optional local adapter.** [Studio #1628](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5aa718e9b30855df33336cf99ffb681bceceffaa) and [Studio #1629](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c30bca50e0084eb46a016b443e1d52cb66a991f8) add 13 opt-in native language modes to the six existing pinned browser WASI modes. [Studio #1630](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b5a4b49bb262f9a9aca0b12c5b9029d82e0fb087) adds bounded local project language servers, exact source-only `types` pins in `omi.lock.json`, and explicit instrumented type observations in seven modes. [Studio #1631](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/310be95ac8685da2f08a7a293d647b551be30abd) adds selected-source references and reviewed, single-undo semantic rename; [Studio #1632](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/59c7f6714328f6bef56911bf5d6dc451ba64aeac) adds local function help, formatting and bounded quick fixes/import proposals across 19 modes. Keep these capabilities Preview. The local adapter is not a SPEC-311 server runtime, generic plugin registry or new authority over manuscript state.

Pair through an exact origin and session-only bearer key at the fixed IPv4 loopback endpoint. Probe sends no source. Only explicit run/analysis requests may expose the active draft and checked sibling buffers, bounded at 256 files, 256 KiB each, 4 MiB total, and 6 MiB request / 512 KiB response. Each job uses a fresh Linux container on a local Docker socket; no network, host mounts, ambient credentials or package installation; read-only root, non-root UID, dropped capabilities, temporary scratch, 2 CPUs, 1 GiB memory, 128 processes, two concurrent jobs, 30 s run/observation and 45 s analysis. Completion, formatting and opening a document must never start execution. Static analysis and sampled types are advisory; samples stay in editor memory, and rename/edit proposals require reviewed application against the same snapshot. Exact type pins select only supplied source copies; no package resolution over the network. The author retains editing and review authority.

**Runtime provenance — companion repair proposed.** A mutable local tag cannot identify the runtime behind a persisted scientific result. [Studio #1633](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1633) ([proposed commit](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/3baf232c63e7a0766e226e94de7e851f8ee1f39e)) resolves the fixed tag to the local Docker configuration image ID on first use, pins that exact ID for the bridge session and launches by ID with no pull or fallback. Only a source-free probe may establish the paired identity; the client checks later replies against it. Persist the host-derived ID in the existing bounded `runtime` string for linked visual results, without a profile/schema change. Legacy tag-only records remain readable/editable but outdated; the image ID is local identification, not a signature, registry digest, proof of trust, or reproducible-build certification. Rebuilding requires restarting the bridge and pairing again.

**ADR-019 — evidence.** The mandatory aggregate `Build` still depends on `Compile and test Studio` and the existing seven other jobs; [Studio #1630](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b5a4b49bb262f9a9aca0b12c5b9029d82e0fb087) adds Java 17/.NET 10 setup and the project LSP stdio tests to the compile job. Those tests are required as part of Build; the separate real Docker smoke exercises the actual 13-mode container and seven observations and remains operator/development evidence. Do not equate stdio/mock results with target-device Docker/browser-webview isolation, or make a failed/missing required run advisory. Exact-candidate CI, real Docker and native/browser pairing acceptance remain separate. No OMI core/container version, database migration, API-v1, identity/review authority or PKP connector modification.

**ADR-042 — read-only GitHub history.** [Studio #1628](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5aa718e9b30855df33336cf99ffb681bceceffaa) adds repository/path/head line history and branch-distance reads against the fixed GitHub API using the user's existing transient credential. No source draft is sent for history and the response grants no edit, transfer or identity authority.

## Private review-source exchange and independent publication diagnostics — 2026-12-24

**ADR-008/009/022/036 — separate private artifacts.** [Studio #1621](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e41acaa468a739c4f8835bbe1af8d3a658113622) and [Studio #1626](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/bfc24f70d58cdedc834431e46c689dd80436f7cb) add explicit, independently saved `PRIVATE-current-source.json` (exact UTF-8 bytes of the current review source, up to 8 MiB) and `PRIVATE-source-fingerprint.json` (`omi-private-source-fingerprint` 0.1.0; canonical JSON format/version, UTF-8 byte count and SHA-256; at most 256 bytes). Neither action requires selection, preview or approval. Rebuild the bound source from the current workspace, warn before saving and guard currentness/authority through native destination selection. The unencrypted complete snapshot may contain omitted notes, original imports, other project resources or private result cells; keep it separate from public output, repositories and CI. The fingerprint contains no content or identity but can link copies of a private source. A fingerprint derived from historical evidence cannot establish freshness. No automatic transfer or durable project-resource promotion. For code runs, preserve the recorded envelope timestamp only when rebuilding the same bound result; a fresh envelope may change the digest even for equal cells.

**ADR-019/021/022/036 — independent observations and human authority.** [OMI #431](https://github.com/open-manuscript-initiative/omi/commit/dda455ac4b458da4d972cd87f81e1d40eab3ec9d), [OMI #432](https://github.com/open-manuscript-initiative/omi/commit/f3ff265f1bb2b0b19d99a3376944e1c71d2fd65b), [OMI #433](https://github.com/open-manuscript-initiative/omi/commit/25156081c2d2fd2ee85f19b76637d0a3b82a457d), [OMI #434](https://github.com/open-manuscript-initiative/omi/commit/740ce88335ac8112f773bab5b6bc93cb14d5099d) distinguish historical output/evidence verification, `--check-current` against separately supplied exact current source, `--check-fingerprint` against the verified pair and a separate fingerprint, and `--check-source-fingerprint` for source-only matching (no publication checked). `--source-impact` compares the recorded projection with a separately supplied source: [Studio #1624](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/83c04321c6578cf9cdb121b08c056bdc8e86bd0c) / [OMI #435](https://github.com/open-manuscript-initiative/omi/commit/acb524b3f5eba7b0182c09f364a7f0290e494726) for graph/metadata, [Studio #1625](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5612cca0bab75bd4ff564954d28fc269b2b84a46) / [OMI #436](https://github.com/open-manuscript-initiative/omi/commit/8f0c7c93096c6fb3723291213bf37cd03abe0a1f) for result matrices/charts; [Studio #1627](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/92eeef8ddafd6ec5cff397026ddac510c88e465b) / [OMI #439](https://github.com/open-manuscript-initiative/omi/commit/6abb472bf2be7408a66bdd999103fca43bbe4b49) additionally distinguishes equal selected tuple multisets in a different order, preserving duplicate counts, types and exact numeric tokens. Diagnostics report positions/counts and classifications, never private values; order may affect rendering. Even a change outside selection invalidates the previous source binding. Exact agreement permits only a new editable selection ([Studio #1620](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6548b089f33e8c806d523d24c43de899c6c0934f)); graph node/edge label opt-ins are cleared, there is no restored approval, preview or import into live workspace. Mismatches remain mismatches, including formatting changes. The independent reviewer neither executes code nor verifies origin, live freshness, consent, publication authority or provider state; it never grants approval. The review owner must review and approve the new exact source/decision/output before public delivery.

**ADR-019/021 — scoped evidence, not release promotion.** The [Studio main exchange job](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/51470316868/job/159057648439) passed 63 synthetic checks against OMI `c2f4d5c8263b6922d1434e56307a0b4050176b90`; its distinct row-order-v1 comparison was skipped because that reference did not contain the fixture. The [OMI reciprocal job](https://github.com/open-manuscript-initiative/omi/actions/runs/51510046102/job/159189011956) passed its producer/pair/reader cases against the newer OMI revision but did not yet exercise the Studio row-order comparison. The reciprocal OMI workflow now byte-compares `row-order-v1.json` and explicitly runs Studio's publication suite with `OMI_COMPARE_ROW_ORDER=1` against the adjacent OMI checkout. Require actual success on the same recorded revision pair; skipped/missing evidence is not a pass. The 63-check report count and row-order-v1 observation remain separate; this is bounded synthetic SPEC-350/360 evidence, not a production or independent provider assessment, a public hosting grant, Stable promotion or a change to the mandatory E02 release gate.

No change to the OMI core/container or research-project envelope version, Tiptap boundary, application-state ownership, API-v1, identity/review authority, database, PKP connector contracts or mandatory E02 release gates. The public projection remains experimental; public hosting, access control, revocation and independent provider/physical platform acceptance remain open.

## Public result diagnostics, project rescue and platform/compute evidence — 2026-12-23

**ADR-008/009/019/021/022/036 — reviewed public result projections.** [Studio #1605](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/54a77b1c7549d5937ae2bd68a6f98365bf42189e), [Studio #1606](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e44ae26ac8594aebcfb427daed8d7e5809f56924), [OMI #425](https://github.com/open-manuscript-initiative/omi/commit/030252b4198ea630ca09c0a2314e133d591c88eb) extend experimental `omi-public-project-resource` 0.1.0 to selected code-run tables/charts and applied, stored manuscript results (`org.example.result-chart`, schema version `1`, `result-chart` projection, existing `result-table` selection). Preserve manual manuscript edits; keep full source/run/link/dependency and omitted rows in separate private evidence, verify the current source and delivery authority even after a native dialog, never execute code during verification. The independent CLI checks the recorded source/decision/output, not the live source or authorization. Older experimental readers may reject the new kind. [Studio #1607](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/921973edb82098148862ce63d223d8919042e9d8) restores only a fresh editable selection on an exact match; [Studio #1610](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e9f70f0e509b123ad73b40729f550c67d45aa7ac) searches/pages only the public preview and [Studio #1612](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c0d0aca0cdbbe689b1d9ee3453e3653a44de4430) bounds explicit row selection to 500, with new review after change/undo. No hosting or searchable public index, no durable project-resource promotion. [Studio #1609](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ca487e410b45b36c90a69cbe13f0212570950d7) / [OMI #426](https://github.com/open-manuscript-initiative/omi/commit/58cd738fff9bb282182ee517b89958560b71da4b) exposed disagreement on insertion/deletion and numeric token fidelity. The paired correction ([Studio #1617](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1617) and the companion independent reviewer correction) uses common-key ranks, exact numeric lexemes, typed keys, compatible chart type and column metadata, rejects blank/duplicate keys, emits positions only (Studio one-based, CLI zero-based). Comparison never grants approval or restores consent; byte mismatch remains a mismatch even for formatting.

**ADR-006/013/036 — separate rescue copy.** [Studio #1613](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/138a5e103be1d095f6cb87744b72f79a0eea819e) / [Studio #1615](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/68a67fcc9760fdd3bb0de1f240dbf58e7ab3e537) offer a browser download and a dedicated Windows/Linux/macOS native new-copy command when a separate backup exactly matches receipt size/SHA-256 and parses as a canonical project. Native command checks transport bytes before the OS dialog, stages/readbacks, atomically publishes an unused `.omi-project.json` name with no overwrite or direct-write fallback. The selected linked file, binding, project identity and pending review stay untouched; explicit reopen/recheck is required. A receipt is observed bytes only, not freshness or durability; directory/location warnings and unsupported filesystems are separate. Android/iOS remain read-only for this rescue path; native picker, provider and physical-device acceptance remain separate.

**ADR-016/019, D05 — iOS evidence split.** [Studio #1614](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0c62b6b276891d1bc95753cabd7f529b0e621162) replaces per-PR macOS simulator builds with Linux Playwright WebKit emulated phone/tablet portrait and landscape smoke on PR/main, failing the workflow on assertion failure; scheduled/manual native Apple Silicon simulator build remains, and exact-commit native build precedes signed IPA in the manual release workflow. Browser emulation is not native WKWebView, real touch/file-provider, signing or device acceptance; native build does not boot a simulator. Branch protection was not changed by this PR; if the old job was required, an administrator must update the required check to the new WebKit check after verification. The seven E02 workflow classes and exact-SHA/latest-attempt policy remain unchanged.

**ADR-039/019 — Open Compute.** [Studio #1616](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/dd173b01d66d6cfe39ae6f422850abfd2a00ec16) implements the negotiated paired workstation PDF strict canonical two-string UTF-8 envelope, rejects duplicate/extra members, BOM, trailing bytes and decoded HTML over the ceiling before execution, budgets temporary parsing memory and returns `COMPUTE_ENVELOPE_INVALID` for invalid bound requests. Legacy unbound request contract remains. Studio discovery/receipt/coordination readers tokenize bounded flat scalar records and reject decoded duplicates, invalid UTF-8/BOM, nonintegral/unsafe numbers before contacting/accepting a provider as applicable. REQ-OCI-032–033 implementation evidence is scoped to these paths; provider launchers, other environments, independent protocol interoperability, resource/isolation/cleanup and full SPEC-311 Draft 0.1.0 conformance remain separately assessed. No change in authority, direct payloads or fallback policy.

No OMI core/container or research-project envelope version, Tiptap boundary, application-state ownership, API-v1, database migration, PKP connector contract, mandatory E02 gate or Stable promotion follows from this checkpoint.

## Linked research review and publication projections — 2026-12-22

**ADR-036/005/006/008/013 — linked graph review.** [Studio graph review](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/32a30d18417408a3cac2c57ccf9b9ddb329cbd90), [checkpoint](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/184e2fabcd19e827056f54133e0b6e4225ae5de5), [autosave](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7e19e75b50d5bcc076a148707b4409e2f16fd052) and [readback](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f87112317400b19bef849db7e5939ff01214552f) implement a bounded SPEC-360 Draft 0.3.0 slice. The configured selected file holds project authority; a project-ID-scoped local cache and a separately retained verified common ancestor support explicit three-way graph review. Merge only a complete validated proposal after explicit application, preserve both candidates on conflict, and recheck actual file bytes before writing. Without a verified base or when identity/peer resources are incompatible, use explicit whole-copy resolution. The browser/native OS-file adapter has no atomic provider CAS. [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) proposes canonical-only, duplicate-member and unsafe-number rejection at the linked read/write boundary, explicit disconnect recovery and preservation of the ordinary legacy import workflow.

Private experimental `omi-graph-review-checkpoint` 0.1.0 (immutable [checkpoint schema](https://github.com/open-manuscript-initiative/omi/blob/6755afe3e3d05e7460464925f5f95f7222405a6c/static/schemas/graph-review-checkpoint-0.1.schema.json)) holds fingerprints, choices and undo/redo, not project contents, paths, credentials or identity authority. Limit 4,096 conflicts, 1,024 retained actions and 512 KiB. Device IndexedDB autosave is scoped to account/workspace, panel, exact comparison and mode; use revision-checked writes, seven-day expiry with cleanup on eligible review, explicit resume/delete and no automatic replay. Exported full earlier remote copies are separate private files. A separate linked-project-readback 0.1.0 receipt establishes actual selected-file bytes, size and digest after writing; cache, read-only open and imported receipts do not mint it. It is not provider durability or authority.

**ADR-008/009/017/019/021/022/036 — reviewed public export.** [Studio #1601](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1729138333566a06146d439180ebd09cf0796353) implements [OMI #421](https://github.com/open-manuscript-initiative/omi/commit/996ffffa4cfd13101a9afa6a508d2f2f12ae63d0) and [OMI #422](https://github.com/open-manuscript-initiative/omi/commit/ff4a8cd2c453963557ce81a54cdeb7e7d1fcff8f): experimental metadata and graph/result-table profiles 0.1.0. Default deny; select metadata fields, records/labels and edges with selected endpoints, or rows/columns. Exact source, selection and artifact bytes bind an explicit local approval, invalidated on change. Export a separate public JSON only, exclude private source/IDs and unselected fields by default. Private review evidence contains the exact source and decision and is saved separately after warning; never publish it. The mechanics result-table resource is temporary, not a registered durable resource. [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) aligns resource identity limits with the reference reviewer. A local review is not an identity signature, anonymization, disclosure authority or remote publication receipt. The source remains private; hosting, searchable bundle/index, access controls, updates and withdrawal stay open. Author editing and other exchange operations remain independent.

**Informative SPEC-360 implementation scope.** The published [Draft 0.3.0 source](https://github.com/open-manuscript-initiative/omi/blob/85ef9d38f1b4ff39a92ae48db11dfb00e7706ca8/docs/specifications/research-project-model.md) remains byte-identical so that the existing source-bound assessments stay reproducible. This checkpoint supplements its implementation notes. The [reference graph review](https://github.com/open-manuscript-initiative/omi/tree/6755afe3e3d05e7460464925f5f95f7222405a6c/tests/project-graph) covers parts of REQ-PRJ-010/011/014/015/019/025–027 only. Checkpoint import requires the same three snapshots and source mode; only explicitly chosen unchanged answers can transfer to a refreshed comparison. Readback receipts can be checked against an independently retained copy without restoring it. Linked-file exchange supports parsed JSON semantics, not arbitrary original number lexemes or formatting. In the [publication reference profiles](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-publication), graph output uses projection-local IDs and table output preserves selected numeric tokens within the supported subset. Independent comparison requires the exact private source, review decision and public output bytes. This covers parts of REQ-PRJ-021/022/025; it does not establish scientific validity, anonymization or general conformance.

**Status and evidence.** The source implementation is merged; the linked-file and identifier hardening is proposed in [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604). Existing core/manuscript/container/envelope versions, API-v1, PKP capability and mandatory E02 gates are unchanged. Independent producer/consumer, browser/native and real provider acceptance remain separately scoped. The [SPEC observation workflow](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/204fe28b3c59f4ec3306cb6a3c2e4cfcea6d4ea1) reports advisory, source-pinned suite results, not release authorization.

## Mechanics compatibility, project operations and Open Compute — 2026-12-21

**Research projects (ADR-008/022/036).** [Studio #1590](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c10baa761c27b2e071c4d84434080a1c42ae47e4) proposes the module-specific version boundary required by #1588: classic case version 1 and resource schema `1` remain interoperable; strength kinds profile, plane, shaft, thermal and plastic use case version 2 and resource schema `2`. Mixed workspaces use v2; known mislabeled v1 strength data migrate with original cached bytes retained. No silent downgrade, new core or envelope version. Reject unsupported input with recoverable original bytes. For [SPEC-360 Draft 0.3.0](https://github.com/open-manuscript-initiative/omi/commit/4a648541679354b0a5a2eee377b8dc7cd20a1f44) REQ-PRJ-025–027 capture project ID, resource ID, type, media and version, verify the same target at execution, preserve opaque resources and all unrelated metadata, and persist the validated package before activating a selection. Schema migration is separate from payload editing. Account/workspace selects a local cache; manuscript insertion remains explicit and reviewed.

**Compute (ADR-039/017/019/043).** [SPEC-311 Draft 0.1.0](https://github.com/open-manuscript-initiative/omi/commit/33f5855637a1f5e546b092d088298b3538dabd2d) supersedes the earlier Reserved/Exploratory lifecycle; 39 requirement groups specify the three experimental delegated PDF profiles. Retain the distinct local workbench, direct data and credential path, non-confidential input restriction, current authority and exact approval, bounded original-job recovery, result identity, cleanup and no automatic fallback. Local scientific execution is outside these profiles; new operations require versioned negotiation. Closed-request/UTF-8 and duplicate-member checks (REQ-OCI-032–033) are still incomplete across the pinned provider/client parsers. Reference evidence does not establish operational isolation or production promotion.

**Evidence.** [SPEC-350 Draft 0.3.0](https://github.com/open-manuscript-initiative/omi/commit/4a648541679354b0a5a2eee377b8dc7cd20a1f44) REQ-CON-039–041 separates module, resource version, operation, role, environment and placement by build. [Isolated Nextcloud restart](https://github.com/open-manuscript-initiative/omi/commit/26a6bbacb571f26ba1e986640bd6bb9d1dc37f62) and the reference archive/receipt checks advance parts of SPEC-360; neither establishes direct cloud synchronization in the Mechanics UI, archive support in Studio, or provider confirmation from a local cache. No new required E02 workflow or relaxation.

## Code authoring, local execution and research projects — 2026-12-20

[Studio #1572](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ac6728a57b743fa114fe7ae3dfb7161a2af8efb) · [#1574](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/4c5f0f5f53f532ea0c0aa998cbcfc3674c9b04fc) · [#1576](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f90f40a95f92f8115b967cefb3f2cc656d72806) · [#1585](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/401c9c248f913a685737056c7f56bb43e403898a) · [#1586](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/727016865c5c60bd612790e7b2288aac3eba2daf)

The optional [Studio code-authoring compatibility profile 1](https://openmanuscript.org/schemas/studio-code-authoring-1.schema.json) describes the existing persisted project document structure, source-node attributes, linked table/chart metadata and prior result snapshots. The schema validates a subject `{ kind, value }` extracted from the existing fields; the wrapper is not a new manuscript member. Keep OMI-SPEC-320 0.3 and container bytes/version unchanged. Validate supported shapes in working state and retained revisions, with additional bounds, rectangular cells, plot sample/range consistency and timestamps. Unknown additive data remains opaque; an absent or stale source link is an author-repairable state. Results and displayed actor labels are not verified execution, identity, code-signing or publication receipts. CodeBlock Tiptap attributes are interim adapter fields pending ADR-004 AST mapping; publish saved text/data only, never execute a manuscript on open/render. Hidden source, run metadata, private parameter text, input paths and result history are removed from public projection; public function-plot expressions and saved samples are intentional scholarly content.

Under ADR-043, the user-initiated local scientific runtime is a separate Preview workbench, not ADR-020's deferred third-party plugin runtime. Guest input is a selected source/dependency closure; no ambient access to the manuscript, host paths, provider tokens or network bridge. Use pinned bundled guest engines, fresh disposable workers, bounded source/output/memory/active execution, abort on session changes, and bounded suspended-debug/interactive lifetime (proposed five-minute idle and thirty-minute job ceilings). No automatic execution on opening, import or publication; explicit reviewed insertion only. Actual device isolation and hostile input tests remain necessary before any promotion.

GitHub is an external destination even when the adapter runs on-device. Document the narrow local-only permission exception to ADR-014 as Preview: user-supplied token stays in the dialog and only the fixed GitHub API origin receives selected bytes; approval binds the actor/session, reviewed repository/branch/head/path and exact changes. Full .omi package upload needs separate consent, a private repository and a local non-shared project; deny manuscript source uploads from shared replicas pending server-derived disclosure authority. A private repository remains accessible to its authorized members; no automatic retry after uncertain writes. Preserve selected public source exchange and local editing. Remote GitHub commits are not OMI revision, review or identity authority. Live provider acceptance, confidentiality negative cases and source attribution/own-work provenance remain separate evidence requirements.

Mechanics uses the OMI-SPEC-360 Draft envelope with an inline `org.omi.mechanics` resource schema version 1. Keep project identity, timestamps and opaque inline resources across edits and project JSON round-trip. The account/workspace selects one project-ID-keyed local cache; legacy case-list bytes remain available for recovery, and a broken active pointer fails closed rather than falling back to another project. Recompute case reports before source-visible, explicitly approved manuscript contribution. The per-case JSON import/export remains a separate input-only exchange. Cloud sync and interoperability with other module adapters remain unproven.

Status: proposed companion Studio repair; verify merge, exact-candidate CI and deployment/device/provider evidence separately. No core schema or container version bump, database migration, new Studio API endpoint or change to mandatory E02 workflow classes. Preserve author editing.


## Personal reference-library ingestion — 2026-12-19

[Studio #1571](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f98d24957ad35df94eed6db962f63a7e88c0696) adds local ReadCube CSV/RIS/BibTeX exchange and optional Enterprise metadata ingestion. The working manuscript and citation IDs remain Studio-owned; the library is not a manuscript, identity, review or publication authority. Local file preview remains on-device; only selected bibliographic records cross the application boundary. RIS delivery contains bibliographic metadata, not private library links or credentials.

[Studio #1573](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1573) ([proposed source](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f95a043a8b434cb61d64105ccc13a25cde2f18b)) proposes the canonical `/api/v1/integrations/readcube/enterprise` GET and POST `/grant` and `/sync` contract, with shared legacy handlers. A server-issued, one-use 60-second grant authorizes only the authenticated actor's personal read-only library pull against the configured endpoint and current connection version (connect/refresh). No manuscript/revision or confidential data is sent, and no document mutation, review grant or provider write is implied. Credentials remain encrypted and endpoint-bound; public HTTPS pinning, redirect refusal, bounded pagination and an allow-listed metadata projection remain. Content-free auditing records the operation. Grants are process-local and fail closed across processes/restarts. Deployment requires matched server/client versions; older clients without a grant cannot sync. Apply locally reviewed updates without replacing citation IDs. The Enterprise capability stays Preview pending real licensed-endpoint and native acceptance. No core/container migration or change to mandatory E02 inventory.

## Image v3, local HTR and release handoff — 2026-12-17

**ADR-040 — image authoring v3.** [OMI #385](https://github.com/open-manuscript-initiative/omi/commit/399018ab2f7d42d2aa43c12c9d6e666aac6021c8) · [Studio #1542](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9e88a201160cf39eabe673211421e367dec2e485). The optional [v3](/schemas/studio-image-authoring-3.schema.json) profile adds nonidentity raster tone (`recipe.tone`) to v1 operations and optional v2 perspective. It requires a raster source and excludes an editable vector until the advanced tone is reset. Validate ordered black/white levels, bounded RGB gains, gamma, monotone fixed-knot curve and asset/geometry invariants in every current and retained snapshot. Reset may return the current edit to v1/v2 or no profile; never rewrite history. V1/v2 bytes and the original source are unchanged. Public projection includes the selected rendition only; display RGB corrections do not establish ICC fidelity or PDF/X conformance. The core schema, OMI-SPEC-320 container, API and Tiptap boundary remain unchanged.

**ADR-008/013/022/036 — palaeography and local HTR.** [Studio #1543](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c23be9207b9af202dd8cbaa6884df9e542240e27) · [#1545](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7de7b092cc170255bf73cdd649052f38a1dbd32b) · [#1556](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/464f8007f944fe37a076adc7d7db7789d042cd0a). The local `omi-palaeography` JSON project accepts v1–v7 (v6 line strips, v7 word/letter parts); its data and verified readings are separate from manuscript ownership. Source scans/PDF page images are separately retained by explicit opt-in and excluded from project JSON. HTR models are reusable, private research tools, not manuscript content or implicitly owned by an imported project: local browser/app account/workspace/module scope, per hand/direction/model profile. Persistence in `omi-palaeography-htr` is opt-in; its versioned IndexedDB record includes active weights, one undo checkpoint and evaluation summary, with compare-and-swap protection against concurrent changes. Explicit model JSON export/import is separate; matching base model/hand/direction is required where applicable. A model may encode learned information; deleting a page or clearing a scan does not untrain weights. Forget affected models and backups separately; do not silently delete models during source edits. Only author-reviewed, attributed excerpts cross into the manuscript. This is bounded local/manual transfer, not canonical OMI-SPEC-360 project storage, cloud synchronization or Stable HTR evidence. Future project resource integration requires identity/access, migration and deletion review.

**ADR-019 — collaboration gate replacement.** [Studio #1559](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/06506176da2120b10dd2ac807df8740ff5d3b9a9) retires the isolated synthetic demo. E02 and aggregate Build now require `Collaboration proxy checks` instead of `Collaboration demo checks`; all seven workflow classes, other jobs/archives and exact-candidate/latest-attempt policy remain. Keep the production `/collaboration/ws` proxy, actual manuscript identity/authorization, PostgreSQL and real two-client acceptance separate from fixture/provisioning tests. Older Plesk hosts need a reviewed one-time migration with both deployment WebSocket probes and rollback evidence; preserve the production location even inside legacy markers.

**ADR-016/019 — Android distribution.** [Studio #1554](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f339663210fa441539e39c16c2de29011d3ebdb1) separates signed artifact/track commit, Google Play review submission and availability. Version-triggered uploads and default manual dispatch defer review to Play Console; explicit manual automatic submission is conditional on Google permission. Track and version-code availability require a separate receipt. The E02 Android APK requirement, signing and existing track authorization remain unchanged; an accepted upload or E02 pass is not proof of device delivery.

## Scan authoring v2 and exact-candidate Press evidence — 2026-12-16

**ADR-040, v2 scan geometry.** Register the [v2 authoring profile](/schemas/studio-image-authoring-2.schema.json) introduced by [IMG-04](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ffd5523dd737fe8d4cc0f4da81a085319383da3). V1 stays byte-for-byte unchanged. Only explicit perspective correction opts the current image into v2; a raster original and four normalized pixel-edge points are required, clockwise from the top left of the EXIF-oriented source. Require convex, resolvable geometry and asset checks in addition to the schema. Rectification precedes crop and tracing, with area bounded by the source pixels. The rectified page becomes the coordinate space; a stored vector must not be projected twice. Preserve source, recipe, derived asset and historical versions. Unsupported profiles fail editable import without rewriting the input; retain it for a compatible reader. Removing perspective may restore v1 in the current revision, never rewrite history. Public output contains only the rendition. Core schema, OMI-SPEC-320 container and Tiptap ownership are unchanged.

**ADR-019.** The seven existing exact-candidate E02 workflow classes include the mandatory `press-production.yml` specimens, independent structural checks and long-issue delivery archive, added on [7 December](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a88824bec947fb8b962ecff2030921cbf88a25ca). Strict actual vector-fidelity measurement runs separately in `press-vector-fidelity.yml` and is supplementary: its absence or failure does not alter E02, and a passing E02 cannot attest to vector fidelity, colour or PDF/X conformance. Do not waive any existing required job or archive.

## Editable images, JATS delivery and PDF evidence — 2026-12-15

**ADR-040.** Each current or historical image may omit editing state. For v1 validate structure and cross-asset references, decoded budgets, crop and SVG viewport. Preserve the immutable source and edit recipe, including a traced vector if present. Layer, name and lock attributes (`data-omi-vector-*`) are editing hints, never authorization. Public outputs use the rendition only. This does not revise the OMI-SPEC-320 container or introduce Tiptap-owned state.

**ADR-041.** Use `POST /api/v1/integrations/connections/{connectionId}/publication-artifact`; keep the unversioned alias on the same handler. Inspect the bound target and credentials before transfer. `publication.jats.svg.write` requires matching `omi-jats-images/1` media and `omi-svg-static/1` limits plus write authorization. Verify original transfer bytes, XML links and ordered SHA-256 receipts. OJS uses native planned-issue article galleys and dependent files. OMP uses a private proof manifest for a standalone publication or a specific chapter and digital format, never the entire edited volume. Bind and echo a fresh `jatsImageSet`. Only a safe unsupported graphic may use warned PNG conversion before writing; reject unsafe content. Never retry a write on another path.

For browser printing await embedded images and fonts. Keep renderer-specific object and visual results separate from the E02 workflow inventory.

## External PDF processing and publication evidence — 2026-12-14

[ADR-039](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/47f30412f50c2707b8fb4ec91c49f04b6ae64004/docs/architecture/adr-039-open-compute.md) (proposed; experimental providers) · OMI-SPEC-311: Reserved / Exploratory · OMI-SPEC-230 `0.4.0` Draft · OMI-SPEC-240 `0.4.0` Draft

The three built-in paths remain. Direct external PDF export is a separate opt-in for reviewed, non-confidential snapshots. Studio does not relay HTML, provider keys or PDF bytes. The platform adapter captures caller and server selection; recheck before sending. Probes use a fixed sample only.

- Personal web/native: authenticated `GET /api/v1/publication/personal-pdf` checks explicit deployment opt-in and account eligibility only. Confirm destination and job separately; revoke the HMAC key at the provider.
- Institutional web: `GET /api/v1/publication/institutional-pdf` discovers the destination. POST on that path checks current membership and approved digest together before issuing a short-lived Ed25519 permit bound to destination, region, job, input and proof. Native institutional simulation stays offline.

Bind article XML and ordered dependency digests to the installation, publication and build. Preserve each output independently. Derive DOI label and link from the same component assertion; inspect both on the exact PDF and each slice. No receipt authorizes publication.

## Processing permissions, reader exports and Windows installation — 2026-12-13

**Server policy.** Before each shared processing request, verify permission on the selected server. Unverified or denied permission stops that operation. In `coordination-only` mode the API authenticates and refuses standalone processing before body parsing. Collaboration and publication acceptance retain their own checks. The seven permissions include `pressPdf`, which also covers validator inspection and a pinned specimen test. Neither result qualifies the final PDF/X file.

**Versioned API.** RC13 includes [Studio #1478](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1478). The [API contract](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/caa790b39a5e3edeaca70264e9ad0abcab340590/docs/api/publication-compute-v1.openapi.json) defines public, content-free policy discovery at `GET /api/v1/publication/compute-policy`. The isolated worker runs the validator probe at `POST /api/v1/publication/validate/press-connection` for an authenticated session.

Deploy the server first. The `/api/publication` aliases apply the same admission rules. Only a Studio JSON `404 NOT_FOUND` on policy discovery triggers one legacy GET within the original five-second deadline. The client never automatically repeats a validator POST.

**Reader exports.** Offline restart caches only the size- and SHA-256-verified print program. The user reopens a local file for read-only browser printing. In the collaborative presentation reader, opening and refreshing remain read-only. Only explicit PDF export captures a committed local revision and binds its verification JSON to the revision state, profile, HTML and PDF. Invalidate pending delivery on source, session or processor changes. Once a native write starts, complete its matching sidecar. This checkpoint does not establish a globally agreed revision or transfer desktop layout ownership.

**Windows.** Machine-wide MSI installation defaults to Program Files without inheriting per-user installation paths from HKCU. An administrator may explicitly select a different directory. Device language preferences remain separate from manuscript content.

[Studio #1470](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/29169d5792839bd8ef0658a862f9c7c4f2e7049d) · [Studio #1476](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/937de69f0c34e4b748ee221ed97babec7d7648e1) · [Studio #1460](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/8ef4963c9762ab40f7139e9f9a19aa772cc8454a) · [Studio #1475](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5fecb6d297747f8da34b2cd6040bd52a77a7e38b) · [Studio #1469](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f8378fc5ead6dc0dbdc69f010c10d1e89b25aebd) · [Studio #1474](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/777af33ca31c9c7692c1b0c7f43dff0d22a0360e) · [Studio #1477](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ac0866ea5071b09f70a1f268e3435f39110ce4dd)

## Local publication processing and OJS delivery — 2026-12-12

Keep three distinct execution paths: browser-local preview, explicit paired loopback workstation jobs, and the isolated hosted processor. The app binds a job to the selected destination through completion; local failure does not authorize a hosted retry. Desktop package launch and installation require a configured native trust key; the optional signed catalog is a separate distribution channel. Per-job private workspaces limit accidental mixing, not OS-level filesystem or network access.

Publication proof preparation may refuse a busy or oversized job before reading artifact bytes. Asynchronous metadata encoding must produce the same canonical bytes and build identity as the synchronous reference. Article transfer and whole-issue PDF/HTML galley transfer are separate OJS operations. Native article JATS may include exact-digest images when the installed receiver advertises image support. OJS retains native publication authority.

[Workstation](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e2bdf6f9461887c14fced8f7a843313a0fee6445) · [Job workspace](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/73a5e0ee9edac0a83a01dd4b8574b0dd0d301) · [Canonical bytes](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/639e4135b102a41ac932773a02ec199e1a72a4cf) · [Issue galley](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/da1569013f323dd6af451df11adf8f129409f0f8) · [JATS images](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/99b93f8bd92ee5d2ef5c7ce55fdcf5a0a78bd0b7)

## Translation and PKP PDF proof delivery — 2026-12-10

Studio writes experimental `studio-translation-0.2` under `urn:omi:studio:translation:1`. Its ordered target paragraphs and variant-local review binding live in the existing application session and revision history. Read 0.1 without rewriting; on a 0.2 translation write, retain unbound approvals as history and require explicit group review for a reviewed proof. Tiptap paths remain transitional locators. The separate SPEC-170 Draft 0.3.0 snapshot profile is not the OMI-SPEC-320 manuscript or container contract.

A PKP PDF receipt reports a native editorial proof, not publication authority: OJS returns a galley and file ID; OMP returns a publication format and file ID. OMP whole-monograph proof transfer remains a separate Preview capability; a new proof is unapproved, unavailable and non-viewable. A missing or mismatched response leaves the transfer unconfirmed. Verify the destination before an explicit retry. The SPEC-230 Draft 0.3.0 evidence profile does not supply an operational journal or a new release gate.

[Studio #1380](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/77298e83a400eb2ecc95e4f9e9b3ec9cb18d08b5) · [OMI #367](https://github.com/open-manuscript-initiative/omi/commit/7b3ab3cd274b63c057b873ec9324eaee324df2ab) · [OMI #370](https://github.com/open-manuscript-initiative/omi/commit/05a65bafdbf97133964402500fb76671f1f70b4b) · [OMP #39](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/e9f7133861fb5a20f0e099d68ba852c16e9355b5)

The proposed Studio correction for legacy review readiness and exact proof receipt checks is [Studio #1384](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1384). Treat those checks as implemented on main only after it merges; this documentation does not establish a deployed result.

## RC8 architecture checkpoint — 2026-12-08

Shared publication layout persists a versioned projection against one committed manuscript revision. The source OMI package, history and assets are retained for export. Later manuscript edits are not silently included. Current active collaboration membership governs access; owner provisioning and owner/editor layout changes do not authorize delivery or peer review. The canonical publication-only surface is planned under `/api/v1/collaboration`, with RC8 paths retained as compatibility facades. OJS keeps control of native publication. Article EPUB 3 transfer is Preview and separate from whole-issue EPUB download.

[Studio #1362](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1362), [Studio #1363](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1363), [Studio #1365](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1365), [OJS #62](https://github.com/open-manuscript-initiative/omi-ojs-plugin/pull/62).

## RC7 architecture checkpoint — 2026-12-02

Native JSON saves serialize writes to the same path, check for external edits by SHA-256 and verify written UTF-8 bytes. Own-device overwrite requires an acknowledged IndexedDB recovery checkpoint. A separate new copy is atomic on supported desktop filesystems; existing-file replacement and mobile provider writes do not carry that guarantee.

OMI-SPEC-340 Draft 0.8.0 adds exchange, independent validation and conformance-review contracts. Track Studio coverage and independent evidence per profile; the Draft is neither a Stable capability nor a new RC gate. RC7 retains OMI-SPEC-320@0.3.0.

[#1148](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/24b1dfd1c537343e8479b30b0edc5a9781b0ee04), [#1141](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/89a57c2a443e865ed955193cd51dab3f4fd981e9), [#1144](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9ed1fa7cc03372954cc9c06baca7938d308df19a), [#1146](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a50dd82d0a22a25b23312b235b0b6ad5e312270c), [OMI #344](https://github.com/open-manuscript-initiative/omi/commit/14501118cbba4e4dd12bc85f26944037b58fc686).

## Live publication editor → OJS — 2026-11-18

Live publication rendering accepts an explicit immutable style/publisher snapshot. The existing profile publicationStyle digest and artifact/renderer-input hashes bind the chosen HTML/PDF outputs to the committed manuscript. The application facade prepares the selected files before any remote write; OJS retains stage/role/publication authority.

Select HTML and/or one PDF mode, preview, then explicitly confirm. Native Production inspection and the existing workflow token are required. A changed local source/style/server invalidates the prepared group. Each native file transfer remains atomic independently; confirmed earlier files survive later failure. Reinspect before retrying, without automatic replay or publication. Existing schema/container/build/connector versions and database migrations remain unchanged.

Maintainer-approved direction; proposed implementation pending companion merge/CI, with deployment acceptance separate. [Studio ADR-038](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/426247b82fd5f3f25167aa020f4b655f155dae6a/docs/architecture/adr-038-live-publication-ojs-handoff.md). [Studio PR #933](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/933).


## Editorial production and connector reconciliation — 2026-11-18

Keep the new native copyediting/proof workflow and external OJS authority. Canonical production and connection editorial APIs use additive `/api/v1` mounts; old paths share the same handlers with deprecation links. Zod request/response DTOs generate checked OpenAPI and client types. A semantic production repository port keeps row locks, CAS, immutable files, source acceptance and the existing atomic delivery/outbox claim in the persistence adapter.

Native READY is an exact-source/exact-artifact delivery gate, not scientific acceptance or an editing lock. Authors may edit every document part; changed proofs need renewed approval. OJS workflow/metadata are versioned profile extensions behind `omi-publishing-editorial/1` capability discovery and native authorization. Current OMP explicitly reports these new operations unsupported; existing OMP flows remain. No complete connector freeze, new external review assurance, automatic metadata replay or distributed transaction is claimed.

Status: proposed coordinated repair pending merge/CI. Keep the existing reviewed production-table migration; this repair adds none. Production/OJS deployment and real workflow acceptance are separate from repository tests. New tests strengthen the existing gates, not a gate waiver. Existing OJS exact-candidate manual gates must include the new workflows and exact plugin/package identities; the six PKP E02 jobs and current receipt requirements remain mandatory. OJS 1.8.3 package/native-install checks do not by themselves certify live workflow operation.

[Studio ADR-037](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/7e79e002d1d06c46fef60e40c1dd09017d946d82/docs/architecture/adr-037-editorial-production-and-connector-contract.md) records contract, alternatives, rollback and revisit triggers. Refines ADR-005/006/009/010/014/015/017/019/021/032/033. Proposed implementation: [Studio PR #932](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/932).

Production services own policy; HTTP owns transport; repository and native connector adapters own persistence and protocol mapping. Preserve authoring freedom and external editorial authority.


## Research-project contract reconciliation — 2026-11-15

ADR-036 refines ADR-022: the research project owns module resources; the account/workspace only selects a project-ID-scoped local cache. OMI-SPEC-360 Draft 0.3.0 retains envelope 0.1.0 for inline graph and mechanics adapters. Opening a project preserves its identity, timestamps and opaque inline resources; adding graph records preserves the destination identity. Cloud authority is conditional on a configured, evidenced storage adapter, not a claim about current local/manual saves.

Status: proposed coordinated repair pending companion merges/CI; deployment and provider acceptance remain separate. No manuscript/container generation change or database migration.

[Contract, compatibility and current implementation](https://openmanuscript.org/docs/specifications/research-project-model/#20-implementation-status).


## Text-box and research provenance — 2026-11-13

The canonical OMI Draft schema owns graphical text boxes. Studio pins immutable upstream schema/fixture bytes; a separate experimental 0.1 paragraph/run profile replaces new unversioned editor-JSON writes. Legacy and unknown content remain recoverable without locking author editing. Module workspaces contribute only explicitly reviewed snapshots and source metadata through one staged manuscript change.

Status: proposed coordinated repair; merge/CI and deployment acceptance remain separate. No database migration, container-generation change or new review authority.

[Profile, decision and acceptance scope](https://openmanuscript.org/docs/governance/studio-1.0-architecture/text-box-and-research-provenance-2026-11-13/).


## Privacy/API boundary repair — 2026-11-08

Refines ADR-012/015/016/017/019. New clients use `/api/v1/privacy` and `/api/v1/account/data`; the original `/api/privacy` and `/api/account/data` delegate to identical handlers, session policy and a shared export limiter. Legacy responses carry `Deprecation` and a successor link; content-free events name only the fixed route. No removal date is asserted.

The Zod privacy/account-overview/error schemas generate the checked OpenAPI 3.1 document and client types. Application scope/serialization/strict validation depend on a repository port; identity adapters select fields and preserve optional-role missing-column compatibility. Account selection comes only from the authenticated session. Dates, 1000-row collection caps and `incompleteSections` are explicit; secrets and shared manuscript/review data stay out. Read-only GETs require no write idempotency key. HTTP owns no-store/nosniff, request correlation and standard 401/404/429/500/503 errors. Native account downloads use the platform transport; public notices carry no credentials.

The server operator's reviewed controller facts are legal/operational assertions, separate from identity, editorial and review authorities. A partial overview is not a full access/portability response. Deploy API before clients. The repair adds no OMI/container change, migration or editing restriction; existing exact-candidate identity/API/privacy gates remain.

[Studio ADR-034](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/2f65195633542fe194c9dc37760fd47ecfb95a46/docs/architecture/adr-034-privacy-api-and-account-overview.md); [Studio PR #886](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/886).


## PKP support and release evidence — 2026-12-10

OJS 3.5.0-4 through 3.5.0-7 are in the Stable acceptance scope. OMP remains Preview for the same four versions. E02 requires eight version-specific results and archives. The v1 receipt requires 15 manual gates, including the new `ojs-3.5.0-7` gate.

Support tier, executable server capability and release evidence remain separate. PKP keeps review/private-file authority. [Current support decision](https://openmanuscript.org/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/).


## Publication rendition boundary — 2026-11-04

The source manuscript, editable publication rendition and exported artifact have distinct authority. Typesetting is publication preparation, not source processing: independent frame stories are legitimate publication state. Preserve unrestricted author editing within existing permissions; source updates require explicit reconciliation rather than overwriting publication edits. Internal revision/digest lineage and semantic fidelity remain implementation work.

[Inspected source, decision and acceptance work](https://openmanuscript.org/docs/governance/studio-1.0-architecture/publication-renditions-2026-11-04/).




## Outbound security and acceptance checkpoint — 2026-11-02

ADR-012/014/016/017: the API service retains its shared non-root Plesk identity. A service-cgroup IP filter supplies partial host containment; application HTTP adapters independently enforce public-address DNS pinning on the actual socket. The PDF worker remains a separate OS identity and network namespace. These are distinct trust boundaries.

**Current evidence authority:** [reviewed security/acceptance checkpoint](https://openmanuscript.org/docs/governance/studio-1.0-architecture/security-acceptance-2026-11-02/). Its dated status supersedes older claims below that #765/#774 are open or that connection-time pinning has no implementation. Historical findings remain historical; closed issues do not supply missing RC receipts.

> Historical checkpoint: **2026-11-01**. Earlier checkpoints are historical where superseded. Proposed repairs require merge/CI; real acceptance remains separate.

## Session, integration and release evidence reconciliation — 2026-11-01

Reviewable repairs: [Studio #813](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/813) · [Studio #814](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/814) · [Studio #815](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/815) · [Studio #816](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/816) · [Studio #817](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/817). During the repair, [Studio #812](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/812) merged the E02 collector. #817 reuses that existing latest-attempt/same-SHA/job/archive gate (including OMI-SPEC-320 conformance), adds candidate-only build/review and binds actual publication bytes/manual receipt; it does not introduce a competing workflow inventory.

The coordinated repair keeps the working editor, revision engine and renderers. Source review: Studio [6139a144](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6139a144) and OMI [65f25c9](https://github.com/open-manuscript-initiative/omi/commit/65f25c9). Proposed until companion PR merge/CI and actual deployment acceptance; [Studio ADR-030](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-030-session-integration-and-release-boundaries.md) gives the detailed decisions.

| Boundary | Contract |
|---|---|
| Remote Office → native/API | Opaque-origin iframe enforced by HTML and HTTP CSP sandbox; no same-origin/forms/popups, no API self connection. Parent verifies null origin + exact window + random channel. Only scoped launch configuration crosses. Matched API/native rollout; actual provider/device acceptance required. |
| Application → UI/store | Application session manager owns all open manuscripts, pending batches and selection/proofing projections. Zustand projects the active session; React observes snapshots. Keep checkpoint-on-switch; the previous report did not prove pending-loss on this already-checkpointing path. Capture outgoing state before other opens; persist runtime recovery separately. |
| Session → native storage | Opaque working locations keyed by manuscript ID, never global last-file authority. Save A cannot use B's path. Native paths stay out of OMI/recovery; unbound sessions use Save As. Shared-device policy clears all bindings. |
| Registry → API/repository | Additive `/api/v1/integrations/extensions[/capabilities]`, legacy `/api` facade, same authenticated router, service and per-owner repository. Payload API version and HTTP version are distinct. No unrelated execution-route rename or plugin activation/grant. |
| Container → history | Explicit Draft Studio serialization profile; recursively normalize current-document image previews, preserve exact historical snapshot bytes/digest semantics. Unknown explicit profiles reject; absent legacy profile stays readable. Shared synthetic golden in both repositories; [non-normative profile](https://openmanuscript.org/docs/specifications/container-architecture/). |
| API → PDF worker | Production requires isolated socket, regardless of false opt-out. Dedicated worker invokes its local executor, never self-dispatches. Test/dev fallback remains explicit. Host/systemd/ACL/cgroup/network acceptance is mandatory and not inferred from source. |
| Evidence → 1.0 publication | Exact reviewed prior native build, actual release-file digests, successful same-SHA main CI/CodeQL/PKP/readiness runs, all manual acceptance references and strict issue gate before tag. Owner attestation is not independent certification. Missing evidence blocks promotion, not author editing. |

No application release bump, DB migration, OMI schema generation or OJS/OMP protocol change. Stable ContentCodec, secure native storage and complete independent interoperability still remain open. Do not reinterpret the existing v1 state-digest algorithm to compensate for historical preview removal.


> Current reconciliation: **2026-10-31**, below. Earlier checkpoints remain historical where superseded. Proposed repairs require merge and CI; local evidence is not deployment acceptance.

## Draft translation, exchange and authority checkpoint — 2026-10-31

Audited implementation: Studio [f41dadf](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f41dadf07f566ea782e9eaf3193271ff9def8e12); specification evidence: OMI [c9f135f](https://github.com/open-manuscript-initiative/omi/commit/c9f135f018f0a1152d1075b551412ecf32a40292). The coordinated repair is proposed until the Studio companion is merged and CI passes. It introduces no schema/container version, API-route rename, DB migration or authoring lock.

| Boundary | Target contract / retained implementation |
|---|---|
| Translation → public proof | Use the existing public-note predicate before collecting output units and checking readiness. Hidden, workflow and non-note annotations and their target text/anchors are excluded from both parallel and target HTML. Recheck current visibility. Private-note edits do not gate public release. The original manuscript, private translation ledger and history remain intact; a reviewed alignment is not permission to disclose. |
| Application → session adapter | `createTranslationCommands(TranslationSessionPort)` owns translation use cases and pending-change/checkpoint orchestration. Zustand/auth lookup is only the composition adapter. Updates are synchronous and atomic; reject a different active manuscript. Keep current history/checkpoint engine and all source editing. |
| Editor adapter → portable local profile | `urn:omi:studio:translation:1`, `studio-translation-0.1`, and `translation.model.set` are experimental Studio contracts. Tiptap JSON paths are transitional locators with source-fingerprint stale detection, not frozen OMI anchors or completed ContentCodec. Stable adoption requires explicit versioned conversion and shifted-path/round-trip fixtures. Future profiles remain opaque. |
| Export application → renderer/delivery | `ExportExchangeSession` owns report lifecycle, warnings, byte/envelope inspection, cancellation and failure; UI owns format selection/notices and platform delivery. Office preparation remains a framework-independent receipt service. Keep existing renderers/sidecars. Complete registry, streaming and semantic validators remain incremental work. |
| Membership authority → collaboration transport | ADR-028's whole-manuscript single-node policy: accepted database membership + ACTIVE account, admission/per-message checks, idle sweep 15 s, authorization deadline 5 s. Downgrade means read-only; revocation/expiry/unavailable authority closes transport. Fresh tickets do not turn denied local edits into shared writes. No role implies publication approval or segment-level translator permissions. |
| Evidence → release governance | Keep manuscript-validation, exchange, conformance-self-assessment, core-review and publication-build artifacts distinct. An envelope check is not semantic target validation, translation review is not peer review, and unapproved/incomplete suites remain indeterminate. Existing exact-candidate RC/privacy/security gates still apply. |

The bounded core-review validator/schema/fixtures target new Draft source revisions only. Existing OMI-SPEC-320 producer declarations and normal validation reports remain unchanged; no silent adoption of the revised semantic contracts. The same shared validator in OMI and Studio is not independent evidence. See [Studio ADR-029](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-029-translation-export-and-application-boundaries.md) for the repair and its exclusions.

## Security boundary reconciliation — 2026-10-30

Verified implementation: Studio [`540f67a`](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/540f67a018b200d21c5c74d98c3fe80ada8260c6), including [admin bootstrap](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f7497cf08c9841e21567aab1e044c3bd4c712380), [Origin/parser controls](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a2eede7898bd092020a6e1cbb4d45e05d780a6d2) and [PDF admission](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d81c8c7f67d8a5dd0895039595084b273adb9b9c). This checkpoint supersedes less specific earlier security statements; it changes no OMI schema/container, editor boundary or authors' ability to edit manuscript content.

| Boundary / owner | Contract and dependency direction |
|---|---|
| Authentication → local authorization (ADR-012/017) | Central/institutional bootstrap requires ACTIVE allow-listed account plus matching linked OIDC/SAML email with boolean `emailVerified: true`. Username, password, passkey or unrelated SSO link is insufficient. Existing grants remain operational records, requiring separate private review. This is not scholarly identity, manuscript access or review authority. |
| HTTP transport → session service → application (ADR-015/017) | Unsafe cookie writes require exact approved Origin; missing/opaque/foreign Origin fails closed. Native marker + bearer only bypasses Origin: the session service must validate bearer with no invalid-bearer fallback to cookie. Only exact signed PKP POST review-launch paths have the additional Origin exception; session, HMAC, expiry/nonce and scope verification remain mandatory. CORS is independent. |
| HTTP admission → parsers (ADR-015/017) | Rate limits precede JSON allocation; the large document routes explicitly listed in `app.ts` authenticate before JSON decoding. PDF raw import checks session/admission before raw decoding, then synchronously rechecks quota before job insertion. Legacy and v1 mounts share the global policy; no route renaming is required. |
| PDF import application → process registry (ADR-017) | Queued/processing caps: user 1, process 2; retained caps: user 12, process 100. User capacity returns 429, process capacity 503, structured codes and route `Retry-After: 60`. Registry is process-local, lazily expires at 30 minutes from creation and is lost on restart; early admission does not reserve an upload slot. |
| PDF platform worker adapter (ADR-016/017) | Poppler/Vivliostyle inherit allow-listed runtime variables, excluding API secrets and `NODE_OPTIONS`. This is environment minimization, not filesystem/network isolation. Worker identity, mounts, CPU/RAM/pid/temp and connection-time egress controls remain deployment responsibilities and RC gates. |

Preserve the working services and adapters. The targeted repair adds an [operational runbook](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/server/security-contract-rollout.md) and HTTP/service contract regressions, without changing database authority or introducing a replacement auth/PDF subsystem. Its proposed tests mock the session store/repositories; real IdP, PostgreSQL, PKP and deployed sandbox acceptance remain separate.

Threat paths still open: same-OS-user worker access to credential files (#774); connection-time private/metadata egress and DNS rebinding (#765); cluster-wide PDF admission. Keep these in the gap/PR register until deployment-specific evidence exists. Security fixes do not justify weakening Origin or verified-email rules during rollback.


**Status:** proposed 1.0 target architecture, prepared for architecture-freeze decisions  
**Audit date:** 2026-09-19  
**Primary implementation baseline:** `open-manuscript-studio/main` @ `eca2cf45762116e1c00a89b3397840ed89109511`  
**Related baselines:** `omi` @ `e2f421707f1154c0ed30cb7750e0689a837e9b0a`; `omi-ojs-plugin` @ `6c0842fc1ce6c4a1ea75f7b27660af8011be303b`; `omi-omp-plugin` @ `4f7a2c0a2f29f68e3ad05ac73ca7652bc6410ac7`

> This is an implementation-architecture document. Normative OMI specifications remain authoritative for interoperable OMI semantics. Where implementation and specification differ, this document records the gap rather than silently treating either side as equivalent.

## 1. Executive decision

Open Manuscript Studio 1.0 should be created by stabilizing the existing working product behind explicit contracts, not by designing a replacement application.

The following implementation assets should remain central to 1.0:

- the Tiptap-based editor and semantic extensions;
- study-level continuous editing and progressive mounting;
- the current immutable revision/revert semantics;
- the secure OMI container reader;
- publication build, artifact hashing, and provenance;
- DOCX, JATS, HTML, PDF, and related format processing;
- cloud-storage adapters and existing SSRF controls;
- the Tauri shell and mobile platform work;
- server-side PKP authorization and signed launch handling in the OJS/OMP integrations.

The deepest changes are required at boundaries where the current implementation has accumulated multiple responsibilities:

1. OMI-SPEC-320 must become a runtime-enforced interoperable format contract.
2. Tiptap/ProseMirror representation must move behind an editor adapter instead of behaving as portable manuscript data.
3. application use cases must move out of React/Zustand state management;
4. identity, review, integration, and external-writeback authority must be explicit;
5. 1.0 release evidence must be generated on one exact RC commit without path-filter omissions.

## 2. Evidence model

The audit applies three evidence classes:

- **implementation** is the primary evidence of current operational behaviour;
- **tests and CI** are evidence that a behaviour is currently verified;
- **OMI specifications** define the intended interoperable contract and the target for conformance.

A working implementation is not automatically wrong when it differs from an unfinished specification. Conversely, existing behaviour is not automatically a stable contract. Differences must be made explicit and then resolved deliberately.

Key audited areas include:

- `src/types/omi.ts`, `src/document/createBlankManuscript.ts`, and `src/services/exportOmi.ts`;
- `src/components/BlockEditor.tsx`, `src/editor/continuousManuscriptDocument.ts`, `progressiveStudyMounting.ts`, and focus lifecycle code;
- `src/app/useStudioStore.ts`, action modules, and session persistence;
- versioning, working-state, and integrity models;
- OMI container and ZIP handling;
- publication profiles, renderers, manifests, and artifacts;
- backend routes, services, both Prisma schemas, and integration services;
- OJS/OMP Studio adapters and both PKP plugins;
- OMI-SPEC-320 schema, fixtures, and file-format tests;
- Studio and OMI CI/release workflows.

## 3. Target dependency architecture

```mermaid
flowchart TB
  UI["UI: React + Zustand projections"]
  Platform["Platform adapters: Web / Tauri / Mobile"]
  Connectors["Integration and delivery adapters"]
  Editor["Editor adapter: Tiptap runtime"]
  App["Application core: commands, queries, policies"]
  Domain["OMI domain + portable format contracts"]
  Infra["Persistence, renderers, server repositories"]

  UI --> App
  UI --> Editor
  Platform --> App
  Connectors --> App
  Editor --> App
  Infra --> App
  App --> Domain
  Editor --> Domain
```

Arrows describe dependency direction. Core layers define ports; adapters implement them.

The domain layer must not import React, Tiptap, Zustand, Tauri APIs, Prisma clients, OJS/OMP transport DTOs, or network clients.

### 3.1 Target module boundaries

The project does not need to become a multi-package monorepo merely for architectural cleanliness. The required boundaries can first be enforced inside the existing repository:

```text
src/
  core/
    omi/
      format/
      manuscript/
      identity/
      annotations/
      references/
      assets/
      history/
      proofing/
    review/
  application/
    documents/
    editing/
    history/
    import/
    export/
    publishing/
    review/
    references/
    identity/
    ports/
  editor-tiptap/
    codec/
    runtime/
    extensions/
    mounting/
  adapters/
    persistence/
    platform/
    renderers/
    importers/
    connectors/
    api/
  ui/
    state/
    components/
server/
  api/v1/
  application/
  domain/
  adapters/
```

These paths describe a target shape, not a request for one mechanical move PR. Existing imports should survive temporarily through compatibility re-exports while call sites move.

### 3.2 Dependency rules

| Layer | May depend on | Must not depend on |
|---|---|---|
| `core/omi` | standard TypeScript utilities, pure validation primitives | React, Tiptap, Zustand, Tauri, fetch, Prisma, OJS/OMP |
| `core/review` | minimal public OMI core types | connector DTOs, UI, Prisma |
| `application` | core and application-owned ports | React components, concrete platform/storage/provider implementations |
| `editor-tiptap` | core plus application command/query API | Zustand internals, persistence adapters |
| `adapters` | application ports plus wire contracts | unrelated concrete adapters except at composition roots |
| `ui` | application facade, editor facade, UI/session state | Prisma, parsers, renderer internals |
| `server/api` | server application facade plus transport schemas | direct Prisma business mutations |

These rules should be executable through lint/import-boundary tests rather than remaining prose only.

## 4. OMI Core

### 4.1 Ownership

OMI Core owns portable manuscript meaning and interoperable representation:

- envelope and document kind;
- volume, study, section, block structure, stable identifiers, and ordering;
- scholarly agents and contributions;
- descriptive and local scholarly metadata;
- annotations, notes, citations, bibliography, anchors, and cross-references;
- asset identity, checksum, media type, and semantic role;
- revision/history semantics and publication corrections;
- portable proofing/tracked-change semantics;
- namespaced extension data and declared profiles/capabilities.

It does not own editor instances, selection, focus, viewport, undo stacks, local paths, browser file handles, cloud object identifiers, login sessions, OAuth tokens, OJS/OMP workflow state, publication CSS, installed font locations, or Prisma rows.

### 4.2 Current-to-target placement

| Current area | 1.0 ownership | Direction |
|---|---|---|
| `src/types/omi.ts` | multiple `core/omi` modules | SPLIT |
| identity/contributor models | `core/omi/identity` | KEEP/HARDEN |
| citation/reference models | core references plus renderer adapter for rendering | SPLIT |
| notes/anchors/xrefs | `core/omi/annotations` | HARDEN |
| assets + asset repository | asset domain plus persistence adapter | SPLIT |
| versioning/working state | history semantics plus application history | KEEP/HARDEN |
| proofing | `core/omi/proofing` | REFACTOR anchors/payloads |
| publication profile/style model | application publishing / renderer contract | MOVE from manuscript domain |
| empty placeholder domain modules | no independent entry point | REMOVE after re-export migration |

## 5. File-format contract and version policy

Studio 1.0 must distinguish separate version axes:

| Version axis | Carrier | Meaning |
|---|---|---|
| OMI file-format version | `omi.version` | envelope and required wire vocabulary |
| exact schema identity | top-level `schema` URI | exact JSON Schema document |
| container version | container manifest | package, paths, checksums, entry rules |
| generator/application version | provenance | software that produced the artifact |
| manuscript revision | history/revision ID | intellectual/content state, not wire-format version |

No additional `schemaVersion` field should be introduced. The `schema` URI and `omi.version` already express schema identity and format generation. Adding a third equivalent field would create another drift source.

### 5.1 Source of truth

The released JSON Schema in the `omi` repository is the normative machine-executable wire contract. Studio should:

1. vendor an immutable released schema pinned by checksum;
2. generate or derive wire types/codecs from it;
3. keep richer domain types separately;
4. check URI, version, and checksum consistency in CI;
5. execute the same conformance fixtures as the OMI repository.

Schema validation is necessary but not sufficient. The complete gate is:

`schema validation + semantic/domain invariants + referential integrity`.

### 5.2 Validation lifecycle

```mermaid
flowchart LR
  Bytes["Untrusted bytes"] --> Envelope["Envelope + version gate"]
  Envelope --> Schema["JSON Schema"]
  Schema --> Invariants["Domain invariants"]
  Invariants --> Draft["Editable aggregate"]
  Draft --> SaveGate["Pre-save validation"]
  SaveGate --> Artifact["Atomic write / export"]
```

Validation occurs:

- before open/import: quotas, safe parsing, envelope/version classification;
- before editable state: exact schema, invariants, references, asset manifest;
- after commands: cheap local invariants where useful;
- before checkpoint/save/export/submission: complete validation;
- during container restore: package integrity first, manuscript validation second;
- at server boundaries: transport validation and authorization before domain mapping.

Invalid state must never silently overwrite the source file.

### 5.3 Compatibility policy

| Input | Open | Edit | Overwrite | Policy |
|---|---:|---:|---:|---|
| supported frozen stable generation | yes | yes | after validation | normal |
| later minor in same major with explicit forward policy | yes | policy-dependent | only after proven preservation | capability/extension check |
| later minor without policy | quarantine/read-only | no | no | raw export or controlled Save As |
| later major | quarantine/read-only | no | no | no silent downgrade |
| earlier stable version with explicit migration | yes | after migration | as target version | audited `from -> to` migration |
| pre-stable experimental Studio format | best-effort import or reject | only after successful import | write a new stable artifact | no permanent legacy guarantee |
| invalid/unknown envelope | no | no | no | diagnostics and raw recovery |

Compatibility obligations begin with the first frozen stable format. Pre-stable experimental formats do not require an indefinite migration framework.

### 5.4 Unknown extensions

A standard namespaced `extensions` map should preserve vendor extension payloads even when Studio cannot interpret them.

Known extension codecs may validate and interpret their payloads, but the raw semantic payload must remain preservable. A failed extension decode must not imply silent deletion.

Forward-minor files are editable only if policy and tests prove unknown data can survive the round trip. Export diagnostics distinguish at least: unchanged, normalized, downgraded, externalized, and dropped.

## 6. Editor Engine

### 6.1 Tiptap remains the editor runtime

Tiptap is retained for 1.0. The audited implementation already demonstrates rich editing, semantic marks, citation/note/xref nodes, continuous editing, and study lifecycle.

Tiptap is an adapter, not the portable manuscript wire model:

```text
Portable OMI content tree
        ⇅ versioned ContentCodec
ProseMirror document / Tiptap extensions
        ⇅ EditorSession
React view + runtime-only state
```

The first codec implementation may still read the existing serialized Tiptap JSON representation. That allows incremental migration. Every consumer should move behind the codec before the stable portable representation is changed.

### 6.2 Portable versus runtime-only

| Portable | Runtime-only |
|---|---|
| stable document/study/section/block IDs | Tiptap `Editor` instance |
| semantic block type and content tree | ProseMirror transaction/plugin state |
| semantic inline marks | selection/head/anchor positions |
| citation/note/xref/asset IDs | focus registry and toolbar state |
| list/table/equation structure | viewport and mounted-editor set |
| portable tracked changes and attribution references | local undo/redo stack |
| stable domain annotation anchors | decorations/search highlights |

### 6.3 Large-document lifecycle

Study-level ProseMirror documents and progressive mounting should remain.

Hardening requirements include:

- bounded active editor count and memory budgets at 500k synthetic words;
- selection preservation through mount/unmount and tab restore;
- atomic cross-study cut/paste commands;
- virtualized outline and search results;
- cache invalidation keyed by document revision and codec version;
- worker/background execution for expensive import/render work with cancellation and progress.

### 6.4 Undo versus revision history

Editor undo/redo is session-local runtime behaviour.

Working changes are application-level semantic mutations.

A revision is a durable, identified, validated commit with actor/time/message/provenance.

A publication correction is an auditable event linked to published evidence.

Undo state is not serialized as portable history. Reverting a durable revision creates a new revision rather than deleting history.

## 7. Application Core

The application layer owns user-facing use cases independently of React:

| Context | Representative use cases |
|---|---|
| Documents | create, open, validate, save, Save As, close, recover, import study |
| Editing | add/move/delete study, volume, section, block; semantic edits |
| History | checkpoint, commit revision, revert, integrity verify |
| Import | probe, import, inspect diagnostics/fidelity, commit draft |
| Export | select renderer, construct context, render, validate, deliver |
| Publishing | resolve profile, reproducible build, sign/hash, submit |
| Review | create anonymous projection, workspace, form/attachment, recommendation, writeback |
| References | lookup, import, synchronize providers, reconcile |
| Identity | link verified account evidence to scholarly agents |
| Integration | authorize scoped execution, minimize payload, execute, audit, apply suggestion |

A lightweight command/query facade is sufficient. A large CQRS framework is not required.

Commands carry expected revision/preconditions where concurrency matters and return structured diagnostics. Domain events can drive checkpoint scheduling, UI projections, and outbox work without making UI state authoritative.

## 8. State ownership

Zustand remains useful for view and session projections but should cease to be the universal application/domain service.

| State | Authority | Examples |
|---|---|---|
| portable manuscript | document/application aggregate | structure, metadata, scholarly objects |
| editor runtime | editor session | selection, mounted editors, local undo |
| UI state | Zustand | panel visibility, active tab, zoom |
| account/session | auth session service | actor and role projection, not raw secret |
| persistence session | `DocumentSession` | location, dirty state, last saved digest, recovery |
| cache | cache services | parsed documents, search index, thumbnails |

The existing automatic checkpoint timer should be consolidated into one scheduler service rather than allowing component/action-level timer chains.

The legacy alpha workspace model should not be merged into 1.0 core without usage evidence. It should either be removed after verification or isolated as post-1.0 experimentation.

## 9. Persistence and authority

### 9.1 Authority matrix

| Data | Authority | Projection/cache |
|---|---|---|
| portable manuscript current state | open working OMI document and saved OMI artifact | IndexedDB recovery, UI projection |
| revision history | document-scoped `RevisionRepository` | memory index/container optional entries |
| native working location | platform-owned `DocumentLocation` | session metadata |
| container manifest/assets | container artifact | extraction cache |
| server workflow manuscript snapshot | explicit server workflow snapshot | client session |
| account/auth | identity database | `StudioPrincipal` projection and client session |
| scholarly agent/contribution | portable manuscript | verified account-agent evidence |
| institution/membership/admin | identity database | authorization claims |
| integration credentials | encrypted credential repository | short-lived token cache |
| review workflow | Studio review DB or external PKP system according to origin | assignment-scoped workspace |
| OJS/OMP publication workflow | OJS/OMP | connector receipt/status |
| publication profile | versioned profile/build input | UI draft |

A cloud provider is a byte store, not a manuscript semantic authority.

### 9.2 Persistence ports

The application layer should depend on ports such as:

- `ManuscriptRepository`;
- `RevisionRepository`;
- `AssetRepository`;
- `RecoveryRepository`;
- `DocumentLocation` and platform file operations.

Save should be atomic where the platform permits it and should use digest/version preconditions to detect concurrent or external modification.

## 10. Import and export

### 10.1 Importer contract

All importers should expose common behaviour:

- `probe` is side-effect free;
- descriptors declare MIME types, extensions/signatures, random-access/streaming needs, platform requirements, limits, and output profile;
- import returns a draft plus imported assets, diagnostics, fidelity report, and provenance;
- imported content becomes current document state only after an explicit application-level commit.

### 10.2 Renderer/export contract

A renderer receives a versioned render request/context and returns:

- byte artifacts;
- diagnostics;
- fidelity/loss report;
- validation results;
- render provenance.

The renderer does not open a save picker and does not directly call download APIs. Artifact delivery is a separate port implemented by browser download, native Save As, Android SAF, Apple Files, cloud stores, or connectors.

### 10.3 Diagnostics and fidelity

Diagnostics require stable codes, severity, phase, source object/location, recoverability, localized message key, and structured details.

Manuscript text and local paths are not logged by default.

Fidelity outcomes should at least distinguish preserved, normalized, approximated, externalized, dropped, and blocked.

### 10.4 1.0 format classification

| Format | 1.0 architecture status |
|---|---|
| OMI JSON/container | stable contract after schema/container freeze and conformance |
| ODT import/export | Preview; actual ZIP quotas, explicit losses and independent ODF/office acceptance required |
| DOCX import/export | strong stable candidate; requires fidelity contract |
| PDF import | best-effort with explicit loss report |
| HTML import/clipboard | stabilizable sanitized subset |
| spreadsheet/table/image import | stabilizable importers with asset limits |
| MusicXML | preview-to-stable according to semantic fixture evidence |
| MIDI | implementation exists but routing defect must be fixed before support claim |
| RIS/BibTeX/CSL-JSON | stabilizable reference interchange |
| JATS and semantic HTML export | strongest stable export candidates |
| print PDF | stable candidate with pinned renderer/font and visual regression evidence |
| interactive PDF | separate capability/profile |
| EPUB/LaTeX | preview until fidelity corpus is sufficient |
| IDML/XPress/MIF/Scribus | preview or deferred stable guarantee |

Large-file interfaces should support streams or spooling where practical. Random-access requirements and limits must be declared. Long operations need cancellation, progress, resource budgets, and deterministic cleanup.

## 11. Publication architecture

```mermaid
flowchart LR
  OMI["Validated committed OMI"] --> Context["Rendering context"]
  Context --> Profile["Versioned profile + resources"]
  Profile --> Renderer["Pinned renderer"]
  Renderer --> Validator["Target validators"]
  Validator --> Artifact["Artifact set"]
  Artifact --> Evidence["Manifest, hash, signature"]
```

Only a validated committed revision may produce a release artifact. A working-state render must be explicitly a draft artifact.

Validation is required both before rendering and after artifact generation.

A rendering context contains immutable manuscript projection, locale, cross-reference map, bibliography view, asset resolver, font/resource manifest, and source revision digest. It must not expose raw editor-runtime state.

Publication profiles are versioned build inputs rather than implicit manuscript mutations. Renderer and validator versions, font/resource digests, source revision, artifact hashes, and target profile become reproducibility evidence.

## 12. Publishing System Connector API

OJS and OMP should implement a shared connector vocabulary rather than separate application semantics.

The common contract covers:

- launch/handshake and signed context;
- actor and capability/scopes;
- submission/project identity;
- metadata projection;
- file list and content retrieval;
- review assignment and projection;
- writeback operations;
- idempotency and receipts;
- supported protocol/profile versions.

Journal and monograph differences remain profile-specific.

External writeback is distributed work. The Studio transaction commits local intent and a durable outbox record; external execution occurs with idempotency and produces a receipt/status. Retriable failure does not require pretending that two databases share one transaction.

## 13. Peer review

Peer review is a publishing-system-neutral application/domain context, not an OJS DTO model.

It owns concepts such as assignment, round, projection, workspace, attachment, form, recommendation, visibility, and writeback.

Double-anonymous handling is a server-side security boundary. The server constructs a projection from a committed source revision. The client never receives a complete manuscript and then hides identifying fields.

Anonymity review must cover:

- contributor metadata;
- filenames;
- asset metadata and EXIF;
- SVG/XML embedded metadata;
- provenance and identifiers;
- comments/track-change authorship where relevant;
- cache keys, logs, and error messages.

Review IDs are assignment scoped where disclosure risk exists. Confidential integration access requires a server-issued grant bound to the assignment.

## 14. Identity architecture

Six concepts remain distinct:

1. account;
2. authentication/provider identity;
3. scholarly agent;
4. institution/membership;
5. contribution;
6. publication evidence.

The identity database is authoritative for account, authentication, institutional membership, and administration. The main database may maintain a `StudioPrincipal` projection required for workflow foreign keys.

The scholarly agent and contribution remain portable manuscript concepts. Matching an email address or typed ORCID must not automatically merge an account and scholarly agent. The link is explicit and evidence-bearing.

Cross-database coordination uses idempotent ensure/reconciliation or outbox behaviour rather than a fictional cross-database transaction.

Browser sessions may continue using secure HttpOnly/SameSite cookie patterns. Native bearer tokens move from `localStorage` to a `SecureStorage` platform adapter backed by OS credential facilities.

## 15. Integration architecture

Core integration vocabulary:

- **Connector** — provider/protocol adapter;
- **Credential** — secret, rotatable, account/install/provider-scoped data;
- **Capability** — allowed operation such as `reference.read` or `review.write`;
- **ExecutionGrant** — actor + connector + document/revision + purpose + data scope + capability + confidentiality + expiry/idempotency;
- **Execution** — bounded provider call with limits, cancellation, and minimized payload;
- **AuditEvent** — actor, provider, scope, digests, outcome, and correlation data without manuscript content.

The policy is default deny. A connector receives the minimum data required for one purpose.

AI and translation output defaults to suggestion semantics. Applying a suggestion is an application command. Direct provider mutation is not required as a stable 1.0 capability.

Zotero/Mendeley operate on reference scopes; ORCID provides identity evidence; storage providers operate on encrypted or controlled byte objects.

The current extension registry is not an arbitrary executable plugin sandbox. Stable 1.0 should support reviewed built-in connectors and explicitly defer a general third-party executable runtime.

## 16. Storage and cross-platform ports

`DocumentLocation` is an opaque platform handle, not a domain string path.

Adapters include:

- browser file APIs/download fallback;
- native filesystem with atomic replacement;
- Android Storage Access Framework;
- Apple Files/security-scoped URLs/bookmarks;
- synchronized local folders;
- remote object stores such as WebDAV/Nextcloud, Dropbox, OneDrive/SharePoint, Google Drive;
- OMI container repository.

After download, content always passes through the same schema/container validation path. Cloud storage never edits manuscript semantics. Conflicts use provider version/ETag preconditions instead of last-write-wins.

Common platform ports cover open/save, secure storage, auth handoff, updater/distribution, font discovery, share/open-with, and notifications.

The existing Tauri allowlist, updater, Android installation work, and delivery code form useful adapter implementations. Module-global current native paths should move to session-owned `DocumentLocation`.

## 17. Backend/API 1.0

The stable first-party transport begins at additive `/api/v1/...`.

Migration:

1. define shared Zod/OpenAPI request/response schemas and an error envelope;
2. point `/api/v1` and legacy facades at the same application handlers;
3. mark legacy routes with deprecation policy/telemetry;
4. migrate clients;
5. remove legacy routes only under the published compatibility policy.

The PKP signed integration protocol may retain installed route shapes where necessary, but payload protocol/profile version is explicit.

The server request flow is:

```text
HTTP route
  -> transport validation
  -> authentication
  -> authorization policy
  -> application use case / transaction
  -> repository and connector ports
  -> response mapping and audit
```

Route handlers do not perform direct Prisma business mutations.

Create/submit/upload operations use idempotency keys. Updates use optimistic versions/preconditions.

Standard transport errors include validation, unauthenticated, forbidden, conflict, rate-limited, external-unavailable, and integrity-failed classes.

Secrets use versioned envelope encryption and external key authority. Refresh-token rotation/revocation and provider scopes are explicit. Audit events are append-only and content-free.

Application shutdown closes both Prisma clients and long-running workers/render processes deterministically.

## 18. Security trust boundaries

```mermaid
flowchart TB
  Untrusted["Untrusted: JSON, ZIP, DOCX, XML, HTML, assets"] --> Parse["Quota + safe parsers"]
  Parse --> Validated["Validated OMI domain"]
  Validated --> Sensitive["Review / identity / credentials"]
  Validated --> Build["Render sandbox + validators"]
  Sensitive --> External["Scoped connectors"]
  Build --> Artifact["Hashed and signed artifacts"]
```

| Boundary | 1.0 control |
|---|---|
| OMI JSON | quota/depth protection, version gate, schema + invariants, quarantine |
| OMI container | keep existing traversal/size/integrity controls; add fuzz and semantic validation |
| Office/XML/HTML | shared safe ZIP/XML policy, no XXE, no unintended remote fetch, path/relationship limits |
| binary assets | magic/MIME decode, checksum, decompression limits, SVG sanitation, metadata policy |
| JATS/XML | exact schema/profile pinning, safe parser corpus/fuzz |
| HTML artifacts | forbid active script/form/event-handler/remote-content behaviour according to profile |
| OAuth/OIDC | PKCE/state/nonce, exact redirects, short state TTL, token redaction/rotation |
| connector endpoints | signed scoped grants, replay protection, redirect-aware SSRF control, timeout/idempotency |
| review data | server projection, assignment-scoped identifiers, leak tests |
| AI/translation | minimized payload, purpose/retention policy, confidential grant |
| plugins/extensions | no stable arbitrary-code claim; reviewed allowlist until sandbox exists |
| publication artifacts | exact-byte hashes, provenance, validation before transfer, key-rotation evidence |
| logs/CI | synthetic/public fixtures, redaction, no manuscript content/path leakage |

## 19. Test architecture and release gates

### 19.1 Test layers

The 1.0 test architecture includes:

- domain unit/property tests;
- OMI schema and conformance fixtures;
- explicit stable-version migration fixtures;
- importer/exporter golden fixtures;
- OMI and editor semantic round trips;
- application integration tests for save/recovery/concurrency/outbox;
- server transport/authz/database tests;
- connector contract tests shared by OJS/OMP;
- Playwright and PKP integration E2E;
- platform build/run/open/save/update smoke tests;
- security SAST/dependency/SBOM/secret scan and hostile-input corpora;
- accessibility automation plus keyboard/screen-reader smoke;
- 10k/120k/500k-word performance and resource budgets;
- crash/save corruption/recovery/outbox retry/update rollback tests.

### 19.2 Required release gates

1. **Format:** frozen schema/container, checksum pin, shared conformance fixtures, future-version and extension tests.
2. **Data integrity:** open/save/container/assets/history round trip plus atomic-save fault injection.
3. **Import:** all stable importers with fidelity and hostile-input evidence.
4. **Publication:** JATS schema/profile, HTML security/a11y, pinned PDF renderer/font and visual evidence, artifact manifest/hash/signature.
5. **Review:** role/visibility transitions and anonymity leak corpus.
6. **Connector:** common OJS/OMP contract, supported real-version E2E, replay/scope/retry/idempotency/writeback receipt.
7. **Identity/API:** `/api/v1` compatibility, database migrations, identity reconciliation, authn/authz, secure native token storage.
8. **Platform:** stable platform install/open/edit/save/reopen/update.
9. **Security:** SAST, dependencies, licenses/SBOM, secret scan, hostile parser corpus, privacy/log checks.
10. **Accessibility:** critical journeys against WCAG 2.2 AA targets with manual smoke evidence.
11. **Performance:** agreed budgets including a 500k-word synthetic document and bundle-size regression control.
12. **RC evidence:** all required gates execute on the same exact RC commit without path filters and produce an evidence manifest.

## 20. Stable 1.0 contracts

The architecture freeze should cover:

- the required portable OMI-SPEC-100 content grammar;
- OMI-SPEC-320 envelope/schema/compatibility rules;
- OMI-SPEC-330 manifest/path/checksum/security profile;
- the portable OMI-SPEC-160 history boundary;
- the required OMI-SPEC-150 agent/contribution subset;
- diagnostics, fidelity, validation, and provenance contracts for import/render;
- publication profile/build manifest/renderer descriptors;
- the common Publishing System Connector schema;
- review projection/visibility/writeback semantics;
- public `/api/v1` transport and error/idempotency policy;
- platform and persistence ports visible to core/application layers.

The full aspirational OMI-SPEC-310 API, arbitrary executable plugin runtime, CRDT/branching history, and stable fidelity for every DTP target do not need to freeze for base 1.0.

### Architecture freeze is complete when

- every ADR is Accepted or explicitly Deferred;
- schema/container/protocol candidates are available by immutable digest;
- dependency-boundary checks are active;
- new use cases access adapters only through stable ports;
- compatibility and deprecation policies are documented;
- every user-visible capability is classified stable, preview, or deferred;
- no open P0 data-loss, anonymity, credential, or integrity blocker remains.

## 21. Documentation/implementation drift recorded by the audit

| Area | Documentation/specification | Audited implementation | Required convergence |
|---|---|---|---|
| OMI format | OMI-SPEC-320 0.2.0 schema/envelope | Studio 0.1 identifiers; empty 0.2 vendored schema | released schema pin + codec + explicit pre-stable import/reject |
| container | governance/status text partly behind reality | secure ZIP manifest/checksum/history/profile/output code exists | derive normative profile and cross-repo fixtures |
| content | semantic portable model intended | serialized Tiptap JSON/legacy text in block content | freeze OMI content grammar + codec migration |
| identity | documentation partially describes future state | identity DB, OIDC/ORCID/admin operational; local password policy differs | document actual authority and freeze hash/version policy |
| API | OMI-SPEC-310 is high-level | many working but mixed unversioned routes | additive `/api/v1`, not mass rename |
| review | status material trails implementation | server projection, visibility serializer, PKP writeback exist | derive review contract/tests and harden anonymity |
| release scope | stable/preview direction exists | workflows partly path-filtered | exact-RC aggregate evidence |

## 22. Audited verification baseline

At the audit baseline:

- Studio unit/pretest suite: 441/441 passed;
- frontend lint and production build passed;
- server Prisma generation, typecheck, and build passed;
- publication release tests 16/16, direct submission 15/15, publication artifact 13/13;
- local readiness 6/6;
- OMI file-format fixtures 8/8 and OMI Docusaurus build passed;
- general Studio CI, CodeQL, desktop/Tauri, Android, and promotion workflows were green on the audited commit;
- OJS and OMP plugin CI were green on their audited commits.

Limitation: not every readiness/PKP/iOS workflow ran on the exact Studio commit because of path filters, and the OMI website build did not itself execute the file-format conformance suite. Those limitations are why exact-RC evidence is a target requirement rather than an already proven property.

## 23. Pinned sources

- [Open Manuscript Studio baseline](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/eca2cf45762116e1c00a89b3397840ed89109511)
- [OMI baseline](https://github.com/open-manuscript-initiative/omi/commit/e2f421707f1154c0ed30cb7750e0689a837e9b0a)
- [OJS plugin baseline](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/6c0842fc1ce6c4a1ea75f7b27660af8011be303b)
- [OMP plugin baseline](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/4f7a2c0a2f29f68e3ad05ac73ca7652bc6410ac7)
- [OMI-SPEC-320 file format](https://github.com/open-manuscript-initiative/omi/blob/e2f421707f1154c0ed30cb7750e0689a837e9b0a/docs/specifications/file-format.md)
- [OMI 0.2 schema](https://github.com/open-manuscript-initiative/omi/blob/e2f421707f1154c0ed30cb7750e0689a837e9b0a/static/schemas/omi-manuscript-0.2.schema.json)

## 24. Summary

The target architecture places stable boundaries around a valuable working implementation.

The correct strategy is:

**contract first → prove current behaviour → migrate consumers → remove obsolete paths last.**

The architecture does not justify replacing Tiptap, revision semantics, the secure ZIP parser, publication build, cloud provider layer, Tauri shell, or PKP integrations. Deeper refactoring is justified only where current coupling creates concrete format, data-loss, security, portability, or release-evidence risk.

## 21. Website publication assurance supplement — 2026-09-23

This supplements the dated audit baseline; it does not promote the current implementation to stable or redefine portable OMI semantics.

### Independent review authority

Journals and presses without OJS/OMP may use Studio-native review assignments and rounds. A completed scientific round is not an acceptance decision: a separate server-authorized editor must accept the exact committed manuscript revision and state digest. Externally bound assignments are excluded from native decisions; OJS/OMP remain authoritative for their workflows.

Publication intent (`public-interest`, `popular-science`, `newsletter`, `scholarly-article`, `book-chapter`) is independent of review assurance. Unreviewed publishing is valid, including scholarly work, but must carry explicit visible and machine-readable disclosure.

### Rendering and delivery boundary

The existing HTML renderer produces an immutable committed artifact. `PublicationAssurance` is inserted before the final build hash, with either `peer-reviewed` and editorial evidence or `not-peer-reviewed`. The circular mark is language-independent: `OMI · PEER REVIEW · VERIFIED` or `OMI · PEER REVIEW · NOT VERIFIED`; the adjacent explanation is localized. The mark attests recorded workflow evidence, not scientific truth or an OMI endorsement. Public metadata contains decision ID, evidence digest, review round and decision time, never reviewer identity, confidential comments or recommendations.

Website/WordPress connectors implement only `ArtifactDeliveryPort`; they never own review authority or portable manuscript semantics. A server-issued execution grant binds artifact/build/assurance and the target configuration version. The durable outbox owns delivery state, idempotency and external receipts. Generic endpoints receive exact standalone HTML; WordPress receives a declared article/media projection whose exact outgoing digest is receipted separately from the approved standalone digest.

### Verified publication-venue authority

For non-PKP journals and presses, publication-venue authority is a separate
identity boundary. A one-time DNS TXT challenge proves control of the venue
domain and grants only `DOMAIN_ADMIN`. The domain administrator may authorize
existing Studio accounts as `EDITOR` or `EDITOR_IN_CHIEF`; domain control
alone cannot create review assurance.

A publisher-verified editorial acceptance requires both the venue editor role
and manuscript-workspace `EDITOR` access, plus the completed Studio-native
scientific review round. It is bound to revision ID, manuscript-state digest
and the assurance-neutral publication-content digest. The stored decision
includes an immutable authority snapshot (venue, domain, DNS verification
identity/time and editor role). DNS is revalidated before new decisions when
the prior check is stale; revocation affects future authority, not historical
decision provenance.

### Application/API ownership

- `PrepareWebPublication`: checkpoint, supported-asset checks, evidence retrieval and immutable artifact preparation. Move orchestration from React/Zustand behind an application facade; retain the renderer.
- `RecordEditorialDecision`: permission and native-round validation plus immutable acceptance for an exact revision/digest.
- `ApproveWebPublication` / `ExecuteWebPublication`: scoped grant, configuration/evidence revalidation, outbox and receipt.
- Additive routes: `/api/v1/reviews/workspaces/:workspaceId/editorial-decisions` and `/api/v1/publications/web/...`. The unsafe pre-v1 client-boolean publication route returns 410.
- Server workflow repositories own assignments/decisions; delivery repositories own grants/outbox/receipts; neither belongs in the portable manuscript.

### Freeze and release conditions

Freeze the assurance/authority distinction before schema/API freeze (ADR-021). Delivery remains **Preview** pending PostgreSQL migration tests, real receiver E2E, crash/timeout/retry recovery, privacy, tamper and accessibility evidence. False reviewed seals, missing unreviewed disclosure, reviewer leaks, undeclared/unreceipted transformation and data loss block release even for Preview. Do not advertise a public independent verification service or a cryptographically unforgeable visual badge.

## 2026-10-09 implementation reconciliation — research modules and Draft format

The Studio now writes and validates standalone OMI-SPEC-320@0.2.0 using a
vendored Draft schema, conformance fixtures and semantic checks. This is
implementation evidence against a Draft contract, not a stable 1.0 format
freeze or independent conformance certification. The logical format and
container versions remain separate; the current unknown-field edit/save
fixture protects a tested subset of lossless behavior. A future unsupported
format version remains an explicit refusal, so read-only quarantine and a
post-stable migration policy still need a decision before 1.0.

Discipline-module project records are separate local research workspace data,
not manuscript state. The current module insertion action is being corrected in
[Studio PR #630](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/630):
it inserts the module title and description only, with no implicit transfer of
saved records. A future typed projection requires an allow-list, mandatory structured source
attribution visibly rendered with the excerpt, exact-content/source preview,
explicit confirmation, provenance/loss diagnostics and OMI validation. Local
research data needs a separate persistence/retention owner and failure signal;
no module JSON export is automatically an OMI interchange format. Treat
transcripts and participant data as a distinct confidentiality boundary.

## 2026-10-09 source attribution extension (ADR-023)

Studio-created blank objects remain authoring state. Every externally created
scholarly object inserted into an editable manuscript requires a nonempty,
visible source, prefilled from file/record/provider metadata where available
and reviewed before insertion. Preserve machine provenance separately. Treat
review-confidential and participant identifiers as a security boundary; a
source label cannot waive confidentiality. Current file/clipboard visual import
is in [Studio PR #632](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/632).
Whole-document DOCX/PDF, PKP, HTML/JATS, assets and reference-manager paths
need individual contract mapping and fixtures. Do not make the Draft OMI wire
schema reject older valid documents solely to implement an application import
gate.

### External source implementation coverage (2026-10-09)

The Studio import gate is being rolled out by ingress owner: visual file and
clipboard objects (#632); converted DOCX/PDF manuscripts with source review
(#634); editorial OJS/OMP projections with provider/title attribution and no
private filename in the notice (#636); bibliographic record preview (#635);
and additional allow-listed research fields (#637). OMI containers and JSON
remain read/validated without retroactive source rewriting. JATS is an export
format in Studio today, not a standalone manuscript importer. External HTML
visual objects use the visual path. The PKP reviewer projection remains a
separate anonymity boundary. Adjacent source text is an interim visible
representation; a semantic object-to-source link and exporter fidelity are
still an architecture-freeze decision, not a completed guarantee.

## 2026-10-10 boundary checkpoint

IDML and every other public artifact must project annotations by type,
rendering hint and visibility before writing any story/notes stream. The
self-authored origin declaration remains in portable state but never in a
public or anonymous payload. [Studio #654](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/654)
contains the merged IDML repair; privacy fixture coverage across renderers
remains required by ADR-017/023.

The DOCX source-font mark is a transitional editor compatibility hint decoded
at `extractOmiInlineRuns`, not a frozen OMI AST or scholarly semantic.
[Studio #657](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/657)
characterizes the existing adapter; ADR-004 still requires a versioned
`ContentCodec` before a portable content freeze.

Native server selection belongs in a platform adapter, with bearer-token
invalidation before origin persistence. [Studio #656](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/656)
implements that boundary; native secure storage and origin-scoped caches remain
mandatory follow-up. The continuously published main containers are beta
artifacts. [Studio #655](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/655)
separates beta/commit-addressed tags and triggers readiness on each commit;
RC/stable promotion still needs the E02 exact-commit evidence aggregator.

## 2026-10-11 merged-state reconciliation and remaining gates

The October 10 repairs #654–#657 are merged in Studio main at audit commit `302450babf4390585b006c761731fcc51591424b`. IDML privacy, unconditional readiness triggering, native origin-selection ownership and the existing source-font adapter characterization are implemented. These are partial boundary repairs, not completion of the portable ContentCodec, SecureStorage or exact-commit RC aggregator.

A further audit found public-note leakage in LaTeX/MIF/SLA/XPress Tags and visibility-filter omissions in HTML/JATS/DOCX. [Studio #662](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/662) introduces a non-mutating public manuscript view used by eight renderers. Remove private annotation bodies and known private inline anchors before rendering; retain unresolved references for existing diagnostics. Never save this publication view as portable working state. EPUB is included for anchor privacy although its existing renderer does not implement note-body export. IDML retains its already merged guard. PDF inherits HTML filtering where it uses the semantic HTML renderer; binary and editorial print acceptance still require separate fixtures.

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


## External editor and paid recognition boundary — 2026-10-18

Ordinary EuroOffice DOCX documents remain separate from portable OMI manuscripts. Studio owns the canonical DOCX bytes and revision; the external editor owns its live editing session. Final status-2 callbacks commit with an exact base-revision precondition under a database row lock. Status-6 force saves are immutable recovery snapshots and do not advance the canonical head. They must remain usable throughout a session. Duplicate callback receipts are acknowledged without reapplying; conflicting final saves and late force saves remain downloadable without replacing newer content. The prior canonical content is backed up atomically before replacement. An owner-only recovery list/download exposes these snapshots; downloads do not implicitly restore the head.

The callback service checks an expiring document capability, editor key and fixed HTTPS origin, rejects redirects, caps actual streamed bytes at 25 MiB before full buffering, and validates bounded ZIP/OPC integrity and required XML parts before persistence (25 MiB per expanded part, 100 MiB aggregate, 4096 entries; no ZIP64/encryption/symlinks/DTD/entities). This is not full OOXML schema or rendering-fidelity conformance. The server never logs provider exception URLs or DOCX contents. New launches use `/api/v1/integrations/eurooffice`; interactive clients use `/api/v1/eurooffice`. Legacy mounts delegate to the same services.

Transkribus uses `/api/v1/integrations/transkribus` and `/api/v1/modules/critical-text-edition/transkribus`. A module grant is short lived and the recognition service validates its actor/capability/workspace before reserving a paid intent. The durable intent binds connection ID, configured provider origin, model ID, image digest, purpose, uploaded-image data scope, grant ID/expiry and an account/workspace idempotency key. It contains no image, password, access token or recognized text. Acceptance stores the provider process ID. Network uncertainty or a crash leaves UNKNOWN/SUBMITTING, which must not cause another paid POST under the same key. Duplicate accepted requests recover the existing job. A mismatched payload under the same key is a conflict. The client persists its key before submission. This uploaded-image grant does not authorize automatic confidential manuscript/reviewer export; such a feature needs assignment-scoped authorization first.

A shared platform transport resolves the selected native origin and bearer token on each request. EuroOffice and Transkribus no longer implement their own Tauri/localStorage token paths. Existing native origin switching invalidates the prior token.

Both capabilities remain Preview until real provider and platform acceptance. ADR-024/025 supplement ADR-006/007/008/014/015/016/017. The proposed repair requires merge, migration and CI evidence before it becomes an implemented guarantee.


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
