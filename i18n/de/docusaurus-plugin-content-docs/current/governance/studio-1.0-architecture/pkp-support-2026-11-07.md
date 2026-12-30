---
title: OJS/OMP 3.5 support — 2026-12-10
sidebar_label: OJS/OMP support and acceptance
---

# OJS/OMP-Unterstützung und Freigabenachweise — 2026-12-10

| Publikationssystem | Versionen | Studio-Supportstufe | Erforderliche Abnahme |
| --- | --- | --- | --- |
| OJS | 3.5.0-4, 3.5.0-5, 3.5.0-6, 3.5.0-7 | Stable-Abnahmeumfang | Vier versionsgebundene E02-Jobs/Archive und vier manuelle Prüfpunkte. |
| OMP | 3.5.0-4, 3.5.0-5, 3.5.0-6, 3.5.0-7 | Preview | Alle vier E02-Regressionsjobs/Archive bleiben verpflichtend; keine Stable-Zusage. |

Diese Klarstellung präzisiert ADR-010 und ADR-019: Preview ist allgemein nicht freigabeblockierend, die ausdrücklich deklarierte PKP-Regressionsmatrix mit acht Zielen bleibt jedoch verbindlich. Fehlende, fehlgeschlagene, übersprungene, abgebrochene, veraltete oder SHA-fremde Nachweise blockieren E02. Sicherheits-, Datenschutz- und Datenverlustfehler blockieren jede Supportstufe.

Das aktuelle v1-Abnahmeprotokoll benötigt **15** manuelle Prüfpunkte einschließlich `ojs-3.5.0-4`, `ojs-3.5.0-5`, `ojs-3.5.0-6` und `ojs-3.5.0-7`. Neue Entwürfe bleiben vollständig offen. Jeder Nachweis ist an den ausgewählten Quell-SHA, einen tatsächlichen Beobachtungszeitpunkt und eine bereinigte HTTPS-Referenz gebunden. Historische Protokolle mit 13 oder 14 Prüfpunkten bleiben unverändert und genehmigen den erweiterten Umfang nicht. CI-Erfolg ersetzt keine manuelle Bestätigung.

Serverfähigkeiten, installierte Plugin-Version und Benutzer-/Auftragsberechtigungen bestimmen die verfügbaren Funktionen. OJS/OMP behalten die Hoheit über ihre Workflows, Entscheidungen, den Review-Abschluss und private Dateien. Schema, Container, API-v1 und Datenbankvertrag bleiben unverändert.

Beim Import und beim Hinzufügen von Kapiteln übernimmt Studio die Autor:innenreihenfolge des jeweiligen OMP-Kapitels. Dies berücksichtigt die Änderung in OMP #10570. Die Installation und Aktualisierung beider Plugins werden mit PHP 8.3 und 8.4 auf 3.5.0-7 geprüft. Die Studio-Tests verwenden für beide Systeme die offiziellen PKP-Images für 3.5.0-7.

Versionshinweise: [OJS 3.5.0-7](https://github.com/pkp/ojs/blob/3_5_0-7/docs/release-notes/README-3.5.0) · [OMP 3.5.0-7](https://github.com/pkp/omp/blob/3_5_0-7/docs/release-notes/README-3.5.0)

Testläufe: [Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/48530483929) · [OJS](https://github.com/open-manuscript-initiative/omi-ojs-plugin/actions/runs/48528931241) · [OMP](https://github.com/open-manuscript-initiative/omi-omp-plugin/actions/runs/48528946849)

OMP -6 wird bei fehlendem offiziellem Docker-Tag aus dem exakten offiziellen Quellstand `9e2a7fd0054ca73e5f5a04c40fdcf9da2545dc6c` mit rekursiven Submodulen und gesperrten Composer-Abhängigkeiten auf der offiziellen -5-PHP/Apache-Laufzeit aufgebaut. CI prüft die tatsächliche Anwendungsversion. Dies ist kein offizielles OMP-3.5.0-6-Image und keine Produktionsaktualisierung oder RC-Freigabe.

Die historischen CI-Nachweise und die vollständige Entscheidung stehen in der [englischen Übersicht](https://openmanuscript.org/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07/) und [Studio ADR-033](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/architecture/adr-033-pkp-support-and-release-evidence.md). Bestehende Plugin-Downloads werden nicht neu versioniert. C06–C09, D08 und E02–E05 behalten ihre Aufgaben; die ursprünglichen 54 geplanten Einheiten bleiben unverändert.

[Studio implementation PR #878](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/878).

## Gallery-Pakete und Connector-Vertrauen — 2026-12-30

[OJS #70](https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/60829584b9f5ae917e46a0a0edc3ee78930e15a7) (Quellversion `1.16.1.0`) und [OMP #45](https://github.com/open-manuscript-initiative/omi-omp-plugin/commit/2f648e9927f45171323bd04dabb8d6beea893b78) (Quellversion `1.9.1.0`) verlangen HTTPS für die Studio-Basisadresse; HTTP ist nur für localhost, 127.0.0.1 und `[::1]` erlaubt. Gültige Pfadpräfixe bleiben möglich; eingebettete Zugangsdaten, Query, Fragment und Backslashes werden abgelehnt. Eine ungültige Bestandsadresse verhindert den Start. Neue gemeinsame Geheimnisse benötigen mindestens 32 Byte; ein leeres Eingabefeld erhält das bestehende nichtleere Geheimnis, auch ein schwaches Altgeheimnis. Gespeicherte oder abgelehnte Geheimnisse werden nicht angezeigt. Altgeheimnisse müssen ausdrücklich und abgestimmt mit Studio rotiert werden. Native Einstellungsänderungen bleiben autorisierte PKP-Administrator-POSTs. Die tatsächlichen Gallery-ZIP/tar-Pakete und SHA-256/MD5-Prüfsummen werden geprüft, Entwicklungs- und Testdateien ausgeschlossen und Upgrades von per Prüfsumme fixierten veröffentlichten Paketen getestet; OJS-Tags müssen auf den gebauten Commit zeigen, vorhandene Release-Dateien werden nicht überschrieben. Signierter Start, Fähigkeiten und redaktionelle/Privatdatei-Autorität bleiben unverändert. CI und Kompatibilitätsprüfungen der exakten Quellcommits sind erfolgreich; Veröffentlichung, Gallery-Freigabe und Live-Upgrade-Abnahme sind getrennt. OJS bleibt im definierten Umfang Stable, OMP Preview; alle acht Matrixziele und 15 manuelle Gates bleiben Pflicht.

CI: [OJS](https://github.com/open-manuscript-initiative/omi-ojs-plugin/actions/runs/52573978993) · [OJS PKP](https://github.com/open-manuscript-initiative/omi-ojs-plugin/actions/runs/52573979007) · [OMP](https://github.com/open-manuscript-initiative/omi-omp-plugin/actions/runs/52574054091) · [OMP PKP](https://github.com/open-manuscript-initiative/omi-omp-plugin/actions/runs/52574053962).
