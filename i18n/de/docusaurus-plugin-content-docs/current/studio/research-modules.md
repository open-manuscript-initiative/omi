---
title: Forschungsmodule in Open Manuscript Studio
sidebar_label: Forschungsmodule
description: Der aktuelle Funktionsumfang und die Grenzen der disziplinspezifischen Forschungsmodule von Open Manuscript Studio.
slug: /studio/research-modules
---

# Forschungsmodule in Open Manuscript Studio

**Aktualisiert am 18. Dezember 2026:** anhand des [Studio-Quellcodes](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/75a034674502987663c22c1230ef25775698b35d) (Entwicklungsstand 1.0.0-rc.14) geprüft. Diese Anleitung beschreibt implementierte Funktionen; der [aktuelle Status](/status) informiert über verifizierte bereitgestellte und verteilte Versionen.

Die optionalen Forschungsmodule unterstützen disziplinspezifische Aufgaben vor und während der Manuskripterstellung. Aktivieren Sie die benötigten Module unter **Research → Modules** oder in den Einstellungen für Forschungsmodule. Die Installationsadministration verwaltet die Verfügbarkeit; jedes Konto wählt die aktiven Module für den Arbeitsbereich. Das Forschungssymbol in der Manuskript-Werkzeugleiste öffnet auf unterstützten Oberflächen auch die Forschungs-Seitenleiste, in der aktive Module ausgewählt und umsortiert werden können.

## Verfügbare Module

Der integrierte Katalog umfasst derzeit **19 Forschungsmodule**. Die Liste ist nach den deutschen Bezeichnungen alphabetisch sortiert. Die Kulturerbe-Funktionen sind in die Archäologie integriert. Transkribus ist ein optionales Werkzeug der kritischen Textedition, kein eigenes zwanzigstes Modul.

