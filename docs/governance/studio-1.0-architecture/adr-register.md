---
title: Open Manuscript Studio 1.0 — ADR Register
sidebar_label: ADR Register
description: Proposed architecture decision record register for the Studio 1.0 stabilization programme.
---

# OMI Studio 1.0 ADR Register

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

These refinements retain the existing ADR identifiers and acceptance status. Revisit ADR-043 for wider remote authority, host access or persistent execution; ADR-042 for shared disclosure, credential persistence or background release; ADR-012/015 for new identity authority or provider contracts.

## LaTeX note compatibility, exchange review and candidate evidence — 2026-12-27

**ADR-001/004/005/006/008 — persisted Preview fields.** [Studio #1644](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9a130aec4c4c619aa8949dc21c180ce33b7bedd9), [#1645](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f890ed5653182b758ed1749610701e8f534280e3), [#1650](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/de3a741b62b933740797c6422c70428bd13e9725) introduce explicit and nested footnote numbering, note math/citation bindings, bibliography ownership and grouped references. Add an experimental [compatibility profile 2](https://openmanuscript.org/schemas/studio-latex-authoring-2.schema.json) while retaining profile 1 byte-for-byte. The Draft 0.3 annotation admits a nonnegative literal `noteExplicitNumber` (maximum 2147483647), mutually exclusive with the existing custom mark. Validate known fields in current and retained states, including rich note content; retain missing and stale references for manual correction. Nested notes belong to their enclosing annotation. Source intent is descriptive, not an identity claim or a second canonical AST. Authors retain full editing authority; validation does not require resolving every source binding.

**ADR-006/008/009 — exchange preflight.** The application exchange session owns the LaTeX coverage check and consent against the exact captured source sections. Destination-specific warnings apply to the known destination; an unspecified destination includes all relevant warnings. The UI presents findings and asks whether to proceed; stale snapshots or declined consent cancel that preparation. Generic export receipts retain warning codes and outcomes without private filenames or TeX fragments. No implicit compilation, publication authority transfer or new release gate.

**ADR-019/043 — evidence.** [RC15](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/d4ede032105c1d35ba26713f304e474b64576296) has ordinary release evidence, but its [Readiness run](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52001377870) skipped strict readiness. Full exact-candidate E02 acceptance and manual Go/No-Go are not verified; distribution availability and the optional real Docker smoke are separate evidence. Keep the existing required seven workflow runs and 15 manual gates. Do not assign a later main revision's evidence to RC15. No core/container version bump, database migration, API-v1 or PKP connector change.

## Linked LaTeX authoring and private archive boundary — 2026-12-26

**ADR-001/004/005/006/008 — Preview authoring, not a second document authority.** [Studio #1638](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0aef9cbc1fae93fd70dcb9f488f0069f495dc5db), [#1639](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f25a5d6d422236996760287cb8be0c6fe99e0824), [#1642](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/0be24cff6e83b342656db00f180a791edd20b57c) add linked LaTeX block editing, static macro interpretation, native footnotes, multi-file sources, checked writeback and attached binaries including PDF figures. The current opaque editor encoding retains source text in publication-hidden code blocks, JSON-string `omiLatexMap` (versions 1 and 2) and `omiLatexAssets` (original/replacement bytes, digests), and the `omiInlineMath` mark. Publish the separate experimental compatibility profile 1 ([schema](https://openmanuscript.org/schemas/studio-latex-authoring-1.schema.json), [synthetic example](https://openmanuscript.org/examples/studio-latex-authoring/1.json)); it describes decoded known fields, not the canonical OMI AST. Shape and size checks cover current and retained revisions. Stale or missing bindings do not invalidate authoring; only checked replay against the current source permits automatic writeback. Preserve unknown future map versions opaquely within the envelope budget and do not interpret them. Source paths are virtual, and size, hash, collision and reference checks apply before readback/export. The author can continue editing all manuscript content and source; failed regeneration is a diagnostic, not an editing lock. Loss reporting, canonical ContentCodec conversion, interoperable asset storage and independent round-trip evidence remain open. No OMI-SPEC-320, core/container version or database migration.

**ADR-006/008/009/017/042 — private delivery.** The opt-in `% OMI-ARCHIVE/1` `.omi.tex` wrapper embeds the entire unencrypted native OMI ZIP after the visible source, with separate SHA-256 bindings and exact byte length. It is a private recovery artifact, not a publication format, a new authoritative container, or a compiler input. Recover unchanged archives only through validated native import; source edits require review against the matching current snapshot. Use a `PRIVATE-` filename and explicit warning for full backup and original/updated linked source exports; metadata and unpublished attachments stay out of public projections even when a code block is made visible. Reject private wrapper markers/content and `.omi.tex` in generic source transfer or local compiler/LSP input, including a renamed archive; standard `.omi` backup retains the existing private-only GitHub policy. Ordinary LaTeX source and the visible-figure package remain separate; check fidelity before publication.

**ADR-016/017/019/043 — local adapter extension.** [Studio #1634](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b43ec723089beb009dffff6bf5c9f317bfdfcab1) / [#1636](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/ecd35173323641c33ee6c10f1e7412bc5fb6ef0a) add explicit import-request traces across 19 modes. The paired image also offers explicit pdfLaTeX, XeLaTeX and LuaLaTeX builds and selected macro observations. The same image ID, origin, session key, fresh non-root networkless container, quotas and no host mounts apply; LuaLaTeX can execute Lua inside the guest, so shell-escape disabled is not a sandbox substitute. Use fixed engines only. Retain the 6 MiB request, 256 files, 256 KiB/source, 4 MiB total source, 30 s run/observation and 45 s analysis/build; only the `latex` action admits up to 9 MiB response including at most 6 MiB PDF and 10,000 source locations, and up to 32 selected attachments / 3 MiB. Other responses remain 512 KiB. Measurements are advisory snapshots and require reviewed acceptance; compilation is opt-in. The local PDF is a preview, not the pinned publication build, PDF/X evidence or a PKP transfer authority. No API-v1, identity/review or connector change.

Decision refinement: retain private source recovery independent of publication projection, reject generic archive transfer, and keep local compilation opt-in. Revisit before stable profile/AST adoption, guest capabilities, authority or publication fidelity change.

## Paired local toolchain, runtime identity and release evidence — 2026-12-25

**ADR-043/016/017/019 — optional local adapter.** [Studio #1628](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5aa718e9b30855df33336cf99ffb681bceceffaa) and [Studio #1629](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c30bca50e0084eb46a016b443e1d52cb66a991f8) add 13 opt-in native language modes to the six existing pinned browser WASI modes. [Studio #1630](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b5a4b49bb262f9a9aca0b12c5b9029d82e0fb087) adds bounded local project language servers, exact source-only `types` pins in `omi.lock.json`, and explicit instrumented type observations in seven modes. [Studio #1631](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/310be95ac8685da2f08a7a293d647b551be30abd) adds selected-source references and reviewed, single-undo semantic rename; [Studio #1632](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/59c7f6714328f6bef56911bf5d6dc451ba64aeac) adds local function help, formatting and bounded quick fixes/import proposals across 19 modes. Keep these capabilities Preview. The local adapter is not a SPEC-311 server runtime, generic plugin registry or new authority over manuscript state.

Pair through an exact origin and session-only bearer key at the fixed IPv4 loopback endpoint. Probe sends no source. Only explicit run/analysis requests may expose the active draft and checked sibling buffers, bounded at 256 files, 256 KiB each, 4 MiB total, and 6 MiB request / 512 KiB response. Each job uses a fresh Linux container on a local Docker socket; no network, host mounts, ambient credentials or package installation; read-only root, non-root UID, dropped capabilities, temporary scratch, 2 CPUs, 1 GiB memory, 128 processes, two concurrent jobs, 30 s run/observation and 45 s analysis. Completion, formatting and opening a document must never start execution. Static analysis and sampled types are advisory; samples stay in editor memory, and rename/edit proposals require reviewed application against the same snapshot. Exact type pins select only supplied source copies; no package resolution over the network. The author retains editing and review authority.

**Runtime provenance — companion repair proposed.** A mutable local tag cannot identify the runtime behind a persisted scientific result. [Studio #1633](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1633) ([proposed commit](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/3baf232c63e7a0766e226e94de7e851f8ee1f39e)) resolves the fixed tag to the local Docker configuration image ID on first use, pins that exact ID for the bridge session and launches by ID with no pull or fallback. Only a source-free probe may establish the paired identity; the client checks later replies against it. Persist the host-derived ID in the existing bounded `runtime` string for linked visual results, without a profile/schema change. Legacy tag-only records remain readable/editable but outdated; the image ID is local identification, not a signature, registry digest, proof of trust, or reproducible-build certification. Rebuilding requires restarting the bridge and pairing again.

**ADR-019 — evidence.** The mandatory aggregate `Build` still depends on `Compile and test Studio` and the existing seven other jobs; [Studio #1630](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/b5a4b49bb262f9a9aca0b12c5b9029d82e0fb087) adds Java 17/.NET 10 setup and the project LSP stdio tests to the compile job. Those tests are required as part of Build; the separate real Docker smoke exercises the actual 13-mode container and seven observations and remains operator/development evidence. Do not equate stdio/mock results with target-device Docker/browser-webview isolation, or make a failed/missing required run advisory. Exact-candidate CI, real Docker and native/browser pairing acceptance remain separate. No OMI core/container version, database migration, API-v1, identity/review authority or PKP connector modification.

**Implementation checkpoint (ADR-042) — read-only GitHub history.** [Studio #1628](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/5aa718e9b30855df33336cf99ffb681bceceffaa) adds repository/path/head line history and branch-distance reads against the fixed GitHub API using the user's existing transient credential. No source draft is sent for history and the response grants no edit, transfer or identity authority.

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

Revisit ADR-036 before an accepted projection profile, automatic publication, shared approval authority, provider CAS or mobile rescue; ADR-016/019 before changing actual mandatory checks or claiming native acceptance; ADR-039 before expanding provider authority or publishing a conformance claim. No OMI core/container or research-project envelope version, Tiptap boundary, application-state ownership, API-v1, database migration, PKP connector contract, mandatory E02 gate or Stable promotion follows from this checkpoint.

## Linked research review and publication projections — 2026-12-22

**ADR-036 refinement (ADR-005/006/008/013/017/019).** [Studio graph review](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/32a30d18417408a3cac2c57ccf9b9ddb329cbd90), [checkpoint](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/184e2fabcd19e827056f54133e0b6e4225ae5de5), [autosave](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7e19e75b50d5bcc076a148707b4409e2f16fd052) and [readback](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f87112317400b19bef849db7e5939ff01214552f) realize explicit three-way graph conflict review for one bounded inline resource. A private versioned checkpoint is an auxiliary artifact; it binds all three fingerprints, mode, choices and bounded undo/redo, not authorship. Local autosave belongs to the device/account/workspace/panel/comparison/mode, with revision-checked transaction, expiry (seven days), explicit resume/delete; never a competing project authority or automatic merge approval. The optional earlier remote full copy is private. Selected-file readback receipts attest only observed byte size/digest after a write, not provider durability, identity or freshness. Reject whole-project silent migration at a linked write target; [Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) proposes canonical-only safe parsing and explicit unlink recovery. Keep the existing ordinary import path. A non-atomic OS-file race remains. Revisit for atomic provider writes, multiple resources, archive support, cross-account/shared review authority, new checkpoint versions or durable recovery claims.

**ADR-036 publication refinement (ADR-008/009/017/019/021/022).** [Studio #1601](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1729138333566a06146d439180ebd09cf0796353) produces only explicitly selected public JSON under the experimental 0.1.0 profiles ([OMI #421](https://github.com/open-manuscript-initiative/omi/commit/996ffffa4cfd13101a9afa6a508d2f2f12ae63d0), [OMI #422](https://github.com/open-manuscript-initiative/omi/commit/ff4a8cd2c453963557ce81a54cdeb7e7d1fcff8f)). Source, selection, resource and output are exact-byte bound; change requires new review. Separate full private evidence from artifact, require warning and deliberate save. The temporary mechanics result table is not a new durable resource. Reject implicit disclosure of private project data and any claim that a local approval proves reviewer identity, permission or anonymization. Keep source and manuscript editable. Revisit before a normative profile, automatic or service-side publication, access/host/index/update/withdrawal changes or Stable promotion. Existing release gates stay mandatory and advisory suite results cannot replace exact-candidate evidence.

## Mechanics compatibility, project operations and Open Compute — 2026-12-21

**ADR-008/022/036 — mechanics compatibility and edit binding.** [Proposed Studio #1590](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c10baa761c27b2e071c4d84434080a1c42ae47e4) maintains classic case/resource v1 and introduces v2 for the five strength kinds. Keep known mislabeled v1 migration with raw cache backup, no implicit downgrade, one mechanics descriptor plus opaque resources in the existing 0.1.0 envelope, and raw recovery export for unreadable data. Bind ordinary payload edits to project and resource IDs/type/media/version (SPEC-360 REQ-PRJ-025–027); preserve unrelated metadata and select only after local persistence. Revisit for new case/resource versions, multiple mechanics resources, archive members or direct provider authority.

**ADR-039/017/043 — Open Compute lifecycle.** [SPEC-311 Draft 0.1.0](https://github.com/open-manuscript-initiative/omi/commit/33f5855637a1f5e546b092d088298b3538dabd2d) is active, replacing the former reservation. Its 39 groups refine experimental PDF interoperability. Existing direct non-confidential data path, scoped personal/institutional authority, explicit approval, result verification, bounded recovery/deletion and no automatic fallback remain. Local code execution is separate. REQ-OCI-032–033 strict parser gaps and operational isolation/independent evidence are open. Revisit for new operation, confidential scope, durable recovery, multi-tenant or Stable claim.

**ADR-019 — scope of evidence.** [SPEC-350/360 Draft 0.3.0](https://github.com/open-manuscript-initiative/omi/commit/4a648541679354b0a5a2eee377b8dc7cd20a1f44) add scoped evidence and edit/recovery requirements. [Nextcloud/adapter tests](https://github.com/open-manuscript-initiative/omi/commit/26a6bbacb571f26ba1e986640bd6bb9d1dc37f62) support bounded recovery; reference archive and receipt checks do not certify Studio archive support or production provider transfer. Keep the existing exact-candidate E02 contract and separate module/profile evidence. Revisit before a required-gate or capability promotion.

## Code authoring, local execution and research projects — 2026-12-20

[Studio #1572](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ac6728a57b743fa114fe7ae3dfb7161a2af8efb) · [#1574](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/4c5f0f5f53f532ea0c0aa998cbcfc3674c9b04fc) · [#1576](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f90f40a95f92f8115b967cefb3f2cc656d72806) · [#1585](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/401c9c248f913a685737056c7f56bb43e403898a) · [#1586](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/727016865c5c60bd612790e7b2288aac3eba2daf)

The local execution proposal in OMI #392 was originally numbered 041. Cite it as **ADR-043**. Earlier 041 references concerning images continue to identify [JATS delivery](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/82d41af73c1a926bbbe94c3a36a5c58d708e93eb/docs/architecture/adr-041-jats-images.md).

**Proposed ADR-043 — local code authoring and scientific execution.** Refines ADR-001/004/007/008/016/017/019/020/039. Adopt a separate experimental compatibility profile for existing persisted code metadata; keep the portable AST migration and core/container versions unchanged. Local intentional scientific execution is a bounded guest capability, not a general plugin registry or server execution. Review when engine/package/host access, public result semantics or platform isolation changes.

**Proposed ADR-042 — GitHub local project exchange.** Refines ADR-008/013/014/017/019/023/036. Permit selected source exchange with a transient user token and exact explicit approval, deny full packages to public repositories and shared manuscript source uploads pending server authorization. No remote authority over manuscript identity/history. Revisit for background/sync writes, shared disclosure, persisted credentials, new destinations or stable promotion.

**ADR-036 implementation checkpoint.** Mechanics project resources use Draft 360 and a project-scoped cache; retain legacy input backup, resource identity and opaque members. Project switching changes the contribution source identity. No claim of cloud synchronization. Revisit on external archive members, concurrent edits or multi-module project composition.

Status: proposed companion Studio repair; verify merge, exact-candidate CI and deployment/device/provider evidence separately. No core schema or container version bump, database migration, new Studio API endpoint or change to mandatory E02 workflow classes. Preserve author editing.


## ReadCube personal library access — 2026-12-19

**ADR-008/014/015/017/019 — proposed refinement.** [Studio #1571](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f98d24957ad35df94eed6db962f63a7e88c0696) adds a distinct personal metadata ingress; [Studio #1573](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1573) ([proposed source](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6f95a043a8b434cb61d64105ccc13a25cde2f18b)) constrains it. Use the existing OMI bibliographic records and stable citation IDs; local CSV/RIS/BibTeX exchange is independent of the optional Enterprise API. The canonical v1 connection, grant and sync routes share the legacy handlers. Issue a one-use, 60-second server grant for the authenticated actor, fixed endpoint, current connection version and operation; the purpose and capability are fixed to personal library metadata read, with no manuscript or confidential scope. Do not treat this as general document ExecutionGrant authority. Keep credentials encrypted and bound to endpoint/auth mode, enforce pinned public HTTPS and bounded mapped responses, audit no content, and apply reviewed changes locally. No remote write, background scheduling, automatic deletion or replay. Grants fail closed on restart or instance mismatch. Legacy sync without a grant fails closed, requiring a matched rollout. Enterprise remains Preview until live licensed-provider and native-device acceptance. Revisit before changing protocol, scope, topology, or promotion; no new mandatory release gate is implied by this proposal.

## Image v3, local HTR and release handoff — 2026-12-17

**ADR-040 — Image authoring v3 (proposed refinement).** [OMI #385](https://github.com/open-manuscript-initiative/omi/commit/399018ab2f7d42d2aa43c12c9d6e666aac6021c8) · [Studio #1542](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9e88a201160cf39eabe673211421e367dec2e485). Register the optional [v3](/schemas/studio-image-authoring-3.schema.json) raster-only tone extension alongside unchanged v1/v2. Nonidentity advanced tone enables v3; tracing requires reset first, and perspective is optional. Validate ordering, bounded curve and cross-asset rules beyond schema. Current neutral reset may return to v1/v2 or no profile, but unknown or retained history is never discarded. Public rendition, core/container and editing ownership remain unchanged. Revisit for colour-managed output, new transforms or compatibility changes.

**ADR-022/036 — local research tool refinement (proposed).** [Studio #1543](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/c23be9207b9af202dd8cbaa6884df9e542240e27) · [#1545](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/7de7b092cc170255bf73cdd649052f38a1dbd32b) · [#1556](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/464f8007f944fe37a076adc7d7db7789d042cd0a). Portable palaeography JSON v1–v7 owns reading/geometry records; source copies and HTR tool checkpoints are separate. A local account/workspace/module selects the reusable HTR cache; each hand/direction/profile has its own weights and undo checkpoint. Explicit opt-in local persistence and separate model backup are allowed; no implicit transfer or manuscript ownership. Model deletion and file erasure are separate from removing a source or a project; learned information may remain. Keep CAS, version/identity validation and manual reviewed provenance. The accepted SPEC-360 project-resource target is unchanged. Revisit before project-scoped/cloud storage, sharing, new portable format, automated insertion or Stable promotion.

**ADR-019 — required collaboration job replacement.** [Studio #1559](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/06506176da2120b10dd2ac807df8740ff5d3b9a9). Retire the separate synthetic demo; require `Collaboration proxy checks` instead of the former demo job, with no relaxation of the remaining exact-SHA workflow/artifact or operator evidence. Production collaboration authority and durability remain; confirm proxy migration and real collaboration on the target host. Revisit for another required job/authority change.

**ADR-016/019 — Play handoff clarification.** [Studio #1554](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f339663210fa441539e39c16c2de29011d3ebdb1). A signed AAB and accepted track edit are intermediate results. Default defer review in Play Console; explicit manual automatic review requests depend on Google's authorization. Verify availability separately. No new E02 workflow class, waiver, signing or production-track promotion.

## Scan authoring v2 and exact-candidate Press evidence — 2026-12-16

**ADR-040 — Image authoring v2 (proposed refinement of v1).** Register [v2](/schemas/studio-image-authoring-2.schema.json) as an optional versioned authoring extension alongside the unchanged [v1](/schemas/studio-image-authoring-1.schema.json). A raster original plus four ordered, normalized points defines rectification before the existing recipe and optional trace. Retain the original and immutable revision history; validate geometry and asset identity beyond schema validation. Unsupported versions are rejected for editing, not reinterpreted or discarded. A current edit may explicitly return to v1 when perspective is removed. Public rendering still uses only the derivative. Revisit for any other geometry/compatibility change or core promotion. Source: [IMG-04](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/6ffd5523dd737fe8d4cc0f4da81a085319383da3).

**ADR-019 — clarify existing Press evidence.** The [7 December](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a88824bec947fb8b962ecff2030921cbf88a25ca) E02 contract already requires the ordinary `press-production.yml` workflow. Its jobs and attempt-bound long-issue archive remain mandatory. Strict actual SVG/PDF fidelity diagnostics are separate, manual evidence in `press-vector-fidelity.yml` with their own failed or successful result and candidate SHA. They cannot substitute for or poison the required workflow inventory. A gate-scope change still requires a separate decision.

## Editable images, JATS delivery and PDF evidence — 2026-12-15

**ADR-040 — Image authoring v1 (proposed; ADR-001/003/004/008/018/023/035).** Use the [versioned extension](/schemas/studio-image-authoring-1.schema.json) at `visual.imageEditing`, not editor JSON or a new container. Keep original, optional editable vector and derived asset distinct. Unknown edits must not be silently rewritten. Revisit before a breaking edit or promotion to the core schema.

**ADR-041 — JATS image delivery v1 (proposed; ADR-009/010/014/015/017/038).** Negotiate [image capability](https://openmanuscript.org/schemas/omi-jats-images-1.schema.json) and [static SVG](https://openmanuscript.org/profiles/omi-svg-static-v1.json) for the inspected publication. A capability grants neither write permission nor publication. Revisit before changing admissible bytes, destination scope or access policy.

**ADR-009/019.** Keep strict PDF vector diagnostics separate from E02. Unit checks and a reproducible fixture do not attest to the rendered geometry, colour or PDF/X conformance.

## External PDF processing and publication evidence — 2026-12-14

[ADR-039](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/47f30412f50c2707b8fb4ec91c49f04b6ae64004/docs/architecture/adr-039-open-compute.md) (proposed; experimental providers) · OMI-SPEC-311: Reserved / Exploratory · OMI-SPEC-230 `0.4.0` Draft · OMI-SPEC-240 `0.4.0` Draft

**ADR-039 (refines ADR-008/009, 014–017 and 019).** Keep local preview, paired workstation and isolated shared processing. Permit a separate, explicitly chosen direct export of non-confidential HTML. Never fall back to another processor. Institutional issuance binds membership and input; personal eligibility does not authorize an assignment. A personal provider checks its own key. Relaying that key through Studio would broaden its trust boundary. Revisit before confidential use, new operations, durable recovery or promotion. The 311 reservation grants no conformance status.

**ADR-010/019/021.** Separate delivery, public readback and rendered fidelity. REQ-PUB-025/026 require scoped receipts and partial outcomes. REQ-RPP-251/252 separate identifier text from its target. These checks supplement E02; changing mandatory gates requires another decision.

## Processing permissions, reader exports and Windows installation — 2026-12-13

**ADR-015/017 — API and trust.** Apply additive v1 to processing policy discovery and validator connection checks. Retain the old paths as shared handlers. A single compatibility GET on the selected server requires a Studio `404 NOT_FOUND` response, the original deadline and unchanged credentials. A denied or unverified policy cannot authorize a shared upload. Never retry a processing POST on a different route or processor. A reference sample and the finished PDF require separate evidence (ADR-009).

**ADR-005/007/009 and [Studio ADR-028](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/5fecb6d297747f8da34b2cd6040bd52a77a7e38b/docs/architecture/adr-028-draft-exchange-capability-permission-models.md).** Viewer export does not grant mutation rights. Only an explicit PDF request establishes a local export checkpoint. A matching PDF and sidecar attest to the captured inputs, not peer consensus or editorial approval.

**ADR-008/016/017/019.** Keep the offline print program separate from user files. Revisit before caching manuscripts or supporting offline editing. Windows machine-wide defaults must not inherit user-writable installation paths. Installed upgrade and retention checks strengthen the Windows job; changing the candidate matrix or support tier needs a separate decision.

## Local publication processing and OJS delivery — 2026-12-12

ADR-008/009/016/017/019: record browser preview, explicit paired workstation execution and hosted processing as distinct capability paths. Signed desktop bundles and catalog entries authorize only compatible reviewed code distribution; pairing authorizes the chosen work, not publication or a new Stable claim. Private workspaces, process cleanup and package verification are separate from physical host isolation. Keep the existing build identity and exact-byte parity across synchronous and asynchronous verification; a local budget refusal must not lower verification or change destination.

ADR-010/014/015 and Studio ADR-038: distinguish native OJS issue-galley writes from article proofs and from final publishing. Require fresh inspection after an uncertain result. Article JATS images are separate digest-bound payloads with individual native access controls.

[Workstation](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/e2bdf6f9461887c14fced8f7a843313a0fee6445) · [Job workspace](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/73a5e0ee9edac0a83a01dd4b8574b0dd0d301) · [Canonical bytes](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/639e4135b102a41ac932773a02ec199e1a72a4cf) · [Issue galley](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/da1569013f323dd6af451df11adf8f129409f0f8) · [JATS images](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/99b93f8bd92ee5d2ef5c7ce55fdcf5a0a78bd0b7)

## Translation and PKP PDF proof delivery — 2026-12-10

ADR-004/005/007 and Studio ADR-029: the local 0.2 extension uses ordered target IDs and review digests without making editor paths canonical. Preserve 0.1 evidence as history on translation writes under 0.2; do not infer a group approval or scientific peer review. ADR-011/017/023 continue to govern audience projection.

ADR-010/014/019 and Studio ADR-038: distinguish live OJS handoff, the separate Preview OMP proof adapter and the offline SPEC-230 reconciliation profile. A native receipt is evidence of delivery only; a reuse report is weaker than matching native IDs observed twice. Avoid automatic replay and retain the existing E02 promotion policy. Revisit for a deployed durable delivery ledger, chapter-specific evidence, live OMP parity or mandatory SPEC-230 aggregation.

[Studio #1380](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/77298e83a400eb2ecc95e4f9e9b3ec9cb18d08b5) · [OMI #367](https://github.com/open-manuscript-initiative/omi/commit/7b3ab3cd274b63c057b873ec9324eaee324df2ab) · [OMI #370](https://github.com/open-manuscript-initiative/omi/commit/05a65bafdbf97133964402500fb76671f1f70b4b) · [OMP #39](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/e9f7133861fb5a20f0e099d68ba852c16e9355b5)

The proposed Studio correction for legacy review readiness and exact proof receipt checks is [Studio #1384](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1384). Treat those checks as implemented on main only after it merges; this documentation does not establish a deployed result.

## RC8 architecture checkpoint — 2026-12-08

ADR-005/006/007/015/017: separate revision-bound layout persistence from authoring and apply the existing additive API policy to the publication endpoints. ADR-008/023/035: distinguish a visible SVG snapshot from explicit inclusion of editable research data; do not promote the Studio field to a normative OMI contract. ADR-009/010/014/019/038: journal EPUB is a capability-negotiated Preview output, with native permission, exact artifact validation and no implicit publishing. Review Draft 360 and 240 coverage by profile before any promotion.

## RC7 architecture checkpoint — 2026-12-02

ADR-006/013 distinguish acknowledged recovery, verified overwrite and atomic new-copy creation. Interrupted staging copies are opened explicitly after validation and never become overwrite targets. ADR-008/019 retain separate browser, native and release evidence; ADR-001/004 retain schema and codec ownership.

OMI-SPEC-340 Draft 0.8.0 adds exchange, independent validation and conformance-review contracts. Track Studio coverage and independent evidence per profile; the Draft is neither a Stable capability nor a new RC gate. RC7 retains OMI-SPEC-320@0.3.0.

[#1148](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/24b1dfd1c537343e8479b30b0edc5a9781b0ee04), [#1141](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/89a57c2a443e865ed955193cd51dab3f4fd981e9), [#1144](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/9ed1fa7cc03372954cc9c06baca7938d308df19a), [#1146](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a50dd82d0a22a25b23312b235b0b6ad5e312270c), [OMI #344](https://github.com/open-manuscript-initiative/omi/commit/14501118cbba4e4dd12bc85f26944037b58fc686).

## Live publication editor → OJS — 2026-11-18

ADR-038 refines ADR-009/010/014/017/019/032/037: optional HTML/PDF selection, immutable live style input, exact per-file receipts and explicit partial-result reconciliation. It grants neither native OJS approval nor an external peer-review seal. Revisit for frame-rendition export, OMP support, persistent receipts or batch outbox/atomicity.

Select HTML and/or one PDF mode, preview, then explicitly confirm. Native Production inspection and the existing workflow token are required. A changed local source/style/server invalidates the prepared group. Each native file transfer remains atomic independently; confirmed earlier files survive later failure. Reinspect before retrying, without automatic replay or publication. Existing schema/container/build/connector versions and database migrations remain unchanged.

Maintainer-approved direction; proposed implementation pending companion merge/CI, with deployment acceptance separate. [Studio ADR-038](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/426247b82fd5f3f25167aa020f4b655f155dae6a/docs/architecture/adr-038-live-publication-ojs-handoff.md). [Studio PR #933](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/933).


## Editorial production and connector reconciliation — 2026-11-18

Keep the new native copyediting/proof workflow and external OJS authority. Canonical production and connection editorial APIs use additive `/api/v1` mounts; old paths share the same handlers with deprecation links. Zod request/response DTOs generate checked OpenAPI and client types. A semantic production repository port keeps row locks, CAS, immutable files, source acceptance and the existing atomic delivery/outbox claim in the persistence adapter.

Native READY is an exact-source/exact-artifact delivery gate, not scientific acceptance or an editing lock. Authors may edit every document part; changed proofs need renewed approval. OJS workflow/metadata are versioned profile extensions behind `omi-publishing-editorial/1` capability discovery and native authorization. Current OMP explicitly reports these new operations unsupported; existing OMP flows remain. No complete connector freeze, new external review assurance, automatic metadata replay or distributed transaction is claimed.

Status: proposed coordinated repair pending merge/CI. Keep the existing reviewed production-table migration; this repair adds none. Production/OJS deployment and real workflow acceptance are separate from repository tests. New tests strengthen the existing gates, not a gate waiver. Existing OJS exact-candidate manual gates must include the new workflows and exact plugin/package identities; the six PKP E02 jobs and current receipt requirements remain mandatory. OJS 1.8.3 package/native-install checks do not by themselves certify live workflow operation.

[Studio ADR-037](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/7e79e002d1d06c46fef60e40c1dd09017d946d82/docs/architecture/adr-037-editorial-production-and-connector-contract.md) records contract, alternatives, rollback and revisit triggers. Refines ADR-005/006/009/010/014/015/017/019/021/032/033. Proposed implementation: [Studio PR #932](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/932).

ADR-037 is the proposed implementation decision refining the listed ADRs. Revisit for a persisted production-model change, OMP parity, remote metadata replay, new proof types, external assurance or capability promotion.


## Research-project contract reconciliation — 2026-11-15

ADR-036 (accepted target) refines ADR-022 with portable project ownership and future direct storage. The bounded inline-JSON repair aligns the actual envelope, preserves unsupported data and original prototype input, and separates project opening from graph import. Local cache success is never provider confirmation. Revisit for new resource types, archive members, direct-provider transfer, concurrent updates or public projections; retain ADR-008 loss/migration and ADR-019 evidence requirements.

Status: proposed coordinated repair pending companion merges/CI; deployment and provider acceptance remain separate. No manuscript/container generation change or database migration.

[Contract, compatibility and current implementation](https://openmanuscript.org/docs/specifications/research-project-model/#20-implementation-status).


## Text-box and research provenance — 2026-11-13

ADR-035 refines ADR-001/002/004/008/018/019/022/023: canonical Draft byte provenance, separately versioned experimental text-box content, retained legacy/future payloads with explicit supported edits, and reviewed graph contribution with external-source or own-work assertions. Reject divergent schemas, relabelled editor JSON, implicit graph publication and general author-editing locks. Revisit on profile/codec vocabulary, source synchronization or authority-bearing evidence changes.

Status: proposed coordinated repair; merge/CI and deployment acceptance remain separate. No database migration, container-generation change or new review authority.

[Profile, decision and acceptance scope](https://openmanuscript.org/docs/governance/studio-1.0-architecture/text-box-and-research-provenance-2026-11-13/).


## Privacy/API boundary repair — 2026-11-08

ADR-034 refines ADR-012/015/016/017/019: additive v1 privacy/account-copy contracts, shared legacy facades/quota, strict Zod-generated OpenAPI and client types, application/repository separation, standard errors/correlation and selected-origin native transport. The identity database stays account/authentication authority. Operator controller facts neither certify compliance nor grant identity/editorial/review authority; the overview remains explicitly partial.

Reject a breaking URL rename, separate legacy policies, complete-user serialization and a full-rights-export claim. Keep mandatory privacy/API evidence under existing exact-candidate release gates. Revisit on export-scope/schema expansion, shared/review data disclosure, new identity authority or legacy removal. Status: proposed repair pending companion merge/CI and separate deployment acceptance.

[Studio ADR-034](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/2f65195633542fe194c9dc37760fd47ecfb95a46/docs/architecture/adr-034-privacy-api-and-account-overview.md); [Studio PR #886](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/886).


## PKP support and release evidence — 2026-12-10

OJS 3.5.0-4 through 3.5.0-7 are in the Stable acceptance scope. OMP remains Preview for the same four versions. E02 requires eight version-specific results and archives. The v1 receipt requires 15 manual gates, including the new `ojs-3.5.0-7` gate.

Refines ADR-010 and ADR-019; [Studio ADR-033](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-033-pkp-support-and-release-evidence.md) records this proposed reconciliation, consequences and revisit conditions. [Current support decision](https://openmanuscript.org/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/).


## Publication rendition boundary — 2026-11-04

ADR-032 clarifies ADR-004/005/007/008/009/018/019/021: the canonical source and a separately editable publication rendition can coexist. Record source revision and rendition/build lineage internally; name/ORCID is visible author credit, not a revision identifier, signature or review grant. Modified publication content cannot inherit assurance solely from a source reference. Missing mapping/evidence must not be addressed by locking author editing.

[Inspected source, decision and acceptance work](https://openmanuscript.org/docs/governance/studio-1.0-architecture/publication-renditions-2026-11-04/).




## Outbound security and acceptance checkpoint — 2026-11-02

Refine ADR-012/014/016/017 with the two-layer outbound policy and compatibility restrictions; refine ADR-019 with separate issue, source-test, operator and exact-candidate receipt states. Alternatives, consequences and revisit conditions are recorded in the linked checkpoint and Studio ADR-031. No new private-address exemption or stable support promise is approved.

**Current evidence authority:** [reviewed security/acceptance checkpoint](https://openmanuscript.org/docs/governance/studio-1.0-architecture/security-acceptance-2026-11-02/). Its dated status supersedes older claims below that #765/#774 are open or that connection-time pinning has no implementation. Historical findings remain historical; closed issues do not supply missing RC receipts.

> Historical checkpoint: **2026-11-01**. Earlier checkpoints are historical where superseded. Proposed repairs require merge/CI; real acceptance remains separate.

## Session, integration and release evidence reconciliation — 2026-11-01

Reviewable repairs: [Studio #813](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/813) · [Studio #814](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/814) · [Studio #815](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/815) · [Studio #816](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/816) · [Studio #817](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/817). During the repair, [Studio #812](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/812) merged the E02 collector. #817 reuses that existing latest-attempt/same-SHA/job/archive gate (including OMI-SPEC-320 conformance), adds candidate-only build/review and binds actual publication bytes/manual receipt; it does not introduce a competing workflow inventory.

The following refinements are recorded in [Studio ADR-030](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-030-session-integration-and-release-boundaries.md), pending companion merge and CI.

| ADR / question | Decision | Alternatives / reason | Consequence / revisit condition |
|---|---|---|---|
| 014/016/017 — remote Office authority? | Opaque sandbox at element and HTTP policy, no API self connection; exact window/channel + null origin | API-origin `allow-same-origin` rejected; separate cookieless host valid but not required infrastructure | Matched rollout and real browser/native acceptance; revisit provider need for storage, never weaken API-origin isolation |
| 004/005/006/007 — tab/session owner? | Application manager, active-store projection, pending/selection recovery; per-ID native save binding | React manuscript list/global path rejected; no state-library rewrite | Retain checkpoint-on-switch; revisit editor focus/undo and validated scoped-handle restoration; no portable session fields |
| 014/015/020 — registry API version? | Additive v1 plus shared legacy router/service/repository; declaration is not grant | Payload version alone insufficient; no general executable runtime | Owner/parity tests; revisit public DTO or lifecycle expansion with explicit version policy |
| 007/018 — may previews rewrite historical evidence? | Preserve exact historical snapshots; explicit current-document serialization profile + shared golden | Silent v1 canonicalization change or destructive history rewrite rejected | Larger historical parts bounded by quotas; future normalization requires separately versioned evidence-preserving conversion |
| 016/017 — production PDF fallback? | Required socket, dedicated worker local executor | Same-user API execution rejected in production | Missing worker disables PDF only; real systemd/ACL/network/limits gate. Revisit supported deployment topology |
| 019 — what permits RC publication? | Exact prior build SHA/file hashes + trusted workflow results + complete owner/manual receipt + strict issue gate | Green markers/issue closure/rebuilt different bytes insufficient | No missing-evidence promotion; attestation is not independent certification. Revisit gate scope and workflow/artifact contract changes |

No OMI schema/container generation, database migration or general manuscript editing restriction is introduced. The previous claim of pending-change loss on tab switching was not established: that path already checkpointed. The global save-location defect and historical v1 digest change were verified by concrete regressions.


> Current reconciliation: **2026-10-31**, below. Earlier checkpoints remain historical where superseded. Proposed repairs require merge and CI; local evidence is not deployment acceptance.

## Draft translation, exchange and authority checkpoint — 2026-10-31

This refines existing ADRs after Studio [f41dadf](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/f41dadf07f566ea782e9eaf3193271ff9def8e12), retaining the original dependency direction. The coordinated repair is proposed until reviewed/merged; [Studio ADR-029](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-029-translation-export-and-application-boundaries.md) records concrete implementation boundaries.

| ADR / question | Decision | Alternative and reason | Consequence / revisit |
|---|---|---|---|
| ADR-011/017/023: may reviewed translation disclose private notes? | No. Public-note predicate before output unit collection/readiness, both HTML modes, current visibility. Keep private manuscript/history/translation data. | Dump all reviewed alignments or delete source notes: rejected for privacy/data loss. | Mandatory negative export gate; private units do not block public proof. Revisit explicit new audiences; anonymous review remains separate server projection. |
| ADR-004/005/007: who owns translation commands and anchors? | Session-port application commands, Zustand/auth composition facade, existing checkpoints. Current profile/path locators are experimental. | New store/history product or freezing editor JSON paths as semantic anchors: unnecessary/unsafe. | Plain-session and store/reopen/revert tests; unknown profiles opaque. Revisit canonical 170, ContentCodec or versioned locator conversion. |
| ADR-008/009: who owns exchange-report execution? | Application `ExportExchangeSession` owns warning/inspection/delivery-state/failure lifecycle; UI selects/composes existing renderers and delivery. | React as report authority or wholesale renderer rewrite: rejected. | Complete registry/streaming/remaining callers still open. Revisit new formats, audience or target validation. |
| ADR-007/011/012/017: collaboration authority? | Current accepted DB membership + ACTIVE account; each message and 15 s idle recheck, 5 s deadline; read-only downgrade, fail-closed expiry/revocation/unavailability. | Portable authorship/admin label/client boolean as grant: rejected. | Single-node whole-manuscript profile; no implied editorial/segment grant; reconnect cannot bypass denial. Revisit federated/multi-node authority, translator scopes and revocation SLA. |
| ADR-001/008/019: do the new reports establish conformance? | Keep validation, exchange, self-assessment, bounded core-review and publication-build artifacts separate. Incomplete/unapproved coverage remains indeterminate. | Envelope validity, copied validator or a passing local suite as independent/Stable proof: rejected. | Exact versions/subjects/freshness/exclusions and existing RC gates; newly revised core Drafts do not alter producer declarations. Revisit approved canonical profiles and independent evidence. |

No schema/container/API-v1 rename or DB migration is implied. Normal manuscript editing stays available, including deletion and replacement of imported content.

## Security boundary reconciliation — 2026-10-30

These refinements apply to ADR-012/015/016/017/019 and supersede less specific historical checkpoints. Facts are verified against Studio [`540f67a`](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/540f67a018b200d21c5c74d98c3fe80ada8260c6). The coordinated repair is a documentation/test proposal until merged; it does not claim host controls have been deployed.

| ADR / question | Decision | Alternatives and reason | Consequences / review trigger |
|---|---|---|---|
| ADR-012: what authorizes administrator bootstrap? | ACTIVE allow-listed local account plus linked OIDC/SAML boolean-verified matching email. Explicit central operator candidates also require ACTIVE verified federation. Older grants need private review; authentication evidence is separate from scholarly/review authority. | Reject email-only bootstrap, any-SSO linkage and username-derived verification: they do not prove the allow-listed address. Avoid a replacement identity model. | Trusted IdP reauthentication, second-owner recovery and audit; never fabricate claims. Revisit on issuer/claim policy, account-email change or a designed break-glass mechanism. |
| ADR-015: what protects legacy/v1 cookie writes? | Global exact-Origin policy for unsafe cookie requests, structured 403/no-store. Rate/session gates before applicable large parsers. Additive v1 strategy remains unchanged. | CORS alone, path-wide integration exemptions and weakening checks for older clients are rejected. | Update script/native client contracts and test both surfaces; no mass route rename. Revisit new cookie clients, form routes or additional v1 mounts. |
| ADR-016: what does the native marker mean? | Marker plus nonempty bearer bypasses only Origin; downstream validates bearer first and cannot fall back to cookie on invalid bearer. Native runtime remains a platform adapter concern. | Marker as authentication or implicit trust in Tauri Origin is rejected. | HTTP positive/negative regression; secure storage/origin-scoped caches remain open. Revisit transport/auth-handoff changes. |
| ADR-017: how are PKP and PDF boundaries enforced? | Exact POST review-launch exceptions retain session, HMAC/nonce/expiry/scope verification. PDF quota 1/2 active, 12/100 retained per user/process; 429/503 and retry header. Environment allowlist minimizes inherited secrets but is not an OS sandbox. | Blanket connector exception, unbounded jobs, full env inheritance or calling process-local quotas global are rejected. | Keep working code; require worker filesystem/resource/network isolation and connection-time egress acceptance (#774/#765), distributed quota before multi-instance support. Revisit topology, renderer or connector protocol changes. |
| ADR-019: what evidence blocks promotion? | Fast unit security gate plus server HTTP/bootstrap contract suite; real deployment/IdP/PKP/native evidence and exact-candidate aggregation still mandatory. Preview does not waive security. | Helper/static tests alone, mocked database as integration proof or green env-filter tests as sandbox proof are rejected. | S01–S05 in PR plan, with controlled rollout/recovery. Revisit capability promotion, new subprocess or evidence-aggregation changes. |

[Security rollout and recovery](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/server/security-contract-rollout.md) specifies errors/exceptions and operational limits. No OMI/container version or DB migration changes. All manuscript parts remain editable; service admission and publication authorization do not become document-editing restrictions.


**Date:** 2026-09-19

**Interpretation:** these are **proposed decisions**. Moving an ADR from Proposed to Accepted is part of the Phase A architecture freeze. Inclusion in this register does not retrospectively approve a decision without project review.

## Status summary

| ADR | Decision | Proposed freeze status |
|---|---|---|
| ADR-001 | OMI file-format source of truth | Accepted |
| ADR-002 | Schema and version fields | Accepted |
| ADR-003 | Compatibility and migration policy | Accepted |
| ADR-004 | Tiptap ↔ OMI content boundary | Accepted, conditional on AST-profile freeze |
| ADR-005 | Application-state ownership | Accepted |
| ADR-006 | Persistence authority and document session | Accepted |
| ADR-007 | Revision/history model | Accepted |
| ADR-008 | Importer/exporter contract | Accepted |
| ADR-009 | Publication pipeline | Accepted |
| ADR-010 | Publishing System Connector API | Accepted |
| ADR-011 | Peer-review domain and anonymity | Accepted |
| ADR-012 | Identity boundaries | Accepted |
| ADR-013 | Storage abstraction | Accepted |
| ADR-014 | Integration capability and permission model | Accepted |
| ADR-015 | Backend API versioning | Accepted |
| ADR-016 | Cross-platform adapter boundary | Accepted |
| ADR-017 | Security trust boundaries | Accepted |
| ADR-018 | OMI container, provenance, and signatures | Accepted, conditional on OMI-SPEC-330 fixtures |
| ADR-019 | Stable/preview capability policy | Accepted |
| ADR-020 | General executable plugin runtime | Deferred |
| ADR-021 | Website publication assurance and editorial authority | Proposed; delivery remains Preview |
| ADR-022 | Research module project and manuscript contribution boundary | Proposed; partial implementation in Studio PRs #630/#631 |
| ADR-023 | External object source attribution at Studio import boundary | Proposed; staged import coverage in Studio PRs #632/#634–#637 |
| ADR-032 | Editable publication rendition and source lineage | Proposed clarification; lineage/fidelity implementation pending |
| ADR-034 | Privacy API and partial account overview | Proposed repair; companion merge/CI and deployment acceptance pending |

---

| ADR-026 | Federated server discovery authority | Proposed repair / Preview |

## ADR-001 — OMI file-format source of truth

**Question.** Which artifact is the normative wire-format authority: TypeScript interfaces, JSON Schema, or prose specification?

**Decision.** The released OMI JSON Schema in the `omi` repository is the normative machine-executable wire contract. The prose specification defines semantics and invariants that JSON Schema cannot express. Studio currently vendors and validates against the OMI-SPEC-320@0.3.0 **Draft** schema, with a shared fixture corpus. Before a stable 1.0 promise, pin an immutable released schema by checksum and derive wire types/codecs from it; richer domain types may remain separate.

**Alternatives considered.** TypeScript-first schema generation; manually synchronized TypeScript and schema; making Studio the format authority.

**Rationale.** Interoperability spans languages and the PKP plugins. TypeScript is not language-neutral. The original 2026-09-19 audit found parallel hand-maintained definitions and an empty vendored 0.2 artifact. Studio has since adopted the 0.2 Draft schema and validator. That implementation change closes the original artifact gap but does not promote the Draft to a stable normative release.

**Consequences.** Schema releases and checksums become required. Generated artifacts are not hand-edited. Domain-invariant validation remains a separate layer. Any schema change triggers compatibility review.

**Revisit when.** JSON Schema cannot stably describe the wire shape, or all supported languages can demonstrably generate the same schema from another shared IDL.

---

## ADR-002 — Schema and version fields

**Question.** Should a new `schemaVersion` field be added beside top-level `schema` and `omi.version`?

**Decision.** No. `omi.version` is the OMI file-format version; `schema` is the exact schema URI. Readers verify that they are consistent. Container version, generator/application version, and manuscript revision remain independent version axes in their own layers.

**Alternatives considered.** Add `schemaVersion`; use only the schema URI; use only `omi.version`.

**Rationale.** A third equivalent field is redundant and creates another drift source. The URI gives exact schema identity while `omi.version` gives a negotiable semantic format generation.

**Consequences.** A mismatch is a fatal diagnostic. Code should use distinct typed concepts for file-format version, container version, application version, and revision ID.

**Revisit when.** Schema URIs cease to be immutable or a single format version is intentionally allowed to refer to incompatible normative schemas.

---

## ADR-003 — Compatibility and migration policy

**Question.** What backward/forward compatibility should Studio promise, and should early beta formats receive a permanent migration framework?

**Decision.** Compatibility obligations begin with the first frozen stable OMI generation. Pre-stable files receive an explicit best-effort importer or rejection path, not an indefinite compatibility promise. Later breaking stable changes require exact `from → to` migrations, fixtures, loss reports, and writes to a new target artifact. Newer major versions are quarantined/read-only; newer minor versions are editable only under an explicit forward-compatibility policy.

**Alternatives considered.** Permanent migration for every experimental format; silent best-effort open/save; supporting only the latest version.

**Rationale.** There is no evidence of production document stock that justifies a large pre-stable migration framework. Silent downgrade, however, creates unacceptable data-loss risk.

**Consequences.** UI distinguishes import, migration, read-only recovery, and normal open. Migration never runs implicitly at save time. Stable formats receive a published support policy.

**Revisit when.** Significant production pre-stable documents are discovered, or the number of stable generations justifies an explicit migration graph.

---

## ADR-004 — Tiptap ↔ OMI content boundary

**Question.** Can Tiptap/ProseMirror JSON be the portable OMI content model?

**Decision.** No. OMI-SPEC-100 and the file schema define the portable content AST. Tiptap remains the editor runtime. A versioned, loss-reporting `ContentCodec` converts between OMI AST and ProseMirror documents. During migration, the codec may read the existing serialized Tiptap JSON.

**Alternatives considered.** Standardize ProseMirror JSON as OMI; replace Tiptap with an editor built directly on a custom AST; let every exporter continue parsing editor JSON directly.

**Rationale.** The ProseMirror schema depends on editor/plugin configuration and already leaks into many independent consumers. Tiptap itself is working and well tested, so replacing it would not address the actual architectural problem.

**Consequences.** Every rich-text consumer uses the codec API. Unknown node/mark diagnostics and golden round-trip fixtures are mandatory. Selection and editor undo are runtime state, not portable state.

**Implementation checkpoint (2026-10-10).** The DOCX importer records the Word source typeface in an `omiSourceFont` Tiptap mark; `extractOmiInlineRuns` translates it into a presentation hint consumed by IDML. The existing IDML fixture and [Studio PR #657](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/657) characterize this interim route. It is not a frozen OMI-SPEC-100 field or proof of portable cross-editor round-trip. Keep the hint behind the adapter, report unsupported marks, and require a versioned AST mapping and save/reopen golden corpus before B06/schema freeze; do not delete a working font-fidelity path during that migration.

**Revisit when.** The ProseMirror ecosystem provides a durable language-neutral wire standard that losslessly expresses all required OMI semantics.

---

## ADR-005 — Application-state ownership

**Question.** Should manuscript state/use cases be owned by Zustand actions, React components, or an application service?

**Decision.** A platform-independent application core executes commands/use cases and owns the document session. Zustand becomes UI/session projection plus compatibility facade. React sends intent and reads view models. Editor runtime has its own session ownership.

**Alternatives considered.** Keep the large Zustand store as authority; rewrite into another state library; use component-local state.

**Rationale.** The issue is mixed responsibility and lifetime, not Zustand as a technology. Replacing one state library with another would preserve the underlying coupling.

**Consequences.** Commands carry optimistic revision preconditions where needed. UI mutations migrate incrementally. Existing pure model functions remain reusable.

**Revisit when.** UI-projection cost or future concurrency requirements provide evidence for a different runtime model.

---

## ADR-006 — Persistence authority and document session

**Question.** Which copy is authoritative among native file, recovery cache, server snapshot, cloud copy, and open UI state?

**Decision.** A `DocumentSession` explicitly tracks source/location plus last-saved revision/digest. The user-saved OMI file/container is the portable document artifact. IndexedDB recovery, cloud byte storage, and server workflow snapshots are explicitly named replicas/snapshots. Native locations are opaque handles, not domain path strings.

**Alternatives considered.** Last-write-wins across every store; server is always authoritative; Zustand state is implicit authority.

**Rationale.** Studio supports offline/native and external workflow use cases. There is no universal single store. Hidden authority creates data loss and conflict ambiguity.

**Consequences.** Save preconditions, conflict receipts, atomic replace, and recovery journal are required. Cloud providers do not edit manuscript semantics.

**Revisit when.** A future collaboration service introduces explicit multi-writer authority and a CRDT/transaction model.

---

## ADR-007 — Revision/history model

**Question.** How do editor undo, working changes, and durable revision history relate, and how should history be stored?

**Decision.** Editor undo is session-local. Working changes are application semantic commands. A revision is an immutable linear commit; revert creates a new commit. Current revision semantics remain but move behind `RevisionRepository`. The first adapter may continue full snapshots; content-addressed or delta storage is introduced only after measurement.

**Alternatives considered.** Treat PM undo as history; immediately move to CRDT/event sourcing; remove revisions and rely on file backups.

**Rationale.** The current revision model is strong and tested. The problem is ownership and storage scaling, not semantic correctness.

**Consequences.** Storage algorithm remains internal. An export profile determines which history is portable. Branching/collaborative history is not part of the base stable 1.0 contract.

**Revisit when.** Concurrent multi-user editing becomes a stable requirement or benchmarks prove full snapshots unacceptable.

---

## ADR-008 — Importer/exporter contract

**Question.** How should heterogeneous import and export formats share one architecture?

**Decision.** Use registry-based `Importer` and `Renderer` contracts with shared descriptors/capabilities, diagnostics, fidelity/loss, provenance, progress/abort, and streaming source/artifact models. Platform-specific delivery is a separate `ArtifactDeliveryPort`.

**Alternatives considered.** Independent UI/service per format; one giant switch; require every renderer to be a CLI process.

**Rationale.** Existing importers/exporters can remain as adapters, but inconsistent diagnostics and delivery currently couple them too closely to UI/store state.

**Consequences.** Stable/preview format capabilities are runtime-queryable. Renderers cannot open file pickers. Large-file/random-access requirements are declared.

**Revisit when.** Streaming or process-isolation requirements prove that separate contract families are needed; shared result/evidence concepts should still remain.

---

## ADR-009 — Publication pipeline

**Question.** What is the final reproducible publication-build sequence?

**Decision.** Validated committed OMI revision → immutable rendering context → versioned publication profile/resources → pinned renderer → target validators → artifact set → build manifest/hash/signature → delivery/transfer. Pre- and post-validation are mandatory.

**Alternatives considered.** Export directly from live store; embed profile/CSS in manuscript domain; validate only after upload.

**Rationale.** Existing build manifests and artifact hashing are strong foundations, but rendering live/raw editor state and presentation-model augmentation leave reproducibility gaps.

**Consequences.** Semantic reproducibility and byte reproducibility are separate claims. Renderer, font/resource, and validator versions are recorded. Invalid stable artifacts cannot be transferred by stable connectors.

**Revisit when.** A live/interactive publication class cannot meaningfully be expressed as a deterministic build; it should then receive a separate artifact class/ADR.

---

## ADR-010 — Publishing System Connector API

**Question.** Should OJS and OMP remain separate integration architectures?

**Decision.** A shared Publishing System Connector API handles capability discovery, signed launch, submission/metadata/contributors/files, review assignment/form/recommendation, revision/attachment/artifact upload, and workflow return. OJS/OMP remain profile adapters with extensions. The external publishing system remains authoritative for its own workflow state.

**Alternatives considered.** Two completely independent clients; lowest common denominator with no extensions; force the OJS object model onto OMP.

**Rationale.** Both plugins already implement common `omi-integration/1` concepts. A common contract reduces drift without denying genuine journal/monograph differences.

**Consequences.** Shared schemas and fixture suites are required. Writeback uses idempotent outbox semantics. Future journal/press/repository integrations implement the same port.

**Revisit when.** At least two additional systems demonstrate that the abstraction is still overly PKP-specific.

---

## ADR-011 — Peer-review domain and anonymity

**Question.** Is peer review merely part of the publishing connector, and where is double-anonymous protection enforced?

**Decision.** Review is an independent publishing-system-neutral domain: assignment, round, projection, workspace, attachment, form, recommendation, visibility, and writeback. Anonymous projection is a server-side security boundary derived from a committed source revision; never a client-side hide operation.

**Alternatives considered.** Use OJS/OMP DTOs directly; send the full manuscript and hide fields in the client; maintain a manual anonymized copy.

**Rationale.** The existing server allowlist and PKP reviewer scopes are strong starting points. An anonymity failure is high consequence and requires an explicit domain plus adversarial leak corpus.

**Consequences.** Asset metadata, filenames, EXIF/SVG, and provenance are included in projection policy. Use assignment-scoped identifiers and no-store caching. Confidential AI/integration access is possible only through a server-issued grant.

**Revisit when.** Open review or post-publication review requires a different visibility policy; the projection boundary itself remains.

---

## ADR-012 — Identity boundaries

**Question.** How do account, auth provider identity, scholarly agent, institution, contribution, and publication evidence relate?

**Decision.** Treat them as six distinct concepts/relationships. The identity database is authoritative for account/authentication/membership/admin. The main database holds a `StudioPrincipal` projection for workflow foreign keys. Scholarly agent and contribution belong to the portable OMI manuscript. Account↔agent linking requires explicit verified evidence; email or ORCID equality is not an automatic merge. Authorization is a separate policy.

**Alternatives considered.** One universal User model; ORCID as the primary user ID; two independent authoritative user databases.

**Rationale.** Publication attribution is portable and historical while an account is revocable operational identity. Duplicate authority across the current Prisma schemas creates drift risk.

**Consequences.** Principal projection needs reconciliation/outbox behaviour. Signatures/evidence use a separate store. Linking/revoking an auth provider does not silently rewrite manuscript authorship.

**Revisit when.** Consolidating to one transactional database is demonstrably simpler without collapsing domain concepts.

---

## ADR-013 — Storage abstraction

**Question.** How should native files, browser files, Android SAF, Apple Files, synchronized folders, and cloud storage share one model?

**Decision.** Use two port families: `DocumentStorage`/`DocumentLocation` for user-managed documents, and `RemoteObjectStore` for backup/sync byte objects. Platform adapters own pickers, permissions, and bookmarks. Providers never interpret manuscript semantics.

**Alternatives considered.** A unique save use case per provider; force every file through server upload; use a path string as the universal identifier.

**Rationale.** Platform permission models differ, but open/read/writeAtomic/conflict semantics are shared. A string path cannot represent browser, SAF, or security-scoped handles.

**Consequences.** Opaque handles stay in session/persistence layers. ETag/digest conflicts are explicit. Downloaded cloud copies pass through the same validators.

**Revisit when.** True multi-device synchronization requires merge semantics; that would be a separate Sync Service domain rather than a larger storage provider.

---

## ADR-014 — Integration capability and permission model

**Question.** What manuscript data may Zotero, Mendeley, DeepL, AI, storage, OJS/OMP, ORCID, or OIDC connectors receive?

**Decision.** Default deny, using server-issued `ExecutionGrant`: actor, provider/connection, document/revision, purpose, data-access scope, capability, confidential scope, expiry, single-use/idempotency. The server minimizes the payload. AI/translation output is a suggestion by default, not a direct mutation.

**Alternatives considered.** Full-manuscript access after user consent; automatically accept scopes requested by provider manifests; client-side allow flags.

**Rationale.** Manuscript and peer-review data can be sensitive. A client-supplied confidential flag is not authority, and providers need different minimum scopes.

**Consequences.** A scope taxonomy and audit-retention policy are required. Credentials live in a separate encrypted repository. Review-confidential grants derive from server-side assignments.

**Revisit when.** A fully on-device provider justifies a simpler local grant profile; scope and audit still apply.

---

## ADR-015 — Backend API versioning

**Question.** Should all current routes be renamed into `/api/v1` at once?

**Decision.** Introduce additive `/api/v1` with shared Zod/OpenAPI schemas, error envelopes, idempotency, optimistic concurrency, and correlation policy. Legacy routes remain compatibility facades calling the same application handlers, with deprecation telemetry. No one-shot mass rename.

**Alternatives considered.** In-place route rename; header-only versioning; freeze all current routes forever.

**Rationale.** Existing clients work today; mass rename adds unnecessary migration risk. A v1 namespace gives clear support and contract-diff semantics.

**Consequences.** Two route surfaces coexist temporarily. Business logic moves from routes into application services. External PKP protocols may maintain their own explicit profile/version.

**Revisit when.** Studio becomes an entirely atomically deployed client/server product; even then, external connector DTOs remain versioned.

---

## ADR-016 — Cross-platform adapter boundary

**Question.** How should one core support web, Windows/Linux/macOS, Android, and iOS/iPadOS?

**Decision.** Application ports cover file picker/storage, secure storage, auth handoff, updater/installer, system fonts/resources, capability detection, share/open-with, and notifications. Concrete web/Tauri/Android/Apple adapters are selected only at composition roots.

**Alternatives considered.** Platform checks throughout services; separate forks per platform; constrain all capability to the web lowest common denominator.

**Rationale.** Current Tauri/mobile code is useful but direct imports and user-agent detection leak into shared areas. Ports preserve one core while allowing honest platform capability differences.

**Consequences.** Every adapter receives a contract suite. Stable/preview classification is declared per artifact. iOS can remain preview without a core fork.

**Implementation checkpoint (2026-10-10).** Native endpoint selection currently reads/writes localStorage and clears the native token on server switch. [Studio PR #656](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/656) moves runtime detection and storage access behind a platform adapter and tests fail-closed token invalidation. This is an incremental boundary, not B10 completion: secure storage, per-origin account/cache isolation and auth handoff still need contract tests before native 1.0 promotion.

**Revisit when.** A platform lifecycle genuinely requires different use-case semantics; extend application policy before considering domain forks.

---

## ADR-017 — Security trust boundaries

**Question.** Where is data treated as untrusted, and which controls block unsafe data from the domain?

**Decision.** Establish explicit boundaries before imported JSON/container/DOCX/PDF/HTML/XML/assets, OAuth/OIDC credentials, connectors, confidential review data, AI providers, plugins, and publication artifacts. Each boundary combines quotas, safe parsing, validation, authorization, and content-free auditing according to its risk.

**Alternatives considered.** UI-only validation; trust local files; one generic sanitizer for every format.

**Rationale.** The current implementation already contains strong but scattered controls such as ZIP limits, LIBXML_NONET, SSRF helpers, and signed launches. They should be organized as threat boundaries rather than replaced.

**Consequences.** Hostile synthetic corpus, fuzzing, and negative-auth matrices become release gates. Diagnostics/logs do not contain manuscript content or local paths. A security fix may override compatibility promises under a documented emergency policy.

**Publication projection checkpoint (2026-10-10).** IDML previously appended all manuscript annotations to a visible notes section, including `renderingHint: hidden` self-origin declarations and `editor_only` notes. [Studio PR #654](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/654) projects only public notes and suppresses private inline markers. This privacy defect blocks preview publication too; require synthetic negative fixtures for every public renderer and anonymous projection.

**Revisit when.** A new input, protocol, provider, or trust assumption is introduced.

---

## ADR-018 — OMI container, provenance, and signatures

**Question.** Is the container merely ZIP transport, or the authority for manuscript/history/assets/profile/output/signatures?

**Decision.** The container is a separately versioned packaging layer with manifest, canonical paths, checksums, and optional profile/history/output/evidence entries. Manuscript JSON remains the portable semantic core. Signatures cover manifest and exact artifact digests; they are not ad hoc top-level manuscript fields or localStorage state.

**Alternatives considered.** One large JSON with base64 assets; couple container and schema version; inject signatures into the manuscript object.

**Rationale.** The current container parser is secure and implementation already supports much of the needed package behaviour. A separate packaging layer preserves JSON interoperability while allowing large assets/history/evidence to be externalized.

**Consequences.** OMI-SPEC-330 needs a manifest schema and cross-repository golden fixtures. Container validation is two-stage: package integrity then manuscript semantics. Key lifecycle is separate from document semantics.

**Revisit when.** Streaming/content-addressed remote packaging exceeds ZIP limits; a new container major can then evolve without changing OMI JSON.

---

## ADR-019 — Stable/preview capability policy

**Question.** Must every implemented or visible feature be guaranteed as stable in 1.0?

**Decision.** No. A stable/preview/experimental/deferred capability manifest defines support per platform and format. Existing code or a smoke test is not a stable support promise. Preview failure is not generally release-blocking, except for privacy, data-loss, and security defects.

**Alternatives considered.** Every visible feature is stable; remove all preview features; one global platform status.

**Rationale.** Evidence maturity differs substantially between JATS/HTML/DOCX and some DTP/EPUB/iOS areas. Working code should not be deleted merely because it has not yet earned a stable guarantee.

**Consequences.** Runtime UI, documentation, and release metadata are generated from or checked against the same capability manifest. Promotion requires a defined evidence gate. Demotion of stable capability within 1.x requires exceptional cause.

**Image/readiness checkpoint (2026-10-10).** The main deploy currently publishes `latest` and a commit image after build/collaboration checks, while readiness is path-filtered. [Studio PR #655](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/655) runs readiness on every main commit and labels main images `beta` plus commit-addressed tags. An immutable tag alone does not earn RC approval. E02 still requires exact-commit aggregation of readiness, PKP, security and Stable-platform installer evidence before any 1.0/RC image promotion; existing `latest` installations need an explicit channel/pin migration.

**Revisit when.** Every release is planned and whenever a capability completes its promotion corpus.

**PKP scope refinement (2026-11-07).** The explicitly declared OJS/OMP -4/-5/-6 E02 regression jobs/archives are mandatory even for Preview OMP. OJS -6 adds a separate manual gate, bringing the v1 receipt to 14. This exception does not promote OMP or waive security, privacy or data-loss gates.

---

## ADR-020 — General executable plugin runtime

**Question.** Should 1.0 include a general plugin system that executes third-party code?

**Decision.** Deferred. 1.0 supports built-in reviewed connector adapters and a declarative manifest/capability registry. Arbitrary plugin code execution, sandboxing, signing marketplace, and plugin permission UX are a separate post-1.0 programme.

**Alternatives considered.** In-process JavaScript plugins; remote HTTP plugins with full-manuscript access; permanently hard-code every integration.

**Rationale.** The current registry is not an execution sandbox. A safe plugin runtime is a new trust boundary and product area, not a small stabilization task.

**Consequences.** 1.0 documentation must not claim arbitrary plugin execution. New integrations are added as reviewed adapters with scoped grants. Registry payloads cannot activate executable code.

**Revisit when.** There are at least three concrete third-party plugin use cases, a threat model, a viable sandbox, signing/distribution policy, and a dedicated maintenance owner.

## ADR-021 — Website publication assurance and editorial authority

**Question.** How may a website artifact say that it is peer reviewed when a journal or press does not use OJS or OMP, without making a website connector or a client-side switch the authority?

**Decision.** Publication intent and review assurance are separate. Every Studio website artifact carries a visible, accessible and machine-readable assurance of either `not-peer-reviewed` or `peer-reviewed`. The circular mark is language-independent and uses the fixed wording `OMI · PEER REVIEW · VERIFIED` or `OMI · PEER REVIEW · NOT VERIFIED`; the adjacent explanation remains localized. `VERIFIED` refers to Studio-recorded workflow evidence, not an OMI endorsement of content or scholarly quality. The reviewed value requires a completed Studio-native scientific review round and a separate server-side editor acceptance decision bound to the exact committed revision and manuscript-state digest. Review completion alone is not acceptance. When OJS/OMP owns the workflow it remains authoritative; externally bound assignments cannot create a Studio-native decision. The website/WordPress adapter is only an `ArtifactDeliveryPort`. The assurance notice is part of the rendered bytes before the publication-build hash is calculated, and a server-issued execution grant binds the selected target-configuration version and revalidates the evidence before delivery. A declared WordPress transport projection may extract the article and relocate embedded media, but its exact outgoing digest is receipted separately from the approved standalone-artifact digest. Public evidence contains decision ID, evidence digest, round and time, never reviewer identity, confidential feedback or recommendations. The seal attests workflow evidence, not the truth of the article.

For a journal or press without OJS/OMP, publication-venue authority may additionally be verified by a one-time DNS TXT challenge under the venue's domain. DNS TXT data is public by design: the value is **not a secret credential and does not identify an editor**. The proof comes from an authenticated Studio account being able to publish a fresh, server-issued challenge at the required DNS name before expiry. The challenge is bound server-side to that account and may be consumed only once; reading the public TXT value cannot grant another account authority. DNS control is therefore an **organizational authority proof, not peer-review evidence**. Successful DNS verification grants the claimant a `DOMAIN_ADMIN` role. An active domain administrator may delegate additional `DOMAIN_ADMIN`, `EDITOR` or `EDITOR_IN_CHIEF` memberships to existing Studio accounts without creating another DNS TXT record. Delegated administrators receive the same venue-administration authority; the server forbids revocation of the last active domain administrator. Only editor roles, combined with manuscript-workspace editor access and a completed native scientific review round, may create a publisher-verified acceptance. The decision is also bound to the assurance-neutral publication-content digest and stores an immutable snapshot of venue, domain, DNS verification identity/time and editor role. Later DNS checks establish continued public domain assertion, not possession of a secret. Later DNS or membership changes do not rewrite historical decision provenance.

**Alternatives.** A user-selected “reviewed” boolean; infer review from a completed assignment; require OJS/OMP for every reviewed publication; let WordPress or the receiving website set the status; embed reviewer names or reports in the artifact.

**Reason.** Independent journals and presses need the Studio review workflow and web delivery without adopting PKP software. A default-deny assurance boundary preserves that capability without weakening anonymity, external workflow authority, provenance or the distinction between editorial acceptance and reviewer recommendation.

**Consequences.** Editing creates a new revision and invalidates use of the prior decision for a new reviewed artifact. Unreviewed scholarly and public-interest publishing remains valid but is never ambiguous. The idempotency identity includes assurance evidence and target configuration version. Website delivery stays Preview until outbox recovery, tamper, accessibility, receiver-contract and privacy tests pass. A false reviewed seal, missing unreviewed notice, undeclared or unreceipted transport transformation, or reviewer leak is release-blocking even while the feature is Preview.

**Review when.** A standard review-taxonomy or external evidence format is selected, a non-PKP publishing-system adapter supplies authoritative editorial decisions, or post-publication/open review requires additional public assurance states.

## Parameters to quantify before freeze

These are not new ADRs; they are concrete values required by the decisions above.

| Parameter | Decision input | Deadline |
|---|---|---|
| first stable OMI file-format version | OMI-SPEC-100/150/160/320 readiness | end of Phase A |
| forward-minor policy | unknown-field round-trip evidence | A05 |
| container size/entry/depth limits | current parser plus platform-memory benchmarks | A07/E01 |
| history snapshot/delta threshold | 120k/500k-word benchmarks | B07/D06 |
| stable exporter list | fixture/fidelity/validator evidence | C14 |
| website assurance and receiver contract | tamper, transport-digest, recovery, privacy and accessibility evidence | C15 |
| exact supported OJS/OMP versions | Docker E2E matrix | C07/C08 |
| token/session TTL and credential rotation | security review | B10/C12 |
| performance and bundle budgets | current baseline plus representative devices | D06 |
| RC soak length and blocker SLA | release ownership | before E05 |

## ADR-022 — Research module project and manuscript contribution boundary

**Question.** May a discipline module's browser-stored project record be copied into portable manuscript content when the researcher selects “Insert module section”?

**Decision.** No. The action inserts a localized module title and description only. Project JSON and IndexedDB records are separate research workspace state; they are neither OMI-SPEC-320 documents nor implicit manuscript content. A later contribution is allowed when it is a typed, versioned, allow-listed projection with a **mandatory source record/citation or a clearly identified researcher-authored source**, provenance/loss diagnostics, explicit exact-content preview and confirmation, confidentiality-aware authorization, OMI validation, and a revision-aware application command. The source must be carried as structured portable citation/provenance where the OMI profile supports it and rendered visibly with the inserted excerpt; a label alone is insufficient. Confidential interview and participant fields are excluded by default. Storage failure and backup/recovery state must be visible to the user.

**Alternatives considered.** Recursive flattening of arbitrary records; inserting full project JSON as a blob; prohibiting all future contribution; immediate migration of every module into OMI.

**Rationale.** The existing recursive flattening could disclose private research material and discard structure without a deliberate editorial decision. Modules have different record schemas and retention requirements; a shared portable manuscript format is not their project database.

**Consequences.** [Studio PR #630](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/630) contains the immediate transfer. Merged [Studio PR #631](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/631) adds opt-in, source-visible excerpts for four module types. [Studio PR #637](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/637) extends the same allow-listed projection to legal, reproducibility, spatial, archaeology, experimental, and non-confidential social research records. These remain partial implementations: source text is not a semantic OMI citation, and statistical IndexedDB records are outside this projection. Versioned module repositories and opt-in projections are separate incremental PRs. Existing module exports retain their own scope and compatibility policy. Synthetic confidential-data, missing-source, source-integrity, storage-failure, validation and round-trip tests gate a later projection. Source metadata must not disclose reviewer or participant identity in an anonymous projection.

**Revisit when.** A reviewed module projection contract and privacy fixtures prove exact-content consent, authorization, retention and reversible manuscript insertion.

---

## ADR-023 — External object source attribution at the Studio import boundary

**Question.** When an image, table, chart, equation, score, research excerpt or other scholarly object originates outside the current OMI manuscript, where is source attribution required?

**Decision.** Studio requires a nonempty, user-visible source before adding external scholarly material to an editable manuscript. Prefill it from trustworthy available input metadata (file name, archive part, declared URL, module record source, or publishing-system file metadata), then let the researcher review/correct the exact value before insertion. Preserve machine import provenance separately. For multiple objects, apply the rule per object, with a visible source adjacent to each. Studio-authored blank objects are exempt. Opening a valid OMI file preserves its own identity, citation and history; the rule does not retroactively reject or silently rewrite it. A source label alone does not authorize disclosure of confidential data.

**Author-created outside OMI.** A researcher may explicitly attest that imported material is their own work created earlier in another editor. In that case Studio omits the visible source notice, but persists a portable, hidden semantic origin declaration anchored to the imported content. This is a self-attestation, not verified authorship or a bibliographic citation. The declaration must survive OMI save/reopen and revision history; public renderers must omit the notice, and anonymous projections must not leak account, path, or filename metadata. Third-party material still requires a reviewed visible source. The option is scoped to the exact imported manuscript or object, never a blanket preference or a claim that all content in a mixed batch is self-authored.

**Alternatives considered.** Optional attribution; blindly accepting filenames as citations; changing the OMI-SPEC-320 schema to require a new field on every block; appending one source to an entire mixed batch.

**Rationale.** Existing visual import provenance already knows file names/parts but is not always visible in artifacts; clipboard and module inputs may lack a source. An application-level confirmation gate can improve attribution without breaking canonical OMI compatibility. Filename is a hint rather than verified bibliographic evidence.

**Consequences.** [Studio PR #632](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/632) handles file/clipboard visual objects. [Studio PR #631](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/631) handles four module excerpt types. [Studio PR #634](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/634) adds a reviewed visible source to DOCX/PDF whole-document conversion; dependent [PR #636](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/636) adds editable OJS/OMP launch-import notices. [PR #635](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/635) previews imported bibliography records whose citations carry the actual source, while [PR #637](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/637) covers additional allow-listed module excerpts. HTML visual inputs are addressed by #632; there is no general standalone JATS manuscript importer to claim. The audited asset attachment call site is the visual insertion path, while existing package restore is a distinct trusted-document operation. [Studio PR #638](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/638) implements the self-authored option for DOCX/PDF whole-document conversion. Dependent [Studio PR #639](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/639) adds a per-object visual choice and one revision batch for object plus hidden declaration. OJS/OMP mixed intake still requires a separately reviewed ownership path. Each open PR is conditional on review/merge. The remaining cross-format obligation is a stable semantic OMI source-object link, export/reimport fidelity, and a synthetic round-trip/anonymization corpus. Visible source text is currently not a semantic OMI citation; source-object linkage and exporter fidelity remain 1.0 gates. Do not claim universal enforcement until these paths are covered.

**Revisit when.** The OMI specification defines a stable structured object-provenance/citation link and independent import/export fixtures prove it, or a source is legally unsafe to expose in an anonymized review projection.

**IDML drift (2026-10-10).** The hidden self-authored declaration was visible in the IDML notes appendix. [Studio PR #654](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/654) is the targeted repair. Do not consider ADR-023 satisfied until its privacy regression runs on the merged commit and remaining public formats are audited with synthetic fixtures.

---

## 2026-10-11 merged-state reconciliation and remaining gates

- **ADR-004:** #657 is merged adapter characterization. No new stable portable AST or ContentCodec decision is implied.
- **ADR-016/017:** #656 is merged origin-selection containment. SecureStorage and origin-scoped account/cache ownership remain unsatisfied; token invalidation does not constitute keystore protection.
- **ADR-017/023:** #654 is merged IDML privacy containment. #662 extends a shared non-mutating publication view to HTML/JATS/DOCX/EPUB/LaTeX/MIF/SLA/XTG. Public output excludes non-note, hidden and workflow-visible annotations and their known inline anchors; portable state retains them. This is a renderer boundary and does not modify the OMI wire schema. Revisit when structured source-object linkage or anonymous/print projection changes.
- **ADR-019:** #655 is merged continuous readiness/beta-channel repair. Stable/RC compatibility promotion still requires E02 exact-commit/digest evidence; mutable commit-addressed tags alone prove no artifact immutability.

Alternatives rejected for annotation privacy: deleting private data from portable state; UI-only hiding; eight independent ad hoc rules. The shared view preserves current renderers and makes the public decision testable. Its scope is annotation disclosure, not a general-purpose anonymous manuscript projection or proof that every metadata field is safe.

## 2026-10-12 current implementation checkpoint

This checkpoint supersedes earlier dated **implementation-state** descriptions; it does not retrospectively change their audit evidence or declare architecture freeze. Studio main was verified at `6242dbae4e6e7be3f9bff9470f64647554f363d8`; OMI at `bc932272d0cbe18b8e45f758fbdb0d6076344bbf`.

- Studio now writes/validates OMI-SPEC-320@0.3.0 **Draft** with `schema` and `omi.version`, and retains the separately versioned container/history layers. Do not add a redundant schemaVersion field or promise pre-stable 0.2 migration. Stable compatibility obligations still begin with the first frozen stable generation.
- OMI-SPEC-225@0.1.0 defines `sourceAttributions`: independently identified `prov:wasDerivedFrom` links to bibliographic records with explicit machine-inferred / author-declared / author-confirmed status. These are distinct from citation occurrences, technical import provenance, rights and authorship evidence. The model exists; universal ingress/export coverage does not.
- [Studio PR #674](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/674) proposes atomic source-relationship cleanup on block-subtree deletion, retaining unrelated relationships, bibliography records and prior revision snapshots. It also proposes explicit HTML/JATS `source-attribution-not-preserved` warnings. Until merged and verified, these are repairs under review, not main guarantees. The warnings disclose loss; they do not establish a lossless mapping or generate a citation/licence claim.
- Mandatory regression evidence for this repair is actual insertion → checkpoint → subtree deletion → checkpoint → OMI save/reopen → historical revert, plus HTML/JATS per-relationship loss diagnostics and non-mutation. Fixtures must be synthetic/public. Broader deletion/merge paths, additional exporters, anonymous projection and OMI-container source-graph round trips remain separately assessed gates.
- Preserve the working editor, snapshot history and renderers. Portable AST/ContentCodec, immutable schema provenance, unknown-field/future-version handling, secure native storage and exact-commit RC evidence remain prerequisites; 0.3 adoption is not 1.0 readiness.

### ADR reconciliation

| ADR | Current decision / consequence |
|---|---|
| ADR-001 | OMI remains the wire authority; 0.3 Draft replaces 0.2 as the observed Studio candidate. Schema provenance/checksum and generated-contract gates remain before stable freeze. |
| ADR-002 | Existing schema URI plus omi.version remain sufficient; application, container and revision versions remain independent. |
| ADR-003 | No new pre-stable migration obligation. Explicit refusal is permitted for experimental 0.2 files; unsupported future stable generations still require the agreed quarantine policy. |
| ADR-007 | Current-state object deletion must update dependent source links in the same revision batch. Historical snapshots retain the old graph; historical revert restores it. No silent rewriting of old revisions. |
| ADR-008/009 | Unsupported source relationships require explicit fidelity diagnostics. HTML/JATS warnings are proposed in #674; validForExport is not a claim of losslessness. Revisit when target mappings and reimport fixtures exist. |
| ADR-023 | Structured source linkage is now partially implemented under OMI-SPEC-225 and 0.3 Draft. Adjacent source text is a presentation choice, not the semantic link, rights or verified authorship. Remaining ingress/lifecycle/export/privacy evidence blocks universal enforcement claims. |

These updates reconcile implementation evidence and consequences; they do not promote the Draft schema, ADR-023 or the architecture to frozen/stable status.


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


## ADR-024 — Ordinary DOCX callback authority and recovery

**Status:** Proposed; implementation repair pending merge and acceptance.

**Question.** How can repeated external editor saves avoid stale overwrite without breaking force-save sessions?

**Decision.** Studio owns the canonical DOCX head. Bind each session to its starting revision. Preserve status-6 force saves and conflicting status-2 callbacks as immutable owner-downloadable recovery snapshots; only a final status-2 callback may advance the head under row lock/CAS. Back up the prior head and receipt the callback in the same transaction. Deduplicate by document/editor key/status/callback URL digest; never persist that source URL. Validate streamed size and ZIP/OPC/XML integrity before storage. Use service/repository ports and additive v1 routes with legacy facades.

**Alternatives.** Unconditional last-arrival wins; consume the capability after every force save; require an undocumented provider sequence counter; discard conflicts.

**Rationale.** Repeated force saves are normal. Arrival order is not trustworthy edit order, and provider serverVersion describes its software version, not a monotonic save sequence. Recovery must not silently overwrite newer canonical data.

**Consequences.** New recovery tables/owner downloads, database growth and an explicit retention policy; no silent pruning in this repair. Final close remains authoritative; crash force saves are recovered by download. Deployment drains active editors and expires legacy sessions. PostgreSQL concurrency/migration and real-provider lifecycle evidence are mandatory before promotion.

**Revisit when.** The provider supplies a verified monotonic save sequence or a durable collaborative session contract that safely supports force-save head promotion; recovery retention/storage quotas require a separately reviewed policy.

## ADR-025 — Paid recognition intent and grant binding

**Status:** Proposed; implementation repair pending merge and acceptance.

**Question.** How is a paid external recognition submission authorized and recovered after an ambiguous network result?

**Decision.** The service validates an expiring server module grant, then persists a unique account/workspace request identity bound to connection, provider origin, image digest, model, purpose and uploaded-image scope before its single paid POST. ACCEPTED stores process ID; unknown/in-flight outcomes do not authorize resubmission under the same key. Accepted retries read the prior job and mismatched payloads conflict. Status lookup is account/workspace scoped. Client request identity is saved before sending. No source images, credentials or recognized text belong in this ledger. This scope does not authorize automatic confidential manuscript/review export.

**Alternatives.** Consent checkbox only; retry every timeout; keep intent only in browser memory; promise external exactly-once billing.

**Rationale.** A timeout does not prove the provider rejected a billable request. Database uniqueness prevents competing local submits, but cannot atomically commit a remote provider transaction.

**Consequences.** Additive persistence and v1 status contract, retained unknown outcomes, explicit provider-side reconciliation. Generic retries never spend more credits. Existing stateless job handles remain account bound; the paid ledger is not an OMI history or publication-identity record.

**Revisit when.** The provider exposes a verified idempotency/reconciliation API or confidential research export is requested; then extend the authorization/data-minimization contract before enabling it.


## 2026-10-21 — Federated discovery repair checkpoint (ADR-026)

The new server directory is an operational discovery authority, separate from account, manuscript, review and publication authorities. DNS proves domain control only. Heartbeat `online` denotes a recent authenticated heartbeat, not service health, compatibility, capacity or trustworthiness. Browser selection opens the chosen origin; native selection retains the existing origin/token boundary. Discovery never proxies application traffic or transfers accounts/documents automatically.

The repair introduces `/api/v1/server-registry`; the old `/api/server-registry` is a shared-handler facade. The route delegates to application service, repository and GitHub audit adapters. Registration needs a private claimant capability distinct from public DNS data, expires in 24 hours, and uses database CAS for PENDING → VERIFYING → ACTIVE. Unknown audit outcomes stay quarantined without automatic issue resubmission. ACTIVE credentials survive the additive migration; old PENDING entries must re-register. Rotation/revocation/heartbeat updates compare current state and token atomically.

This is a proposed repair checkpoint, not a completed 1.0 freeze. Mandatory evidence includes synthetic negative/dual-mount tests, actual PostgreSQL migration/concurrency/lifecycle tests, plus controlled external DNS/GitHub acceptance and operational recovery. Deploy migration → API → clients/CLI/website; keep discovery Preview until acceptance evidence exists. Origin-scoped account/cache ownership and native SecureStorage remain separate open work.

### ADR-026 — Federated server discovery authority

**Status:** Proposed repair; Preview pending CI and operator acceptance.

**Question:** How can independent Studio instances advertise availability without inheriting account, editorial or manuscript authority?

**Decision:** Keep opt-in metadata discovery separate from all application traffic. Registry DB owns registration/token/liveness state; GitHub issues are audit evidence, not an authoritative catalogue of current membership. Require private expiring claimant capability plus public DNS proof, atomic single-owner activation, hashed credentials and CAS rotation/revocation. Unknown GitHub outcomes are quarantined for reconciliation. Use v1 contracts with shared legacy facades and service/repository/adaptor separation.

**Alternatives:** Public DNS alone (cannot authenticate the recipient); GitHub as live database (unnecessary coupling); automatic retries after uncertain issue creation (duplicates); proxy/load balancer (outside discovery scope).

**Reason:** Prevent public proof replay and token races while preserving decentralized Studio operation.

**Consequences:** An additive DB migration invalidates old pending registrations only. Operators retain the private registration token for verification. Lost activation responses and uncertain audit results require controlled reconciliation and fresh registration. Heartbeat is not health/compatibility certification. Tests must cover real database races and credential scope; external acceptance is still required.

**Review trigger:** Dedicated registry hosting, independent moderation, DNS revalidation policy, durable audit outbox/reconciliation tooling, compatibility certification, or any automatic server/account/document movement.


## 2026-10-22 — Document import origin clarification (ADR-023)

This checkpoint supersedes the requirement to anchor whole-manuscript own-work declarations to imported content. OMI-SPEC-225@0.2.0 permits own-work imports without bibliographic attribution. An explicit own-work choice for DOCX, ODT or PDF stores the version-1 `https://openmanuscript.org/extensions/manuscript-import-origin/1` document extension: `sourceFormat`, `importedAt`, and `assertion: author-declared:self-authored-outside-omi`. It is self-attestation, separate from a citation and verified authorship. No filename, path, URL, account identity, section ID, block ID or anchor is stored. Other import paths retain their existing per-object policy.

Every document part remains editable, replaceable, movable and deletable. The declaration is document metadata and creates no content relationship; replacing all imported content does not produce dangling anchors. It records a historical import declaration, not authorship of later edits. Working OMI, history snapshots and core-snapshot interchange preserve it via the existing namespaced extension contract, without a schema-version change. Public publication projections omit the extension without mutating the working document; anonymous server review projections remain allow-listed and exclude it.

Validation for the repair: DOCX/ODT/PDF own-work intake, deletion/replacement of imported content and titles, save/reopen, history-free core-snapshot round-trip, revision snapshot retention, public export omission and anonymous review filtering. Keep the existing editor, import parsers and revision engine. No database migration or legacy-marker conversion is required. Deployment status remains proposed until the coordinated Studio repair is merged and CI passes.

## 2026-10-25 — Publisher profile import repair (ADR-009)

External file, URL and catalog profiles must pass a shared nested contract validator before activation. Validate required rule groups, enums, finite bounded layout values, citation style identifiers, protection shape, attached style structure and JSON complexity; reject prototype keys. Invalid input must not enter storage or change the active profile. The import boundary records SHA-256 over the exact received bytes for all three paths; catalog imports additionally compare the independently supplied catalog digest. A digest identifies content, not publisher identity. Imported protection metadata remains an unverified read-only declaration, never an authorization credential.

Generic scholarly and humanities profiles with independent note/bibliography defaults advance to 0.2.0. Retain explicit 0.1.0 definitions; resolve known versions exactly and reject unavailable versions instead of silently selecting newer behavior. Existing publication-build manifests already hash the resolved profile; retain that digest independently from local download provenance. Changes to render-affecting profile defaults require a new profile version. No application release bump or OMI-schema migration is needed for this repair.

Release evidence: negative nested-input fixtures, checksum mismatch and malformed UTF-8 rejection, deterministic byte hashes, old/new profile resolution, existing publication-build and renderer regression suites. The validator remains an application contract for the alpha profile model, not a newly frozen normative OMI schema. Further limits for streamed network reads and independently authenticated publisher signatures remain hardening work; checksum comparison alone does not establish trust. This checkpoint is proposed until the coordinated Studio PR is merged and CI passes.

## 2026-11-08 — Automatic daily server discovery (ADR-026 update)

Public production Studio APIs now announce their existing canonical HTTPS origin automatically at startup and daily. The registry verifies a fresh nonce at the origin's fixed public identity endpoint using socket-pinned public DNS, no redirects, bounded response size and timeout, then persists metadata obtained from that endpoint. No per-instance DNS, token or registration command is required. The central registry maintains its own entry locally without HTTP self-calls. Explicit revocations and uncertain manual audits remain blocked; the earlier DNS/private-proof workflow above is retained for manual compatibility.

The website reads a separate daily public endpoint and refreshes while open without editing, rebuilding or deploying the website. Entries expire from the next daily listing after 48 hours without a verified signal; last-seen and generation times are visible. This is discovery metadata, not account authority or a real-time service-health guarantee. See [automatic server directory](/docs/studio/server-directory) and the Studio operator guide for rollout.
