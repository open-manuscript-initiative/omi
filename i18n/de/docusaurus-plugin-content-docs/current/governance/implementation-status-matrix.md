---
id: implementation-status-matrix
title: Implementierungsstatus
---

import StudioSpecChanges from '@site/src/components/StudioSpecChanges';
import EvidenceLink from '@site/src/components/EvidenceLink';

## Prüfergebnisse für Studio 1.0.0 {/* #studio-1-0-0 */}

Die [stabile Version](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/43a6f6363984c995edee4d226112ac8c0cc394f7) bestand am 28. Dezember 2026 [389 Tests in 26 Testsuiten](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52279513833/job/161676025861). Das Register enthält **795 Anforderungen**. Ein Test kann mehrere Regeln oder nur einen Teil einer Anforderung prüfen.

Für 24 Testsuiten nennt der Bericht konkrete Anforderungen. **SPEC-220** prüft die Literaturrecherche mit Beispieldaten, **SPEC-310** den Serverwechsel im Client. Beide liefern nur ergänzende Hinweise. Konflikte zwischen lokalen Datensätzen und die serverseitige Autorisierung bleiben offen.

Der [gesonderte Austausch von Publikationsdaten](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52279513833/job/161676349363) mit [OMI 8cde89d](https://github.com/open-manuscript-initiative/omi/tree/8cde89d70a73264e264c3cbd3123f220d013a599) bestand 63 synthetische Prüfungen zu REQ-PRJ-021 und REQ-PRJ-022. Auch der Vergleich der Reihenfolge ausgewählter Zeilen war erfolgreich. Beide Ergebnisse werden getrennt von den 389 Studio-Tests ausgewiesen.

<EvidenceLink file="studio-spec-reconciliation-2026-12-28.json">Bericht und Testergebnisse für Studio 1.0.0 (JSON)</EvidenceLink>. Die Tabelle am Seitenanfang trennt die Ergebnisse der stabilen Version von aktuellen Studio-Läufen und OMI-Referenztests.

### Ergänzende Tests nach der stabilen Version {/* #studio-220-310 */}

Im [Testlauf zu Studio-PR #1665](https://github.com/open-manuscript-initiative/open-manuscript-studio/actions/runs/52363165270/job/161960050761) bestanden alle 404 Tests. Die beiden erweiterten Testsuiten enthalten die bisherigen und die neuen Fälle.

- **SPEC-220 · 17/17.** Die 7 neuen Tests prüfen unter anderem das erneute Öffnen eines Manuskripts mit zwei Datensätzen derselben DOI. Die Zitate behalten ihre lokalen Ziele und Seitenzahlen.
- **SPEC-310 · 9/9.** Die 8 neuen Tests prüfen die Nachrichtenfunktionen des Servers und die Verbindungstickets nach Rechteänderungen. Sitzungsabfrage und Datenspeicher sind simuliert.

Der <EvidenceLink file="studio-spec-220-310-2026-12-28.json">ergänzende Bericht (JSON)</EvidenceLink> nennt die berührten Anforderungen. Die Ergebnisse gelten nur für das geprüfte Verhalten.

## Änderungen in Studio {/* #studio-changes */}

Der zuletzt angenommene Bericht zeigt, welche Spezifikationen redaktionell geprüft werden sollten. Die Anzahl geänderter Dateien und Tests belegt keine Konformität und ändert keinen Entwurfsstatus. Einzelne Pfade und ungeklärte Verweise stehen im JSON-Bericht.

<StudioSpecChanges locale="de" />

### SPEC-350 und SPEC-360 · Prüfungen zur Veröffentlichung

[Studio #1625](https://github.com/open-manuscript-initiative/open-manuscript-studio/pull/1625) und [OMI #436](https://github.com/open-manuscript-initiative/omi/pull/436) prüfen Metadaten, Graphen, Mechanik- und Code-Ergebnistabellen sowie Diagramme. Auch Änderungen an ausgelassenen Daten machen die Freigabe ungültig. Ein lokaler Vergleich zeigt, ob die Auswahl betroffen ist. Der Mechanikadapter unterstützt die Ressourcenversionen 1 und 2 im Projektformat 0.1.0.

Die Zeilen für SPEC-350 und SPEC-360 zeigen Studio-Tests und die gemeinsame Exportprüfung getrennt. Der verlinkte Lauf enthält die Ergebnisse der synthetischen Testfälle. Die letzte redaktionelle Prüfung kann sich auf einen älteren Stand beziehen. Die Ergebnisse erteilen keine Freigabe und belegen keine vollständige Konformität.

### SPEC-360 · Speicherung einer verknüpften Projektdatei prüfen

Studio vergleicht die ausgewählte Datei nach dem Schreiben Byte für Byte. **Speicherbeleg sichern** exportiert Dateigröße und SHA-256-Prüfsumme. Die [Offline-Prüfung](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph/visual) vergleicht die Datei mit dem Beleg und auf Wunsch mit einem separat aufbewahrten Original. Ein lokaler Zwischenspeicher erzeugt keinen Beleg. Eine Übereinstimmung bestätigt keinen abgeschlossenen Cloud-Upload.

Mit **Gespeicherten Beleg prüfen** liest Studio die verknüpfte Datei erneut oder prüft eine andere Datei ohne Import. Beide Prüfwerkzeuge erkennen eine passende Sicherung auch bei beschädigter Projektdatei. Dateien und offene Entscheidungen bleiben unverändert.

[Prüfprofil](https://github.com/open-manuscript-initiative/omi/blob/main/tests/project-graph/linked-readback.md) · [Belegschema](https://openmanuscript.org/schemas/linked-project-readback-0.1.schema.json)

### SPEC-360 · Graphvergleich fortsetzen

Die [lokale Vergleichsansicht](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph/visual) speichert Entscheidungen und ihren Verlauf in einer eigenen Datei. Öffnen Sie dieselben drei Dateien in derselben Reihenfolge mit demselben Quellenmodus. Prüfen Sie die Zusammenfassung, bevor Sie die aktuellen Entscheidungen ersetzen. Bei geänderten Eingaben wird der gespeicherte Stand abgelehnt. Nur ein vollständiger, geprüfter Graph kann als Projekt exportiert werden.

Am 21. Dezember 2026 bestanden alle 31 synthetischen Testfälle. Die Datei enthält den Entscheidungsverlauf und digitale Fingerabdrücke. Behandeln Sie sie vertraulich. Die Prüfsumme erkennt Schäden, bestätigt aber keine Urheberschaft. Der Test betrifft die lokale Überprüfung im Rahmen des Entwurfs 0.3.0.

Mit **Entscheidungen vergleichen** können zwei Personen ihre Entscheidungen zu denselben drei Versionen abgleichen. Antworten auf offene Fragen lassen sich gemeinsam auswählen. Bereits getroffene Entscheidungen müssen einzeln ausgewählt werden. Jede Übernahme lässt sich separat rückgängig machen. [Entscheidungstabelle](https://github.com/open-manuscript-initiative/omi/blob/main/tests/project-graph/reconciliation.md)

Unter **Entscheidungen laden** können Sie zwei bis acht Dateien zugleich auswählen. Gemeinsam lassen sich nur offene Fragen mit derselben Antwort in allen Dateien auswählen. Fehlende oder abweichende Antworten und Änderungen früherer Entscheidungen prüfen Sie einzeln. Bei einer fehlerhaften Datei bleiben Ihre Entscheidungen erhalten.

Ändert sich die verknüpfte Datei während des Vergleichs, liest **Vergleich aktualisieren** die neue Version ein. **Frühere Antworten prüfen** bietet nur Entscheidungen an, bei denen alle drei Werte unverändert sind. Bestätigen Sie die Übernahme ausdrücklich. Eine gespeicherte Entscheidungsdatei erfordert weiterhin die ursprünglichen Versionen.

Nach dem erneuten Öffnen können Sie über **Frühere Entscheidungen wiederherstellen** Antworten auf unveränderte Fragen aus einer früheren Cloud-Kopie und ein bis acht passenden Entscheidungsdateien übernehmen. Basis, lokale Version und Quellenmodus müssen gleich bleiben. Die separate Kopie enthält das gesamte Projekt und ist vertraulich zu behandeln.

Ab der ersten Entscheidung speichern Studio und das Offline-Werkzeug den Verlauf sieben Tage auf diesem Gerät. Öffnen Sie dieselben Versionen im gleichen Profil und Quellenmodus. Mit **Lokale Sicherung prüfen** können Sie den letzten abgeschlossenen Speichervorgang prüfen und die Arbeit fortsetzen oder einzelne Antworten übernehmen. Das verknüpfte Projekt bleibt unverändert. Bewahren Sie zusätzlich eine Entscheidungsdatei auf.

<EvidenceLink file="graph-review-checkpoint-2026-12-21.json">Prüfbericht zum Fortsetzen</EvidenceLink> · [Schema der Entscheidungsdatei](https://openmanuscript.org/schemas/graph-review-checkpoint-0.1.schema.json)

### SPEC-360 · Visueller Vergleich von Graphen

Die [lokale Vergleichsansicht](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph/visual) zeigt die gemeinsame Ausgangsversion und zwei bearbeitete Forschungsprojekte nebeneinander. Die ungarische HTML-Datei aus dem Workflow-Artefakt des Graphtests enthält ein Beispiel und kann drei eigene JSON-Dateien laden. Bei offenen Entscheidungen zeigt die Vorschau vorläufig die andere Version. Entscheidungen lassen sich bis zum nächsten Vergleich oder bis zum Schließen der Seite rückgängig machen und wiederholen. Nur das vollständig geprüfte Ergebnis steht als Kopie zum Download bereit. Der Prototyp schreibt weder in Studio noch in die Cloud.

### SPEC-360 · Einzelne Namensvarianten, Quellen und Graphattribute

Am 21. Dezember 2026 bestanden alle 46 neuen Prüfungen und die 80 bisherigen Prüfungen auf Datensatz- und Feldebene. Die Referenzimplementierung führte unabhängige Namensvarianten zusammen, behielt gleichnamige Quelldateien mit unterschiedlichen Kennungen und behandelte jedes Gephi-Attribut gemeinsam mit seinem Typ. In 4.225 weiteren Einfügetests behielt sie beide Reihenfolgen bei oder forderte bei Widersprüchen eine Entscheidung an.

Quellenangaben gelten nur bei ausdrücklicher Auswahl als Liste mit einem Eintrag pro Zeile. Bei mehrdeutiger Zuordnung ist eine Entscheidung über die gesamte Liste erforderlich. Die Tests liefen unter Linux mit synthetischen Daten und dem Projektleser von Studio. Die Zusammenarbeit in Echtzeit erfordert eine eigene Prüfung.

<EvidenceLink file="project-graph-items-2026-12-21.json">Prüfbericht zu allen drei Verfahren</EvidenceLink> · [Entscheidungen zu einzelnen Einträgen](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph#item-level-decisions)

### SPEC-360 · Parallele Änderungen einzelner Felder im selben Datensatz

Am 21. Dezember 2026 bestanden alle 40 Feldprüfungen und alle 40 bisherigen Prüfungen auf Datensatzebene. Bei getrennten Änderungen an Geburtsdatum und Quelle las der Projektleser von Studio nach dem lokalen Speichern beide Angaben wieder ein. Zwei unterschiedliche Geburtsdaten erforderten nur eine Entscheidung über das Datum. Andere unabhängige Änderungen an derselben Person oder Beziehung blieben erhalten.

Die Prüfung behandelt Endpunkte, Richtung, Beziehungstyp, Abstammungsart und Familienkennung als Einheit. Nach manuellen Entscheidungen prüft sie den Graphen erneut. Die Tests liefen lokal unter Linux mit synthetischen Daten. Die Zusammenarbeit in Studio erfordert eigene Prüfungen.

<EvidenceLink file="project-graph-fields-2026-12-21.json">Bericht zu Datensätzen und Feldern</EvidenceLink> · [Entscheidungen und Beispiele](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph#field-level-decisions)

### SPEC-360 · Parallele Bearbeitung desselben Graphen

Am 21. Dezember 2026 bestanden alle 40 Prüfungen mit dem [Graphmodell von Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/aff72b32d19a25f2b6a401ec5494c95210867acf/src/modules/genealogy). Die Referenzimplementierung führte unabhängige Änderungen an Knoten und Kanten anhand ihrer Kennungen zusammen. Bei Konflikten verlangte sie eine Entscheidung pro Datensatz. Sie erkannte fehlende Endpunkte und Zyklen in der Abstammung auch nach einer manuellen Auswahl. Nach einem bedingten Schreibvorgang in SQLite öffnete der Projektleser von Studio das zusammengeführte Projekt erneut. Beide Ausgangsversionen blieben erhalten.

Die Tests liefen lokal unter Linux mit synthetischen Daten. Die Zusammenarbeit in Studio und die Speicherung in der Cloud erfordern eigene Prüfungen.

<EvidenceLink file="project-graph-2026-12-21.json">Prüfbericht zum Graphmodell</EvidenceLink> · [Entscheidungsregeln und Anleitung](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-graph)

### SPEC-360 · Parallele Bearbeitung und Versionskonflikte

Am 21. Dezember 2026 bestand die Referenzimplementierung alle 24 Prüfungen. Getrennte Änderungen am Balken und am Graphen führten in beiden Reihenfolgen zum gleichen Vorschlag. Abweichende Änderungen an derselben Ressource erforderten eine Entscheidung. Eine frühere Freigabe galt nur für die geprüfte Version.

In fünf SQLite-Tests lasen zwei Clients dieselbe Version, bevor beide gleichzeitig schreiben durften. Nur der erste Schreibvorgang änderte die aktive Version. Beide Entwürfe blieben nach dem erneuten Öffnen erhalten. Eine dritte Änderung machte einen älteren Vorschlag auch dann ungültig, wenn ein späteres Rückgängigmachen den ursprünglichen Inhalt wiederherstellte. Die Tests liefen lokal unter Linux mit synthetischen Daten. Die Zusammenarbeit in Studio und die Speicherung in der Cloud erfordern eigene Prüfungen.

<EvidenceLink file="project-concurrency-2026-12-21.json">Bericht zur parallelen Bearbeitung</EvidenceLink> · [Entscheidungsregeln und Anleitung](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-concurrency)

### SPEC-360 · Projektarchive und lokale Speicherbestätigungen

Am 21. Dezember 2026 bestand der Referenzleser alle 21 Archivprüfungen. Im 1.703 Byte großen Beispiel blieben die Balkendaten in der Projektbeschreibung. Der Graph und eine unbekannte Ressource lagen als separate Dateien vor. Die Projektkennung und alle drei Ressourcenkennungen blieben erhalten. Der Leser erkannte fehlende, nicht aufgeführte und veränderte Dateien ohne Entpacken auf die Festplatte.

Alle elf Prüfungen zum erneuten Lesen der lokalen Datei waren erfolgreich. Ein eigener Prozess schrieb und synchronisierte die Datei. Der Leser verglich die Bestätigung und die erneut gelesenen Daten mit dem Original. Er wies eine ältere Version auch mit ihrer eigenen passenden Bestätigung zurück. Das Ergebnis gilt für ein eingeschränktes ZIP-Profil unter Linux. Die Archivunterstützung in Studio, das Speichern in der Cloud und die Wiederherstellung nach Stromausfall bleiben offen.

<EvidenceLink file="project-archive-2026-12-21.json">Prüfbericht zu Archiven und Speicherbestätigungen</EvidenceLink> · [Profil und Anleitung](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-archive)

### SPEC-360 · Wiederherstellung nach dem Neustart von Nextcloud

Am 21. Dezember 2026 bestand der [WebDAV-Adapter von Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/72bbfcc6ef587c8bdf710d0951b60b347145cbe6/server/src/cloud/providers/webdav/WebDavProvider.ts) alle acht Prüfungen mit einer isolierten Nextcloud-Instanz der Version 33.0.12.2. Nach dem Neustart des Containers erhielten zwei Konten jeweils ihre eigene gleichnamige Datei. Die Prüfung wies eine abgeschnittene Sicherung und ein fremdes Projekt zurück. Der Mechanikadapter öffnete das geprüfte Projekt in einem neuen lokalen Prozess.

Zehn Offline-Tests prüften die Adapter für OneDrive, Dropbox und Google Drive sowie die Konfiguration. Externe Konten wurden noch nicht geprüft. Der Nextcloud-Test deckt Teile von REQ-PRJ-010, 011, 026 und 027 ab. Die Wiederherstellung nach einem Datenträgerverlust bleibt offen.

<EvidenceLink file="project-provider-nextcloud-2026-12-21.json">Nextcloud-Bericht</EvidenceLink> · [Testlauf](https://github.com/open-manuscript-initiative/omi/actions/runs/50738389166) · [Lesetests mit externen Konten](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-recovery/providers)

### SPEC-360 · Wiederherstellung im Browser und aus der Cloud

Am 21. Dezember 2026 bestanden [zwei getrennte GitHub-Actions-Jobs](https://github.com/open-manuscript-initiative/omi/actions/runs/50729652418) alle 17 Prüfungen mit Chrome 159 unter Linux. Der erste Job exportierte ein synthetisches Projekt mit 1127 Byte. Der zweite lud es aus dem Artefaktspeicher von GitHub Actions, prüfte Größe und SHA-256 anhand separat übermittelter Angaben und stellte es in einem leeren Profil wieder her. Nach einem weiteren Neustart entsprachen der bearbeitete Balken, der Graph und die unbekannte Ressource der erwarteten Version.

| Bereich | Bestanden | Ergebnis |
|---|---:|---|
| Browser | 5/5 | Neustart, getrennte Speicherschlüssel, erschöpftes Kontingent, beschädigter Eintrag und vollständiger Export. |
| Lokales WebDAV | 5/5 | Bei getrennter Verbindung blieb die lokale Kopie erhalten. Eine veraltete Schreibanforderung erhielt HTTP 412. Beide Versionen blieben erhalten. |
| Cloud-Übertragung | 7/7 | Abgeschnittene, veränderte, projektfremde und veraltete Sicherungen wurden vor dem Überschreiben lokaler Daten abgewiesen. |

Die Prüfung mit dem Studio-Adapter und einem separaten Testclient deckt Teile von REQ-PRJ-010, 011, 013, 014, 026 und 027 ab. Sie umfasst weder externe WebDAV-, OneDrive-, Dropbox- oder Google-Drive-Verbindungen noch die gesamte Bedienoberfläche oder Stromausfälle.

<EvidenceLink file="project-portability-send-2026-12-21.json">Senderbericht</EvidenceLink> · <EvidenceLink file="project-portability-receive-2026-12-21.json">Empfängerbericht</EvidenceLink> · [Anleitung](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-recovery/browser)

### SPEC-360 · Wiederherstellung nach einem Prozessneustart

Am 21. Dezember 2026 bestand der [Mechanikadapter von Studio](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/72bbfcc6ef587c8bdf710d0951b60b347145cbe6/src/modules/mechanics/project.ts) alle 13 Prüfungen unter Linux mit Node 24 und dateibasiertem Web Storage. Nach einem Prozessabbruch zwischen dem Speichern und der Auswahl eines zweiten Projekts öffnete sich das bisherige Projekt. Eine geänderte Balkenlast ließ den Graphen und die unbekannte Ressource unverändert. Sechs beschädigte oder fehlende Einträge führten zu einer Fehlermeldung, ohne das Ersatzprojekt zu öffnen.

Die Prüfung deckt Teile von REQ-PRJ-011, 026 und 027 ab. Die Bewertung nach SPEC-350 gilt nur für diese Adapterversion und lokale Testdaten. Diese frühere Prüfung umfasste weder Browser noch Cloud oder Stromausfälle. <EvidenceLink file="project-recovery-2026-12-21.json">Prüfbericht</EvidenceLink> · [Anleitung](https://github.com/open-manuscript-initiative/omi/tree/main/tests/project-recovery).

## Spezifikationen der Prüfung von Studio 1.0.0 – 28.12.2026

Das aktuelle Register enthält 26 aktive Entwürfe. Frühere Nachweise gelten für die damals geprüften Versionen. [Canonical registry](https://openmanuscript.org/docs/governance/specification-registry/).

{/* current-draft-versions:start */}

| Kennung | Modell | Aktueller Draft |
|---|---|---|
| `OMI-SPEC-000` | Grundprinzipien | 0.3.0 |
| `OMI-SPEC-100` | Dokumentmodell | 0.2.0 |
| `OMI-SPEC-110` | Ankermodell | 0.2.0 |
| `OMI-SPEC-120` | Wissenschaftliches Objektmodell | 0.3.0 |
| `OMI-SPEC-130` | Annotationsmodell | 0.3.0 |
| `OMI-SPEC-140` | Metadatenmodell | 0.2.0 |
| `OMI-SPEC-150` | Identitäts- und Mitwirkermodell | 0.2.0 |
| `OMI-SPEC-160` | Versions- und Änderungsmodell | 0.2.0 |
| `OMI-SPEC-170` | Übersetzungsmodell | 0.3.0 |
| `OMI-SPEC-180` | Validierungsmodell | 0.2.0 |
| `OMI-SPEC-190` | Zusammenarbeits- und Berechtigungsmodell | 0.2.0 |
| `OMI-SPEC-200` | Begutachtungsmodell | 0.2.0 |
| `OMI-SPEC-210` | Zitiermodell | 0.3.0 |
| `OMI-SPEC-220` | Bibliografisches Datensatzmodell | 0.2.0 |
| `OMI-SPEC-221` | Referenzbibliothek und Register | 0.2.0 |
| `OMI-SPEC-225` | Quellen- und Ableitungsmodell | 0.3.0 |
| `OMI-SPEC-230` | Veröffentlichungsmodell | 0.4.0 |
| `OMI-SPEC-240` | Darstellungs- und Publikationsprofilmodell | 0.4.0 |
| `OMI-SPEC-300` | Plugin-Architektur | 0.2.0 |
| `OMI-SPEC-310` | Plattform-API | 0.2.0 |
| `OMI-SPEC-311` | Open Compute Interface | 0.1.0 |
| `OMI-SPEC-320` | Dateiformat | 0.3.0 |
| `OMI-SPEC-330` | Containerarchitektur | 0.2.0 |
| `OMI-SPEC-340` | Import- und Exportmodell | 0.8.0 |
| `OMI-SPEC-350` | Fähigkeits- und Konformitätsmodell | 0.3.0 |
| `OMI-SPEC-360` | Forschungsprojektmodell | 0.3.0 |

{/* current-draft-versions:end */}

Das Verzeichnis umfasst jetzt 795 Anforderungskennungen. SPEC-350 trennt Nachweise nach Modul, Vorgang und Ausführungsumgebung. SPEC-360 behandelt gezielte Änderungen, Datenerhalt und Wiederherstellung. Die Prüfung des [Mechanik-Quelltexts](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/82d41af73c1a926bbbe94c3a36a5c58d708e93eb/src/modules/mechanics/project.ts) ersetzt keine Prüfung der neuen Anforderungen. <EvidenceLink file="module-review-2026-12-20.json">Ergänzende Prüfung</EvidenceLink>.

Die [Offline-Tests für SPEC-311](/docs/specifications/open-compute-interface/#offline-coverage) umfassen jetzt alle 39 Anforderungsgruppen. Die ursprüngliche Testsuite prüft 26 Gruppen teilweise. Hinzu kommen 187 synthetische Fälle für die übrigen 13 Gruppen. Unabhängige Interoperabilitäts- und Betriebsprüfungen stehen noch aus. [Testverzeichnis](https://openmanuscript.org/examples/open-compute/coverage-1.json).

### Referenzdienste für SPEC-311

Ein Python-Client verband sich über HTTPS mit drei lokal ausgeführten Studio-Diensten. Der [Linux-Test](https://github.com/open-manuscript-initiative/omi/actions/runs/50692343308/job/156422258995) verwendete die ursprünglichen Startprogramme und Unix-Sockets. Pro Dienst wurden nacheinander 1, 4, 8 und 16 Aufträge gleichzeitig eingereicht, insgesamt bis zu 48 auf einmal.

| Profil | Aufträge | Geprüfte PDFs | Belegt (429) | Dauer je Gruppe |
|---|---:|---:|---:|---:|
| Festes Muster | 29 | 4 | 25 | 2,66–2,91 s |
| Institutionell | 29 | 4 | 25 | 2,62–2,88 s |
| Persönlich | 29 | 4 | 25 | 2,65–2,91 s |

Jeder Dienst bearbeitete jeweils einen Auftrag. Die Dauer umfasst den ersten Upload bis zur Kontrolle nach der Löschung einschließlich PDF-Prüfung. Beide privaten Dienste hielten verspätete Ergebnisse nach einem Abbruch zurück und meldeten bei gestopptem Worker bereits vor dem Upload HTTP 503. Diese Prüfungen und vier abgelehnte Eingaben wurden separat gezählt. Dauerlast und Isolation auf Betriebssystemebene erfordern weitere Prüfungen.

[Messwerte mit Unix-Sockets](https://openmanuscript.org/evidence/compute-loopback-311-unix-1.json) · [Separater Lauf mit Standarddatenströmen](https://openmanuscript.org/evidence/compute-loopback-311-stdio-1.json)

**SPEC-230 Draft 0.3.0.** Der Prüfer unterscheidet einen unbekannten Übertragungsstatus, eine vom Empfänger gemeldete Wiederverwendung, übereinstimmende native Beleg-IDs und widersprüchliche Übertragungen. Die Integrationstests prüfen die erneute Übertragung von Druck- und interaktiven PDF-Dateien mit identischem Dateinamen für einen OJS-Artikel und eine vollständige OMP-Monografie mit Version 3.5.0-6 beider Systeme.

**Nachtrag vom 9. Dezember · SPEC-170 Draft 0.3.0.** Drei Referenztests prüfen das Speichern und Wiederöffnen geteilter Zielabsätze, die erneute Prüfung nach einer Zieltextänderung und die Auswirkungen einer geänderten Quelle auf zwei Sprachfassungen.

**OMI-SPEC-340 Draft 0.8.0:** Draft 0.8.0 konsolidiert die experimentellen Verträge und Referenzprüfer der kanonischen Austauscharchitektur (PRs #331–#343; Abschnitte 13.65–13.73). Neben Mapping-, Aushandlungs-, Transformations- und Verlustberichtmodellen umfasst der Entwurf 135 Diagnosecodes mit englischen, ungarischen und deutschen Meldungen, 24 Invarianten, drei Konformitätsklassen, zwölf kanonische Import-/Exportpfade, 36 zusammengesetzte Routen und 72 Testpläne. Hinzu kommen zweistufige Nachweisbindung, lokale und externe Validatoren, Sicherheits-, Datenschutz- und Barrierefreiheitsbeobachtungen, Studio-Adapterverträge und die Konformitätsprüfung mit zwölf Prüfschritten. Alle PR-bezogenen CI-Workflows der konsolidierten Stände #338 und #343 waren erfolgreich. Dies belegt weder produktive Konvertierung noch vollständige native Interoperabilität oder tatsächliche Studio-Integration. Die 34 normativen Anforderungen, vorhandene Schema- und Profilkennungen, festgelegte Vertragsrevisionen und der Draft-Status bleiben unverändert.

**OMI-SPEC-340 Draft 0.7.0:** Draft 0.7.0 konsolidiert die integrierten Dokument- und visuellen Austauschreferenzprofile der Abschnitte 13.62–13.64.8.10 (PRs #297–#329): Text, Noten und gruppierte Bibliografie, Zitationen in Noten, verbundene und verschachtelte Tabellen, formatierte Zellen und Bildunterschriften, eingebettete Rasterbilder, visuelle Verweise, exakte Bildausschnitte und Rahmengeometrie, theoretische effektive PPI sowie eingeschränkte schwebende Bilder in JATS/HTML, DOCX/ODT und EPUB/IDML. Alle vier CI-Workflows auf dem konsolidierten Stand #329 waren erfolgreich. Diese begrenzten Referenznachweise belegen weder vollständige native Anwendungsinteroperabilität noch Layoutgleichheit, kanonische Modellintegration oder Studio-Konformität. Alle 34 normativen Anforderungen, vorhandene Schema- und Profilkennungen und der Draft-Status bleiben unverändert.

**OMI-SPEC-340 Draft 0.6.0:** fasst die integrierten informativen Bibliografie- und Zitationsnachweise der Abschnitte 13.40–13.61 (#273–#295) zusammen: strukturierte Mitwirkende und gruppierte Zitationen in JATS/HTML, DOCX/ODT und EPUB/IDML, CSL-Brücke, Text- und Notenstile sowie zitationsbezogene Optionen, eingeschränkte Zotero- und Mendeley-Inventarisierung und Normalisierung, BibTeX-, BibLaTeX- und RIS-Datenaustausch, wissenschaftliche Kennungen und Beziehungen sowie mehrsprachige Varianten und Übersetzungsbeziehungen. Auf dem konsolidierten Entwicklungsstand #295 bestanden 406 native Austauschtests und 17 CSL-Referenztests. Diese begrenzten Referenznachweise belegen weder kanonische Modellintegration noch vollständige Formatvalidierung, native Anwendungsinteroperabilität oder Studio-Konformität. Alle 34 normativen Anforderungen, vorhandene Schema- und Profilkennungen und der Draft-Status bleiben unverändert.

**OMI-SPEC-340 Draft 0.5.0:** integrierte Referenztests bis Abschnitt 13.39 (#233–#271), formatierte mehrabsätzige und gemischte Notizen, zehn Notizfälle und strukturierte JATS-/HTML-Bibliografie. 291 native Tests auf dem letzten Entwicklungsstand bestanden; keine vollständige native Validierung oder Studio-Konformität.

Nachweismatrix 0.16.0 mit Ergänzung vom 11. November 2026. Der Quellenbestand für 24 Modelle behält den Stand vom 31. Oktober. Alle Modelle bleiben Draft; Studio verwendet das Dateiformat 0.3.0. Für die untersuchten 66 Anforderungen aus vier Kernmodellen bestehen nun 66 Teilnachweise, 0 Anforderungen sind ohne Beobachtung und 0 vollständig belegt. Die letzten elf IDs erhalten 22 neue Studio-Prüffälle. Dies ist weder vollständige Konformität noch ein Fertigstellungsprozentsatz.

Alle Berichte betreffen eine Referenzimplementierung. Unabhängige Interoperabilität und vollständige normative Nachweise bleiben offen.

<EvidenceLink file="core-remaining-2026-11-11.json">Aktueller kombinierter Index</EvidenceLink> · <EvidenceLink file="studio-remaining-2026-11-11.json">Studio-Bericht</EvidenceLink>

[English evidence matrix](https://openmanuscript.org/docs/governance/implementation-status-matrix/) · <EvidenceLink file="readiness-2026-10-31.json">Machine-readable inventory</EvidenceLink>