| Modul | Aktueller Funktionsumfang |
| --- | --- |
| **Archäologie und Kulturerbe** | Archäologische Kontexte, Schichten, Funde, Proben und Quellen erfassen. Der integrierte Kulturerbebereich verwaltet Objekte, Rechte, Provenienz und Bildregionen. JSON-Datenaustausch; externe Suche bei Pleiades, ARIADNE und Open Context. |
| **Beziehungsnetzwerke** | Beziehungen zwischen Personen, Institutionen und anderen Entitäten bearbeiten und visualisieren; GEDCOM, GEXF und GraphML importieren, portables Projekt speichern und öffnen, SVG oder Beziehungs-CSV exportieren. Gemeinsamer Datensatz mit Stammbäume und Genealogie. |
| **Experimentelle und Laborforschung** | Studien, Protokolle, Materialien, Geräte und Kalibrierung, Versuchsverfahren, Messungen und Forschungsartefakte dokumentieren; JSON-Import und -Export. Datenbanksuche: INSPIRE-HEP, PubChem, GBIF, OpenAlex, USGS ScienceBase und ERIC. |
| **Forschungsdaten und Reproduzierbarkeit** | Forschungsergebnisse mit Versionen, Repositorien, persistenten Identifikatoren, Lizenzen und Notizen verknüpfen; SHA-256-Dateiprüfsummen ohne Speicherung des Dateiinhalts berechnen. JSON-Export und Zenodo-Suche. |
| **Geschichte und Archive** | Europeana und den U.S. National Archives Catalog in Studio durchsuchen. Weitere auswählbare Archive für externe Recherche: eLevéltár, rumänisches Nationalarchiv, italienische Archivi Nazionali (ICAR), SIUSA und weitere europäische Portale. |
| **Korpus und linguistische Annotation** | DOCX, TXT und Markdown importieren; Konkordanzen mit Kontext durchsuchen, Sprachmerkmale annotieren und Paralleltexte ausrichten; JSON- und CSV-Export. Suche im CLARIN Virtual Language Observatory. |
| **Kritische Textedition** | Textzeugen, Transkriptionen und stellenbezogene Varianten erfassen; Lesarten vergleichen und einen kritischen Apparat erstellen; JSON- und TEI-XML-Export. OpenAlex-Suche und optionale Transkribus-Erkennung mit eingerichtetem Konto. |
| **Literaturwissenschaft** | TXT und Markdown importieren; Ausgaben, Quellen und Rechte dokumentieren; Motive, Narration, Poetik und Intertextualität annotieren; Werkbeziehungen, Konkordanzen und Worthäufigkeiten untersuchen. JSON-Projekt- und Annotations-CSV-Export. |
| **Mathematik** | LaTeX-Formeln mit Vorlagen für Brüche, Wurzeln, Summen, Integrale, Matrizen und mehr sowie gerenderter Vorschau erstellen; bearbeitbare Gleichungen mit optionaler Kennzeichnung und Beschriftung ins Manuskript einfügen. Formelerstellung, kein Computeralgebrasystem. |
| **Medizin und Gesundheitswissenschaften** | Studiendesign, Registrierung, Interventionen, Vergleiche, Endpunkte, aggregierte Ergebnisse, unerwünschte Ereignisse und Ethik dokumentieren. Suche in PubMed, Europe PMC und ClinicalTrials.gov; ausgewählte Literaturverweise zur Prüfung übernehmen. JSON-Export; keine Patientendatenbank oder Diagnostik. |
| **Musikwissenschaft** | Unkomprimiertes MusicXML und unterstützte MIDI-Notenereignisse importieren; musikalische Ereignisse nach Takt, Schlag, Stimme, Tonhöhe, Dauer und Aufnahmezeit erfassen. JSON-Export; externe RISM- und MusicBrainz-Suche. Keine Notendarstellung. |
| **Paläographie und Handschrifterkennung** | Scans und PDF-Seiten bearbeiten; Schriftproben bestätigen, Zeilen erkennen, begradigen und korrigieren, Wort- und Buchstabengruppen abgrenzen, ähnliche Formen suchen und Transkriptionen prüfen. Experimentelle lokale HTR-Modelle trainieren, auf reservierten Testseiten prüfen und separat speichern. JSON-Projekt- und TXT-Lesartenexport. Jeder Vorschlag erfordert fachliche Prüfung. |
| **Psychologie** | Instrumente, Versionen, Sprachen, Nutzungsrechte, Bewertungsregeln, fehlende Antworten, eingegebene psychometrische Ergebnisse und Ethik dokumentieren. Suche in PubMed, Europe PMC und ClinicalTrials.gov; externe Links zu PsychArchives, APA PsycInfo und WHO ICTRP. JSON-Export; keine automatische Diagnostik oder psychometrische Auswertung. |
| **Raumbezogene Forschung und GIS** | Räumliche Objekte, Zeiträume, Koordinaten, Quellen und Notizen verwalten. GeoJSON-Import und -Export, WGS-84-Koordinaten. Forschungsdatenbereich, keine vollständige GIS-Desktopanwendung. |
| **Rechtsquellen und Zitate** | Rechtsordnung, Zitate, Daten, Quellenlinks und gespeicherte Textfassungen verwalten; zwei Fassungen vergleichen. Externe Suche bei EUR-Lex, InfoCuria, der UN Treaty Collection sowie in römischen und vatikanischen kirchenrechtlichen Quellen. |
| **Religiöse Texte und Quellen** | Sefarias jüdische Texte und Kommentare durchsuchen und kurze zitierte Auszüge anzeigen. Externe Bibel-, Koran- und buddhistische Textportale. |
| **Sozialwissenschaftliche Daten und Methoden** | Forschungsdesign und Ethiknotizen dokumentieren, Codebuch verwalten und ausgewählte Transkriptpassagen codieren. ERIC- und OpenAlex-Suche; nur anonymisierte Forschungsdaten verwenden. |
| **Stammbäume und Genealogie** | Personen, Institutionen, Ereignisse, Orte, Verwandtschaft und Quellenverweise bearbeiten; Generationen visualisieren. Gemeinsames portables Graphprojekt mit Beziehungsnetzwerke; GEDCOM-, GEXF- und GraphML-Import, SVG- und CSV-Export. |
| **Statistik und Datenanalyse** | CSV-/TSV-Daten oder Labormessungen importieren; Stichprobengröße und Randomisierung planen, Studiendesign und Abweichungen dokumentieren; deskriptive Statistik, Histogramm, Welch-t-Test, einfaktorielle ANOVA und lineare Regression. JSON-Bericht und Randomisierungs-CSV; externe Suche bei Eurostat und nationalen Statistikämtern der EU. |

## Forschungsdaten, Einfügen und Portabilität

