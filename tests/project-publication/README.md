# OMI-SPEC-360: reviewed public project metadata

This experimental reference check addresses a **subset** of Draft 0.3.0
REQ-PRJ-021 and REQ-PRJ-022 (explicit projection and review, independently
materialized output, privacy by default). It introduces no normative field,
wire format, or change to the project envelope. It cannot confer complete
conformance or permission to publish.

Run from the repository root:

```sh
npm ci
node --test tests/project-publication.test.mjs
```

The same suite runs under `npm run test:core-models` and is associated with
SPEC-360 by the website's per-specification reference suite map.

## Check a Studio export locally

After `npm ci`, run this command from the repository root with the two
original files from one review. Keep both outside the repository. The
private evidence contains the entire review source. Never upload it to CI,
include it in a report or publish it alongside the public JSON.

```sh
node scripts/review-studio-publication.mjs public.json PRIVATE-research-review.json
```

The adapter accepts the Studio `omi-private-publication-review` 0.1.0 envelope.
It passes the exact UTF-8 contents of `sourceText` and `decisionText` and the
unmodified public bytes to the metadata or resource verifier selected by
the decision profile. Only the outcome, fixed diagnostic codes and applicable scope flags go to stdout.
Exit 0 means valid within the selected scope, 1 means invalid, and 2 means
indeterminate (for example unavailable files or exceeded limits).

The adapter reads regular files and caps the private envelope at twice the
combined 8 MiB source and 128 KiB decision budgets plus 1 KiB for wrapping.
The public input limit is 256 KiB. Metadata has narrower limits of 64 KiB for
output and 8 KiB for the decision. A match concerns only the recorded snapshot.
It cannot establish that the current project still matches, authenticate the
reviewer or grant permission to publish. Compare against a separately trusted
current source when assessing freshness.

## Current-source check and fresh review

This experimental reference check for SPEC-360 Draft 0.3.0 separates a
historical pair match from a match against a supplied current source. It
exercises the explicit review and privacy boundaries of REQ-PRJ-021/022.
It adds no field to the envelope or decision.

```sh
node scripts/review-studio-publication.mjs --check-current public.json PRIVATE-review.json PRIVATE-current-source.json
```

The API is `checkCurrentStudioSource(output, evidence, currentSource)`.
Supply three byte arrays. The CLI reads bounded regular files. Keep both
private inputs outside public repositories, logs and publication bundles.

1. Obtain the current review source independently from the active workspace.
   In Studio expand **Offline source check** and choose **Save private review
   source**. This optional, unencrypted file contains omitted data. Keep
   it private. A fingerprint alone cannot be used for `--source-impact`.
   Use the same profile and serialization as the original producer. Graph
   and metadata sources represent the complete validated project. A mechanics
   result includes an ephemeral table. Code output uses the current run's
   bound result envelope, including its creation time.
2. The reviewer verifies the original pair, including the decision, selected
   projection, source and public output bytes. A rejected or malformed review
   cannot pass by supplying an identical third file.
3. Compare the third input with the verified source bytes exactly, up to 8 MiB.
   There is no whitespace, BOM or newline normalization. Any change to an
   omitted note, unselected record or opaque extension also breaks equality.

| Condition | CLI result |
| --- | --- |
| Valid pair and identical current snapshot | Exit 0, `CURRENT_SOURCE_MATCH`, `approvalGranted: false` |
| Valid pair and different current bytes | Exit 1, `CURRENT_SOURCE_MISMATCH` |
| Invalid pair | Existing profile error, without a current match |
| Missing, unreadable or oversized current input | Exit 2, indeterminate. No fallback to a two-file review. |

The result exposes no private content or identifier. The caller is responsible
for the third input's origin and freshness. Extracting it from the historical
evidence merely compares the snapshot with itself. This check grants no
publication authority, runs no project code and cannot observe later edits.

### Compact private source fingerprint

For an offline check without saving another complete private project,
open the relevant review in Studio. Expand **Offline source check** and
choose **Save private source fingerprint**. Use the resulting file locally.

