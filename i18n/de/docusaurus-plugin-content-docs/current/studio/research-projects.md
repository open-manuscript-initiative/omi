---
title: "Stammbäume, Netzwerke und portable Forschungsprojekte"
sidebar_label: "Stammbäume, Netzwerke und portable Forschungsprojekte"
description: "Ein GraphML-Netzwerk unter Android importieren · GEDCOM, GEXF, GraphML, SVG"
---

# Stammbäume, Netzwerke und portable Forschungsprojekte

Aktivieren Sie **Stammbaum** und/oder **Beziehungsnetzwerke** in den Forschungsmodulen. Beide verwenden dasselbe ausgewählte Projekt mit Personen, Institutionen, Orten, Ereignissen, Beziehungen, Quellen und Notizen. Datensätze und Beziehungen bearbeiten, Generationen-/Netzwerkansichten verschieben und zoomen sowie SVG und Beziehungs-CSV exportieren.

## Import und Quellenerhalt

GEDCOM 5.5, 5.5.1 und 7 werden für Kerndatensätze unterstützt, mit Vorschau und getrenntem Hinzufügen/Ersetzen. Historische Datumsangaben, Adoptiv-/Pflegebeziehungen und strittige Aussagen bleiben unterscheidbar. Nicht unterstützte Medien und Sonderstrukturen verbleiben in der Originalquelle; GEDCOM-Export wird nicht angeboten. Unicode-Export aus dem Quellprogramm wird empfohlen.

Netzwerke unterstützen auch GEXF 1.2/1.3 und GraphML. Prüfen Sie Vorschau und Hinweise zu nicht unterstützten Feldern; vollständige Übernahme jeder Funktion anderer Netzwerkanwendungen wird nicht vorausgesetzt.

## Ein GraphML-Netzwerk unter Android importieren {/* #android-graphml */}

1. Speichern Sie das [Beispielnetzwerk](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/caa790b39a5e3edeaca70264e9ad0abcab340590/tests/fixtures/gephi-917-mixed.graphml) im Download-Ordner. Öffnen Sie **Beziehungsnetzwerke** in einem leeren Projekt.
2. Tippen Sie unter **GEDCOM / JSON importieren** auf das Dateifeld und wählen Sie in der Android-Dateiauswahl die `.graphml`-Datei.
3. Prüfen Sie Warnungen und Vorschau. Das Beispiel enthält **3 Knoten und 4 Beziehungen**. Wählen Sie **Zum Projekt hinzufügen** und suchen Sie nach **Sárospatak**. Beim Ersetzen des Projekts wird das bisherige Netzwerk überschrieben.

## Portable Projekte und Synchronisierung

Die portable Forschungsprojektdatei überträgt den bearbeitbaren Datensatz zwischen Geräten und verwendet das Projektformat **0.1.0** gemäß **OMI-SPEC-360 Draft 0.3.0**. Projektidentität und projektbezogene lokale Daten bleiben vom Manuskript getrennt. Älteres Graph-JSON lässt sich nach Vorschau importieren.

Wählen Sie für die lokale Überprüfung im Exportbereich **Private Prüfquelle speichern**. Die unverschlüsselte Datei `PRIVATE-current-source.json` enthält auch ausgelassene Daten. Bewahren Sie sie getrennt von öffentlichen Dateien auf. Das Speichern erteilt keine Freigabe.

**Hat sich nur die Reihenfolge geändert?** Wählen Sie bei einer Ergebnistabelle oder einem Diagramm aus demselben Lauf **Gespeicherten Export prüfen**. Öffnen Sie die ursprüngliche öffentliche Datei und den privaten Prüfnachweis. Lassen Sie die zusätzliche Prüfung des Fingerabdrucks ausgeschaltet und wählen Sie **Mit aktuellem Projekt vergleichen**. Kommt jede ausgewählte Zeile gleich oft vor wie zuvor, weist Studio gesondert auf die geänderte Reihenfolge hin. Die Details zeigen die betroffenen Positionen. Prüfen Sie die Abbildung vor der Veröffentlichung erneut, da die Reihenfolge der Punkte den Verlauf einer Linie verändern kann.

**Projekt-Cloud-Datei** verbindet eine Datei in einem synchronisierten Ordner oder Betriebssystem-Dateianbieter. Auf jedem Gerät dieselbe Datei öffnen. Bei geöffnetem Modul werden Änderungen verzögert geschrieben und externe Änderungen regelmäßig geprüft. Die Übertragung des Anbieters kann sich verzögern. Bei beidseitigen Änderungen pausiert automatisches Schreiben bis zur Auswahl der zu behaltenden Fassung. Gleichzeitiges Bearbeiten vermeiden: Der Adapter bietet keine atomare Anbieter-Revisionsprüfung. Dies ist getrennt von OAuth-Manuskriptsicherungen und einer gemeinsamen Serverdatenbank.

**Diagramm ins Manuskript einfügen** zeigt das genaue SVG und einen bearbeitbaren Quellenvorschlag. Quelle bestätigen oder eigene Forschungsdaten erklären, dann einfügen. Standardmäßig fügt Studio eine statische SVG-Grafik samt geprüfter Quelle ein. Bei einem bearbeitbaren Netzwerk enthält die `.omi`-Datei den vollständigen Graphen, Notizen, ursprüngliche Importdateien und ausgeblendete Datensätze. Prüfen Sie die Daten vor der Bestätigung. Soll der Empfänger nur die Abbildung sehen, behalten Sie die SVG-Option bei.

Siehe [Forschungsmodule](/docs/studio/research-modules), [Quellendokumentation](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/docs/genealogy-networks.md) und [Forschungsprojektmodell](/docs/specifications/research-project-model).
