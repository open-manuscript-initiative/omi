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
      'The signed APK is available with a GitHub account. Google Play manages store updates separately.',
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
      'OJS 3.5.0-4, -5, -6 and -7 have separate acceptance requirements; OMP remains Preview.',
      'Native Linux and macOS are Preview; iOS/iPadOS is Experimental. Mobile publication uses a reading/presentation view.',
      'The standard and large Word import paths preserve supported review comments and their anchors. Unreadable comment parts and unsupported revision snapshots produce warnings.',
      'Press previews and structural checks do not establish full independent PDF/X conformance or printer approval.',
      'OMI specifications retain their own lifecycle; Studio releases do not promote Draft specifications.',
    ],
    next: 'Priorities before stable 1.0',
    priorities: [
      'Check imported review comments, tracked changes, selection and undo with representative editorial manuscripts.',
      'Complete installed desktop, Microsoft Store update and physical mobile-provider checks. Store installations already delegate updates to the Store.',
      'Measure long-document performance on reference devices and verify the supported browser workflows.',
      'Bind the required artifacts, E02 evidence and 15 manual acceptance records to the final commit, then complete strict readiness and the release decision.',
    ],
    verified: 'What has been verified',
    playInternal: 'Google Play internal test',
    releaseFeatures: 'On Android, Studio can use translations installed by Google Play when its own catalog falls back to English.',
    nativeResult: 'Interrupted desktop saves passed on Windows, Linux and macOS. Mobile Save writes a verified new copy through the selected document provider.',
    pkpResult: 'All eight OJS and OMP integration jobs passed for 3.5.0-4, -5, -6 and -7. OMP retains Preview status.',
    readinessResult: 'Release evidence was built. The strict acceptance job was skipped on this run.',
    releaseNotes: 'Release notes',
    standards: 'OMI standards on the path to 1.0',
    standardsState: 'The registry lists 25 active Draft specifications. SPEC-350 now maps test results to versioned requirements. SPEC-360 checks research resource identities and file integrity. Both are at Draft 0.2.0. Stable status requires review under the specification lifecycle.',
    matrix: 'Implementation evidence',
    lifecycle: 'Specification lifecycle',
    registry: 'Specification registry',
    currentRoadmap: 'Current 1.0 roadmap',
    implementationPlan: 'Studio 1.0 implementation plan',
    pkpAcceptance: 'OJS and OMP acceptance criteria',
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
    candidateBuilds: 'Desktop candidate builds on GitHub',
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
      'Az aláírt APK GitHub-bejelentkezéssel tölthető le. Az áruházi frissítéseket a Google Play kezeli.',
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
      'Az OJS 3.5.0-4, -5, -6 és -7 külön elfogadási feltételekkel rendelkezik; az OMP továbbra is Preview.',
      'A natív Linux és macOS Preview, az iOS/iPadOS kísérleti. A mobilos kiadványnézet olvasásra és bemutatásra szolgál.',
      'A normál és a nagy Word-fájlokra szolgáló importáló is megőrzi a támogatott megjegyzéseket és azok szövegbeli helyét. Az olvashatatlan megjegyzésekről és a nem támogatott változtatásokról figyelmeztetést ad.',
      'A nyomdai előnézet és a szerkezeti ellenőrzés nem jelent teljes független PDF/X-megfelelőséget vagy nyomdai átvételt.',
      'Az OMI-specifikációk saját életciklussal rendelkeznek; egy Stúdió-kiadás nem emeli automatikusan magasabb érettségi szintre a Draft modelleket.',
    ],
    next: 'Feladatok a stabil 1.0 előtt',
    priorities: [
      'Szerkesztőségi kéziratokon ellenőrizni az importált megjegyzéseket, a követett változtatásokat, a kijelölést és a visszavonást.',
      'Telepített asztali alkalmazással, Microsoft Store-frissítéssel és fizikai mobileszközön is elvégezni az átvételt. A Store-ból telepített alkalmazás már az áruházra bízza a frissítést.',
      'Referenciakészülékeken megmérni a hosszú kéziratok teljesítményét, és végigjárni a támogatott böngészős munkafolyamatokat.',
      'A végleges forrásváltozathoz rendelni a csomagokat, az E02 ellenőrzés eredményeit és a 15 kézi átvételi igazolást, majd elvégezni a szigorú kiadási ellenőrzést és meghozni a kiadási döntést.',
    ],
    verified: 'Mit igazoltak az ellenőrzések?',
    playInternal: 'Google Play belső teszt',
    releaseFeatures: 'Androidon a Studio a Google Play által telepített fordítást is használhatja, ha egy felirat a saját nyelvi katalógusában csak angolul szerepel.',
    nativeResult: 'A megszakított asztali mentés tesztje Windows, Linux és macOS alatt is sikerült. Mobilon a mentés új példányt ír a kiválasztott tárhelyre, majd ellenőrzi a fájl tartalmát.',
    pkpResult: 'Mind a nyolc integrációs teszt sikerült az OJS és az OMP 3.5.0-4, -5, -6 és -7 verzióival. Az OMP támogatási szintje továbbra is Preview.',
    readinessResult: 'Elkészült a kiadási ellenőrzéshez szükséges jelentés. A szigorú átvételi ellenőrzés ebben a futásban kimaradt.',
    releaseNotes: 'Kiadási jegyzetek',
    standards: 'Az OMI-szabványok útja az 1.0-ig',
    standardsState: 'A nyilvántartás 25 aktív specifikációtervezetet tartalmaz. A SPEC-350 a teszteredményeket verziózott követelményekhez köti, a SPEC-360 a kutatási erőforrások azonosítóját és a fájlok sértetlenségét ellenőrzi. Mindkettő 0.2.0-s tervezet. A stabil minősítéshez a specifikációk saját felülvizsgálati eljárása szükséges.',
    matrix: 'Megvalósítási mátrix',
    lifecycle: 'A specifikációk életciklusa',
    registry: 'Specifikációs nyilvántartás',
    currentRoadmap: 'Aktuális 1.0-s ütemterv',
    implementationPlan: 'A Stúdió 1.0 megvalósítási terve',
    pkpAcceptance: 'Az OJS és az OMP átvételi feltételei',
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
    candidateBuilds: 'A kiadásjelölt asztali telepítői a GitHubon',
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
      'Die signierte APK steht nach Anmeldung bei GitHub zum Download bereit. Google Play verwaltet die Store-Updates separat.',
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
      'OJS 3.5.0-4, -5, -6 und -7 haben getrennte Abnahmeanforderungen; OMP bleibt Preview.',
      'Native Linux- und macOS-Pakete sind Preview; iOS/iPadOS ist Experimental. Die mobile Publikationsansicht dient Lesen und Präsentation.',
      'Der normale Import und der Import großer Word-Dateien erhalten unterstützte Kommentare und ihre Textanker. Bei unlesbaren Kommentaren und nicht unterstützten Änderungsständen erscheint eine Warnung.',
      'Druckvorschau und Strukturprüfung belegen keine vollständige unabhängige PDF/X-Konformität oder Druckereiabnahme.',
      'OMI-Spezifikationen behalten ihren eigenen Lebenszyklus; ein Studio-Release stuft Draft-Spezifikationen nicht automatisch hoch.',
    ],
    next: 'Aufgaben vor der stabilen Version 1.0',
    priorities: [
      'Kommentare, nachverfolgte Änderungen, Auswahl und Rückgängig-Funktion anhand redaktioneller Manuskripte prüfen.',
      'Installierte Desktop-Anwendungen, Updates aus dem Microsoft Store und mobile Speicheranbieter auf echten Geräten abnehmen. Store-Installationen überlassen die Aktualisierung bereits dem Store.',
      'Lange Manuskripte auf Referenzgeräten messen und die unterstützten Browserabläufe prüfen.',
      'Artefakte, E02-Nachweise und 15 manuelle Abnahmebelege an den endgültigen Commit binden, die strikte Prüfung abschließen und über die Freigabe entscheiden.',
    ],
    verified: 'Ergebnisse der Prüfung',
    playInternal: 'Interner Google-Play-Test',
    releaseFeatures: 'Unter Android kann Studio von Google Play installierte Übersetzungen verwenden, wenn der eigene Katalog einen Text nur auf Englisch enthält.',
    nativeResult: 'Die Tests für unterbrochene Speichervorgänge waren unter Windows, Linux und macOS erfolgreich. Mobil wird beim ausgewählten Speicheranbieter eine neue Kopie geschrieben und geprüft.',
    pkpResult: 'Alle acht Integrationstests für OJS und OMP in den Versionen 3.5.0-4, -5, -6 und -7 waren erfolgreich. OMP bleibt in der Vorschau.',
    readinessResult: 'Der Lauf erzeugte die Freigabenachweise. Die strikte Abnahmeprüfung wurde bei diesem Lauf übersprungen.',
    releaseNotes: 'Versionshinweise',
    standards: 'OMI-Spezifikationen auf dem Weg zu 1.0',
    standardsState: 'Das Register führt 25 aktive Entwürfe. SPEC-350 ordnet Testergebnisse versionierten Anforderungen zu. SPEC-360 prüft Ressourcenkennungen und Dateiintegrität in Forschungsprojekten. Beide liegen als Entwurf 0.2.0 vor. Die Einstufung als stabil erfordert die Prüfung nach dem jeweiligen Spezifikationslebenszyklus.',
    matrix: 'Implementierungsnachweise',
    lifecycle: 'Spezifikationslebenszyklus',
    registry: 'Spezifikationsregister',
    currentRoadmap: 'Aktueller Fahrplan für 1.0',
    implementationPlan: 'Implementierungsplan für Studio 1.0',
    pkpAcceptance: 'Abnahmekriterien für OJS und OMP',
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
    candidateBuilds: 'Desktop-Builds des Release Candidate auf GitHub',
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