```sh
node scripts/review-studio-publication.mjs --check-fingerprint public.json PRIVATE-review.json PRIVATE-source-fingerprint.json
```

The experimental API is
`checkStudioSourceFingerprint(output, evidence, fingerprint)`. All three
inputs are byte arrays. The original pair must pass its normal review,
including independent recomputation of the source and output digests.
The third file is limited to 256 bytes. It must equal the compact UTF-8
serialization below, with the displayed member order, no BOM, whitespace
or final newline. The values shown are for the synthetic graph fixture.

```json
{"format":"omi-private-source-fingerprint","version":"0.1.0","sourceBytes":1084,"sourceSha256":"df9a89ebd965cb49d0b292c5b283e154e920e7a5f2f8203adecce835476d62da"}
```

Count the UTF-8 bytes of the complete review source before escaping it for
storage in the evidence. Compute SHA-256 on those same bytes and encode as
64 lowercase hexadecimal digits. A graph and its metadata may intentionally
share one fingerprint. Each public artifact still requires its own valid
decision and evidence.

| Result | Meaning |
| --- | --- |
| Exit 0, `SOURCE_FINGERPRINT_MATCH` | Verified pair and matching fingerprint. `approvalGranted` is false. |
| Exit 1, `SOURCE_FINGERPRINT_MISMATCH` | Different fingerprint or noncanonical file. Verify the source and file format. |
| Exit 1, profile error | Invalid pair. No fingerprint can repair a failed review. |
| Exit 2 | Indeterminate, including missing, unreadable or oversized inputs. |

A fingerprint can link copies of a private source. Keep it private.
Anyone with the old evidence can reconstruct the fingerprint. Its origin
and freshness must be checked separately. For direct comparison of all
bytes, use `--check-current` with an independently obtained complete source.
The two commands accept different inputs and never fall back to each other.

Nyissa meg a Stúdióban **A forrás ellenőrzése internetkapcsolat nélkül**
részt, majd válassza a **Privát forráslenyomat mentése** gombot. A fájl a teljes
ellenőrzött forrás UTF-8-bájthosszát és SHA-256-lenyomatát tartalmazza.
Azonos források összekapcsolhatók vele, ezért tartsa a privát fájlok
között. Az egyezés önmagában nem igazolja a forrás frissességét vagy a
közzétételi jogosultságot.

### Check only the current source

Use this experimental SPEC-360 check when there is no public export or
review decision. Supply the complete current review source and a separately
saved private fingerprint. Keep both inputs on the local device.

```sh
node scripts/review-studio-publication.mjs --check-source-fingerprint PRIVATE-current-source.json PRIVATE-source-fingerprint.json
```

The API is `checkSourceFingerprint(source, fingerprint)`. The first byte
array must contain a supported project envelope (up to 8 MiB). Validate
it before comparing the fingerprint. No package member is fetched. A
missing external member gives an indeterminate result. Hash the original
source bytes, including any final newline, and check the same compact
fingerprint representation and 256-byte limit as `--check-fingerprint`.

| Input or result | Scope |
| --- | --- |
| `SOURCE_ONLY_FINGERPRINT_MATCH` (0) | The supplied project bytes match. Both `publicationChecked` and `approvalGranted` are false. |
| `SOURCE_FINGERPRINT_MISMATCH` (1) | Different bytes or a noncanonical fingerprint. An invalid project fails its own validation first. |
| Indeterminate (2) | Missing, unreadable, unsupported, incomplete or oversized inputs cannot establish a match. |

The scope is the project envelope and its exact bytes. This check cannot
validate a public projection, restore a selection, certify calculations or
establish who supplied either file. Studio can perform the same comparison
against the open review source without writing a complete project copy.
For an older code result, preserve the original envelope timestamp by
verifying the pair in Studio and requiring the fingerprint there.

