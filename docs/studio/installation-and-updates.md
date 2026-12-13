---
title: Installing and updating Studio
sidebar_label: Installation and updates
description: Choose a Studio download, set the interface language and move from the Windows EXE to the MSI while keeping your profile.
---

# Installing and updating Studio

Open [Studio downloads](/studio) and check the [version for your platform](/status). The web app opens in a browser. The desktop buttons offer the latest permanent release. To try the release candidate, follow the separate build link, sign in to GitHub and download the archive for your system before it expires.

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

For a Play installation, check for updates in Google Play with the account enrolled in the relevant track. An internal test build is available only to invited testers. The signed APK on GitHub is a separate, time-limited download. Check the version code on the status page before comparing two installations.

To try the file picker, follow [Import a GraphML network on Android](/docs/studio/research-projects#android-graphml). For offline reading and printing, see [Print after a browser restart](/docs/studio/publication-editor#offline-print).
