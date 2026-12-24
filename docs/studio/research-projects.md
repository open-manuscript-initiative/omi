---
title: "Family trees, networks and portable research projects"
sidebar_label: "Family trees, networks and portable research projects"
description: "Import a GraphML network on Android · GEDCOM, GEXF, GraphML, SVG"
---

# Family trees, networks and portable research projects

Enable **Family tree** and/or **Relationship networks** in the research modules settings. They share the same selected project: people, institutions, places, events, relationships, source references and notes. Edit records and relationships, inspect generation/network diagrams, drag nodes, pan/zoom and export SVG or relationship CSV.

## Import and retain sources

GEDCOM 5.5, 5.5.1 and 7 core records are supported, with an import preview and separate add/replace choices. Historical date wording, adoption/foster relationships and challenged assertions stay distinct. Unsupported media/custom structures remain in the retained original source; GEDCOM export is not provided. Unicode export from the source program is recommended.

Network import also supports GEXF 1.2/1.3 and GraphML. Review the import preview and unsupported-field diagnostics rather than assuming all features of another network application are retained.

## Import a GraphML network on Android {/* #android-graphml */}

1. Save the [sample graph](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/caa790b39a5e3edeaca70264e9ad0abcab340590/tests/fixtures/gephi-917-mixed.graphml) to Downloads. Open **Relationship networks** in an empty project.
2. Under **Import GEDCOM / JSON**, tap the file field and choose the `.graphml` file with the Android system picker.
3. Review the warnings and counts. The sample has **3 entities and 4 relationships**. Choose **Add to this project** and look for **Sárospatak**. Replacing a project discards its existing graph.

## Portable projects and synchronization

Save/open the portable research-project file to move the editable dataset between devices. The project uses envelope version **0.1.0** as described in **OMI-SPEC-360 Draft 0.3.0**. Project identity and project-owned local caches remain separate from the manuscript. Legacy graph JSON can be imported with an explicit preview.

For local verification, open **Offline source check** in the export panel and choose **Save private review source**. The unencrypted `PRIVATE-current-source.json` includes omitted data. Store it separately from public exports. Saving it grants no approval.

**Did only the order change?** For a result table or chart from the same run, choose **Verify saved export**, select the original public file and private evidence, leave the fingerprint option off and choose **Compare with current project**. If each selected row still occurs equally often, a sort is reported separately. Expand the positional details if needed. Review the chart again before publication. A different point order can change a line chart.

**Project cloud file** links one project file in a synchronized folder or OS file provider. Open the same file on each device. While the module is open, edits are written after a short delay and the file is polled for remote changes. Provider propagation may be delayed. If both sides change, automatic writes pause for a choice of which copy to keep. Avoid simultaneous editing: the file adapter has no atomic provider revision check. This is separate from OAuth manuscript cloud backups and a shared server database.

**Insert diagram into manuscript** previews the exact SVG and an editable source suggestion. Confirm the source or explicitly declare own research data before insertion. By default Studio inserts a static SVG with the reviewed source. If you choose an editable network, the `.omi` includes the full graph, notes, original import files and records outside the visible view. Check this material before confirming. For a recipient who only needs the figure, keep the default SVG.

See [research modules](/docs/studio/research-modules), the [source guide](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/genealogy-networks.md) and [research-project model](/docs/specifications/research-project-model).