A `--check-source-fingerprint` kapcsolóval közzététel előtt is összevethető
az aktuális forrás és a korábban mentett lenyomat. A nyilvános fájl és
a jóváhagyás ellenőrzéséhez használja a háromfájlos `--check-fingerprint`
parancsot. A forrás egyezése önmagában nem ad közzétételi engedélyt.

### Diagnosing a fingerprint mismatch

Both fingerprint commands keep exit 1 and the code `SOURCE_FINGERPRINT_MISMATCH`.
The optional `reason` field explains a failed byte comparison. Consumers
should continue to handle the same code from older reviewers without a
reason. The original source or pair must pass verification first.

| Reason, in evaluation order | Interpretation |
| --- | --- |
| `INVALID_FINGERPRINT` | Invalid UTF-8 or JSON, duplicate, missing or extra keys, unsupported format or version, invalid byte count or digest. |
| `NONCANONICAL_FINGERPRINT` | The decoded fields are supported but their encoding differs from the compact format. Examples include a BOM, newline, reordered keys or alternate number spelling. |
| `SOURCE_LENGTH_DIFFERS` | The recorded UTF-8 byte count differs from the source length. This takes precedence over a different digest. |
| `SOURCE_DIGEST_DIFFERS` | The byte counts agree and the SHA-256 digests differ. Even an edit to a withheld note can produce this result. |

A valid byte count is an integer from 1 through 8,388,608. A digest is
exactly 64 lowercase hexadecimal digits. Parsing only explains failure.
Never rewrite a file and accept the rewritten bytes. Formatting errors
can coexist with source changes. The reason cannot identify which file
changed or why. No lengths, digests, paths or private values are returned.
The existing 256-byte limit and indeterminate outcomes still apply.

The shared `fingerprint-mismatches.json` cases target the synthetic graph
in `studio-publication-pairs.json`. Decode the outer array once and pass
each `file` string as exact UTF-8 bytes to both checks.

A `reason` mező külön jelzi a hibás szerkezetet, az eltérő formázást,
a különböző bájthosszt és az azonos hossz mellett eltérő lenyomatot.
Az eredeti fájlok ellenőrzéséig az eltérés oka nem állapítható meg
biztosan. A jelentés nem tartalmaz privát adatokat vagy lenyomatértékeket.

### How a project edit affects selected public data

Use the complete current project from the workspace (up to 8 MiB). Keep
the current source and the review evidence private.

```sh
node scripts/review-studio-publication.mjs --source-impact public.json PRIVATE-review.json PRIVATE-current-source.json
```

`compareStudioSourceImpact(output, evidence, currentSource)` accepts three
byte arrays. The checker verifies the historical pair first. It then
validates the current envelope, requires the same project ID and compares
only the reviewed metadata fields, graph records or result cells. Graph comparison
requires the original resource descriptor and follows the recorded order,
IDs and label choices. It never substitutes a record by name or adds a
missing endpoint. No code runs and no external resource is fetched.

| Result | Meaning |
| --- | --- |
| Exit 0, `SOURCE_IMPACT` | Comparison completed. `sourceChanged` reports a byte difference in the full source. `approvalGranted` is always false. |
| Exit 1, invalid | The review or input failed validation, or the project ID differs (`DIFFERENT_PROJECT`). |
| Exit 2, indeterminate | Includes missing input and selections that cannot be reconstructed safely (`SELECTION_UNAVAILABLE`). |

With `impact.kind` equal to `unchanged`, a private note, omitted field or
serialization may still have changed. A `metadata` report lists modified
field names. A `graph` report counts changes and gives the first ten
changed positions per list, starting at zero. Positions belong to this
selection only. Reports omit names, private identifiers and field values.
Use `--check-current` for exact equality. Any source edit still fails that
check. Both implementations exercise the edits in `source-impact.json`.

For result tables and charts, supply the current review snapshot including
the inline result. The project ID and resource descriptor must match.
For a Studio mechanics snapshot, the source resource and selected case
must also match. The checker reads the supplied cells without evaluating
the project. A different code run binding yields `DIFFERENT_PROJECT`.

