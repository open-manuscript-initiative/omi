---
title: OJS Integrations-Plugin
sidebar_label: OJS Plugin
slug: /integrations/ojs-plugin
---

# OMI OJS Integrations-Plugin

[Current status / Aktuális állapot / Aktueller Stand](/status).

**Aktualisiert am 20. November 2026:** [RC2-Versionen und Nachweise](/docs/studio/releases/1.0.0-rc.2). Neue Anleitungen: [Vorlagen, Umschlagbogen und OJS Production](/docs/studio/publication-editor), [Anmerkungen](/docs/studio/notes-and-formatting), [Stammbäume/Forschungsprojekte](/docs/studio/research-projects).

Das **OMI-OJS-Integrations-Plugin** verbindet Open Journal Systems (OJS) 3.5.x mit Open Manuscript Studio über die OMI-Integration API. OJS bleibt die zentrale Instanz für den Zeitschriften-Workflow, die Identität der eingereichten Beiträge, die Zuweisung von Gutachtern und geschützte Dateien; Studio greift nicht direkt auf die Datenbank von OJS oder den privaten Dateispeicher zu.

## Neu in der Integrationslinie 1.8

- Nativen Workflow-Status lesen und ausgewählte Titel-, Untertitel-, Abstract- und Schlagwortfelder sprachweise vergleichen. Lizenz/Copyright ausdrücklich importieren; Mitwirkendenidentität, DOI und Publikationszuordnung bleiben unter OJS-Kontrolle.
- Verlags-HTML und/oder eine PDF-Variante in Studio vorbereiten, die genauen Dateien prüfen und an eine vorhandene unveröffentlichte OJS-Production-Publikation mit nativen Rechten und Belegen übertragen. Dies veröffentlicht den Artikel nicht.
- Version 1.13.0 repariert portables OJS-Klassenladen und prüft natives HTTP-Verhalten vor dem Release. Das Paket ist nicht an eine einzelne Domain gebunden; jede Installation benötigt eigene gültige Konfiguration und Zugangsdaten.

Siehe [Publikationseditor](/docs/studio/publication-editor). Studio-Frontend/API und OJS-Plugin entsprechend der benötigten Funktion aktualisieren; das getrennt versionierte OMP-Plugin übernimmt keine OJS-Funktionen automatisch.

## Kompatibilität mit PKP 3.5

Die Kompatibilitätsmatrix umfasst OJS **3.5.0-4, 3.5.0-5, 3.5.0-6 und 3.5.0-7**. Jede Version erhält einen eigenen Installationstest; vor dem Laden des Plugins wird die tatsächliche PKP-Quellversion geprüft. Die Studio-Workflowtests umfassen die OJS- und OMP-Ziele für -7 mit Start, geschützten Dateien, anonymer Begutachtung und Rückübertragung.

Die Abnahmeanforderungen für die stabile OJS-Unterstützung gelten weiterhin. Das -6-Update verbessert API-Anonymisierung und Zugriffskontrollen, ORCID/ROR sowie Publikationsversionen. Siehe [Quellprüfung und Testdetails](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/pkp-3.5.0-6-review.md). Die erweiterte Matrix benötigt erfolgreiche CI-Nachweise; sie ist keine PKP-Zertifizierung und veröffentlicht kein neues Pluginarchiv.

## Aktuelle Version

**Zuletzt bestätigte Version:** `v1.13.1` (PKP `1.13.1.0`)
**Zielplattform:** OJS 3.5.x
**Lizenz:** GNU GPL v3.0

### Herunterladen

