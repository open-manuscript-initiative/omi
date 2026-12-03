# Open Manuscript Initiative (OMI)

> **Write naturally. Structure once. Publish everywhere.**

The **Open Manuscript Initiative (OMI)** is an open-source, platform-independent ecosystem for structured scholarly writing, peer review, publishing, interchange and preservation.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

OMI treats the scholarly manuscript — structure, metadata, contributors, citations, annotations, revisions, review context and publication semantics — as the central portable object. The goal is to keep that object usable across applications, operating systems, institutions and publishing systems instead of rebuilding it at every hand-off.

## Open Manuscript Studio

**Open Manuscript Studio** is the OMI reference implementation.

Prepared source: **`1.0.0-rc.7`** ([RC7](docs/studio/releases/1.0.0-rc.7.md)). Last verified web: **`1.0.0-rc.6`**; direct Android APK: **`1.0.0-rc.2`**. Desktop public downloads: **`0.3.0-beta.13`**.

The last verified signed direct-install Android APK is RC2; RC7 exact-build and deployment acceptance remain pending. [RC2 availability, download and changes](docs/studio/releases/1.0.0-rc.2.md). Linux native and macOS remain Preview; iOS/iPadOS Experimental. Google Play is a separate distribution channel.
Project state: **Web/Android RC; desktop stabilization and interoperability development**.

The shared codebase targets Web, Windows, Linux, macOS, Android and iOS/iPadOS. Studio 0.3.0-beta.13 packages native TLS and Tokio security updates, native plugin fixes and more reliable macOS DMG creation. The portable manuscript format remains `OMI-SPEC-320@0.3.0`. Published releases remain immutable and bound to their exact build commit; Google Play requires a separate signed release run. See the [release notes](docs/studio/releases/0.3.0-beta.13.md) for packaging identities and deployment steps. iOS public distribution still depends on signing, provisioning and device/TestFlight validation.

### 3 December development update

Automatic monitor ICC proof was confirmed by the operator on Android Chrome after installing the missing proof helper and synchronizing the isolated worker. The relative preview of page 1 of an eight-page press PDF and a PNG download link were visible. This is functional acceptance, not calibrated display measurement or independent PDF/X certification. [Monitor ICC proof update](docs/studio/updates/2026-12-03.md).

### 2 December development update

Studio RC7 source preparation (#1150) includes merged #1148/#1149. All eight workflows for #1149 passed; RC7 exact-build, deployment and publication acceptance remain pending. Normal native Save verifies the last observed file digest and reads back exact UTF-8 content. Own-device working-file overwrite waits for the existing IndexedDB recovery checkpoint. A separate safe new copy uses no-replace publication on supported Linux filesystems, Windows NTFS and macOS APFS/HFS+. Android and iOS offer verified new provider copies, not atomic publication. [RC7 development update](docs/studio/updates/2026-12-02.md).

### 27 November development update

RC5 is merged in the Studio source. Complete planned OJS issue import, per-study author editing, multilingual title-matter fields and study-aware running headers are integrated. OJS plugin source 1.9.2.0 includes the compact OMI launcher and subsequent native imprint/masthead changes. Public distribution and live acceptance remain separate. See [the update](docs/studio/updates/2026-11-27.md), [RC5](docs/studio/releases/1.0.0-rc.5.md) and [memory guide](docs/studio/performance-and-memory.md).

### November 2026 capabilities

- Publication editor with reusable volume/journal templates, complete cover sheets, title matter, rich text/graphic frames and automatic paper-based spine calculation.
- Combined ISBN/eISBN, print ISSN/eISSN, DOI and other publication identifiers.
- Directly editable formatted notes, shared header formatting, inline/marginal/numbered note output and an optional starred funding note.
- Family-tree and relationship-network modules, GEDCOM/GEXF/GraphML import, portable research projects and file-provider cloud synchronization with conflict decisions.
- Revision-bound native copyediting/proofs; selected multilingual OJS metadata reconciliation and publisher-styled HTML/PDF transfer to OJS Production.

See the [20 November update](docs/studio/updates/2026-11-20.md), [publication guide](docs/studio/publication-editor.md), [notes guide](docs/studio/notes-and-formatting.md) and [research-project guide](docs/studio/research-projects.md). These are implemented source capabilities with the documented deployment and workflow prerequisites.

### Latest development line

The November 2026 development line makes editing and publication substantially more direct without flattening OMI structure:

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
| Windows x64 | Operational native packages |
| Linux x64 | Automated AppImage/DEB builds |
| macOS Apple Silicon | Automated DMG build target |
| macOS Intel | Automated DMG build target |
| Android | Operational public beta APK |
| iOS / iPadOS | Validated native/simulator target; public distribution pending |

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