A `matrix` impact reports the changed cell count, up to ten zero-based
row and column positions, the indices of columns whose label or unit
changed, and whether the chart type changed. The comparison preserves
cell types, numeric token spelling and exact strings. A missing selected
cell, incompatible chart dimensions or invalid series yields
`SELECTION_UNAVAILABLE`. Changes to omitted cells alone leave the
projection unchanged.

The original row and column selections determine the positions. Studio
can assign IDs by position, so moving a row can change several cells.
Use `--compare` with two public outputs and explicit key columns for
key-based matching. The 14 shared edits in `result-source-impact.json`
use zero-based source coordinates with headings at row zero. Expected
positions count only selected data rows and columns, starting at zero.

A `--source-impact` megmutatja, érinti-e a projekt módosítása a kijelölt
nyilvános adatokat. Egy kihagyott jegyzet változása esetén a kivonat
változatlan maradhat. Az új forrás közzétételéhez ilyenkor is új
ellenőrzés és jóváhagyás szükséges. A táblázatok és diagramok esetén
a jelentés a módosult cellák számát, az első tíz helyét, a megváltozott
fejlécű vagy mértékegységű oszlopok sorszámát és a diagramtípus
változását jelzi. A cellaértékeket nem tartalmazza.

### Producer and consumer interoperability cases

The independent tests use all eight synthetic Studio pairs. The Studio
workflow checks the loaded source again when the user requests a new review.

| Case | Expected behavior |
| --- | --- |
| Exact match and fresh source | Copy editable choices only. No previous preview or approval. |
| Graph labels previously selected | Preserve entity and relationship order. Require fresh opt-in for each label. |
| Metadata fields previously selected | Keep the ordered field names and obtain their values from the current source. |
| Private edit after a successful check | Refuse reuse, including when the public projection would be unchanged. |
| Different source kind, project or resource descriptor | Refuse reuse without looking up a replacement by name. |
| Only the candidate comparison succeeds | No selection reuse or publication approval. |

Az új ellenőrzés a korábbi fájlpárt és a külön beszerzett aktuális
forrást is vizsgálja. Egy kihagyott privát jegyzet módosítása is
megszünteti az egyezést. A Stúdió az új ellenőrzésbe csak a kijelölést
viszi át. A nevek és a kapcsolatok feliratainak közlését ismét ki kell
választani, az új előnézetet pedig külön jóvá kell hagyni.

## Detached review contract

Supply three independent byte arrays to
`reviewProjectPublication(currentProjectBytes, outputBytes, decisionBytes)`:

1. The current portable inline project (envelope 0.1.0); the existing
   project review must return valid-within-scope. External-member projects
   are indeterminate without their bytes; the reviewer never follows a path.
2. The independently materialized, metadata-only JSON output. Its exact
   root shape is a format of `omi-public-project-metadata`, a version of
   `0.1.0`, and a `metadata` object containing only explicitly approved
   fields, copied from the current source.
3. The decision, independently obtained from the review process: an exact
   JSON object with `profile` equal to
   `urn:omi:profile:project-metadata-publication-review:0.1.0`,
   `projectId`, `sourceSha256`, `outputSha256`, `audience` (public),
   `disposition` (approve), and `fields` (a unique nonempty selection).

Both SHA-256 digests refer to the **exact input bytes**, not reserialized
JSON. Even a whitespace-only change requires a fresh decision; a change to
private source data also invalidates the previous decision. Missing decisions,
unavailable members and exceeded resource limits are indeterminate, never a
pass. Rejected decisions, extra fields, edited values and stale digests are
invalid. A matching decision cannot override the profile's exclusion policy.

Allowed fields are only title, description, language, and keywords. The
first two are nonempty text (1,000 and 4,000 Unicode code points respectively),
language matches a narrow language-tag pattern, and keywords contain at most
32 text values of up to 200 code points. Text containing control characters
or recognizable URL forms is refused in this intentionally link-free profile.
Output contains no source identity, source digest, resource descriptors,
participants, private notes, opaque extensions, storage bindings, or decision.
No project or output is written or sent anywhere by the reviewer.