- **[Download OJS plugin v1.13.1 — ZIP](https://github.com/open-manuscript-initiative/omi-ojs-plugin/releases/download/v1.13.1/studioIntegration-ojs-3.5-v1.13.1.zip)**
- **[Download OJS plugin v1.13.1 — TAR.GZ](https://github.com/open-manuscript-initiative/omi-ojs-plugin/releases/download/v1.13.1/studioIntegration-ojs-3.5-v1.13.1.tar.gz)**
- [SHA-256 checksums](https://github.com/open-manuscript-initiative/omi-ojs-plugin/releases/download/v1.13.1/SHA256SUMS.txt)
- [Latest GitHub release](https://github.com/open-manuscript-initiative/omi-ojs-plugin/releases/latest)

Das Release-Archiv enthält das Plugin im Verzeichnis „`studioIntegration/`“, wie es von den Installationsabläufen für PKP-Plugins erwartet wird.

## Wichtigste Funktionen

Der aktuelle Konnektor ermöglicht einen rollenbasierten Start von Studio sowie einen signierten Integrationszugriff für die Arbeitsabläufe von Autoren, Redakteuren und Lektoren bei „OJS“. Zu den implementierten Integrationsbereichen gehören:

- signierte, kurzlebige Start-Assertions;
- explizite Modi für Autoren, Redakteure und Gutachter;
- Rollenbereiche mit minimaler Berechtigung;
- OJS Metadaten zu Beiträgen und Übertragung von Mitwirkenden;
- Suche nach potenziellen Gutachtern für Redakteure;
- geschützte Auflistung von Übermittlungsdateien und Binärübertragung;
- Berechtigung der Prüferdatei, die an die konkrete Prüfungszuweisung „OJS“ gebunden ist;
- nativeOJS-Formular zum Auslesen und Zurückschreiben von Antworten;
- Kommentare, die nur für den Autor sichtbar sind, und Kommentare, die nur für den Lektor sichtbar sind;
- Zugriffsbeschränkungen für Gutachter im Doppelblindverfahren;
- HMAC-signiertes Writeback von Server zu Server;
- zuverlässige Metadaten zum Dateityp für die Auswahl der Quelldateien;
- Native OJS 3.5 – Durchgängige Überprüfung des Zugriffs anonymer Gutachter, erforderliche Begutachtungsformulare, Manuskriptkorrekturen, getrennte Rückmeldungen und unterschriebene Rückmeldungen der Gutachter.

Assertions, die von Gutachtern aufgerufen werden, erhalten bewusst keinen Geltungsbereich für die Identität von Mitwirkenden oder Gutachtern. Gutachterdateien unterliegen den Einschränkungen der PKP-Gutachtenzuweisung und nicht einer allgemeinen Dateiberechtigung auf Einreichungsebene.

## Installation

Installieren Sie das Archiv über die Upload-Oberfläche des Plugins „OJS“, sofern diese unterstützt wird, oder entpacken Sie es wie folgt:

```text
plugins/generic/studioIntegration/
```

Nachdem Sie das Plugin aktiviert haben, konfigurieren Sie die Studio-URL, die Installations-ID, das gemeinsam genutzte Integrations-Secret und die Gültigkeitsdauer des Start-Tokens. In Produktionsumgebungen sollte HTTPS verwendet werden.

Die Datenbanken von „OJS“ und „Studio“ bleiben getrennt. Geben Sie Studio keine direkten Anmeldedaten für die „OJS“-Datenbank und gewähren Sie ihm keinen direkten Zugriff auf das Dateisystem.

## Architektur und API

Der Konnektor nutzt das Integrationsprofil „OMI“:

```text
omi-integration/1/ojs
```

Die umfassendere Dokumentation zu „API“ und den Profilen finden Sie hier:

- [Integration Architecture](./architecture.md)
- [OMI Integration API v1](./integration-api-v1.md)
- [OJS Integration Profile v1](./ojs-profile-v1.md)
- [OJS Manuscript File Import](./ojs-file-import.md)
- [Integration Implementation Status](./implementation-status.md)

## Sicherheitsmodell

Sicherheitsrelevante Vorgänge werden über OJS/PKP-APIen auf Anwendungsebene und Repository-Dienste ausgeführt. Der Connector verwendet kurzlebige signierte Assertions für interaktive Startabläufe und HMAC-SHA256-signierte Dienstanfragen für geschützte Rückschreibvorgänge.

Der Entwurf hält sich an folgende Vorgaben:

- OJS bleibt maßgeblich für Arbeitsabläufe und die Zuweisung von Überprüfungsaufgaben;
- Studio erhält ausschließlich Daten mit explizitem Geltungsbereich;
- Der Zugriff für Prüfer ist an die jeweilige Aufgabe gebunden;
- Private Dateien werden erst nach einer Autorisierung durch OJSübertragen;
- Geheimnisse bleiben auf dem Server;
- Die Rückmeldung zur Überprüfung wird anhand der aktiven Zuordnung „OJS“ und der Formulardefinition validiert.

## Offenlegung der KI-gestützten Entwicklung

Bei der Entwicklung des Plugins kam in den Bereichen Architektur, Implementierung, PKP-API-Analyse, Sicherheitsüberprüfung, CI/CD, Testen und Dokumentation in erheblichem Umfang generative KI zum Einsatz. Das Projekt gewährleistet eine ausdrückliche menschliche Verantwortung für den eingereichten Code und überprüft das PKP-abhängige Verhalten anhand der tatsächlichen PKP-/OJS-Quelldateien und Testergebnisse.

Das Repository enthält eine ausdrückliche Offenlegung des KI-Beitrags für die PKP-externe Begutachtung:

- [AI contribution declaration](https://github.com/open-manuscript-initiative/omi-ojs-plugin/blob/main/AI-DECLARATION.md)

## Quell- und Projektdokumentation

- [Source repository](https://github.com/open-manuscript-initiative/omi-ojs-plugin)
- [README](https://github.com/open-manuscript-initiative/omi-ojs-plugin/blob/main/README.md)
- [Changelog](https://github.com/open-manuscript-initiative/omi-ojs-plugin/blob/main/CHANGELOG.md)
- [License](https://github.com/open-manuscript-initiative/omi-ojs-plugin/blob/main/LICENSE)
- [All releases](https://github.com/open-manuscript-initiative/omi-ojs-plugin/releases)

## PKP-Status

Das Plugin wurde gemäß den Vorgaben von PKP/OJSs 3.5 APIentwickelt und wird derzeit für die Überprüfung durch PKP vorbereitet. Die Veröffentlichung auf der Website OMI und die Verfügbarkeit als installierbare Version bedeuten **nicht**, dass das Plugin bereits in die offizielle PKP-Plugin-Galerie aufgenommen wurde. Die Aufnahme in die offizielle Galerie unterliegt weiterhin der Überprüfung durch die PKP-Betreuer und der Überprüfung der Kompatibilität.


## Freigabenachweise — 2026-11-07

OJS 3.5.0-4, 3.5.0-5, 3.5.0-6 und 3.5.0-7 benötigen jeweils automatisierte E02-Nachweise und eine manuelle Abnahme. Das aktuelle Protokoll hat 15 Prüfpunkte einschließlich `ojs-3.5.0-7`. Historische Protokolle mit 13 Prüfpunkten genehmigen den erweiterten Umfang nicht. Serverfähigkeiten und Berechtigungen bestimmen weiterhin die verfügbaren Aktionen. [Support und Abnahme](https://openmanuscript.org/de/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/).

## Geplante Ausgaben — Vorbereitung 1.9.1

Der integrierte Quellcode unterstützt den Import vollständiger geplanter Ausgaben, ausgabengebundene Dateiübertragung, Artikel-DOI und geprüfte Rückschreibung gedruckter Seitenzahlen. [Plugin 1.9.1](https://github.com/open-manuscript-initiative/omi-ojs-plugin/pull/50) ist noch kein bestätigter Download. Siehe [RC5-Bereitstellung](/docs/studio/releases/1.0.0-rc.5). Praxisabnahme steht aus; keine automatische Veröffentlichung.

## Aktueller Quellstand – 27. November 2026

RC5 ist integriert: vollständiger Import geplanter OJS-Ausgaben, beitragsbezogene Autorenbearbeitung, mehrsprachige Titelei-Felder und beitragsabhängige Kolumnentitel. Studio #1090 und #1091 sowie OJS #52 und #53 sind integriert. OJS main enthält 1.9.2.0; ein früheres Archiv derselben Version kann vor #53 erstellt worden sein. Paketprovenienz und Praxisabnahme prüfen.

Zuletzt bestätigte Referenzen: Web/Android 1.0.0-rc.2, Desktop 0.3.0-beta.13, Store 1.0.0.0; historische OJS v1.13.0 und OMP v1.5.1. Keine neu geprüften Live-Versionen.

[Studio #1091](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1091) · [OJS #53](https://github.com/open-manuscript-initiative/omi-ojs-plugin/pull/53) · [RC5 #1089](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1089) · [Update](/docs/studio/updates/2026-11-27)
