# Offline conformance checks

This suite accompanies **Open Compute Interface, technical proposal 0.1.0,
editorial package revision 0.1.1**. The review-branch changes propose reserving
**OMI-SPEC-311** as **Reserved / Exploratory** in registry **0.17.0**. That
reservation proposal is not an official allocation on `main` and does not
constitute acceptance as an OMI Draft.

It checks the existing LCC-13 wire shapes, exact-byte and cryptographic rules,
candidate parser hardening, and supplied client/provider observations. It runs
offline and does not create a service, contact an endpoint or render a PDF.

The normative proposal is [draft.md](../draft.md). Its 39 numbered clauses are
listed in [requirement-coverage.json](requirement-coverage.json): **26 have
partial offline coverage; 13 require review without direct executable cases**.
Every clause still identifies additional implementation or operational evidence.
No row claims full certification. The matrix is checked against the actual
draft and actual test method names on each suite run.

## Version and reservation binding

| Item | Version or status | Meaning |
| --- | --- | --- |
| Editorial package | `0.1.1` | Adds the identifier-reservation proposal and related editorial metadata |
| Technical proposal and requirements | `0.1.0` | The existing normative requirement labels and technical contract remain unchanged |
| Schemas, test suite and report format | `0.1.0` | Existing schema identifiers, wire tokens and test formats remain unchanged |
| Identifier reservation | `OMI-SPEC-311`, Reserved / Exploratory, proposed registry `0.17.0` | A review-branch proposal pending the normal registry review and merge process |

The report's existing `proposalVersion` and `suiteVersion` fields continue to
identify the unchanged `0.1.0` technical contract and test format. Its
`limitations` field records editorial revision `0.1.1` and the proposed
reservation status. `draftSha256` identifies the exact current normative text,
so the report is not implicitly bound to the earlier editorial package merely
because its technical version is unchanged. No new report fields or schema
identifiers are introduced by this editorial revision.

## Run

Use Python 3.11 or later and the two pinned packages in
[requirements.txt](../requirements.txt). The recorded environment uses Python
3.12.16, `jsonschema` 4.26.0 and `cryptography` 50.0.0. From the proposal root:

```sh
python3 -m pip install -r requirements.txt
python3 conformance/run.py --report conformance/results.json
```

The installation step is unnecessary when those exact dependencies are already
available. Running the suite itself uses no network. `--verbose` prints each
test name. Exit code 0 means all suite cases passed; a failing case returns 1.
The runner records failures, errors and skips separately and validates its own
report against the proposal-local test-report schema before writing it.

The suite currently has **81 test methods**, including positive/negative fixture
cases, cross-language known-answer vectors, receipt sequences, consent changes,
ambiguous submissions, artifact tampering and cancellation/cleanup cases. Several
methods exercise a table of inputs; the report counts test methods, not each
individual table entry as an additional independent test.

The runner binds the report to the exact code, schemas, examples, requirements
and coverage file by SHA-256. It also records the exact `draft.md` digest and
the two upstream source commit IDs. `suiteFiles` lists every file included in
the suite digest. The digest input is the sorted sequence of UTF-8 records
`relative/path`, NUL, lowercase file SHA-256, LF; SHA-256 is applied to that
whole byte sequence. Generated reports and Python caches are excluded, avoiding
a circular hash. A later source or normative-text change requires a new run.
After the editorial/reservation edits are complete, the same command recomputes
the suite, draft and coverage digests; no checksum needs to be edited manually.
The pinned OMI registry commit remains the upstream analysis baseline, while
the proposed `0.17.0` reservation is identified separately as a review-branch
change. A passing run neither merges that change nor advances its lifecycle.

## The seven schemas

All schemas use JSON Schema Draft 2020-12. Their identifiers are under
`https://example.invalid/omi-proposals/open-compute-interface/0.1.0/`; they are
local proposal identifiers, do not resolve over the network, and do not reserve
an OMI-SPEC number. The separate `OMI-SPEC-311` registry reservation proposal
does not rename these identifiers or change their `0.1.0` contracts. The
schemas are self-contained.

