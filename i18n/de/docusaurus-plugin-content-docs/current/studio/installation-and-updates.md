---
title: Studio installieren und aktualisieren
sidebar_label: Installation und Updates
description: Wählen Sie das passende Paket und die Oberflächensprachen und behalten Sie beim Wechsel von EXE zu MSI Ihr Windows-Profil.
---

# Studio installieren und aktualisieren

## Neuerungen in Studio 1.0.1 {/* #studio-update */}

**Speichern Sie jedes geöffnete Manuskript in einer eigenen `.omi`-Datei.** Sichern Sie vor dem Update Ihr Profil, Ihre Projekte, Scans und lokal trainierten Handschriftmodelle. Melden Sie sich danach mit demselben Konto an, öffnen Sie die Dateien und prüfen Sie Anmerkungen, Bilder und Verweise. Falls ein Manuskript fehlt, behalten Sie die Anwendungs- und Browserdaten und folgen Sie der [Anleitung zur Wiederherstellung](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/4e5c8b76fc08cb9ebc9d06218574094c49c10833/docs/office-recovery-validation.md#upgrading-from-studio-10).

- Beim Schließen eines Tabs und beim Abmelden können Sie Änderungen speichern, verwerfen oder den Vorgang abbrechen. Schlägt das Speichern fehl, können Sie es erneut versuchen.
- Studio trennt Wiederherstellungskopien nach Konto. Fehlende Bilder lassen sich aus einer geprüften Kopie desselben Manuskripts wiederherstellen. Neuere Textänderungen bleiben erhalten.
- Beim Öffnen großer Word-Dateien berücksichtigt Studio die Größe des entpackten Inhalts. Die Wortzahl bleibt gleich, wenn Sie einen Absatz in ein Unterkapitel verschieben.
- Der JATS-Export prüft auch Bilder in Unterkapiteln. Wenn ein OJS-Kommentar zu mehreren Textstellen passen könnte, können Sie ihn selbst zuordnen.

## Download auswählen

Wählen Sie Ihr System auf der [Downloadseite](/studio) und prüfen Sie die [Versionsnummer](/status). Die sieben Pakete der [Version 1.0.1](https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/tag/v1.0.1) sind ohne GitHub-Konto verfügbar. Vergleichen Sie die SHA-256-Prüfsumme mit dem Eintrag in [SHA256SUMS.txt](https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/download/v1.0.1/SHA256SUMS.txt). Die direkten Windows-Downloads (EXE und MSI) enthalten keine Authenticode-Signatur.

Windows 11 x64 und Android ab Version 10 werden stabil unterstützt. Ubuntu 22.04/24.04 x64 und macOS bleiben in der Vorschau.

Unter Windows 11 x64 haben das MSIX-Paket aus dem Microsoft Store und das direkt herunterladbare MSI-Paket für Studio **1.0.1** beide die Versionsnummer **1.0.16.0**.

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

Wenn Sie Studio über [Google Play](https://play.google.com/store/apps/details?id=org.openmanuscript.studio) installiert haben, aktualisieren Sie es dort auf **1.0.1**. Die separate Universal-APK auf GitHub gehört ebenfalls zur Version **1.0.1** (versionCode 8000).

Testen Sie die Dateiauswahl mit der [GraphML-Anleitung](/docs/studio/research-projects#android-graphml). Zum Drucken ohne Internetverbindung siehe [Offline drucken](/docs/studio/publication-editor#offline-print).
