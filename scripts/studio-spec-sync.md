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
If OMI main advances before publication, a scheduled run records a notice and
writes nothing. The next schedule assesses the new main. A manual run fails
in this case. Start a new run on main instead of retrying the old job.
Changed Studio history still stops the update. Inspect the history before
changing the cursor. Do not reset a branch over manual edits.

Only the proposal job can write. It uses the OMI repository token with contents
and pull-request write access. GitHub also controls automatic PR creation under
**Settings → Actions → General → Workflow permissions → Allow GitHub Actions to create and approve pull requests**.
Organization policy may restrict that setting.

If GitHub explicitly denies PR creation under this policy, the job issues a
warning and links to the prepared branch in the job summary. Follow the link,
check that only the generated JSON changes and open a PR against main. This
works with the existing permissions. A later sync can update that same PR.
An identical retry reuses the prepared commit. Other API errors, including
unrecognized 403 responses, rate limits and failed PR updates, still fail the job.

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