| Schema | Meaning | What acceptance does not prove |
| --- | --- | --- |
| `capabilities.schema.json` | Exact closed probe, institutional and personal offer shapes | A truthful renderer, region, fee, retention or deployed capability |
| `render-request.schema.json` | `{html,fileName}` structure | Byte identity, safe/offline HTML, file isolation or actual execution |
| `job-receipt.schema.json` | Six fields; completed is 100 plus digest, other states are 0–99 plus null | Sequence validity, ownership, real progress or a correct artifact |
| `artifact-metadata.schema.json` | Local projection of eight public verification headers | A wire response body, a PDF parser result or an authorized source |
| `client-trace.schema.json` | Local observations from submission through cleanup/delivery | Discovery, approval UI, HEAD admission, real network completeness or attestation |
| `provider-observation.schema.json` | Instrumented single-job execution and replay observations in a bounded window | A durable ledger, multi-tenant isolation, global exactly-once behavior or physical erasure |
| `test-report.schema.json` | This suite's scoped report and exact content bindings | A universal SPEC-350 claim, independent implementation certificate or lifecycle advancement |

Probe and institutional capability records intentionally have **no `currency`
or `maxRenderSeconds` field**. The personal profile adds both. All are closed
records. The suite does not silently merge them into a new universal protocol.
Failed/cancelled receipts may lower progress; active receipts cannot. There is
no remote receipt or replay ledger attached to the local `POST /render/pdf`.

## Validate independently supplied files

Structural validation also rejects malformed UTF-8, duplicate JSON members,
non-finite numbers and BOM-prefixed JSON before creating ordinary objects:

```sh
python3 conformance/check.py schema capabilities examples/valid/capabilities-personal.json
python3 conformance/check.py schema job-receipt examples/valid/receipt-completed.json
```

The raw input command hashes the exact file bytes before parsing. It never
substitutes a reserialized document for the transmitted bytes:

```sh
python3 conformance/check.py input examples/valid/input-utf8.json \
  --protocol omi-personal-pdf/1 \
  --sha256 54855df1027b46e5ef8452a811560e2993658f7e8f8834515a0d001c860f188d
```

Use `--max-bytes` for an applicable smaller input ceiling. The local profile
token is `render-pdf/1`; remote tokens are the three existing `omi-.../1`
profiles. Private input additionally requires the existing byte-exact compact
envelope and `manuscript.pdf`. The probe accepts only its exact built-in sample.
This command deliberately does **not** sanitize HTML or run a renderer.

Artifact verification uses actual bytes, a header observation and, for remote
jobs, the completed receipt:

```sh
python3 conformance/check.py artifact examples/valid/artifact-metadata.json \
  examples/valid/artifact-framing.bin \
  --job 00112233445566778899aabbccddeeff \
  --input 54855df1027b46e5ef8452a811560e2993658f7e8f8834515a0d001c860f188d \
  --receipt examples/valid/receipt-completed.json
```

Use `--max-bytes` to impose the effective output ceiling. A valid projection
lowercases the eight relevant HTTP header names and preserves each repeated
field as a separate array item; it must not join duplicates or silently keep
only the last occurrence. The checker requires exactly one of each field.
Other HTTP headers and credentials do not belong in this projection.

**The supplied `.bin` artifact is an intentionally synthetic framing fixture,
not a structurally valid PDF.** It tests byte length, digest, `%PDF-`, the final
1024-byte `%%EOF` window and exact permitted trailing whitespace. An artifact
can pass this transport check and still be invalid, unsafe or badly rendered.
PDF structure, page/link fidelity, fonts, accessibility and independent PDF/X
validation need their own evidence under the relevant rendering profile.

## Client observation adapter

```sh
python3 conformance/check.py trace examples/valid/client-trace.json
python3 conformance/check.py trace examples/valid/client-trace-ambiguous.json
```

An implementation can export the same local observation format. It records
one attempt using relative millisecond timestamps. Submit, recovery, polling,
artifact fetch and DELETE must remain bound to the original origin, fixed
route, job and input. A `verified` event includes actual artifact bytes in
base64 and the public-header projection, so the checker recomputes integrity
rather than accepting a `verified: true` assertion. DELETE observations record
the original target and an independent budget of at most five seconds.
Processing cannot resume after cleanup starts.

The first example verifies a result at 59998 ms, reaches the 60000 ms attempt
deadline, and finishes independent cleanup later. Delivery remains valid.
Caller cancellation or a changed source/account/settings context still
invalidates delivery. A missing DELETE acknowledgement is retained as
`cleanupConfirmed: false`; it does not retroactively invalidate an otherwise
verified, current artifact. A denied submission recorded as never admitted may
finish without DELETE. An uncertain submission requires cleanup even when
authoritative recovery is unavailable.