## Scope of evidence

The tests use synthetic values only, including hostile extra fields and
synthetic credential-bearing URLs. Envelope integrity is not a certification
that the private source itself complies with every SPEC-360 requirement.
The source and decision are private review material, not public evidence.
Diagnostics return only outcome and fixed diagnostic codes, not field values.

A passing result demonstrates the bounded comparison, not the authenticity of
the supplied decision, authority of the reviewer, a live access control, an
anonymization guarantee, or a working Studio publication feature. Free text
may still contain private information or secrets, including unrecognized URL
forms; trusted human review and a separate authorization check remain
necessary before disclosure. The consumer must safely render the JSON as data.
No resource-level publication, arbitrary transformation, remote hosting or
revocation of an already published result is assessed here.

The cases exercise explicit approval, project and byte binding, an allowlist,
source validation, metadata value preservation, privacy exclusions, duplicate
JSON members, invalid UTF-8 and bounds. Every expected negative case must
produce its specified rejection (or indeterminate result where applicable).

## Reviewed resource projections (experimental)

The separate `reviewProjectResourcePublication(sourceBytes, outputBytes,
decisionBytes)` profile extends the same detached comparison to bounded
research graph slices and result tables. It tests a subset of REQ-PRJ-021/022
and the explicit resource identity principle of REQ-PRJ-025. It does not
change the normative SPEC-360 Draft 0.3.0 or the portable envelope. Run:

```sh
node --test tests/project-resource-publication.test.mjs tests/project-publication.test.mjs
```

The resource suite is also included in the website's per-SPEC reference results
and core-model CI. Only the exact public artifact, not the private project or
decision, is a candidate for publication after separate trusted review and
authorization.

### Approval and output

The decision has exactly these keys: `profile` (the value
`urn:omi:profile:project-resource-publication-review:0.1.0`), `projectId`,
`sourceSha256`, `outputSha256`, `audience` (public), `disposition` (approve),
`resource` (exact `resourceId`, `resourceType`, `schemaVersion`, `mediaType`)
and `selection`. The two digests bind exact current private project bytes
and the reviewed output bytes. A new review is required even if only private
source data changes. Missing, stale, unsupported or malformed inputs cannot
establish a pass. External members are not fetched or opened.

The output has exactly the root members `format` (omi-public-project-resource),
`version` (0.1.0) and `projection`. The projector derives an expected value
for comparison, not a document to publish automatically. Explicit selection
order determines output order. All other fields and records are excluded,
and unknown output members fail the comparison even with an otherwise matching
approval. Diagnostic outcomes contain fixed codes, not private field values.

### Family tree / relationship network

The supported input descriptor is `org.omi.genealogy`,
`omi-research-graph/1`, `application/json`, using the corresponding inline
graph model (see [Studio model at c79a797](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/c79a797a134ec63d8095edaaecba2f88ac0288cb/src/modules/genealogy/model.ts)).
The selection is an object containing `kind: "graph"`, `nodes` and `edges`
arrays. Each selection entry contains an exact private record `id` and
`includeLabel` boolean. Only expressly selected nodes and edges are present
in the result. A selected edge with an unselected endpoint is rejected, not
silently included or removed.

For example, the independent public output for two selected nodes and a
reviewed parent relationship can be:

```json
{
  "format": "omi-public-project-resource",
  "version": "0.1.0",
  "projection": {
    "kind": "graph",
    "nodes": [
      {"id": "n1", "kind": "person"},
      {"id": "n2", "kind": "person", "label": "Synthetic name"}
    ],
    "edges": [
      {"id": "e1", "from": "n1", "to": "n2", "kind": "parent",
       "directed": true, "pedigree": "adopted", "certainty": "uncertain"}
    ]
  }
}
```

