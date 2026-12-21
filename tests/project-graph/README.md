# SPEC-360 · Concurrent edits within a research graph

Two editors start with the same project. One corrects a person's name and the
other annotates a correspondence. Selecting either complete graph would drop
an edit. The [reference reviewer](../../scripts/review-graph-conflict.mjs)
combines records by ID and presents conflicting records for a decision. It
does not write to storage.

Try the [offline visual comparison](visual/README.md) to review choices, preview the combined graph and undo decisions before downloading a copy.

## Reproduce the 40 record, 40 field and 46 item cases

Use Linux, Node 24, the OMI lockfile and a separate Studio checkout at
[aff72b32](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/aff72b32d19a25f2b6a401ec5494c95210867acf).
Run from the OMI root.

```sh
npm ci --ignore-scripts
node --test tests/project-graph/values.test.mjs
node tests/project-graph/run.mjs ../open-manuscript-studio > graph-review.json
cmp static/evidence/project-graph-items-2026-12-21.json graph-review.json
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

## Record-level decisions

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

## Field-level decisions

Use `reviewGraphFields(request, studio)` from the same module to combine
independent changes to fields on an existing node or edge. The request uses
the same snapshots, revision and target selections as the record API. The
reviewer returns a preview for confirmation. It never writes the project.

| Local edit | Current edit | Result |
|---|---|---|
| Correct a birth date | Supply the source for that person | Keep both changes. |
| Correct a birth date | Supply a different birth date and a source | Choose the date and keep the source. |
| Remove a position | Change that position | Choose removal or the new position. |
| Edit an edge's source | Update its certainty | Keep both changes. |
| Replace the origin of an edge | Replace its destination | Review the relationship as a unit. |
| Delete an edge | Edit its notes | Decide whether to retain or delete the edge. |

The reviewer compares the exact JSON value of each top-level property against
the base. Equal changes apply once. An absent value differs from null, false
and an empty string. Nested values such as alternate names, coordinates, Gephi
metadata and unknown extensions each remain indivisible. Raw value tokens
preserve opaque decimal precision. Formatting differences inside a value may
require review. Record IDs identify the targets and cannot be selected as
editable fields.

A divergent value returns `FIELD_CHOICE_REQUIRED`. Each conflict identifies
the collection, record ID, affected fields and reason. Display the corresponding
values from the retained candidates. Copy the exact ordered `fields` array
from each conflict into its choice. An empty array denotes a whole-record
deletion versus an edit. For edges, `from`, `to`, `kind`, `directed`,
`pedigree` and `familyId` travel together to avoid inventing a relationship.
The example assumes the only disputed fields are the person's birth date and
the relationship's source.

```js
const result = reviewGraphFields(request, studio);
if (result.code === 'FIELD_CHOICE_REQUIRED') {
  const decision = {
    reviewId: result.reviewId,
    choices: [
      { group: 'nodes', id: 'a', fields: ['birthDate'], choice: 'local' },
      { group: 'edges', id: 'cd', fields: ['source'], choice: 'remote' },
    ],
  };
  const reviewed = reviewGraphFields({ ...request, decision }, studio);
  // Inspect the result again. A choice can invalidate the combined graph.
}
```

A decision belongs to one mode, revision and set of snapshots. Missing,
duplicate, extra or stale choices yield no proposal. Resolving a conflict
keeps unrelated fields from both sides. The same final graph validation and
conditional storage requirements apply in both modes. Applications must still
review whether a citation actually supports the selected date.

## Item-level decisions

Call `reviewGraphItems(request, studio)` to retain independent edits within
supported collections. The record and field APIs keep their earlier behavior.
The item API accepts the same request and checks the graph with the same
Studio reader. It returns a proposal for review, never a storage receipt.

| Collection | Identity and decision unit |
|---|---|
| Node `alternateNames` | Exact unchanged names anchor each edit. A disputed item uses its zero-based position in the verified base. |
| Node or edge `source` | Free text by default. Only use `{ sourceLines: true }` as a third argument when the caller knows that each line represents one citation throughout the reviewed graph. |
| Graph `imports` | The import ID identifies the complete source record. Equal filenames do not identify a source. The original text, binary representation and provenance stay together. |
| Gephi `attributes` and `attributeTypes` | The value and declared type of each key form a pair. |
| Gephi `visual` | Each property is independent of attributes with the same key. Other top-level Gephi properties are compared as whole values. |

For example, the original names are `["A", "B", "C"]`. One editor changes B to
Bee and appends D. The other changes B to Bé and prepends Á. Choosing Bee yields
`["Á", "A", "Bee", "C", "D"]`. The two independent additions survive.

```js
const result = reviewGraphItems(request, studio);
if (result.code === 'ITEM_CHOICE_REQUIRED') {
  // For this example the only conflict is item 1 in the base list for node a.
  const decision = {
    reviewId: result.reviewId,
    choices: [{ group: 'nodes', id: 'a', fields: ['alternateNames', '1'], choice: 'local' }],
  };
  const reviewed = reviewGraphItems({ ...request, decision }, studio);
  // Check the outcome, preview the proposal and apply the same conditional write.
}
```

Use the collection, ID and complete `fields` array from each conflict.
Examples include `['source', '0']`, `['gephi', 'attributes', 'year']`
and `['gephi', 'visual', 'color']`. An import conflict uses group `imports`,
its ID and `[]`. An item choice must match the original snapshots, revision and
source mode. The index refers to the original list even if another editor has
inserted earlier items.

### Order and ambiguity

- Compare exact strings without trimming, case folding or Unicode normalization.
  Between unchanged anchors, a single replacement can be distinguished from an
  insertion or deletion. Competing replacements and deletion versus replacement
  require a choice for that base item.
- Combine insertions in the same gap while preserving both input orders. Emit
  an identical insertion once. Break ties between independent additions by
  UTF-16 order. The separate sequence test checks all 4,225 pairs of ordered
  subsets of four distinct strings.
- If the alignment is ambiguous, ask for a decision on the whole field. Examples
  include duplicate or blank items, reordered anchors, opposing insertion orders,
  the same new string at different positions and adjacent replacements without
  an unchanged separator. No partial proposal is emitted while choices remain.
- The line mode accepts up to 256 citations per input, preserves consistent LF
  or CRLF and uses LF for new lists. Mixed endings fall back to a field choice.
  Punctuation never splits citations. Unknown collections and coordinate pairs
  retain field semantics.
- Studio validates the combined graph, including its 100-name and 50-import
  limits. An oversized result is rejected without truncation. Applications must
  still verify scholarly attribution and whether an import can be removed.

## Boundaries

The [current SPEC-350 report](../../static/evidence/project-graph-items-2026-12-21.json)
binds the three modes to separate operations. It covers parts of REQ-PRJ-014,
015, 025 and 026. Coverage remains incomplete. The runner compares the original
40 record outcomes with the [archived record assessment](../../static/evidence/project-graph-2026-12-21.json)
from [#407](https://github.com/open-manuscript-initiative/omi/tree/8414abd8081906ce7dd760ca1704a04c49ec10ae/tests/project-graph).
It also compares the 40 field outcomes with the [archived field assessment](../../static/evidence/project-graph-fields-2026-12-21.json)
from [#408](https://github.com/open-manuscript-initiative/omi/tree/2d240af1ac97764d9dedc7e8ffcfa1bf9a08ffba/tests/project-graph).
The new source digests belong to the current report only.

The limit is 8 MiB per snapshot. In record mode, changes to different fields
of one record still require a record decision.
The model detects directed parent cycles without forbidding ordinary network
cycles. The experiment does not decide historical truth or establish that
similarly named people are identical.

This is an experimental consumer for SPEC-360 Draft 0.3.0. Live Studio
collaboration, user interaction, remote writes and execution of import operations
require separate evidence. If a pinned input changes, retain the dated report,
review the new adapter and record a new run before updating the CI comparison.
