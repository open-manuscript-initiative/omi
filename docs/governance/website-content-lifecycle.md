---
title: Current information and archive
sidebar_label: Current information and archive
---

# Current information and archive

The [current status](/status) describes verified availability. The [Studio page](/studio) offers distribution channels. The [archive](/archive) contains dated announcements, release notes and superseded implementation snapshots. Usage guides, specifications and active support policies stay in the current documentation.

## Updating current information

Maintain channel identities and the verification date in `src/content/studio-status.json`. Distinguish source, deployed web build, signed Android build, permanent desktop release and Store distribution. A package version or successful build does not prove deployment, Store rollout or release acceptance. Keep known limits and the 1.0 priorities in the shared EN/HU/DE copy, with English fallback for other website locales.

Verify the deployed web bundle, exact build run and artifact expiry before changing availability. Update plugin download URLs in the integration guides when publishing a plugin. Do not copy dated release announcements onto the homepage or into current guides.

## Adding an archived record

Keep its original document path and any explicit slug. Add `archived: true` and a quoted `archived_date: YYYY-MM-DD` to the front matter, including existing translations. The documentation template displays a warning and links to current information.

Register the document in `src/content/site-archive.json` and `archiveSidebar` in `sidebars.js`; remove it from the current sidebar. The index includes the original date, localized titles and a SHA-256 digest of the body after the front matter. Preserve historical content; record later corrections explicitly instead of silently turning an old release announcement into a current claim.

Before replacing a current status page, preserve its full previous body as an archived snapshot. Retain the current page address for the replacement and adjust any relative links in the snapshot to their original destinations.

Run `npm run test:release-metadata` and the complete website build. The checks reject contradictory channel metadata, missing archive notices, historical records in current navigation and changed archive bodies.