Node type, edge type, endpoints, direction, pedigree and uncertainty must be
preserved. The reference checks unique source IDs, valid endpoints, parent
cycles and the supported relationship types; it refuses self-loops in this
narrow subset. It does not validate every private graph field or assess
historical claims. The output uses projection-local node/edge IDs allocated
in approved order, rather than copying the original IDs. No full resource,
original imports, notes, source references, places, dates, family IDs,
alternate names, coordinates or unknown extensions are automatically included.
Labels require separate opt-in for each record. This is data minimization,
not anonymization: topology, type and labels can still identify people.

### Result tables and chart data

To test a provider-neutral result snapshot without pretending that Studio's
manuscript code-authoring result is already a portable project resource, the
examples define a **synthetic, experimental** resource type
`org.example.result-table`, schema version `1`, media type
`application/json`. Its inline object contains `columns` (unique `id`,
`label`, `unit`) and `rows` (unique `id`, `values` object keyed by column
ID). Other private fields are opaque and excluded. This is not a registered
OMI resource type or a general Studio project import/export contract. Studio
[uses this type](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1729138333566a06146d439180ebd09cf0796353) for a temporary
mechanics result snapshot in private review evidence only; it is not persisted
as a durable resource.

The decision selection is `kind: "result-table"` plus unique nonempty
`columns` and `rows` arrays of exact private IDs. An output projection contains
only `kind: "result-table"`, the selected column labels and units in approved
order, and the corresponding rectangular row-major cells. Private row and
column IDs, source code, run history, provider bindings and unselected cells
are excluded. Missing cells are rejected; an explicitly stored JSON null is
preserved and is not converted to zero. Scalar text, boolean, null and finite
numbers can be retained; nested objects are refused. Recognizable URL forms
and control characters in selected text are refused. Numeric JSON tokens must
also match the exact source cell spelling, so rounding of differing decimals
or normalizing the source exponent cannot pass even if the parsed JavaScript
values compare equal. This preserves the source's numeric representation,
not the scientific validity of the original result, or the precision of every
subsequent JSON consumer.

For example, a reviewed table suitable for a separate chart consumer:

```json
{
  "format": "omi-public-project-resource",
  "version": "0.1.0",
  "projection": {
    "kind": "result-table",
    "columns": [{"label": "x", "unit": "s"}, {"label": "y", "unit": "m"}],
    "rows": [[0, 1.25], [2, null]]
  }
}
```

The reference checker does not run code, derive or validate solver results,
certify a calculation, render a graph/chart, attest execution provenance, or
make a Studio publication workflow. A public scientific result needs its
appropriate methodology, provenance and human review independently.

### Code editor tables and charts

This experimental extension uses the existing resource decision and
`result-table` selection for both matrices. Code tables use the same
`org.example.result-table` resource as other tables. Chart snapshots use
`org.example.result-chart`, schema version `1`, media type `application/json`.
Their inline matrix additionally declares `chartType`. Public chart projections
contain exactly `kind: "result-chart"`, `chartType`, `columns` and `rows`.
The resource identity and both digests bind this choice.

The first selected column must be the source label column. Chart rows and
series preserve source order. The supported types are bar, horizontal-bar,
stacked-bar, stacked-100, line, area, pie, donut, scatter and radar. Scatter
requires X and Y following the label. Pie and donut require one nonnegative
series with at least one positive value. Cell strings retain their spelling.
Numeric series must be finite decimal literals, including optional exponents
with decimal points or a decimal comma with one or two fractional digits and
no exponent. Missing values cannot stand for numeric zero.

The Studio snapshot carries a run digest and the complete private cell
matrix. The verifier checks the data projection without executing code or
evaluating a formula. It cannot certify the program, chart rendering,
authenticity of the run, or freshness relative to an open editor.

### Bounds and remaining work