Die meisten Forschungsdatensätze bleiben lokal, nach Konto und Arbeitsbereich getrennt und unabhängig vom Manuskript gespeichert. Je nach Modul können Sie ein JSON-Projekt oder ein Fachformat wie CSV, TEI XML oder GeoJSON exportieren. Statistikdatensätze verwenden nach Möglichkeit IndexedDB. Paläographie kann Quellbilder lokal aufbewahren; behalten Sie die Originalscans separat und sichern Sie das Projekt. Siehe die [Anleitung zur Paläographie (Ungarisch)](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/464f8007f944fe37a076adc7d7db7789d042cd0a/docs/palaeography.hu.md).

Paläographie-Projekt-JSON (bis v7) enthält Lesarten und Zeilengeometrie, keine Quellbilder oder Modellgewichte. HTR-Modelle sind optionale lokale Werkzeuge pro Konto und Arbeitsbereich; sie lassen sich separat exportieren, importieren und auf dem Gerät speichern. Modelle und Originale getrennt sichern. Das Löschen einer Quelle macht das Training nicht rückgängig: betroffene Modelle und exportierte Kopien separat entfernen, wenn gelernte Informationen gelöscht werden müssen. Modell-Dateien können Quellinformationen enthalten und sind vertraulich zu behandeln.

Legen Sie vor dem Training eine Seite derselben Hand als Testseite zurück. Trainieren Sie nur mit geprüften Zeilen anderer Seiten. Vergleichen Sie nach jeder Runde die Zeichenfehlerrate auf der Testseite. Steigt sie, machen Sie die letzte Runde rückgängig. Das ungarische Modell wurde mit synthetischen Schriftproben trainiert. Seine Genauigkeit bei ungarischen Originalhandschriften ist noch unbekannt.

Stammbäume und Beziehungsnetzwerke teilen ein bearbeitbares, portables Projekt. Der optionale Cloud-Dateiadapter synchronisiert bei geöffnetem Modul eine ausgewählte Projektdatei und pausiert bei Konflikten bis zur Benutzerentscheidung. Gleichzeitige Bearbeitung sollte vermieden werden. Details zu Import, Sicherung, Synchronisation und Einfügen finden Sie unter [Forschungsprojekte](/docs/studio/research-projects).

Mit dem Forschungs-Einfügewerkzeug des Manuskripts wählen Sie unterstützte Auszüge aus, prüfen die genaue Vorschau, geben die Quelle an oder bestätigen sie und genehmigen das Einfügen ausdrücklich. Mathematik fügt eine bearbeitbare Gleichung direkt ein. Beim Einfügen eines Graphdiagramms entscheiden Sie gesondert, ob der vollständige bearbeitbare Datensatz ins Manuskript aufgenommen werden soll. Modulaktivierung überträgt Forschungsdaten nicht automatisch ins Manuskript und synchronisiert sie nicht automatisch zwischen Geräten.

## Externe Datenbanken, Quellen und Grenzen

Unterscheiden Sie Suchergebnisse in Studio von Links, die die Website des Anbieters öffnen. Integrierte Suche gibt es bei Europeana, dem U.S. National Archives Catalog, Sefaria, den in der Tabelle genannten Gesundheits- und Forschungsdatenbanken, CLARIN und Zenodo. Archiv- und Rechtsportale, Eurostat und nationale Statistikämter sowie die genannten archäologischen und musikwissenschaftlichen Portale dienen der externen Recherche; ihre Datensätze werden nicht automatisch importiert. Die Suche in Gesundheitsdatenbanken liefert begrenzte Datensatzmetadaten und Links, keine vollständigen Artikel. Transkribus erfordert eine separate Kontoeinrichtung und Dienstzugang.

Suchanfragen können an ausgewählte Anbieter übermittelt werden. Prüfen Sie Kennungen, Zitate, Fassungen und Nutzungsrechte anhand der Primärquelle vor dem Einfügen oder Publizieren. In Gesundheits- und Sozialforschungsmodulen nur anonymisierte oder aggregierte Daten verwenden: Lokaler Speicher ist kein verschlüsselter Patientendatenspeicher; externe Suchanfragen dürfen keine vertraulichen oder identifizierenden Daten enthalten. Aus Gesundheitsmodulen können nur ausdrücklich ausgewählte öffentliche Zusammenfassungen als Forschungsauszüge eingefügt werden. Die Module bestätigen weder Quellenauthentizität, Rechtsgültigkeit, Ethikgenehmigung, statistische Voraussetzungen, klinische Entscheidungen noch wissenschaftliche Schlussfolgerungen.