The trace format **starts at submission**. It does not record or prove
credential-free discovery, a complete request-header/CORS transcript, policy
GET/POST calls, approval UI, HEAD 204 before private PUT, HMAC admission
verification on the wire, or complete upload within the authorization window.
Separate offline approval/cryptographic/time cases test those primitives; an
integrated real transport test is still required. `processing-api` and
`switch-provider` observations are rejected, but omitted traffic cannot be
detected from a tester-supplied trace. Observations are not remote attestation.

Canonical HTTPS caller origins and explicit HTTP loopback development origins
are accepted. Only the probe trace permits its explicitly configured
`tauri://localhost` or `http://tauri.localhost` caller exception. This does not
claim native manuscript export support at the pinned baseline.

Trace artifacts can contain document content. Use synthetic material for
published evidence; keep real captures restricted. Job IDs and input digests
in diagnostic observations are not permission to insert them into public
publication/build manifests.

## Provider observation adapter

```sh
python3 conformance/check.py provider examples/valid/provider-observation.json
```

The provider format records one job ID, a synthetic/redacted credential owner,
input digest, operation, status and instrumented cumulative render count.
It checks duplicate PUT, changed input/owner, DELETE-before-PUT, deleted-artifact
visibility and the private 30-second admission cutoff. A successful artifact
read needs one observed execution; two executions for the same retained ID
fail. The single process and bounded observation window are explicit.

The format uses `issuedOrAdmittedAt`: private profiles use issuance, while the
probe uses admission. The current checker intentionally refuses observations
at or beyond that initial retention window. It therefore does not model the
probe's refreshed DELETE+300-second tombstone interval after the original
receipt expires, private startup blocking/capacity saturation, or concurrent
process/failover behavior. Private authorization freshness/restart cutoffs are
tested separately as timestamp primitives. No probe restart protection is
claimed. Real race, expiry and drain acceptance remains necessary.

## Cryptographic vectors and source provenance

[crypto-vectors.json](../examples/crypto-vectors.json) contains public,
deterministic test keys, a fixed timestamp, multilingual UTF-8 input and both
personal HMAC directions. It was generated with Node's cryptography and the
pinned Studio `personalProofMessage` function, then checked using Python's
independent `hashlib`/`hmac` implementation. The institutional vector was signed
with Node Ed25519 and is verified and reproduced using `cryptography`.
These keys must never be provisioned to a service.

The vector's source-file SHA-256 is the exact retrieved content hash for
`personalPdfProtocol.ts` at Studio commit
`1ae90cc26017e20815b8438cc8308232bbc8cd68`. The suite report separately binds the
proposal's current vector file. Test mutations cover both origins, job, input,
timestamps, every variable offer term, field ordering, nonce commitments,
signature encoding and the `job`/`admit` reflection boundary.

## Candidate hardening versus existing compatibility

Universal duplicate-member rejection, strict UTF-8/scalar handling and a
closed local request receiver are candidate requirements. They are tested as
proposed rules, **not asserted as universally implemented in the baseline**.
The baseline personal-offer parser has a special duplicate check; private
request reconstruction and the fixed probe already reject noncanonical
envelopes. The baseline local worker accepts more permissive parsed requests.
See the draft and implementation evidence for the compatibility distinction.

Portable schema length bounds accompany hexadecimal patterns; the suite
includes trailing-LF counterexamples so a validator's end-anchor behavior
cannot silently accept a 33-character job ID or 65-character digest. Header
observations reject CR and LF anywhere, including a final LF. These checks
test valid protocol scalars, without silently changing existing field names.

## What remains untested here

The machine-readable matrix identifies the remaining evidence clause by
clause. In particular, this package does not execute:

- A Studio build, real browser/native session, identity database, actual
  institutional membership/denial policy, or public/production provider.
- TLS, DNS, raw HTTP/CORS/header delivery, HEAD-before-PUT or network-wide
  credential and coordination traffic measurements.
- Actual HTML/network/filesystem isolation, worker availability, concurrency,
  backpressure, memory allocation/release, temporary-storage limits or process
  draining under races and cancellation.
- Live ledger expiry, provider restart/failover, every admission/DELETE race or
  a comprehensive cross-principal implementation test.
- Billing, actual geographic processing, retention practice, physical erasure,
  publication authority, link fidelity or independent print acceptance.

The report's scope and limitations are mandatory. Neither a passing schema nor
this suite's passing count replaces those acceptance steps.
