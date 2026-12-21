# SPEC-360 · Concurrent project edits

Two editors open the same mixed project. One changes the point load from −12
to −9 kN. The other changes the graph title. Replaying a whole stale file would
lose one edit. The [reference reviewer](../../scripts/review-project-conflict.mjs)
instead proposes applying the first editor's selected payload to the latest
copy. It performs no writes. The example uses SPEC-360 Draft 0.3.0 and the
existing 0.1.0 envelope. The decision protocol below is experimental.

## Reproduce the two assessments

Use Linux with Node 24 and the OMI lockfile. No account or running service is
required. From the repository root run

```sh
npm ci --ignore-scripts
node tests/project-concurrency/run.mjs > concurrent-edits.json
cmp static/evidence/project-concurrency-2026-12-21.json concurrent-edits.json
```

The [published report](../../static/evidence/project-concurrency-2026-12-21.json)
contains two SPEC-350 assessments. The first covers 24 review cases under
REQ-PRJ-014, 015, 025 and 026. The second covers five conditional write
scenarios under REQ-PRJ-014. Both retain incomplete coverage. The plans bind
the fixture, source files, requirement inventory, role, operation and local
environment. The winning writer can vary. The tests compare the reopened
state with the expected result for the actual winner.

## When a conditional write fails

Keep the original base and both candidates before attempting reconciliation.
Use the base digest saved at open time, a current revision token from storage
and the two independently recorded edit targets. Each selection contains
`projectId`, `resourceId`, `resourceType`, `schemaVersion` and `mediaType`.
The caller must establish common ancestry and authorization independently.
A digest supplied by a candidate alone cannot establish either.

```js
import { reviewProjectConflict } from './scripts/review-project-conflict.mjs';

const request = {
  base: originalBytes,
  baseSha256: digestAtOpen,
  local: { bytes: localBytes, selection: localTarget },
  remote: { bytes: currentBytes, selection: remoteTarget },
  revision: currentRevision,
};
const result = reviewProjectConflict(request);
```

| Observed edits | Result | Next action |
|---|---|---|
| Different resources or only local data changed | `proposed` | Preview the combined bytes and confirm before a conditional write. |
| Local payload unchanged or identical to the already stored edit | `unchanged` | Keep the current version. No write is needed. |
| Same resource, different payloads | `conflict / DIVERGENT_PAYLOAD` | Show both candidates and obtain an explicit choice. |
| Unreviewed changes outside the selected spans | `conflict / UNREVIEWED_BYTES` | Inspect the differences and keep both files. |
| Invalid, unsupported or incomplete input | `invalid` or `indeterminate` | Stop the operation and keep the original snapshots. |

For a divergent payload, request a decision only after reviewing both versions.
Call the same function again with the original request and
`decision: { reviewId: result.reviewId, choice: 'local' }` or use `'remote'`.
The review ID binds the original, both candidates, project, resource and current
revision. It identifies the decision context and carries no access rights.
Choosing the local edit returns a proposal. Keeping the current version requires
no write. The later modification time is retained and never decides the winner.

Only a proposal supplies `bytes`, `ifMatch` and `remoteSha256`. Compare both
preconditions and update the head in one atomic operation. If either comparison
fails, retain the proposal, re-read the head and review again. Even an undo
that restores identical bytes invalidates an older revision token.

## Limits

- One selected inline JSON edit per side, up to 8 MiB per snapshot. This profile
  recognizes mechanics schema 1 and genealogy schema omi-research-graph/1.
  Unknown payloads can remain opaque. Module semantics need separate validation.
- Each candidate must pass the existing inline edit checks. Outside the selected
  payload and modification time, the bytes must match the common base exactly.
  Reformatting may therefore require review. The span-based splice preserves
  opaque numeric literals that could otherwise round during serialization.
- The storage experiment uses two Node workers and independent connections to a
  temporary SQLite file. Both read the same revision before the parent releases
  either writer. A failed precondition preserves the candidate in the same
  transaction. Reopening checks both originals and the final active version.
  The store handles synthetic data only and is removed after each test.
- This experiment does not merge individual graph nodes or text operations,
  exercise Studio's live collaboration UI, test remote provider guarantees or
  promote either specification. When revising the procedure, retain the dated
  report and compare CI against a newly reviewed record.
