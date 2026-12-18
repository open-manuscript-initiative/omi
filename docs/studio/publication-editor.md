---
title: "Publication editor: volumes, journal issues and templates"
sidebar_label: "Publication editor: volumes, journal issues and templates"
description: "Lay out a journal issue, print offline, verify a collaborative PDF and transfer the selected files to OJS."
---

# Publication editor: volumes, journal issues and templates

Open **Editor workspace switcher → Publication layout** for typesetting. The author workspace retains title metadata, contributors and manuscript structure. Publication tools are grouped into profiles/publisher, styles/templates, checks, files/export and submission/publishing; switching groups retains unfinished forms.

In the desktop editor, open Publication layout from the workspace switcher. Select a journal or book template, edit the cover, title pages or running headers, then preview the fields against the open publication. Save a copy of a built-in template or update a custom template. Apply the saved template to use it for the issue or volume.

## Print a local file after restarting offline {/* #offline-print */}

1. While online, open **Print preview → Offline printing → Enable** in the web app. Wait for the ready message. The browser caches the print program. Save your manuscript separately as a complete `.omi` file with its images and layout.
2. After restarting, open the Studio home page in the same browser profile. Offline, choose **Open OMI file** and select the saved copy.
3. Choose **Prepare all pages for printing**, then **Print / Save as PDF**. This read-only view uses the browser print dialog. For PDF/X, return to the production workflow and validate the final file.

For shared processing, select a paired workstation or the Studio server and check that the destination accepts the job. A successful validator sample confirms that the validator could process that sample.

## Save a collaborative revision

In the presentation reader, choose **Save print PDF** and save the matching verification JSON alongside the PDF. If another editor changes the source before download, choose **Refresh preview** and export again. Keep each PDF with the file generated for that revision.

## Create and identify a publication

Choose **New volume / journal issue**, select the type and optionally a matching template. ISBN, eISBN, print ISSN, eISSN, DOI and other identifiers can coexist for either type. Journal issues show ISSNs first. Edit the same fields later in title metadata; the imprint template includes supplied identifiers.

## Reuse a publication format

**Publication editor → Publication templates** applies a template to an existing publication or saves its current format as a new template. Built-in starters are A5 book series (148 × 210 mm) and journals (150 × 240 mm). Custom templates can be updated, deleted, exported and imported as `.omi-template.json` with their verified cover artwork.

Templates contain page/margin settings, typography, paragraph styles, publisher rules, covers and title matter. Applying one replaces the target's format and cover drafts while preserving manuscript text and individual publication metadata. Recurring publisher/serial values fill empty fields only; ISBN, DOI and year do not become defaults for later publications. Cover placeholders such as `{{title}}`, `{{publicationYear}}` and `{{isbn}}` resolve using the target metadata when applied.

Custom templates live on the current device. Export/import transfers them between devices. The applied format is a separate snapshot inside the `.omi` publication; later changes to the original template do not alter existing publications. HTML/PDF and IDML publication exports use the saved format. These templates do not copy the manuscript's text or its individual content-frame stories.

## Edit the complete cover sheet

**Covers and title pages** has outside and inside cover faces and separate half-title, series page, title page and imprint. Each cover face is one sheet: back/spine/front on the outside, inside-front/binding-area/inside-back on the inside. Its width is twice the trim width plus the spine. Frames share sheet coordinates and layers and can cross fold guides. Guides are omitted from exports.

Add rich text or graphic frames; move, resize, rotate, choose shapes, fills and strokes, and reorder them by exact layer or one step. Image cropping, offsets, scaling and rotation are independent of the frame. Upload, paste or drop supported artwork. Choose mm, picas or DTP points without changing physical dimensions; font sizes remain points.

**Spine and paper** calculates `ceil(inside pages / 2) × paper thickness + binding allowance`. Use live body pagination plus enabled title pages, a manual final page count, manufacturer-specific paper presets or custom paper data. Cover faces are excluded from the count. A manual spine override is available. Paper estimates require printer confirmation; bleed, flaps and imposition are outside this workflow.

Enabled cover faces export as complete sheets in HTML/PDF. Title matter uses the trim size. Check the generated PDF and font availability before printing.

## Dynamic metadata fields (shortcodes)

Open **Editor workspace switcher → Publication layout → Covers and title pages**. Select a page or text frame, position the cursor, and choose **Insert metadata field**. You may also type a shortcode directly. Keep each token in one text run with uniform formatting. Enable **Preview metadata fields** to display values and disable it to edit the source tokens.

| Shortcode | Value |
| --- | --- |
| `[omi:imprint]` | Imprint: colophon or publisher/address/contact, copyright and available identifiers |
| `[omi:editorial-board]` | Public native editorial masthead, grouped by role |
| `[omi:authors]` | Publication authors |
| `[omi:contents]` | Contents: study authors and titles |
| `[omi:journal]` | Journal or series name |
| `[omi:publisher]` | Publisher |
| `[omi:address]` | Mailing address or publication place |
| `[omi:contact]` | Contact name |
| `[omi:title]` | Publication title |
| `[omi:volume]` | Volume |
| `[omi:number]` | Issue number |
| `[omi:year]` | Publication year |
| `[omi:issn]` | Print ISSN |
| `[omi:eissn]` | Electronic ISSN |
| `[omi:isbn]` | ISBN |
| `[omi:doi]` | DOI |

