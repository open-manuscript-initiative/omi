---
title: Studio installieren und aktualisieren
sidebar_label: Installation und Updates
description: Wählen Sie das passende Paket und die Oberflächensprachen und behalten Sie beim Wechsel von EXE zu MSI Ihr Windows-Profil.
---

# Studio installieren und aktualisieren

Wählen Sie Ihr System auf der [Downloadseite](/studio) und prüfen Sie die [Versionsnummer](/status). Die sieben Pakete der [Version 1.0.0](https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/tag/v1.0.0) sind ohne GitHub-Konto verfügbar. Vergleichen Sie die SHA-256-Prüfsumme mit dem Eintrag in [SHA256SUMS.txt](https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/download/v1.0.0/SHA256SUMS.txt). Die direkten Windows-Downloads (EXE und MSI) enthalten keine Authenticode-Signatur.

Sichern Sie vor dem Update Manuskripte, Projekte, Scans und lokal trainierte Handschriftmodelle. Falls sich eine OMI-Datei nach einem früheren Speicherfehler nicht mehr öffnen ließ, behalten Sie das Original und öffnen Sie die Datei mit Studio 1.0.0. Speichern Sie eine Kopie und überprüfen Sie nach dem erneuten Öffnen Anmerkungen, Tabellen und Verweise. Studio prüft weiterhin die Integrität des Versionsverlaufs.

Windows 11 x64 und Android ab Version 10 werden stabil unterstützt. Ubuntu 22.04/24.04 x64 und macOS bleiben in der Vorschau.

Aktualisieren Sie Installationen aus dem [Microsoft Store](https://apps.microsoft.com/detail/9n3m18z50vm5) direkt im Store. Die EXE- und MSI-Anleitungen gelten für direkte Downloads. Wählen Sie unter Linux das x64-AppImage oder das DEB-Paket und unter macOS das passende DMG für Apple Silicon oder Intel. Beachten Sie den [Teststand für iPhone und iPad](/docs/foundations/ios-ipados-studio).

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

Aktualisieren Sie Installationen aus [Google Play](https://play.google.com/store/apps/details?id=org.openmanuscript.studio) im Store. Studio 1.0.0 hat bei Google Play den Versionscode **7901** und als Universal-APK auf GitHub den Code **7500**. Bleiben Sie beim ursprünglichen Installationskanal.

Testen Sie die Dateiauswahl mit der [GraphML-Anleitung](/docs/studio/research-projects#android-graphml). Zum Drucken ohne Internetverbindung siehe [Offline drucken](/docs/studio/publication-editor#offline-print).
