# OMI-SPEC-360 · Selective graph decision exchange

Experimental project-consumer profile 0.1.0, 2026-12-21. Applies to Draft
0.3.0, in particular REQ-PRJ-014, 015, 016, 022, 025 and 026. It uses
the existing [checkpoint format](visual/README.md#experimental-decision-file-010)
and [schema](../../static/schemas/graph-review-checkpoint-0.1.schema.json).
This profile does not change project envelope or checkpoint version numbers.

## Input and ownership

A current comparison consists of a validated base, local and remote project,
a selected inline graph, source-line mode, ordered conflicts, and local history.
An external decision file is untrusted. Resolve the file against the original
comparison using the checkpoint validation and replay rules, including the
entire redo suffix. Reject any difference in review identity, source mode or
conflict set. Remap positions by conflict fingerprint before comparing choices.

The terms *local* and *remote* identify the sides of the comparison. Two
reviewers may have chosen the same side. Their identities cannot be inferred
from the file. A checksum cannot authenticate its author.

## Decision table

Use only the active choices at the checkpoint's history position. Each row
describes one conflict after remapping. An answer selecting deletion counts
as a decision. A null choice means unanswered.

| Current | Incoming | Classification | Selectable |
| --- | --- | --- | --- |
| Open | Open | Still open | No |
| Chosen | Open | Retained | No |
| Open | Chosen | Available | Yes, individually or in bulk |
| Same side | Same side | Agreed | No |
| One side | Opposite side | Disputed | Yes, individually only |

1. Begin with an empty selection. Show the proposed changes, distinguishing
   current and incoming values. A bulk selection of available answers replaces
   the selection and must exclude all disputed rows, including off-screen rows.
2. Before acceptance, compute the proposed graph from the three inputs and the
   selected decisions. Report pending questions and graph validation errors.
   Provisional choices never become decisions. Refuse an invalid final graph.
3. Accept only a nonempty selection of at most 1024 eligible conflict indices.
   Bound the checkpoint at 4096 conflicts and 512 KiB. Reject invalid selections
   atomically. Cancellation, changed input or read failure leaves the active
   review and redo history intact. A linked consumer rechecks the current
   project and linked file before accepting.
4. Retain all unselected decisions. Discard local redo only upon acceptance.
   Append one ordinary choice per selected conflict in increasing current
   index order and focus the last one. Fold older actions into the initial
   choices as necessary to retain the last 1024 steps. Never append foreign
   resets, undo or redo events, or derive an edit from a missing answer.
5. Saving creates a standard 0.1.0 checkpoint. Project export or synchronization
   requires separate confirmation, full resolution, graph validation and
   the usual storage checks. Keep checkpoints private and exclude record
   values, raw imports, notes, file paths and credentials.

## Multiple decision files

For two to eight incoming files, use the same validated local comparison
throughout. Check the count and per-file size before reading the batch.
Independently verify and remap each file, including its inactive redo suffix.
Stop the entire operation on a failed check or read. No file in this mode
replaces local history. One file alone keeps the existing resume option.

For each conflict gather all active answers by file number. A file number
identifies a position in this selection only. Identical filenames and duplicate
answers are possible. Show which files chose each value and which abstained.
Neither the number of copies nor their order determines the outcome.

| Current choice | Incoming answers | Action |
| --- | --- | --- |
| Open | Every file chose the same side | Eligible for bulk or individual selection |
| Open | Split, or an answer with at least one omission | Individual only |
| Chosen | At least one answer differs | Individual replacement only |
| Any | No active answer differs from the current choice | Keep unchanged |

Start empty. Bulk selection replaces the selection across all pages.
For manual selection, allow at most one supplied, non-null alternative per
conflict. Reject any unsupported choice, unchanged answer or invalid index
atomically. Apply rules 2–5 above to the selected alternatives, including
the final graph check and local undo order. Keep filenames and file numbers
out of the exported checkpoint. No reviewer identity is asserted.

## Refresh after the other project file changes

This is a live consumer operation under REQ-PRJ-011, 014, 015, 022, 023,
025 and 026. Checkpoint loading still requires the exact original review ID.
A changed input never authorizes replay of an old checkpoint.

1. Keep the original validated base, local version, resource selection and
   source-line mode fixed. Read and validate the replacement remote version.
   An unchanged file, failed manual read, incompatible replacement or cancelled
   refresh preserves the active comparison and redo history. Check the active
   comparison again before exposing an asynchronous read.
2. On confirmed replacement, compute the new comparison from those inputs.
   Start with no decisions and no history. A linked writer detecting a stale
   version must stop the write. It may show the newer comparison directly.
3. Consider only active answers from the immediately preceding live comparison.
   For each answer find a unique new conflict by record group, ID and complete
   path. Preserve the conflict kind. Require the same three values using
   separate JSON representations in base, local, remote order. A missing
   value differs from null and from the empty string. A list item refers to
   its original base position. Never match by label or displayed ordinal.
4. Offer a decision only on an exact match, even if the earlier choice selected
   the side that did not change. Count unmatched earlier answers separately.
   A changed, new or previously open conflict requires a fresh decision.
   No chaining of suggestions across versions. A changed local version, base
   or source mode clears suggestions. Apply the 4096-conflict bound to both
   reviews. Each Studio panel keeps its suggestions separate.
5. Apply the selective acceptance rules above, including empty initial
   selection, explicit replacement of a decision, validation and independent
   undo. Bind any newly saved checkpoint to the refreshed inputs. Recheck
   the linked file on acceptance and again before project writes. Refresh
   does not write a project or establish provider revision guarantees.

The offline reviewer retains the first two input byte sequences and asks for
the third file again. Studio uses parsed project snapshots and its existing
serialization rules. Their interoperability tests use Studio export bytes.

## Reproduction

Run `node --test tests/project-graph/reconcile.test.mjs` after installing the
repository dependencies. The two-conflict test spans all 81 pairs of current
and incoming vectors, each with four selection masks. Additional tests cover
remapping, undo capacity, foreign redo and selection rejection. Follow the
[offline test instructions](visual/README.md#reproduce) for browser checks
including three pages of choices and a rejected parent cycle.

### Studio exchange

The graph CI job also runs both implementations on the same synthetic snapshot
exports with citation-line mode off and on. Across the two modes the expected
result is 176 byte-identical combined files and 472 rejected selections. The
multiple-file extension adds 13,122 cases (two source modes, nine current
states, two incoming files with nine states each, and nine possible selections).
Of these, 2,960 produce byte-identical checkpoints and 10,162 must be rejected.
An additional three-file test checks partial and split votes.

Refresh adds 162 combinations of source mode, prior choices and replacement
values for a label and a source. Each can stay unchanged, change or cease to
conflict. Of these, 64 offer at least one previous answer. Accepting all such
answers must yield byte-identical new checkpoints.

The Studio input is pinned separately from the older graph model and validators
used to reproduce existing assessments.

To reproduce, install the OMI dependencies and run these commands from a
trusted [Studio checkout at a599021](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/a59902190dbcada1d05524e0a536890479632eb8)
next to the OMI repository, using Node 24.

```sh
npm ci --ignore-scripts
node --experimental-strip-types --import ./tests/register-ts-extension-loader.mjs ../omi/tests/project-graph/studio-exchange.mjs
```

The tests cover consumer behavior with synthetic data. They do not establish
provider revision guarantees, authorization, reviewer identity or complete
project conformance.
