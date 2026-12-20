# Hungarian research checklist

This optional, browser-only tool is linked from the Hungarian research modules guide. It uses public Studio repository data as a dated snapshot. The user’s changes live in local storage on the current origin. The tool has no GitHub credentials, live CI polling or application backend.

From this directory, run `npm ci`, `npm test` and `npm run build` with Node 24. Commit the source and regenerated files in `../../static/kutatasi-modulok/` together. The site build only copies the static assets. To check a rebuild, run `git diff --exit-code -- ../../static/kutatasi-modulok`.

Update the public entries in `app/verified.json` and `app/seed.ts` together with the snapshot date. Keep entry IDs stable because a local edit overrides the initial record by ID. Never use an exported personal checklist as a public seed.
