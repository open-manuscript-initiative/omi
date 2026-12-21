# OMI-SPEC-360 · Studio recovery experiment

Run on Linux with Node 24, Git and the OMI lockfile. The runner creates a private
temporary directory, copies eight digest-checked files, and deletes the directory
after the run. It never uses an existing Studio profile. In CI, a read-only
checkout supplies the pinned Studio sources. To reproduce locally from OMI root,
use a separate Studio checkout at the commit in `studio.json`.

```sh
npm ci --ignore-scripts
node --test tests/project-recovery.test.mjs
node tests/project-recovery/run.mjs ../open-manuscript-studio > recovery.json
```

The declaration in `studio.json` covers the mechanics adapter, its runtime imports
and the generated envelope validator. The loader maps Studio's Ajv alias to OMI's
identical 8.20.0 runtime. It resolves extensionless TypeScript imports. No Studio
dependency installation is needed. A different source digest stops the experiment
before the first worker starts.

## What the cases establish

Each case starts with a new file-backed Node Web Storage database. A separate
process performs each save, edit, damage injection or reopen. The parent compares
the selector, stored JSON and project returned by Studio with a separately built
expectation. It runs the OMI envelope validator on stored bytes and the inline
edit comparator on the changed project.

| Requirement | Observation |
|---|---|
| REQ-PRJ-011 | Reuse the same project ID under distinct caller-supplied account and workspace keys. Reopen all three and compare their contents. |
| REQ-PRJ-026 | Change the point load from −12 to −9 kN. Check the expected time, graph, unknown resource, metadata and extensions after restart. |
| REQ-PRJ-027 | Switch between two projects, reject an invalid candidate, interrupt writes and handle six damaged or missing entries. |

The failure hook rejects a write before it reaches storage. A separate process
receives SIGKILL just after the second project's entry has been written, before
the selector changes. Reopening must return the original selection, while the
new entry remains readable by its own key. When an active entry is damaged,
Studio must signal an error even with both legacy workspace data and a fallback
project available. A case alone cannot restore the complete envelope.

The OMI-SPEC-350 scoped review binds the case plan, runner, fixture and adapter
manifest to this operation and build. Results use synthetic data. Coverage remains
incomplete. These observations do not test account authentication, UI recovery
messages, browser storage, device power loss, remote durability, concurrent edits
or explicit operation targeting under REQ-PRJ-025.

## Reviewing an update

When a pinned Studio path changes, the Studio impact summary requests reassessment.
Inspect the import graph and the changed files before selecting a new revision.
Keep the historical report and its bindings intact. For a new observation, version
the pins and plan alongside its evidence, update the checkout revision and tests,
then repeat the failure cases. Never reinterpret an earlier pass as a result for a
different adapter or environment.