Inputs are bounded to 8 MiB project bytes, 256 KiB output bytes, 128 KiB decision
bytes and 64 JSON nesting levels. Source graph bounds are 10,000 nodes and
30,000 edges, with at most 1,000 selected nodes and 2,000 selected edges.
Source result tables have at most 64 columns and 1,000 rows, with at most
24 selected columns and 500 selected rows. Graph labels have at most 1,000
code points, table headings 200, units 64, and text cells 500. The same
limits on credentials and human authority as in the metadata profile apply:
recognizable URL checks are not a comprehensive private-data detector.
A successful result is scoped, synthetic reference evidence, not proof of
Studio implementation or overall conformance.

## Studio implementation checkpoint — 2026-12-22

The merged [Studio workflow](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/1729138333566a06146d439180ebd09cf0796353)
produces the experimental metadata and resource artifacts with a separate
private source/decision file after explicit preview and approval.
[Studio #1604](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1604) checks the reference resource
profile's identifier bounds before preview; the general project remains
editable even when a narrower publication profile cannot be used.
The Studio producer and these reference tests are separate source-level
results; they do not certify every actual producer output. Cross-check exact
source/decision/artifact bytes for each supported selection and candidate,
with stale and private-data negative cases. Do not copy the full source or
decision into public artifacts or logs. Review and readback are not authority.

## Comparing public graph and metadata exports

This experimental check covers comparison after explicit review under
REQ-PRJ-021 and REQ-PRJ-022. It adds no field to the project or decision.
Use the original public file and its private evidence as the trusted pair.
Supply a separate public candidate. Graphs and metadata take no key argument.

```sh
node scripts/review-studio-publication.mjs --compare APPROVED.json PRIVATE-review.json CANDIDATE.json
```

The reviewer verifies the baseline before reporting any differences. It
requires the same format, version and public projection kind. The metadata
limit is 64 KiB and the graph limit is 256 KiB. Unknown fields, duplicate
JSON members, invalid text, unsupported graph records and broken relationships
prevent comparison. A stale baseline returns `BASELINE_NOT_VERIFIED`.

| Report | Interpretation |
| --- | --- |
| `PUBLIC_METADATA_COMPARISON` | `added`, `removed` and `modified` list approved profile field names only. Keyword array order matters. |
| `PUBLIC_GRAPH_COMPARISON` | `nodes` and `edges` give original and candidate counts, the number of changed overlapping positions and the first ten changes per list. |
| `exactBytes` | False even for formatting-only differences. A completed comparison always sets `approvalGranted` to false. |

Graph positions are zero-based in the CLI and one-based in Studio. Local
IDs follow the order of the export. Comparing positions cannot establish
that they refer to the same person. A single insertion may shift several
positions. Changes distinguish record kind, endpoints, directionality,
parentage, certainty and label addition, removal or modification. The
report does not copy values, labels, private identifiers or supplied key
names. New records beyond the overlap affect counts only.

Exit 0 means the comparison ran, including when files differ. Exit 1
signals invalid input and exit 2 signals an indeterminate result. No input
is written. The 24 shared cases in `public-record-comparison.json` use the
original synthetic Studio metadata and graph pairs. Independent tests cover
edge changes, stale evidence, byte limits and CLI behavior.

A családfák és kapcsolathálók összevetése a nyilvános listákban elfoglalt
helyeket vizsgálja. A sorszámokból nem lehet személyazonosságra következtetni.
A metaadatoknál a jelentés az új, a hiányzó és a módosult mezők nevét
sorolja fel. A fájlok tartalma és a privát azonosítók nem kerülnek a
jelentésbe. A sikeres összevetés nem ad közzétételi engedélyt.

## Bounded public table/chart comparison

After independently verifying the original public artifact against its
private review, compare it with another saved public JSON locally:

```sh
node scripts/review-studio-publication.mjs --compare APPROVED.json PRIVATE-review.json CANDIDATE.json 0,1
```

The final argument is an explicit comma-separated list of zero-based public
column positions (a composite key in this example). Duplicate or empty keys,
different column metadata, invalid JSON or a candidate outside the bounded
shape stop the comparison. The report lists zero-based added/removed row
positions, moved positions and changed cell coordinates, never cell values.
Numeric tokens are compared exactly rather than via rounded numbers.
Reordering means a changed relative rank among keys present in both files;
insertions and deletions alone do not reorder shared keys. Studio displays
one-based positions; the CLI and the synthetic `public-row-comparison.json`
fixture use zero-based positions. Both implementations exercise the same cases.
A completed comparison is not approval, a schema or chart rendering
certificate, or permission to publish the candidate. A matching file still
requires a new review before a selection may be reused. No file is changed.

Magyarul: a kulcsoszlopokat a nyilvános vetület nullától számozott oszlopai
adják meg. A jelentés csak sor- és oszloppozíciókat közöl; nem ad ki
cellatartalmat vagy privát azonosítót. Az egyezés nem jóváhagyás, a privát
bizonyítékot pedig nem szabad nyilvánosságra hozni.

## SPEC-360 interoperability check for Studio exports

The reference reviewer consumes eight synthetic pairs produced by Studio.
They cover metadata, a graph, a mechanics result with units, a code table
and line, scatter, pie and donut charts. The fixture stores the public JSON
and detached evidence as separate strings. Decode the outer array once and
pass each string as UTF-8 bytes without reformatting the inner JSON.
The same digest of the compact outer array is checked in both repositories.
The test also crosses the pairs and changes source or output bytes separately.

To reproduce the fixture, run this from a Studio checkout with dependencies installed:

```sh
node --experimental-strip-types --import ./tests/register-ts-extension-loader.mjs tests/fixtures/studio-publication-pairs.ts > studio-publication-pairs.json
```

Compare that file with `tests/project-publication/studio-publication-pairs.json`
in this repository. Only the fixed synthetic generator belongs in this check.
Keep real evidence private. A sample match covers the supplied bytes only.

For a candidate chart with matching type and columns, apply the same row
rules used to derive the reviewed chart before pairing keys. Require at
least one row, text labels and finite numeric strings in every series.
Decimal commas allow one or two fractional digits without an exponent.
Pie and donut values must be nonnegative with at least one positive value.
An invalid chart yields `EMPTY_CHART`, `INVALID_CHART_LABEL` or
`INVALID_CHART_VALUE` after the general cell checks. The CLI exits with
status 1 without disclosing a cell. Ordinary tables keep their scalar types.
The two test suites share the 15 cases in `public-chart-comparison.json`.

A Stúdió nyolc mesterséges példáját a független ellenőrző az eredeti
bájtok alapján vizsgálja. A mentett diagram sorait csak akkor lehet kulcs
alapján párosítani, ha az összes adatsor megfelel az előnézet szabályainak.
A kör- és gyűrűdiagramoknál legalább egy pozitív érték szükséges, és
negatív érték nem szerepelhet. A vizsgálat nem ad közzétételi engedélyt.

### Cross-repository check

The Core model review workflow regenerates all eight pairs from Studio
main, checks the six shared fixture files byte for byte and runs the OMI
reader tests on the identical collection. A difference stops the job
without printing file contents. The run summary identifies both checkouts.

In the opposite direction Studio tests its producer against a fixed OMI
revision on each main push and pull request. The synthetic cases include
private current bytes captured before approval, mismatches and rejected
reviews. See [the reporting rules](../../scripts/spec-status.md). Keep
real projects and review files out of both workflows.

### Distinguishing a sort from an edit

An author sorts a table by year. The editor sees different values at many
positions, even though each selected row still occurs exactly as often as
before. A second example swaps the years but leaves the names in place.
This changes which year belongs to each name. Comparing each column in
isolation would miss the error.

The experimental `--source-impact` check reports `rowOrderOnly: true` only
for a changed matrix with equal complete selected rows, including duplicate
counts, cell types and exact numeric tokens. Headings, units and chart type
must also agree. Omitted fields are outside this comparison. The check
preserves the positional differences and never infers record identity.
A line chart can tell a different story after a sort. Review it again.
Neither outcome carries forward approval under REQ-PRJ-021 or establishes
that a projection is safe to publish under REQ-PRJ-022.
