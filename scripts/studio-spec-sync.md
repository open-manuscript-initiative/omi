# Studio change review

Studio runs this repository’s analyzer on branch pushes, PRs and manual checks.
The summary links to model texts. Download the artifact for changed paths, tests,
explicit requirement references and unresolved items. A file can match several models.
Previously reviewed source paths also trigger review. Candidate IDs from the
module supplement are shown separately from explicit references and filtered
against current requirement ownership. Past verdicts do not transfer.
A direct match can flag the models that depend on it under registry section 7.
To add a model, register its requirements and dependencies, extend `routes` and test it.
Path matching is heuristic. Review unclassified paths even when no model matches.
Review public contracts, schemas and examples against the existing tests before
proposing normative changes. A test path only records a changed file.

## Updating the website

The OMI workflow checks Studio main twice an hour or when dispatched on main.
The accepted JSON `through` is the last processed Studio commit. Each first-parent
step is compared separately. Unmerged proposals accumulate from that same cursor.
A changed history or stale OMI head stops the update. Inspect the history before
changing the cursor. Do not reset a branch over manual edits.

Only the proposal job can write. It uses the OMI repository token and needs
contents and pull-request write access plus the repository setting
**Actions → General → Allow GitHub Actions to create and approve pull requests**.
If PR creation is disabled, use the comparison link in the job summary.
The workflow never approves or merges. Approve pending checks if requested.
Merge the proposed JSON to refresh the matrix and advance the cursor. Git history
preserves prior intervals. Rejecting a PR alone does not advance the cursor.
The sync does not grant conformance or change normative text, versions or maturity.

## Replay

From the OMI repository, use Node 24 and a Studio checkout with complete history.
Replay against the OMI revision containing the accepted report so registry hashes match.

```sh
node --test tests/studio-spec-impact.test.mjs
node scripts/studio-spec-impact.mjs --studio ../open-manuscript-studio --mode verify
```

For a preview, use `--mode pr --base <base-sha> --head <head-sha> --output /tmp/review.json`.
For an offline update on a clean review branch, pass `--mode sync --head <studio-main-sha>`.
The only generated repository file is `static/evidence/studio-spec-sync.json`.
