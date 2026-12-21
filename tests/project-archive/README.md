# SPEC-360 · Project archive and local readback experiment

This experiment asks whether an independent reader can recover the same project
and resource identities from a package with separate members, and whether a
local save returned exactly the requested revision. It uses SPEC-360 Draft
0.3.0 and the existing 0.1.0 envelope. The ZIP layout and receipt are experimental.
They have no registered file extension and impose no new requirement on Studio.

## Reproduce the measurement

Use Linux, Node 24, Python 3.12 and the repository lockfile. Run from the OMI root.

```sh
npm ci --ignore-scripts
python3 -B -m unittest discover -s tests -p container_archive_review_test.py
node --test tests/project-archive/limits.test.mjs
node tests/project-archive/run.mjs > archive-review.json
cmp static/evidence/project-archive-2026-12-21.json archive-review.json
```

The [report](../../static/evidence/project-archive-2026-12-21.json) separates
21 archive cases from 11 readback cases under SPEC-350. Both assessments have
incomplete coverage. Each plan binds the SPEC-360 source, operation, role,
environment, sample generator and reader sources. To revise the experiment,
keep the dated record, archive a new run separately and update the comparison
in the Core model review workflow. A difference requires inspecting the plan
and results before adopting the new record.

To inspect the small public example locally, use a fresh directory.

```sh
d=$(mktemp -d)
python3 -I tests/project-archive/fixtures.py "$d"
node scripts/review-project-archive.mjs "$d/mixed.zip"
python3 -I tests/project-archive/store.py "$d" < "$d/mixed.zip" > "$d/receipt.json"
node scripts/review-project-archive.mjs "$d/mixed.zip" "$d/receipt.json" "$d/stored.zip"
```

Replace the last argument with `"$d/stale.zip"` to observe a revision mismatch.
The CLI exits successfully only for `valid-within-scope`. The two Python
programs in this directory are test fixtures for synthetic data. The reader
itself only reads caller-selected files and does not extract members.

## Archive review

The root entry `project.json` contains the exact UTF-8 envelope. The
[example](../../static/examples/research-project/mechanics-1.json) keeps its
beam inline. The graph and the unknown payload become separate UTF-8 JSON files
with byte counts and SHA-256 digests. The project ID, ordered resource IDs and
descriptor extensions stay in the envelope. The reader treats external bytes
as opaque, including unknown types.

1. Apply the [SPEC-330 ZIP byte checks](../../scripts/container-archive-review.py)
   to a single-disk ZIP32 STORE archive. Accept at most 16 MiB in total, 256
   entries including the envelope and 8 MiB per entry. Paths use the reader's
   ASCII subset, at most 240 characters and 16 segments. The reader rejects
   ambiguous paths, links, executable modes, inconsistent headers, gaps, overlaps,
   compression and CRC errors. Only the framing checks are shared with manuscript
   containers.
2. Check the [envelope and resources](../../scripts/review-research-project.mjs)
   against the canonical schema, unique IDs and each declared size and digest.
   Up to 1,000 descriptors can reference the same or different members.
3. Require the exact set of declared paths plus the envelope. No descriptor
   can reference the envelope. When a complete directory lacks a declared
   file, the result is invalid. With only a partial map of supplied members,
   the older envelope-only checker still reports an indeterminate result.

## Local readback

The consumer retains the verified original separately from the adapter. A
Python process creates a new file exclusively, synchronizes the file and its
parent directory, reopens it and compares the bytes. Only then does it emit
a UTF-8 JSON receipt with exactly four fields.

| Field | Value |
|---|---|
| `profile` | `urn:omi:profile:local-project-receipt:0.1.0` |
| `placement` | `local` |
| `sizeBytes` | Byte length of the entire readback archive |
| `sha256` | Lowercase SHA-256 of those same bytes |

After the writer exits, the consumer checks the receipt against the original,
reopens the stored archive and checks its contents, identity and byte revision.
The receipt limit is 64 KiB. Duplicate fields or a different placement fail.
Even a consistent older package and receipt cannot replace the original pair.
The receipt is an observation by the test adapter. It provides no signature,
freshness guarantee, authentication or proof of a remote save.

This checks local file readback across processes. Disk loss, power interruption,
concurrent updates, service authorization, Studio import, external payload
semantics and independent implementations need separate measurements.