```text
IMPRINT
[omi:imprint]

Editorial board
[omi:editorial-board]

[omi:journal] [omi:volume]/[omi:number] ([omi:year])
```

Save the layout as a publication template. Unlike the older double-brace placeholders resolved when a template is applied, these shortcodes remain in the saved text and resolve from the current document in preview and HTML/PDF output. The journal imprint and native editorial board are imported as an OJS snapshot. Reopen a previously imported issue from OJS and choose **Refresh imprint and editorial board** to update that snapshot without replacing article text or layout. Custom masthead/imprint plugins may need a separate adapter. Private account email addresses are not included in the shortcode output.

Missing or unknown values remain visible as tokens and produce export diagnostics. Contents lists authors and titles, not page numbers. Review the final PDF, particularly text-frame overflow. Shortcode expansion in IDML, DOCX and ODT is not established. The complete field list is also available in the Studio Help and the local cover editor help.

### Multilingual title matter

Choose the metadata field language separately from the interface language, or type `[omi:journal:hu]`, `[omi:journal:en]`, `[omi:editorial-board:hu]` and `[omi:editorial-board:en]`. Both languages can appear on the same page. Explicit suffixes override the text frame's language, which otherwise overrides the document language. Regional OJS keys such as `hu_HU` and `en_US` match their language variants. Missing localized fields are not silently translated or replaced by unrelated languages; complete them in OJS and refresh the snapshot. Language-independent identifiers and recorded author names remain unchanged. Editorial public name variants are used if supplied. OJS source data and the final PDF require editorial review.

## Transfer typeset files to OJS

Use an existing, unpublished submission in **OJS Production**, a personal editorial credential and the [OJS integration plugin](/docs/integrations/ojs-plugin). Inspect the target, select HTML and/or one PDF mode, prepare all selected outputs and review them. Confirm the exact files and destination before transfer.

For a complete planned issue, select the issue and language separately. Studio Integration 1.14.0 or later accepts a PDF (up to 32 MiB) or HTML. Version 1.15.0 can receive images with article JATS when the receiver advertises image support. Check the receipt for each image. Publish separately in OJS.

Keep the editable original when you crop an image or change SVG paths, layers, masks and gradients. With the OJS 1.16.0 or [OMP 1.9.0](/docs/integrations/omp-plugin) plugin, check for `omi-svg-static/1` before sending SVG. Review the PNG copy if the target accepts raster figures only. OMP supports JATS proofs of individual studies and chapters. Use PDF or EPUB for the complete volume.

Content, style or selected-server changes invalidate prepared outputs. OJS checks permissions and its inspected workflow state. Each upload has a separate receipt: if one succeeds and another fails, inspect OJS and explicitly prepare only the remaining file. Transfer does not publish the article. OJS keeps workflow authority; this feature does not add an equivalent OMP production workflow.

For Studio-native verified venues, copyediting, layout, proof correction and final approval are separate stages. Source/proof approvals apply to the exact revision and files; replacement invalidates approvals. This remains Preview with installation and acceptance prerequisites.

See [source usage documentation](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/publication-covers-title-pages.md), [template details](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/publication-templates.md) and [OJS transfer](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/ojs-live-publication.md).

See also: [notes and formatting](/docs/studio/notes-and-formatting) and [research projects](/docs/studio/research-projects).

## November 25 interoperability update

Supported Word picture geometry/cropping, native equations (OMML), semantic REF fields and review annotations have expanded regression coverage. Verify imported and exported layouts and review data rather than assuming complete Word fidelity. The publication editor shares the adaptive text-projection cache with the authoring workspace.

[Adaptive memory management](/docs/studio/performance-and-memory).

### Study and page fields in running headers

In **Page styles and section headers**, use `[omi:article-doi]`, `[omi:article-title]`, `[omi:short-article-title]`, `[omi:article-authors]` and `[omi:page-number]`. These fields refer to the current study and printed body-page counter, not the issue DOI or old imported pagination. Use a new page for each study to avoid ambiguous shared-page headers. Continuous HTML has no running page furniture. Review the final paginated PDF; these fields are not cover fields or a new footer editor.

## Monitor ICC soft proof (optional server feature)

Open the reviewed print PDF preview and expand **Monitor ICC proof**. Import a display-class ICC/ICM profile; the local structural check does not establish physical calibration. Optionally remember the profile on this device. Choose the current PDF page, explicitly generate the monitor proof, select relative or absolute colorimetric rendering, and use the profile-embedded PNG download link. Automatic generation requires administrator-enabled API and isolated-worker flags and a matching installed helper. The normal PDF and local proof import remain available if generation fails. On 3 December 2026, an operator confirmed the relative preview on Android Chrome; complete color accuracy and independent PDF/X certification remain separate.

[Studio — monitor ICC proof in production](/docs/studio/updates/2026-12-03) · [Print production](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/print-production.md)
