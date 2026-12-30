---
title: Installing and updating Studio
sidebar_label: Installation and updates
description: Choose a Studio download, set the interface language and move from the Windows EXE to the MSI while keeping your profile.
---

# Installing and updating Studio

## What changed in Studio 1.0.1 {/* #studio-update */}

Before updating, **save each open manuscript to its own `.omi` file** and back up your profile, projects, scans and local handwriting models. After the update, sign in to the same account and reopen the saved files. Check the notes, images and links. If a manuscript is missing, keep the application and browser data intact and follow the [recovery steps](https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/4e5c8b76fc08cb9ebc9d06218574094c49c10833/docs/office-recovery-validation.md#upgrading-from-studio-10).

- When closing a tab or signing out, you can save, discard changes or cancel. If saving fails, you can try again.
- Studio keeps recovery copies separate by account. A verified copy of the same manuscript can restore missing images while preserving later text edits.
- Studio uses the size of the unpacked content to open large Word files. A paragraph still counts toward the word total when you move it into a subsection.
- JATS export checks images in nested sections. If an OJS comment could refer to several passages, you can choose the right one.

## Choose a download

Choose your platform on the [Studio downloads page](/studio) and [check its version](/status). The [1.0.0 release](https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/tag/v1.0.0) includes seven direct downloads. You can download them without a GitHub account. Compare the SHA-256 hash of the file with its entry in [SHA256SUMS.txt](https://github.com/open-manuscript-initiative/open-manuscript-studio/releases/download/v1.0.0/SHA256SUMS.txt). The direct Windows EXE and MSI installers have no embedded Authenticode signature.

Windows 11 x64 and Android 10 or later have stable support. Ubuntu 22.04/24.04 x64 and macOS remain in Preview.

On Windows 11 x64, Studio **1.0.1** uses the **1.0.16.0** MSIX package in the Microsoft Store. The direct MSI installer is still **1.0.15.0** (Studio 1.0.0).

For a Windows installation from the [Microsoft Store](https://apps.microsoft.com/detail/9n3m18z50vm5), use the Store to update. The EXE and MSI instructions below apply to direct downloads. On Linux, select an x64 AppImage or DEB. On macOS, choose the DMG for Apple Silicon or Intel. Check the [iPhone and iPad test status](/docs/foundations/ios-ipados-studio) separately.

## Choose interface languages on Windows

1. In the interactive EXE installer, find a language by name or code. Click it or press Space. Clearing the search shows all selections.
2. Select the language Studio should use at startup from the checked languages. This choice affects the interface. Your manuscript keeps its own language.
3. Start Studio. Silent installs and updates skip the installer page. With an MSI or Store installation, Studio offers setup before sign-in if there is no saved selection. Existing device preferences take precedence.

## Move from an EXE to an MSI

1. Save your open manuscripts to files you can locate again and close Studio.
2. Uninstall the per-user EXE. Leave **Delete the application data** unchecked to keep the profile.
3. Install the machine-wide MSI, then open Studio under the original Windows account. Check the startup language and reopen a saved file.

If the language packs fail to install, check free space and retry with the same selection. Studio saves the new list only when all selected packs are stored.

## Choose an Android channel

Update Studio **1.0.1** on [Google Play](https://play.google.com/store/apps/details?id=org.openmanuscript.studio) if you installed it there. The separate GitHub download is the universal APK for **1.0.0** (7500). Keep using your original installation channel.

To try the file picker, follow [Import a GraphML network on Android](/docs/studio/research-projects#android-graphml). For offline reading and printing, see [Print after a browser restart](/docs/studio/publication-editor#offline-print).
