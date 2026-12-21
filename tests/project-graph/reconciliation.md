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
Studio input is pinned separately from the older graph model and validators
used to reproduce existing assessments.

To reproduce, install the OMI dependencies and run these commands from a
trusted [Studio checkout at 58f8343](https://github.com/open-manuscript-initiative/open-manuscript-studio/commit/58f834350e7b5e66159243e1748e745cafc2a49a)
next to the OMI repository, using Node 24.

```sh
npm ci --ignore-scripts
node --experimental-strip-types --import ./tests/register-ts-extension-loader.mjs ../omi/tests/project-graph/studio-exchange.mjs
```

The tests cover consumer behavior with synthetic data. They do not establish
provider revision guarantees, authorization, reviewer identity or complete
project conformance.
