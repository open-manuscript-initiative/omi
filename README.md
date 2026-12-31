# Open Manuscript Initiative (OMI)

> **Write naturally. Structure once. Publish everywhere.**

The **Open Manuscript Initiative (OMI)** is an open-source, platform-independent ecosystem for structured scholarly writing, peer review, publishing, interchange and preservation.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

OMI treats the scholarly manuscript — structure, metadata, contributors, citations, annotations, revisions, review context and publication semantics — as the central portable object. The goal is to keep that object usable across applications, operating systems, institutions and publishing systems instead of rebuilding it at every hand-off.

## Open Manuscript Studio

**Open Manuscript Studio** is the OMI reference implementation.

[**Studio 1.0.1**](docs/studio/installation-and-updates.md) is available on the web, on Google Play, in the Microsoft Store and on GitHub. It improves manuscript recovery, keeps local work separate by account and handles highly compressed Word files more reliably. The portable format remains `OMI-SPEC-320@0.3.0`.

[Open the web app](https://studio.openmanuscript.org) · [Microsoft Store](https://apps.microsoft.com/detail/9n3m18z50vm5) · [Google Play](https://play.google.com/store/apps/details?id=org.openmanuscript.studio) · [All seven downloads](https://openmanuscript.org/studio) · [SHA-256 checksums](https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/download/v1.0.1/SHA256SUMS.txt)

[Web build 5753](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52817062960/job/163507200260) and the [Windows Store package 1.0.16.0](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52850619743) use the [1.0.1 source](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/4e5c8b76fc08cb9ebc9d06218574094c49c10833). Check [current availability](https://openmanuscript.org/status) before updating. The [GitHub release](https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/tag/v1.0.1) offers seven installers. The Windows MSI is 1.0.16.0 and the universal Android APK uses versionCode 8000. The direct Windows installers are unsigned. Ubuntu x64 and macOS remain in Preview. iOS and iPadOS are experimental.

### Studio capabilities

- [20 research modules](docs/studio/research-modules.md), including Mechanics, with local calculations, editable function plots in Mathematics and source-linked manuscript excerpts.
- [Project code and results](https://openmanuscript.org/docs/studio/research-modules/#code-results) with dependency checks, on-device execution and review of linked tables and charts.
- [ReadCube reference exchange](https://openmanuscript.org/docs/studio/research-modules/#readcube) using local files or a configured Enterprise connection in Preview.
- Publication editor with reusable volume/journal templates, complete cover sheets, title matter, rich text/graphic frames and automatic paper-based spine calculation.
- Combined ISBN/eISBN, print ISSN/eISSN, DOI and other publication identifiers.
- Directly editable formatted notes, shared header formatting, inline/marginal/numbered note output and an optional starred funding note.
- Family-tree and relationship-network modules, GEDCOM/GEXF/GraphML import, portable research projects and file-provider cloud synchronization with conflict decisions.
- Revision-bound native copyediting/proofs; selected multilingual OJS metadata reconciliation and publisher-styled HTML/PDF transfer to OJS Production.

See the [20 November update](docs/studio/updates/2026-11-20.md), [publication guide](docs/studio/publication-editor.md), [notes guide](docs/studio/notes-and-formatting.md) and [research-project guide](docs/studio/research-projects.md). These are implemented source capabilities with the documented deployment and workflow prerequisites.

### Authoring workflows

The shared editing and publication tools make work more direct without flattening OMI structure:

- manuscript-wide editing order across section boundaries;
- paragraph split with Enter and compatible paragraph merge with Backspace/Delete;
- shared physical-keyboard and Android/iOS `beforeinput` handling;
- manuscript-level mouse/touch selection represented by OMI block IDs and offsets;
- **Ctrl+A / Cmd+A selects the complete textual manuscript**, not only one Tiptap block;
- Studio-native mobile selection actions while copy/cut still use the system clipboard;
- structural PDF import with raw bbox visual-row reconstruction for difficult footnote layouts;
- native Android PDF import routed to the Studio API;
- one-step responsive Studio navigation on desktop and mobile;
- cross-platform update notifications with current-release fallback;
- separate printed/archive and interactive PDF export modes;
- safer Android startup when IndexedDB session restoration is blocked;
- provenance-safe immutable release publishing;
- section-level rulers, tabs, columns and text-to-table conversion;
- InDesign-compatible paragraph styles with live publication rendering;
- Studio-native submission, peer review, editorial acceptance and verified publication for non-OJS/OMP venues;
- reusable personal reference libraries and per-document bibliography selection.

The user should experience one continuous manuscript while headings, figures, tables, notes, citations, cross-references, versions and other semantic OMI objects remain explicit.

## Current capabilities

Studio includes structured rich-text authoring, large DOCX import, semantic indexes and generated document structures, multi-document desktop editing, publication styles and publisher profiles, double-blind peer review, OJS/OMP integration, ORCID and federated sign-in, institutional profiles and administration, native file workflows, profile-scoped cloud integrations, proofreading/translation integrations and publication-oriented export.

Portable output includes `.omi.zip`, OMI JSON, JATS XML, semantic HTML, DOCX, EPUB, LaTeX and multiple print/DTP-oriented formats. PDF output can be generated either for print/archive use without active links or as an interactive document preserving usable internal and external links.

## OMI Cloud and federated infrastructure roadmap

The long-term infrastructure direction is an **optional scalable and federatable OMI Cloud service layer**. Managed hosting must not replace local-first ownership or force manuscripts into one provider.

Three storage modes are intended to remain first-class:

1. portable local `.omi` documents;
2. account-linked managed OMI Cloud storage and synchronization;
3. institution-controlled compatible storage/private deployment.

A production-scale deployment would separate API delivery, PostgreSQL-backed transactional workspace/manuscript state, S3-compatible object storage for large assets and exports, and queue-driven background workers for expensive PDF/DOCX/import/export/validation jobs.

The architecture is intended to support cross-device workspaces and institutional collaboration while preserving data sovereignty, explicit EU/EEA residency options and straightforward export. The cloud direction is **planned and funding-dependent**, not an already deployed service.

Read the architecture: [OMI Cloud and Federated Infrastructure](https://openmanuscript.org/docs/foundations/omi-cloud-federated-infrastructure/).

## Platform status

| Platform | Current state |
|---|---|
| Web | Operational hosted Studio |
| Windows x64 | Microsoft Store MSIX and separate EXE/MSI installers |
| Linux x64 | Automated AppImage/DEB builds |
| macOS Apple Silicon | Automated DMG build target |
| macOS Intel | Automated DMG build target |
| Android | Google Play and a separate signed APK |
| iOS / iPadOS | Experimental · WebKit interface tests and separate native simulator builds |

Hosted Studio: **https://studio.openmanuscript.org**  
Downloads: **https://openmanuscript.org/studio/**

## Architecture

```text
OMI specifications / scholarly object model
                 │
        Open Manuscript Studio
                 │
       Web · Desktop · Mobile
                 │
             Studio API
                 │
 identity · review · institution · integrations
                 │
OJS · OMP · ORCID · OIDC · storage · services · workers
```

The manuscript model remains separate from service identity, institution authority, external-service credentials and infrastructure location. Changing platform, institution or storage provider must not redefine the manuscript itself.

## Automatic page keywords

Every Docusaurus locale build enriches rendered, self-canonical, indexable pages with up to ten content-derived keywords when an editor has not already supplied a keywords meta tag. Title and heading words receive extra weight; common words are filtered using lightweight locale-specific stop lists. Navigation, footer, code and hidden content are excluded. Missing meta descriptions can use an extract of a substantive paragraph. Editorial descriptions and keywords are preserved.

The generator runs offline with Python's standard library. Generated tags are in the initial HTML, not dependent on JavaScript; stale generated tags are removed on client-side route changes. Keywords are lexical suggestions, not a semantic translation or ranking guarantee. Google Search does not use meta keywords for ranking or indexing; descriptions may inform snippets. See [Google Search metadata guidance](https://developers.google.com/search/docs/crawling-indexing/special-tags).

Test with `python3 -B -m unittest discover -s tests -p page_keywords_test.py`.

## Documentation

Public documentation: **https://openmanuscript.org/**

- [Vision](https://openmanuscript.org/docs/vision/)
- [Architecture Overview](https://openmanuscript.org/docs/foundations/architecture-map/)
- [Cross-platform Studio](https://openmanuscript.org/docs/foundations/cross-platform-studio/)
- [Word-like Manuscript Editing](https://openmanuscript.org/docs/foundations/word-like-manuscript-editing/)
- [Long-form Authoring](https://openmanuscript.org/docs/foundations/studio-long-form-authoring/)
- [OMI Cloud and Federated Infrastructure](https://openmanuscript.org/docs/foundations/omi-cloud-federated-infrastructure/)
- [Studio Implementation Status](https://openmanuscript.org/docs/governance/studio-implementation-status/)
- [Integration Status](https://openmanuscript.org/docs/integrations/implementation-status/)
- [Roadmap to OMI 1.0](https://openmanuscript.org/docs/governance/roadmap-to-omi-1.0/)

## Search indexing and sitemap

The public sitemap index is https://openmanuscript.org/sitemap.xml and is advertised in robots.txt. Each production website build regenerates Docusaurus route maps for every configured locale. The post-build generator publishes the English map at /sitemap-en.xml and localized maps at /<locale>/sitemap.xml, retaining valid source-derived lastmod dates and omitting unavailable dates.

The sitemap contains only rendered, self-canonical routes without explicit noindex or meta-refresh directives, and excludes search and error pages. The website workflow validates every language map, the complete sitemap index and robots.txt before uploading the deployment artifact. Production verification checks the public index and representative locale maps against that artifact. No Google ping endpoint, indexing API credentials or server-side scheduled job is needed.

Submit the index URL once in Google Search Console; subsequent successful website deployments update the same URL. Sitemap submission supports discovery but does not guarantee indexing. See [Google's sitemap guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap).

Local checks: `npm run test:sitemap` and, after the full `npm run build`, `node scripts/build-sitemap-index.mjs --verify`.

## Repositories

- `open-manuscript-initiative/omi` — specifications, architecture, governance and public website;
- `open-manuscript-initiative/open-manuscript-studio` — Studio reference implementation;
- `open-manuscript-initiative/omi-ojs-plugin` — OJS integration;
- `open-manuscript-initiative/omi-omp-plugin` — OMP integration.

## Contributing and license

Contributions, interoperability testing and specification review are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

MIT License. See [LICENSE](LICENSE).
