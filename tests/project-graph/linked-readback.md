# OMI-SPEC-360 · Linked project file readback

Experimental 0.1.0 profile for REQ-PRJ-010, 011, 014 and 023 of Draft
0.3.0. It covers the selected-file step of a save in Studio's Family tree
and Relationship network. It does not change the project envelope, graph
checkpoint or [local ZIP receipt](../project-archive/README.md#local-readback).

## Producer

1. Keep the intended UTF-8 bytes separately until verification finishes. The
   Studio writer uses two-space JSON with a final LF. Limit both the write
   and readback to 64 MiB. Check the last observed file revision before
   replacing a linked project. An explicit decision concerns that revision.
2. Finish the write and read the selected file again through the adapter.
   Validate the envelope. Compare the full bytes including any BOM, whitespace
   and line endings. On failure retain the previous common base, keep the
   local candidate available and report the discrepancy. Never issue a
   receipt from a cache save, download request or read-only observation.
3. After an exact match, record the revision, receipt and common base binding
   together. Keep the byte revision separate from the parsed project digest.
   Existing bindings without a revision may compare parsed objects until
   the next observation. They acquire no retrospective receipt.
4. Recheck the file against the receipt on restart and before export. A
   changed copy invalidates the displayed receipt. Exporting a receipt is
   separate from replacing a project.

## Consumer

The [JSON schema](../../static/schemas/linked-project-readback-0.1.schema.json)
defines a closed UTF-8 record of at most 64 KiB with unique member names.

| Field | Required value |
|---|---|
| `profile` | `urn:omi:profile:linked-project-readback:0.1.0` |
| `placement` | `selected-file` |
| `sizeBytes` | Whole file size in bytes, from 1 to 67,108,864 |
| `sha256` | Lowercase hexadecimal SHA-256 of exactly those bytes |

The [reference checker](../../scripts/review-linked-project-receipt.mjs)
takes the selected file, receipt and optionally an independently retained
original as byte arrays. It distinguishes a receipt match from an exact
match to all three inputs. An older matching pair can only be distinguished
from the desired version with an independent reference. Missing or oversized
inputs are indeterminate. An invalid receipt, changed file and changed original
produce distinct failure codes. No project parsing or import occurs in this
checker. Project validity requires a separate envelope and resource review.

A digest can link copies of a file. There is no signature, trusted timestamp,
provider revision or upload completion claim. A simultaneous update between
the final check and a write remains possible on APIs without atomic conditional
writes. This profile does not establish device power-loss durability.

## Reproduction

From the OMI root, install the locked dependencies and run
`node --test tests/project-graph/receipt.test.mjs`. The [exchange test](reconciliation.md#reproduction)
compares Studio receipts for three project versions with this independent
checker. The [offline browser tests](visual/README.md#reproduce) exercise the
same precompiled schema, optional original and replacement of a file while
the dialog is open. The Studio browser tests use the origin-private file
system with synthetic files. No provider account is required.
