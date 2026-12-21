# SPEC-360 · Concurrent edits within a research graph

Two editors start with the same project. One corrects a person's name and the
other annotates a correspondence. Selecting either complete graph would drop
an edit. The [reference reviewer](../../scripts/review-graph-conflict.mjs)
combines records by ID and presents conflicting records for a decision. It
does not write to storage.

## Reproduce the 40 cases

Use Linux, Node 24, the OMI lockfile and a separate Studio checkout at
[aff72b32](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/aff72b32d19a25f2b6a401ec5494c95210867acf).
Run from the OMI root.

```sh
npm ci --ignore-scripts
node tests/project-graph/run.mjs ../open-manuscript-studio > graph-records.json
cmp static/evidence/project-graph-2026-12-21.json graph-records.json
```

The loader checks the four [source digests](studio.json) before importing
the Studio graph model, project reader, generated validator and format helpers
from a temporary directory. The Studio Ajv alias resolves to the corresponding
OMI runtime. No Studio installation, cloud account or existing profile is used.

The runner derives a synthetic graph from the [mixed example](../../static/examples/research-project/mechanics-1.json).
It sets the graph title and project ID to match the envelope, adds four people,
two relationships and one synthetic import. Studio creates both candidates.
The tests reopen proposals with its project reader, compare both orders for
independent edits and verify a conditional SQLite save with both originals
retained. A replay of the accepted proposal must fail.

## Decision procedure

Pass the [concurrent edit request](../project-concurrency/README.md) to
`reviewGraphConflict(request, studio)` with the model and project functions
returned by `loadStudio`. Retain the verified base, both candidates and the
current revision independently. The caller establishes common ancestry,
authorization and the two selected targets. Both must identify the same
inline genealogy resource with schema `omi-research-graph/1`.

1. Check both edits against the common base using the SPEC-360 inline reviewer.
   Validate all three projects with Studio. The graph metadata, imports and
   relative order of surviving base records must remain unchanged.
2. Compare whole records by collection and ID. Never match people by name.
   Preserve identical edits once. A one-sided change or deletion applies if
   the other side retained the original. For a combined proposal, keep the
   base order and append new records in UTF-16 ID order within each collection.
   Differing new records with the same ID require identity repair.
3. For competing changes or deletion versus modification, return
   `RECORD_CHOICE_REQUIRED` with a review ID and the affected records.
   Present both candidates. Supply exactly one explicit choice for each
   conflict. The example below keeps the local node and the current edge.

```js
const decision = {
  reviewId: result.reviewId,
  choices: [
    { group: 'nodes', id: 'a', choice: 'local' },
    { group: 'edges', id: 'cd', choice: 'remote' },
  ],
};
const next = reviewGraphConflict({ ...request, decision }, studio);
```

4. Recheck the combined graph after every choice. Stop on a missing endpoint,
   an incompatible node kind, duplicate relation, ancestry cycle or invalid
   workspace. Parallel Gephi edges follow the Studio editor's exception.
   Repair structural conflicts in the source versions before reviewing again.
5. If the current records already match the selection, no write is needed.
   Otherwise preview the proposal. Only an accepted proposal may be stored,
   subject to an atomic check of both `ifMatch` and `remoteSha256`. Any change
   to the reviewed inputs or revision invalidates the previous decision.

## Boundaries

The [SPEC-350 assessment](../../static/evidence/project-graph-2026-12-21.json)
covers parts of REQ-PRJ-014, 015, 025 and 026. Coverage remains incomplete.
The limit is 8 MiB per snapshot. The splice preserves raw selected records
and opaque values. Differences in record serialization can require a decision.
Changes to different fields of the same record still count as competing edits.
The model detects directed parent cycles without forbidding ordinary network
cycles. The experiment does not decide historical truth or establish that
similarly named people are identical.

This is an experimental consumer for SPEC-360 Draft 0.3.0. Live Studio
collaboration, user interaction, remote writes and concurrent import changes
require separate evidence. If a pinned input changes, retain the dated report,
review the new adapter and record a new run before updating the CI comparison.
