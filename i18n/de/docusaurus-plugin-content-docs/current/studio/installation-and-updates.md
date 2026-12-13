---
title: Studio installieren und aktualisieren
sidebar_label: Installation und Updates
description: Wählen Sie das passende Paket und die Oberflächensprachen und behalten Sie beim Wechsel von EXE zu MSI Ihr Windows-Profil.
---

# Studio installieren und aktualisieren

Wählen Sie unter [Downloads](/studio) die Plattform und prüfen Sie die [verfügbare Version](/status). Die Webanwendung läuft im Browser. Die Desktop-Schaltflächen führen zur letzten dauerhaft verfügbaren Version. Für den Release Candidate öffnen Sie den separaten Build-Link, melden sich bei GitHub an und laden das passende Archiv vor dem Ablaufdatum herunter.

## Oberflächensprachen unter Windows auswählen

1. Suchen Sie im interaktiven EXE-Installationsprogramm nach Name oder Sprachcode. Wählen Sie die Sprachen per Mausklick oder Leertaste aus. Löschen Sie die Suche, um die gesamte Auswahl zu sehen.
2. Legen Sie eine der ausgewählten Sprachen als Startsprache fest. Die Sprache des Manuskripts bleibt unverändert.
3. Starten Sie Studio. Unbeaufsichtigte Installationen und Updates überspringen diese Seite. Bei einer MSI- oder Store-Installation bietet Studio die Auswahl vor der Anmeldung an, sofern keine Einstellung vorliegt. Gespeicherte Geräteeinstellungen haben Vorrang.

## Von EXE auf MSI wechseln

1. Speichern Sie die geöffneten Manuskripte, merken Sie sich den Speicherort und schließen Sie Studio.
2. Deinstallieren Sie die benutzerspezifische EXE-Version. Lassen Sie das Kästchen zum Löschen der Anwendungsdaten (**Delete the application data**) leer, damit das Profil erhalten bleibt.
3. Installieren Sie das MSI-Paket für alle Benutzer. Starten Sie Studio mit dem bisherigen Windows-Konto, prüfen Sie die Startsprache und öffnen Sie eine gespeicherte Datei.

Falls die Sprachinstallation fehlschlägt, prüfen Sie den freien Speicher und versuchen Sie es mit derselben Auswahl erneut. Studio speichert die neue Liste erst, wenn alle ausgewählten Pakete vorliegen.

## Android aktualisieren

Aktualisieren Sie eine Play-Installation über Google Play mit dem für den jeweiligen Kanal angemeldeten Konto. Der interne Test erfordert eine Einladung. Die signierte APK auf GitHub ist ein separater, zeitlich begrenzter Download. Vergleichen Sie auch die Versionscodes auf der Statusseite.

Testen Sie die Dateiauswahl mit der [GraphML-Anleitung](/docs/studio/research-projects#android-graphml). Zum Drucken ohne Internetverbindung siehe [Offline drucken](/docs/studio/publication-editor#offline-print).
