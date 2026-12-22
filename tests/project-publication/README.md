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
