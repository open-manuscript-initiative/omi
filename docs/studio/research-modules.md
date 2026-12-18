---
title: Research Modules in Open Manuscript Studio
sidebar_label: Research Modules
description: Current scope, workflows, and limitations of Open Manuscript Studio's discipline-specific research modules.
slug: /studio/research-modules
---

# Research modules in Open Manuscript Studio

**Updated 18 December 2026:** verified against the [Studio source](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/75a034674502987663c22c1230ef25775698b35d) (1.0.0-rc.14 development branch). This guide describes the implemented source capabilities; consult [current status](/status) for verified deployed and distributed builds.

Studio's optional research modules support discipline-specific work before and alongside manuscript authoring. Enable the modules you need in **Research → Modules** or the research module settings. The installation administrator controls the availability list; each account selects its active modules for the workspace. The manuscript toolbar's research icon also opens the research dock where supported: choose an active module and change its display order.

## Available modules

The current built-in catalogue contains **19 modules**. They are listed below alphabetically by localized name. Cultural heritage is integrated into Archaeology, rather than a separate module. Transkribus is an optional tool within Critical text edition, rather than a twentieth module.

| Module | Current capabilities |
| --- | --- |
| **Archaeology and Cultural Heritage** | Record archaeological contexts, layers, finds, samples and sources. The integrated cultural heritage workspace describes objects, rights, provenance and image regions. JSON exchange; Pleiades, ARIADNE and Open Context open external searches. |
| **Corpus and linguistic annotation** | Import DOCX, TXT and Markdown; search concordances with context, annotate linguistic features and align parallel texts; export JSON and CSV. CLARIN Virtual Language Observatory search. |
| **Critical text edition** | Register witnesses, transcriptions and passage-level variants; compare readings and build a critical apparatus; JSON and TEI XML export. OpenAlex search and optional Transkribus recognition using a configured account. |
| **Experimental and laboratory research** | Document studies, protocols, materials, instruments and calibration, assays, measurements and research artefacts; JSON import/export. Database search: INSPIRE-HEP, PubChem, GBIF, OpenAlex, USGS ScienceBase and ERIC. |
| **Family trees and genealogy** | Edit people, institutions, events, places, kinship and source references; visualize generations. Shares a portable graph project with Relationship networks; GEDCOM, GEXF and GraphML import, SVG/CSV export. |
| **History and Archives** | Search Europeana and the U.S. National Archives Catalog within Studio. Select further archives, including eLevéltár, Romanian National Archives, Italian Archivi Nazionali (ICAR), SIUSA and other European portals, for external discovery. |
| **Legal sources and citations** | Keep citations, jurisdictions, dates, source links and saved text versions; compare two versions. External EUR-Lex, InfoCuria, UN Treaty Collection, Roman-law and Vatican canon-law searches. |
| **Literary Studies** | Import TXT/Markdown, record editions, sources and rights; annotate motifs, narrative, poetics and intertextual links; compare works, search concordances and word frequencies. JSON project and annotation CSV export. |
| **Mathematics** | Compose LaTeX formulas with templates for fractions, roots, sums, integrals, matrices and more, and a rendered preview; insert editable equations with optional labels and captions into the manuscript. This is formula authoring, not a computer algebra system. |
| **Medical and Health Sciences** | Document study design, registration, interventions, comparators, endpoints, aggregate outcomes, adverse events and ethics. Search PubMed, Europe PMC and ClinicalTrials.gov; select provisional bibliographic references for review. JSON export; no patient database or diagnostic tool. |
| **Musicology** | Import uncompressed MusicXML and supported MIDI note events; catalogue musical events with measure, beat, part, pitch, duration and recording time. JSON export; external RISM and MusicBrainz searches. No score rendering. |
| **Palaeography and handwriting recognition** | Work with scans and PDF pages; verify specimens, detect, straighten and adjust lines, divide words and letter groups, compare similar forms and review transcriptions. Experimental local HTR models can be trained, compared on reserved test pages and saved separately. JSON project and TXT reading exports. Every suggestion requires expert review. |
| **Psychology** | Document instruments, versions, languages, rights, scoring rules, missing responses, researcher-entered psychometric results and ethics. Search PubMed, Europe PMC and ClinicalTrials.gov; external PsychArchives, APA PsycInfo and WHO ICTRP links. JSON export; no automatic diagnostic or psychometric scoring. |
| **Relationship networks** | Edit and visualize relationships between people, institutions and other entities; import GEDCOM, GEXF and GraphML, save/open a portable project and export SVG or relationship CSV. Shared dataset with Family trees and genealogy. |
| **Religious texts and sources** | Search Sefaria's Jewish texts and commentary and view short cited excerpts. External Bible, Qur'an and Buddhist text portals. |
| **Research data and reproducibility** | Link research outputs to versions, repositories, persistent IDs, licences and notes; compute SHA-256 file checksums without storing file contents. JSON export and Zenodo search. |
| **Social research data and methods** | Document research design and ethics, maintain a codebook and code selected transcript passages. ERIC and OpenAlex search; use only anonymized research data. |
| **Spatial research and GIS** | Manage spatial features, periods, coordinates, source references and notes. Import/export GeoJSON; coordinates use WGS 84. A research-data workspace, not a full GIS desktop application. |
| **Statistical Analysis and Data** | Import CSV/TSV or laboratory measurements; plan sample size and randomization, record a study design and deviations, calculate descriptive statistics, histograms, Welch's t-test, one-way ANOVA and linear regression. JSON report and randomization CSV; external Eurostat and EU national statistical office searches. |

