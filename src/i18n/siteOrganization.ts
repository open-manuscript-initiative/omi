export const siteOrganization = {
  en: {
    status: 'Current status',
    archive: 'Archive',
    downloads: 'Studio & downloads',
    roadmap: 'Path to 1.0',
    checked: 'Checked',
    summary: 'Studio is a release candidate. Stable 1.0 has not been released.',
    intro:
      'Verified versions and availability, kept separate from historical announcements. Source code, deployed services, build candidates and published installers have their own identities.',
    channels: 'Versions and availability',
    channel: 'Channel',
    version: 'Version',
    detail: 'What is verified',
    source: 'Studio source',
    sourceDetail:
      'Current development source; release-candidate status is not stable-release approval.',
    web: 'Hosted web Studio',
    webDetail:
      'Version and build identity observed in the public application bundle.',
    android: 'Signed Android candidate',
    androidDetail:
      'APK and AAB build succeeded on 6 December. This does not confirm a Google Play rollout. GitHub sign-in is required for build artifacts; the current archive expires on 5 January 2027.',
    desktop: 'Direct desktop downloads',
    desktopDetail:
      'Latest permanent GitHub release. Linux and macOS remain Preview; direct Windows installers are unsigned.',
    store: 'Microsoft Store',
    storeVersion: 'See the Store',
    storeDetail:
      'Distribution is available. The website does not claim that the older confirmed package is the version currently offered.',
    plugins: 'Publishing integrations',
    ojs: 'OJS plugin',
    omp: 'OMP plugin — Preview',
    scope: 'Support and known limits',
    limits: [
      'OJS 3.5.0-4, -5 and -6 have separate acceptance requirements; OMP remains Preview.',
      'Native Linux and macOS are Preview; iOS/iPadOS is Experimental. Mobile publication uses a reading/presentation view.',
      'Large Word imports currently omit Word comments with a warning. Existing-file atomic replacement and Store-aware updates remain work for stable 1.0.',
      'Press previews and structural checks do not establish full independent PDF/X conformance or printer approval.',
      'OMI specifications retain their own lifecycle; Studio releases do not promote Draft specifications.',
    ],
    next: 'Priorities before stable 1.0',
    priorities: [
      'Preserve comments and review information in large Word imports.',
      'Prove interrupted native saves and recovery, and separate Store updates from direct installers.',
      'Keep selection, local undo/redo and saved content intact across workspaces.',
      'Verify the supported Firefox/Edge/Chrome paths and representative long-document/device performance.',
      'Collect the required CI, six OJS/OMP targets, native artifacts and E02 evidence for one final source commit, then complete the 14 acceptance gates.',
    ],
    archiveTitle: 'Project archive',
    archiveIntro:
      'Dated announcements, earlier release notes and superseded status snapshots. These records describe their original date, not the current project state. Existing document addresses remain available.',
    archiveNotice: 'Archived record',
    archiveWarning:
      'This document records an earlier state. Versions, downloads and pending tasks may have changed.',
    updates: 'Development announcements',
    releases: 'Earlier release notes',
    snapshots: 'Superseded status and planning snapshots',
    currentDocs: 'Current documentation',
    preserved: 'Earlier status snapshot',
    capabilities: 'What you can do in Studio',
    capabilitiesIntro:
      'Explore the current guides. Dated development announcements are kept in the archive.',
    guides: [
      [
        'Write and review',
        'Structured manuscripts, rich notes, references and editorial tools.',
        '/docs/foundations/word-like-manuscript-editing',
      ],
      [
        'Prepare a publication',
        'Journal issues and volumes, page styles, frames and reviewed PDF output.',
        '/docs/studio/publication-editor',
      ],
      [
        'Connect publishing workflows',
        'Role-specific OJS/OMP exchange; the native publishing system retains editorial authority.',
        '/docs/integrations/ojs-profile-v1',
      ],
      [
        'Organize research',
        'Portable research projects, family trees and editable networks.',
        '/docs/studio/research-projects',
      ],
    ],
    downloadIntro:
      'Open the hosted Studio or choose a distribution channel. Build candidates, permanent downloads and Store releases are listed separately.',
    buildArchive: 'Signed Android build archive (ZIP)',
    storeButton: 'Find Studio in Microsoft Store',
    desktopTitle: 'Permanent desktop downloads',
    androidTitle: 'Android release candidate',
    docsIntro:
      'Use the guides for current workflows and the status page for release information.',
    support: 'Support OMI',
    free: 'Studio and self-hosting remain free. Institutions can separately commission deployment and operational support.',
  },
  hu: {
    status: 'Aktuális állapot',
    archive: 'Archívum',
    downloads: 'Stúdió és letöltések',
    roadmap: 'Út a stabil 1.0-hoz',
    checked: 'Ellenőrizve',
    summary:
      'A Stúdió kiadásra jelölt állapotú. A stabil 1.0 még nem jelent meg.',
    intro:
      'Ellenőrzött verziók és elérhetőség, a korábbi bejelentésektől elkülönítve. A forráskód, az éles szolgáltatás, a buildjelölt és a kiadott telepítő külön azonosítóval rendelkezik.',
    channels: 'Verziók és elérhetőség',
    channel: 'Csatorna',
    version: 'Verzió',
    detail: 'Mit igazoltunk?',
    source: 'A Stúdió forráskódja',
    sourceDetail:
      'Az aktuális fejlesztési forrás; a kiadásra jelölt állapot nem jelent stabil kiadási jóváhagyást.',
    web: 'Webes Stúdió',
    webDetail:
      'A nyilvános alkalmazáscsomagban ellenőrzött verzió és buildazonosító.',
    android: 'Aláírt Android-jelölt',
    androidDetail:
      'Az APK és az AAB december 6-án sikeresen elkészült. Ez nem igazolja a Google Play közzétételét. A buildcsomaghoz GitHub-bejelentkezés szükséges; a jelenlegi archívum 2027. január 5-én lejár.',
    desktop: 'Közvetlen asztali letöltések',
    desktopDetail:
      'A legutóbbi állandó GitHub-kiadás. A Linux és a macOS Preview; a közvetlen Windows-telepítők nincsenek kódaláírva.',
    store: 'Microsoft Store',
    storeVersion: 'A Store-ban ellenőrizhető',
    storeDetail:
      'Az áruházi terjesztés elérhető. A korábban igazolt csomagverziót nem tüntetjük fel a jelenleg kínált verzióként.',
    plugins: 'Publikációs rendszerkapcsolatok',
    ojs: 'OJS-bővítmény',
    omp: 'OMP-bővítmény — Preview',
    scope: 'Támogatás és ismert korlátok',
    limits: [
      'Az OJS 3.5.0-4, -5 és -6 külön elfogadási feltételekkel rendelkezik; az OMP továbbra is Preview.',
      'A natív Linux és macOS Preview, az iOS/iPadOS kísérleti. A mobilos kiadványnézet olvasásra és bemutatásra szolgál.',
      'A nagy Word-import jelenleg figyelmeztetéssel kihagyja a Word-megjegyzéseket. A meglévő fájl atomi cseréje és a Store-t felismerő frissítés még az 1.0 feladata.',
      'A nyomdai előnézet és a szerkezeti ellenőrzés nem jelent teljes független PDF/X-megfelelőséget vagy nyomdai átvételt.',
      'Az OMI-specifikációk saját életciklussal rendelkeznek; egy Stúdió-kiadás nem emeli automatikusan magasabb érettségi szintre a Draft modelleket.',
    ],
    next: 'Feladatok a stabil 1.0 előtt',
    priorities: [
      'Megjegyzések és lektori adatok megőrzése nagy Word-kéziratok importjánál.',
      'Megszakított natív mentés és helyreállítás igazolása; a Store-frissítés elkülönítése a közvetlen telepítőktől.',
      'A kijelölés, a helyi visszavonás és a mentett tartalom megőrzése a munkaterek közötti váltáskor.',
      'A vállalt Firefox/Edge/Chrome útvonalak, a hosszú dokumentumok és a referenciakészülékek teljesítményének ellenőrzése.',
      'Egyazon végleges forráshoz tartozó CI, hat OJS/OMP-cél, natív csomag és E02-jelentés összegyűjtése, majd a 14 elfogadási kapu lezárása.',
    ],
    archiveTitle: 'Projektarchívum',
    archiveIntro:
      'Dátumhoz kötött fejlesztési hírek, korábbi kiadási jegyzetek és felváltott állapotképek. Ezek az eredeti időpont állapotát rögzítik, nem a projekt jelenlegi helyzetét. A korábbi dokumentumcímek továbbra is elérhetők.',
    archiveNotice: 'Archív bejegyzés',
    archiveWarning:
      'Ez a dokumentum egy korábbi állapotot rögzít. A verziók, letöltések és nyitott feladatok azóta változhattak.',
    updates: 'Fejlesztési bejelentések',
    releases: 'Korábbi kiadási jegyzetek',
    snapshots: 'Korábbi állapotképek és tervek',
    currentDocs: 'Aktuális dokumentáció',
    preserved: 'Korábbi állapotkép',
    capabilities: 'Mire használható a Stúdió?',
    capabilitiesIntro:
      'Az aktuális munkafolyamatokat az útmutatók ismertetik. A dátumhoz kötött fejlesztési bejelentetések az archívumba kerültek.',
    guides: [
      [
        'Írás és szerkesztőségi munka',
        'Strukturált kézirat, formázott jegyzetek, hivatkozások és szerkesztőségi eszközök.',
        '/docs/foundations/word-like-manuscript-editing',
      ],
      [
        'Kiadvány-előkészítés',
        'Folyóiratszámok és kötetek, oldalstílusok, keretek és ellenőrzött PDF-kimenet.',
        '/docs/studio/publication-editor',
      ],
      [
        'Kapcsolat a kiadói rendszerekkel',
        'Szerepkörhöz kötött OJS/OMP-adatcsere; a szerkesztői döntések a natív rendszerben maradnak.',
        '/docs/integrations/ojs-profile-v1',
      ],
      [
        'Kutatás rendszerezése',
        'Hordozható kutatási projektek, családfák és szerkeszthető hálózatok.',
        '/docs/studio/research-projects',
      ],
    ],
    downloadIntro:
      'Nyisd meg a webes Stúdiót, vagy válassz terjesztési csatornát. A buildjelölteket, az állandó letöltéseket és az áruházi kiadásokat külön mutatjuk.',
    buildArchive: 'Aláírt Android-buildcsomag (ZIP)',
    storeButton: 'Stúdió keresése a Microsoft Store-ban',
    desktopTitle: 'Állandó asztali letöltések',
    androidTitle: 'Android kiadásjelölt',
    docsIntro:
      'Az útmutatókban az aktuális munkafolyamatok, az állapotoldalon a kiadási információk találhatók.',
    support: 'Támogasd az OMI-t',
    free: 'A Stúdió és az önálló szervertelepítés ingyenes. Az intézmények külön rendelhetnek telepítést és üzemeltetési támogatást.',
  },
  de: {
    status: 'Aktueller Stand',
    archive: 'Archiv',
    downloads: 'Studio & Downloads',
    roadmap: 'Weg zur stabilen Version 1.0',
    checked: 'Geprüft',
    summary:
      'Studio ist ein Release Candidate. Die stabile Version 1.0 wurde noch nicht veröffentlicht.',
    intro:
      'Geprüfte Versionen und Verfügbarkeit, getrennt von früheren Ankündigungen. Quellcode, laufender Dienst, Build-Kandidaten und veröffentlichte Installationspakete besitzen eigene Identitäten.',
    channels: 'Versionen und Verfügbarkeit',
    channel: 'Kanal',
    version: 'Version',
    detail: 'Geprüfter Nachweis',
    source: 'Studio-Quellcode',
    sourceDetail:
      'Aktueller Entwicklungsstand; ein Release Candidate ist keine stabile Freigabe.',
    web: 'Gehostetes Web-Studio',
    webDetail:
      'Version und Build-Identität wurden im öffentlich ausgelieferten Anwendungspaket geprüft.',
    android: 'Signierter Android-Kandidat',
    androidDetail:
      'APK und AAB wurden am 6. Dezember erfolgreich gebaut. Das bestätigt keine Google-Play-Veröffentlichung. Build-Artefakte erfordern eine GitHub-Anmeldung; das aktuelle Archiv läuft am 5. Januar 2027 ab.',
    desktop: 'Direkte Desktop-Downloads',
    desktopDetail:
      'Letztes dauerhaftes GitHub-Release. Linux und macOS bleiben Preview; direkte Windows-Installer sind nicht codesigniert.',
    store: 'Microsoft Store',
    storeVersion: 'Im Store prüfen',
    storeDetail:
      'Die Store-Verteilung ist verfügbar. Die ältere bestätigte Paketversion wird nicht als derzeit angeboten dargestellt.',
    plugins: 'Publikationsintegrationen',
    ojs: 'OJS-Plugin',
    omp: 'OMP-Plugin — Preview',
    scope: 'Unterstützung und bekannte Grenzen',
    limits: [
      'OJS 3.5.0-4, -5 und -6 haben getrennte Abnahmeanforderungen; OMP bleibt Preview.',
      'Native Linux- und macOS-Pakete sind Preview; iOS/iPadOS ist Experimental. Die mobile Publikationsansicht dient Lesen und Präsentation.',
      'Der Import großer Word-Dokumente lässt Word-Kommentare mit einer Warnung aus. Atomarer Ersatz bestehender Dateien und Store-spezifische Updates bleiben Aufgaben für 1.0.',
      'Druckvorschau und Strukturprüfung belegen keine vollständige unabhängige PDF/X-Konformität oder Druckereiabnahme.',
      'OMI-Spezifikationen behalten ihren eigenen Lebenszyklus; ein Studio-Release stuft Draft-Spezifikationen nicht automatisch hoch.',
    ],
    next: 'Aufgaben vor der stabilen Version 1.0',
    priorities: [
      'Kommentare und Begutachtungsinformationen in großen Word-Importen erhalten.',
      'Unterbrochene native Speicherung und Wiederherstellung nachweisen; Store-Updates von direkten Installern trennen.',
      'Auswahl, lokales Undo/Redo und gespeicherten Inhalt beim Arbeitsbereichwechsel erhalten.',
      'Unterstützte Firefox-/Edge-/Chrome-Pfade und repräsentative Langdokument-/Geräteleistung prüfen.',
      'CI, sechs OJS/OMP-Ziele, native Pakete und E02-Nachweise für denselben finalen Commit sammeln und die 14 Abnahmekriterien abschließen.',
    ],
    archiveTitle: 'Projektarchiv',
    archiveIntro:
      'Datierte Ankündigungen, frühere Release-Notizen und abgelöste Statusberichte. Diese Dokumente beschreiben ihren ursprünglichen Zeitpunkt, nicht den aktuellen Projektstand. Bestehende Dokumentadressen bleiben erreichbar.',
    archiveNotice: 'Archivierter Eintrag',
    archiveWarning:
      'Dieses Dokument beschreibt einen früheren Stand. Versionen, Downloads und offene Aufgaben können sich geändert haben.',
    updates: 'Entwicklungsankündigungen',
    releases: 'Frühere Release-Notizen',
    snapshots: 'Frühere Statusberichte und Pläne',
    currentDocs: 'Aktuelle Dokumentation',
    preserved: 'Früherer Statusbericht',
    capabilities: 'Was Studio bietet',
    capabilitiesIntro:
      'Die aktuellen Anleitungen beschreiben die Arbeitsabläufe. Datierte Entwicklungsankündigungen stehen im Archiv.',
    guides: [
      [
        'Schreiben und Begutachten',
        'Strukturierte Manuskripte, formatierte Anmerkungen, Literatur und Redaktion.',
        '/docs/foundations/word-like-manuscript-editing',
      ],
      [
        'Publikationen vorbereiten',
        'Zeitschriftenhefte und Bände, Seitenstile, Rahmen und geprüfte PDF-Ausgabe.',
        '/docs/studio/publication-editor',
      ],
      [
        'Publikationssysteme verbinden',
        'Rollengebundener OJS-/OMP-Austausch; redaktionelle Hoheit bleibt beim nativen System.',
        '/docs/integrations/ojs-profile-v1',
      ],
      [
        'Forschung organisieren',
        'Portable Forschungsprojekte, Stammbäume und bearbeitbare Netzwerke.',
        '/docs/studio/research-projects',
      ],
    ],
    downloadIntro:
      'Gehostetes Studio öffnen oder einen Vertriebskanal wählen. Build-Kandidaten, dauerhafte Downloads und Store-Releases werden getrennt ausgewiesen.',
    buildArchive: 'Signiertes Android-Buildarchiv (ZIP)',
    storeButton: 'Studio im Microsoft Store suchen',
    desktopTitle: 'Dauerhafte Desktop-Downloads',
    androidTitle: 'Android-Release-Candidate',
    docsIntro:
      'Aktuelle Arbeitsabläufe stehen in den Anleitungen, Release-Informationen auf der Statusseite.',
    support: 'OMI unterstützen',
    free: 'Studio und Eigeninstallation bleiben kostenlos. Einrichtungen können Installation und Betriebsbetreuung gesondert beauftragen.',
  },
} as const;

export function getSiteOrganization(locale: string) {
  return (
    siteOrganization[locale as keyof typeof siteOrganization] ??
    siteOrganization.en
  );
}