## Research data, insertion and portability

Most research records remain in account/workspace-scoped local storage, separate from the manuscript. Depending on the module, export a JSON project or a specialist format such as CSV, TEI XML or GeoJSON. Statistical datasets use IndexedDB where available. Palaeography can retain source images locally; keep the original scanned files separately and back up the project. See the [palaeography guide (Hungarian)](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/464f8007f944fe37a076adc7d7db7789d042cd0a/docs/palaeography.hu.md).

Palaeography project JSON (up to v7) records reading and line geometry, not source images or model weights. HTR models are optional, local account/workspace tools; they can be independently exported/imported and remembered on the device. Back up model files and originals separately. Deleting a source does not untrain a model: forget affected models and remove exported copies separately if the learned information must be removed. Model files may retain source information; keep them private.

Before training, set aside a page written by the same hand. Train only on verified lines from other pages. Compare character errors on the reserved page after each round and undo the last round if errors increase. The Hungarian model uses synthetic handwriting. Its accuracy on original Hungarian manuscripts is still unknown.

Family trees and relationship networks share an editable, portable project. Their optional cloud-file adapter synchronizes a selected project file while the module is open and pauses for conflict decisions; simultaneous edits should be avoided. See the [research projects guide](/docs/studio/research-projects) for import, backup, synchronization and insertion options.

Use the manuscript's research insertion tool to select supported excerpts, preview the exact content, provide or confirm the source and approve insertion. Mathematics inserts an editable equation directly. For a graph, use the graph's explicit diagram insertion option and review whether to include the full editable dataset. Activating a module does not automatically transfer its research data into a manuscript or synchronize it across devices.

## External databases, sources and limitations

Distinguish search results displayed in Studio from links that open a provider's own site. Integrated search includes Europeana, the U.S. National Archives Catalog, Sefaria, the health and research database adapters described in the table, CLARIN and Zenodo. Archive portals, legal portals, the statistical office catalogues and the named archaeology/musicology portals are external discovery links; they do not automatically import their datasets. Health search returns bounded record metadata and links, not article full text. Transkribus requires separate account configuration and service access.

Search queries may be sent to selected providers; observe provider terms, licence and reuse restrictions. Verify record identifiers, citations, source versions and rights before inserting or publishing any material. Use only anonymized or aggregate health and social research data: local storage is not encrypted patient storage, and external search must not contain confidential or identifying data. Only explicitly selected public summaries from the health workspaces can be inserted as research excerpts. The modules do not certify authenticity, ethics approval, legal validity, statistical assumptions, clinical decisions or scholarly conclusions.
