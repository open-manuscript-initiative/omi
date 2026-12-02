import React from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';

import {getPublicPageCopy} from '../i18n/publicPages';
import {STUDIO_PUBLISHED_VERSION, STUDIO_SOURCE_VERSION, STUDIO_PUBLISHED_RELEASE_NOTES, STUDIO_SOURCE_RELEASE_NOTES, STUDIO_PUBLISHED_DOWNLOAD_BASE, STUDIO_WEB_VERSION, STUDIO_ANDROID_VERSION, STUDIO_ANDROID_RC_DOWNLOAD_URL, STUDIO_WINDOWS_STORE_VERSION, STUDIO_WINDOWS_STORE_SEARCH_URL} from '../studioReleaseVersions';
import StudioReleaseStatus from '../components/StudioReleaseStatus';
import RecentStudioDevelopments from '../components/RecentStudioDevelopments';
import PkpSupportStatus from '../components/PkpSupportStatus';
import styles from './studio.module.css';

const RELEASE_BASE = STUDIO_PUBLISHED_DOWNLOAD_BASE;
const SERVER_API_PACKAGE_URL = 'https://github.com/open-manuscript-initiative/open-manuscript-studio/pkgs/container/open-manuscript-studio-api';
const SERVER_WEB_PACKAGE_URL = 'https://github.com/open-manuscript-initiative/open-manuscript-studio/pkgs/container/open-manuscript-studio-web';
const SERVER_DEPLOYMENT_URL = 'https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/main/deployment';
const downloads = {
  windowsExe: `${RELEASE_BASE}/Open-Manuscript-Studio-Windows-x64-Setup.exe`,
  windowsMsi: `${RELEASE_BASE}/Open-Manuscript-Studio-Windows-x64.msi`,
  macArm: `${RELEASE_BASE}/Open-Manuscript-Studio-macOS-Apple-Silicon.dmg`,
  macIntel: `${RELEASE_BASE}/Open-Manuscript-Studio-macOS-Intel.dmg`,
  linuxAppImage: `${RELEASE_BASE}/Open-Manuscript-Studio-Linux-x64.AppImage`,
  linuxDeb: `${RELEASE_BASE}/Open-Manuscript-Studio-Linux-x64.deb`,
  android: `${RELEASE_BASE}/Open-Manuscript-Studio-Android-universal.apk`,
};

const CAPABILITY_DOC_TARGETS: Record<number, string> = {
  0: '/docs/specifications/document-model',
  3: '/docs/specifications/review-model',
  4: '/docs/integrations/ojs-profile-v1',
  5: '/docs/specifications/reference-library-registry',
  6: '/docs/foundations/publication-styles-and-publisher-profiles',
  11: '/docs/foundations/studio-live-collaboration',
};

const CURRENT_UPDATE = {
  en: {
    title: "Open Manuscript Studio — Web and Android RC",
    lead: "Studio RC7 source preparation includes merged #1148/#1149: verified native saves, recovery checkpoints, safe new copies and bounded UTF-8 verification. Last verified web RC6 and direct Android APK RC2 remain separate from public desktop and Store channels. RC7 deployment and publication acceptance are pending.",
    items: [
      ['Native dependency security updates', 'Packages rustls-webpki 0.103.16 and Tokio 1.53.3 with regression gates for the affected versions. The wasm32-only root-certificate dependency is also updated.'],
      ['Reliable macOS DMG packaging', 'Transient hdiutil resource contention retries only installer packaging, without repeating application compilation.'],
      ['Responsive long-document print layout', 'Pagination measures manuscript blocks and footnotes in short, cancellable animation-frame chunks, keeping the live publication editor responsive during long documents.'],
      ['Scholarly Studio, separate Office service', 'The embedded EuroOffice editor and its Studio API coupling were removed from the source on 23 November 2026. Studio keeps native DOCX import/export; no new signed release is implied.'],
      ['Explicit Office document exchange', 'EuroOffice is independently deployed and updated. For general Office editing, use the separate service; bring DOCX content into Studio through explicit import. No embedded Office session remains.'],
      ['Transkribus recognition and model picker', 'Browse public models by name, language or creator. Recognize a single page image after explicit credit consent, then review the text and source rights before insertion. Unknown paid requests are not resubmitted automatically.'],
      ['ODT interchange — Preview', 'Import and export supported text, tables, notes and images with archive validation and explicit warnings for source relationships that ODT cannot retain. Keep OMI for the complete source graph and history.'],
      ['Translations and compact settings', 'PO-backed labels and production research-module loading are updated. Desktop settings and language choices use compact wrapping layouts.'],
      ['Semantic source attribution', 'Imported visual objects can link to their bibliographic source record with the portable `prov:wasDerivedFrom` relation. The assertion records whether the source was machine-inferred, declared by the author or confirmed by the author. This relation remains separate from citation rendering and technical import provenance.'],
      ['Live collaboration and accepted invitations', 'Invite a Studio author to a manuscript. The invitation appears in their Studio inbox, and access starts only after they accept. Collaborators edit together in real time and see names and distinct colors beside live cursors and selections.'],
      ['InDesign-compatible paragraph and publication styling', 'The live publication editor now exposes an InDesign-inspired paragraph-style system with inheritance-aware controls and live rendering, while keeping manuscript semantics separate from reusable publication presentation.'],
      ['Section ruler, tab stops and columns', 'Authors can apply ruler-driven tabs and multi-column layout to a selected manuscript section, together with text-to-table conversion and compact value controls suited to publishing work.'],
      ['Studio-native editorial workflow', 'DNS-verified journals and presses that do not use OJS or OMP can run submission, double-anonymous review, author revision, editorial acceptance and publication in Studio. Acceptance is bound to the exact committed revision and remains separate from publication.'],
      ['Personal reference library and document bibliography', 'Authors can save curated bibliographic records to an account-level personal library, reuse them across manuscripts and choose which uncited works appear in each document bibliography. Cited works remain included automatically.'],
      ['HTML5 and print-layout zoom', 'The Word-style document zoom now works consistently in the HTML5 visual publication editor and the paged print-layout view.'],
      ['Direct OJS/OMP author submission', 'From Publication, an eligible standalone study can be prepared and submitted directly to a configured OJS or OMP installation. Studio transfers manuscript metadata and files, preserves draft/retry state, validates the target workflow, and uses the author’s publishing-system API credentials.'],
      ['PKP-compatible scholarly metadata', 'Submission metadata now covers structured contributor identity, separate given/family names, affiliations, ORCID-compatible fields and conflict-of-interest declarations for OJS/OMP exchange without collapsing publication-specific name formatting.'],
      ['Reference-manager interoperability', 'RIS, BibTeX and CSL JSON interchange, bulk import, deduplication and linked-record refresh are available through the reference-management layer, with Mendeley OAuth integration for connected libraries.'],
      ['Reusable personal reference library', 'Authors can save curated bibliographic records to an account-level library, reuse them across manuscripts, and choose which uncited works appear in each document bibliography. Cited works remain included automatically, and copied records remain portable inside the manuscript.'],
      ['Studio-native editorial workflow', 'DNS-verified journals and presses without OJS/OMP can run submission, reviewer assignment, peer review, author revision, editorial acceptance and verified publication directly in Studio. OJS/OMP remain authoritative when configured.'],
      ['InDesign-compatible layout controls', 'The live publication editor now includes InDesign-compatible paragraph styles, section-level rulers, tab stops, columns, text-to-table conversion and live rendering, while manuscript semantics remain separate from presentation.'],
      ['Adaptive form layout', 'Short numeric and fixed-length fields size to their expected content instead of stretching across the full form, improving responsive density on desktop and mobile.'],
      ['Native OMP 3.5 client', 'Studio discovers OMP capabilities, imports authorized source content and can return author revisions, assignment-scoped reviewer attachments, review-form responses and supported native review results while OMP remains authoritative for review completion and editorial decisions.'],
      ['Release integrity and update flow', 'Desktop, mobile and review surfaces can notify users about newer Studio releases. The release pipeline binds a release tag to the exact build commit and never replaces assets of an already published release.'],
      ['One-step responsive navigation', 'Studio navigation opens directly without an intermediate second-level menu. Desktop and mobile use the same responsive navigation model with a same-position close control.'],
      ['Printed and interactive PDF export', 'Publication export distinguishes print/archive PDF from interactive PDF. Print output removes active links, while interactive output preserves usable internal and external links; typeset publication and neutral editorial content modes remain separate.'],
      ['Desktop manuscript workspace', 'Browser-style document tabs, full-window Studio/Account surfaces and a toggleable Word-like document outline support long-form desktop work without changing the mobile structure workflow.'],
      ['Large DOCX and rich-text usability', 'Large Word imports use deferred editor mounting and open directly as OMI manuscripts. Imported standalone DOCX studies are explicitly recognized as studies for direct publishing rather than being mistaken for volumes.'],
      ['Dynamic indexes', 'Word XE markers are imported as semantic index targets instead of page-number text. Studio can present each name once with clickable links to real occurrences, while DOCX export writes XE and INDEX fields so final page numbers are generated from the exported layout.'],
      ['Search, replace and block structure', 'Document search exposes search-and-replace directly and highlights matches. The current paragraph or selected blocks can be transformed between normal paragraphs, headings, block quotes, bullet lists, numbered lists and code blocks.'],
      ['Proofreading, translation and agents', 'Local spellcheck follows manuscript language. Optional grammar/style services, DeepL execution, provider-neutral AI agents and integration audit records operate through explicit, scoped external-service flows.'],
      ['Cross-device account security', 'Password recovery uses single-use expiring reset tokens and revokes prior sessions after password change. Connected sign-in methods can be managed from the account panel without conflating account identity with manuscript permissions.'],
      ['Federated sign-in', 'Google, Microsoft and configurable institutional OpenID Connect providers use Authorization Code + PKCE, state/nonce checks and issuer/audience validation. Existing accounts require explicit identity linking rather than e-mail auto-linking.'],
      ['Device-aware storage', 'Installed clients distinguish trusted personal devices from shared/foreign devices. Own devices can use native local/system storage; shared devices prefer profile cloud connections and do not retain local working paths.'],
      ['Android-native file workflow', 'Android uses the system Documents / Storage Access Framework picker for opening, saving, Save As and portable OMI backup/export destinations instead of broad shared-storage permissions.'],
      ['Android RC and Google Play distribution', 'The signed direct-install Android APK is 1.0.0-rc.2. Google Play remains a separate distribution channel with its own build and update process.'],
      ['iOS and iPadOS native target', 'The shared Tauri client generates and compiles as an Apple Silicon iPhone/iPad simulator app. Files/UIDocumentPicker storage, mobile export delivery and native authentication handoff are implemented; TestFlight/App Store distribution still requires Apple Developer signing, provisioning and Universal Link association.'],
      ['Institutional and central administration', 'Personal and institutional profiles are separated. Institution MEMBER/ADMIN/OWNER roles, administrator sign-in, OMI central administration, scoped institution Admin API credentials and append-only admin audit events are implemented without granting manuscript access.'],
      ['Verified scholarly identity', 'ORCID linking is integrated with cryptographic author signing: immutable committed revisions can be bound to verified ORCID identity and portable WebAuthn/issuer verification evidence.'],
      ['Publishing-system workflows', 'OJS and OMP 3.5 author, editor and double-anonymous reviewer workflows are operational when configured. Native end-to-end tests verify assignment-scoped files, review forms, corrections, separated feedback and signed writeback, while the standalone author flow now also supports direct submission from Studio.'],
    ],
    nativeAppsTitle: 'Native applications and platform builds',
    windowsStoreDescription: 'Microsoft Store MSIX (x64, Windows 10 build 19041+); distinct from direct EXE/MSI installers.',
    windowsStoreAction: 'Search Microsoft Store',
    windowsStoreHint: 'Opens a Store search, not a verified product-specific URL.',
    directWindowsTitle: 'Direct EXE/MSI installers',
    directWindowsNotice: 'Separate 0.3.0-beta.13 installers; not Microsoft Store signed.',
    nativeAppsDescription: "Studio RC7 source preparation includes merged #1148/#1149: verified native saves, recovery checkpoints, safe new copies and bounded UTF-8 verification. Last verified web RC6 and direct Android APK RC2 remain separate from public desktop and Store channels. RC7 deployment and publication acceptance are pending.",
    androidPlayDescription: "The Android RC is distributed directly as an APK package. The Google Play testing channel is separate; its installation link does not identify an RC build.",
    androidPlayAction: "Join the Android closed test",
    iosTitle: 'iOS / iPadOS',
    iosDescription: 'Validated native iPhone/iPad simulator target using the same Studio core. Public TestFlight/App Store installation is not yet available because Apple signing/provisioning and the final Universal Link association are still required.',
    iosAction: 'iOS/iPadOS implementation details',
    serverDeploymentTitle: 'Self-hosted server deployment',
    serverDeploymentDescription: 'Run the prebuilt Studio API and web images with Docker Compose on Linux. Windows Server can run the same Linux containers in an Ubuntu Server VM on Hyper-V. No source checkout or local image build is required. The public images can be pulled without a GitHub account. Images are available for linux/amd64 and linux/arm64.',
    serverApiImage: 'API image on GitHub Packages',
    serverWebImage: 'Web image on GitHub Packages',
    serverPullCommands: 'Pull the images with Docker:',
    serverDeploymentFiles: 'Docker Compose deployment files',
    serverGuideEn: 'Administrator guide (English)',
    serverGuideHu: 'Administrator guide (Hungarian)',
    releaseNotes: 'Release notes',
    androidRcAction: "Download Android RC (ZIP)",
    betaTitle: "Desktop packages",
    buildTitle: "Web and Android RC", buildDescription: "Studio RC7 source preparation includes merged #1148/#1149: verified native saves, recovery checkpoints, safe new copies and bounded UTF-8 verification. Last verified web RC6 and direct Android APK RC2 remain separate from public desktop and Store channels. RC7 deployment and publication acceptance are pending.", buildNotes: "RC7 changes, evidence and support scope",
    betaText: "Studio RC7 source preparation includes merged #1148/#1149: verified native saves, recovery checkpoints, safe new copies and bounded UTF-8 verification. Last verified web RC6 and direct Android APK RC2 remain separate from public desktop and Store channels. RC7 deployment and publication acceptance are pending.",
    maturity: "Web and Android APK are RC. Linux native and macOS remain Preview; iOS/iPadOS is Experimental. Specification maturity is unchanged.",
  },
  hu: {
    title: "Open Manuscript Studio – webes és Android RC",
    lead: "Az RC7 forrásverzió előkészítése a beolvadt #1148/#1149 fejlesztéseket tartalmazza: ellenőrzött mentés, helyreállítási ellenőrzőpont, biztonságos új példány és takarékos UTF-8-ellenőrzés. Az utoljára igazolt webes RC6 és közvetlen Android RC2 külön csatorna az asztali és áruházi kiadásoktól. Az RC7 telepítése és kiadási elfogadása még hátravan.",
    items: [
      ['Natív függőségek biztonsági frissítése', 'A rustls-webpki 0.103.16 és a Tokio 1.53.3 javításait a sérülékeny verziók visszakerülését tiltó tesztek kísérik. A csak wasm32-célon használt gyökértanúsítvány-csomag is frissül.'],
      ['Megbízhatóbb macOS DMG-csomagolás', 'Átmeneti hdiutil-erőforrásfoglaltságnál csak a telepítőcsomag készítése ismétlődik, az alkalmazás újrafordítása nélkül.'],
      ['Reszponzív tördelés hosszú dokumentumokhoz', 'A lapozás rövid, megszakítható képkockánkénti lépésekben méri a kéziratblokkokat és lábjegyzeteket, így a hosszú dokumentumok tördelése közben is használható marad az élő kiadványszerkesztő.'],
      ['Tudományos Stúdió, önálló Office', '2026. november 23-án kikerült a beágyazott EuroOffice és annak API-kapcsolata a forráskódból. A natív DOCX-import és -export megmarad; új aláírt kiadás ettől még nem keletkezett.'],
      ['Tudatos Office-dokumentumcsere', 'Az EuroOffice külön üzemeltethető és frissíthető. Általános irodai szerkesztéshez a külső szolgáltatást kell használni; a DOCX a Stúdió saját importján át vehető át. Beágyazott Office-munkamenet nincs.'],
      ['Transkribus-felismerés és modellválasztó', 'A nyilvános modellek név, nyelv vagy készítő szerint kereshetők. Egy oldalkép felismerése kifejezett kreditjóváhagyás után indul; a szöveg és a forrásjogok beszúrás előtt ellenőrizhetők. Bizonytalan kimenetelű fizetős kérés nem indul újra automatikusan.'],
      ['ODT-adatcsere — előzetes funkció', 'A támogatott szövegek, táblázatok, jegyzetek és képek importja/exportja archívumellenőrzéssel és az elvesző forráskapcsolatok jelzésével működik. A teljes forrásgráf és előzmény megőrzéséhez az OMI-fájlt tartsa meg.'],
      ['Fordítások és tömörebb beállítások', 'Frissültek a PO-alapú feliratok és a kutatási modulok éles fordításbetöltése. Az asztali beállítások és nyelvválasztók kompakt, több sorba tördelődő elrendezést kapnak.'],
      ['Szemantikus forráskapcsolat', 'Az importált vizuális objektumok hordozható `prov:wasDerivedFrom` kapcsolattal hivatkozhatnak a forrásuk bibliográfiai rekordjára. A kapcsolat jelzi, hogy a forrást a rendszer következtette ki, a szerző adta meg vagy a szerző erősítette meg. Ez külön marad a hivatkozás megjelenítésétől és az import technikai eredetadataitól.'],
      ['Élő együttműködés és elfogadott meghívások', 'Hívjon meg egy Studio-szerzőt a kézirathoz. A meghívás a Studio bejövő meghívásai között jelenik meg; hozzáférés csak elfogadás után jár. A szerzők valós időben együtt szerkeszthetnek, és névvel, külön színnel látják egymás élő kurzorát és kijelölését.'],
      ['InDesign-kompatibilis bekezdés- és kiadványstílusok', 'Az élő kiadványszerkesztő InDesign-mintájú bekezdésstílus-rendszert kapott örökléssel, részletes vezérlőkkel és élő megjelenítéssel, miközben a kézirat szemantikája külön marad a kiadványmegjelenítéstől.'],
      ['Szakaszvonalzó, tabulátorok és hasábok', 'A szerző egy kijelölt kéziratszakaszra vonalzóval kezelhető tabulátorokat és többhasábos elrendezést alkalmazhat; a rendszer szöveg–táblázat átalakítást és kompakt értékmezőket is biztosít.'],
      ['Studio-native szerkesztőségi munkafolyamat', 'Az OJS-t vagy OMP-t nem használó, DNS-sel hitelesített folyóiratok és kiadók a Studio rendszerében kezelhetik a beküldést, kettős vak lektorálást, szerzői javítást, szerkesztői elfogadást és publikálást. Az elfogadás az adott rögzített revízióhoz kötődik és külön lépés a publikálástól.'],
      ['Személyes hivatkozástár és dokumentumbibliográfia', 'A szerző fiókszintű saját hivatkozástárba mentheti a bibliográfiai rekordokat, több kéziratban újra felhasználhatja őket, és dokumentumonként kiválaszthatja az idézetlenül is megjelenítendő műveket. A ténylegesen idézett művek automatikusan bekerülnek.'],
      ['HTML5- és nyomtatási nagyítás', 'A Word-szerű dokumentumnagyítás most az élő kiadványszerkesztő HTML5 vizuális módjában és a lapozott nyomtatási elrendezésben is egységesen működik.'],
      ['Közvetlen szerzői beküldés OJS/OMP-be', 'A Publikáció menüből egy beküldhető önálló tanulmány közvetlenül előkészíthető és beküldhető egy konfigurált OJS- vagy OMP-rendszerbe. A Studio átadja a kézirat metaadatait és fájljait, megőrzi a piszkozat/újrapróbálkozás állapotát, ellenőrzi a célrendszer munkafolyamatát, és a szerző publikációs rendszerhez tartozó API-hitelesítését használja.'],
      ['PKP-kompatibilis tudományos metaadatok', 'A beküldési metaadatok strukturált közreműködői identitást, külön család- és keresztnevet, affiliációkat, ORCID-kompatibilis mezőket és összeférhetetlenségi nyilatkozatot kezelnek az OJS/OMP adatcseréhez, a publikációs névformázás feláldozása nélkül.'],
      ['Referenciakezelő-interoperabilitás', 'A referenciakezelő réteg RIS, BibTeX és CSL JSON adatcserét, tömeges importot, deduplikációt és kapcsolt rekordfrissítést támogat; a Mendeley-könyvtárakhoz OAuth-integráció is elérhető.'],
      ['Személyes hivatkozástár', 'A szerző a gondozott bibliográfiai tételeket a fiókjához mentheti, több kéziratban újra felhasználhatja, és dokumentumonként kiválaszthatja az idézetlen, de a bibliográfiában megjelenő műveket. Az idézett tételek automatikusan bent maradnak, az átvett rekordok pedig a kézirat részeként hordozhatók.'],
      ['Studio-natív szerkesztőségi munkafolyamat', 'A DNS-hitelesített, OJS/OMP nélküli folyóiratok és kiadók a beküldést, lektorkijelölést, lektorálást, szerzői javítást, szerkesztői elfogadást és hitelesített publikálást közvetlenül a Studióban kezelhetik. OJS/OMP használatakor továbbra is azok a mérvadók.'],
      ['InDesign-kompatibilis tördelési vezérlők', 'Az élő kiadványszerkesztő InDesign-kompatibilis bekezdésstílusokat, szakaszszintű vonalzót, tabulátorokat, hasábokat, szöveg–táblázat átalakítást és élő megjelenítést kapott, a kézirat szemantikájától elkülönítve.'],
      ['Rugalmas űrlapelrendezés', 'A rövid számos és fix hosszúságú mezők a várható tartalomhoz igazodnak, nem foglalnak automatikusan teljes sorszélességet, így asztali és mobil nézetben is sűrűbb, rugalmasabb az elrendezés.'],
      ['Natív OMP 3.5 kliens', 'A Studio felderíti az OMP képességeit, importálja az engedélyezett forrástartalmat, és vissza tudja küldeni a szerzői javításokat, hozzárendeléshez kötött lektori mellékleteket, lektori űrlapválaszokat és a támogatott natív lektori eredményeket, miközben a lektorálás lezárása és a szerkesztői döntés továbbra is az OMP hatásköre.'],
      ['Kiadási integritás és frissítés', 'Az asztali, mobil és lektori felületek értesíthetnek az új Studio-kiadásokról. A release-folyamat a taget pontosan a build commitjához köti, és egy már publikált kiadás assetjeit később nem cseréli le.'],
      ['Egylépcsős reszponzív navigáció', 'A Studio navigációja köztes második menü nélkül, azonnal megnyílik. Az asztali és mobil felület közös reszponzív modellt használ, azonos helyen elérhető bezáró vezérlővel.'],
      ['Nyomtatott és interaktív PDF-export', 'A kiadványexport külön kezeli a nyomtatási/archiválási és az interaktív PDF-et. A nyomtatott változat eltávolítja az aktív linkeket, az interaktív megtartja a használható belső és külső kapcsolatokat; a tördelt kiadvány és a semleges szerkesztőségi tartalom mód továbbra is külön választható.'],
      ['Asztali kézirat-munkatér', 'Böngészőszerű dokumentumfülek, teljes ablakos Studio/Fiók felületek és kapcsolható, Word-szerű dokumentumvázlat segíti a hosszabb asztali munkát; mobilon megmarad a külön dokumentumszerkezeti nézet.'],
      ['Nagy DOCX és rich-text használhatóság', 'A nagy Word-importok késleltetett szerkesztőbetöltést használnak és közvetlenül OMI-kéziratként nyílnak meg. Az importált önálló DOCX-tanulmányokat a Studio explicit tanulmányként ismeri fel a közvetlen publikáláshoz, nem kötetként.'],
      ['Dinamikus mutatók', 'A Word XE jelölései szemantikus mutatókapcsolatként importálódnak, nem oldalszám-szövegként. A Studio a neveket egyszer jelenítheti meg, a valós előfordulásokhoz kattintható kapcsolatokkal; DOCX exportkor XE és INDEX mezők készülnek, így a végleges oldalszámokat az exportált tördelés állítja elő.'],
      ['Keresés, csere és blokkszerkezet', 'A dokumentumkeresőben közvetlenül elérhető a keresés és csere, a találatok pedig kiemelést kapnak. Az aktuális bekezdés vagy kijelölt blokkok sima bekezdéssé, címsorrá, idézetté, felsorolássá, számozott listává vagy kódblokkká alakíthatók.'],
      ['Nyelvi ellenőrzés, fordítás és ügynökök', 'A helyi helyesírás-ellenőrzés követi a kézirat nyelvét. A bekapcsolható nyelvhelyességi/stílusellenőrzés, a DeepL-fordítás, a szolgáltatófüggetlen AI-ügynökök és az integrációs audit explicit, scope-olt külső szolgáltatási folyamatokon keresztül működnek.'],
      ['Eszközök között használható biztonságos fiók', 'A jelszó-visszaállítás egyszer használható, lejáró tokeneket használ, a sikeres jelszócsere pedig megszünteti a korábbi munkameneteket. A kapcsolt bejelentkezési módok a Fiókban kezelhetők a kéziratjogosultságoktól elkülönítve.'],
      ['Federált bejelentkezés', 'Google, Microsoft és konfigurálható intézményi OpenID Connect szolgáltatók Authorization Code + PKCE, state/nonce és issuer/audience ellenőrzést használnak. Meglévő fiókhoz külső identitás csak kifejezett összekapcsolással rendelhető.'],
      ['Eszköztudatos tárhelykezelés', 'A telepített kliensek megkülönböztetik a saját és a megosztott/idegen eszközt. Saját eszközön használható a natív helyi vagy rendszerszintű tárhely; megosztott eszközön a profilhoz kötött felhőkapcsolat az elsődleges, és a helyi munkafájl útvonala nem marad meg.'],
      ['Android natív fájlmunkafolyamat', 'Androidon a rendszer Dokumentumok / Storage Access Framework választója kezeli a megnyitást, mentést, más helyre mentést és az OMI biztonsági mentések/exportok célját, általános tárhely-hozzáférés nélkül.'],
      ['Android RC és Google Play terjesztés', 'Az aláírt, közvetlenül telepíthető Android APK már 1.0.0-rc.2. A Google Play külön terjesztési csatorna, saját build- és frissítési folyamattal.'],
      ['iOS és iPadOS natív célverzió', 'A közös Tauri kliens már Apple Silicon iPhone/iPad szimulátoros alkalmazásként is generálható és sikeresen fordul. Elkészült a Files/UIDocumentPicker tárhelykezelés, a mobil export és a natív hitelesítési visszatérés; a TestFlight/App Store terjesztéshez még Apple Developer aláírás, provisioning és Universal Link társítás szükséges.'],
      ['Intézményi és központi adminisztráció', 'A személyes és intézményi profilok különváltak. Elkészült az intézményi MEMBER/ADMIN/OWNER modell, az adminisztrátori belépés, az OMI központi adminisztráció, a scope-olt intézményi Admin API és az adminisztrációs auditnapló — kéziratokhoz való automatikus hozzáférés nélkül.'],
      ['Hitelesített tudományos identitás', 'Az ORCID-kapcsolás bekerült a kriptográfiai szerzői aláírásba: változtathatatlan, szerveren rögzített revízió köthető ellenőrzött ORCID-identitáshoz és hordozható WebAuthn/issuer ellenőrzési bizonyítékhoz.'],
      ['Publikációs rendszerkapcsolatok', 'A konfigurált OJS és OMP 3.5 szerzői, szerkesztői és kettős vak lektori munkafolyamatok működnek. Natív végponttól végpontig tartó tesztek ellenőrzik a hozzárendelt fájlokat, lektori űrlapokat, javításokat, elkülönített visszajelzéseket és az aláírt visszaírást; az önálló szerzői folyamat pedig már közvetlen Studio-beküldést is támogat.'],
    ],
    nativeAppsTitle: 'Natív alkalmazások és platformbuildek',
    windowsStoreDescription: 'Microsoft Store-os MSIX (x64, Windows 10 19041-es buildtől); nem azonos a közvetlen EXE/MSI-telepítőkkel.',
    windowsStoreAction: 'Keresés a Microsoft Store-ban',
    windowsStoreHint: 'A Store keresője nyílik meg, nem közvetlen, ellenőrzött terméklink.',
    directWindowsTitle: 'Közvetlen EXE/MSI-telepítők',
    directWindowsNotice: 'Különálló 0.3.0-beta.13 verziójú, nem Microsoft Store-aláírású telepítők.',
    nativeAppsDescription: "Az RC7 forrásverzió előkészítése a beolvadt #1148/#1149 fejlesztéseket tartalmazza: ellenőrzött mentés, helyreállítási ellenőrzőpont, biztonságos új példány és takarékos UTF-8-ellenőrzés. Az utoljára igazolt webes RC6 és közvetlen Android RC2 külön csatorna az asztali és áruházi kiadásoktól. Az RC7 telepítése és kiadási elfogadása még hátravan.",
    androidPlayDescription: "Az Android RC közvetlen APK-csomagból telepíthető. A Google Play tesztelési csatornája külön útvonal; az ottani telepítési link önmagában nem azonosít RC-buildet.",
    androidPlayAction: "Feliratkozás az Android zárt tesztelésére",
    iosTitle: 'iOS / iPadOS',
    iosDescription: 'Validált natív iPhone/iPad szimulátoros célverzió ugyanazzal a Studio-maggal. Nyilvános TestFlight/App Store telepítés még nincs, mert ehhez Apple aláírás/provisioning és a végleges Universal Link társítás szükséges.',
    iosAction: 'iOS/iPadOS megvalósítás részletei',
    serverDeploymentTitle: 'Saját szerveres telepítés',
    serverDeploymentDescription: 'Futtassa az előre elkészített Studio API- és webes image-eket Docker Compose-zal Linuxon. Windows Serveren ugyanez a Linuxos csomag Ubuntu Server virtuális gépben, Hyper-V alatt futtatható. A szerveren nem kell forráskódot letölteni vagy image-et építeni. A nyilvános image-ek GitHub-fiók nélkül is letölthetők. Az image-ek linux/amd64 és linux/arm64 architektúrához érhetők el.',
    serverApiImage: 'API image a GitHub Packagesben',
    serverWebImage: 'Web image a GitHub Packagesben',
    serverPullCommands: 'Image-ek letöltése Dockerrel:',
    serverDeploymentFiles: 'Docker Compose telepítőfájlok',
    serverGuideEn: 'Rendszergazdai súgó (angol)',
    serverGuideHu: 'Rendszergazdai súgó (magyar)',
    releaseNotes: 'Kiadási megjegyzések',
    androidRcAction: "Android RC letöltése (ZIP)",
    betaTitle: "Asztali csomagok",
    buildTitle: "Webes és Android RC", buildDescription: "Az RC7 forrásverzió előkészítése a beolvadt #1148/#1149 fejlesztéseket tartalmazza: ellenőrzött mentés, helyreállítási ellenőrzőpont, biztonságos új példány és takarékos UTF-8-ellenőrzés. Az utoljára igazolt webes RC6 és közvetlen Android RC2 külön csatorna az asztali és áruházi kiadásoktól. Az RC7 telepítése és kiadási elfogadása még hátravan.", buildNotes: "RC7-változások, bizonyítékok és támogatási kör",
    betaText: "Az RC7 forrásverzió előkészítése a beolvadt #1148/#1149 fejlesztéseket tartalmazza: ellenőrzött mentés, helyreállítási ellenőrzőpont, biztonságos új példány és takarékos UTF-8-ellenőrzés. Az utoljára igazolt webes RC6 és közvetlen Android RC2 külön csatorna az asztali és áruházi kiadásoktól. Az RC7 telepítése és kiadási elfogadása még hátravan.",
    maturity: "A webes és az Android APK-változat RC. A natív Linux és a macOS Preview, az iOS/iPadOS kísérleti. A specifikációk érettsége változatlan.",
  },
  de: {
    title: "Open Manuscript Studio — Web- und Android-RC",
    lead: "Die RC7-Quellvorbereitung enthält #1148/#1149: geprüfte native Speicherung, Wiederherstellungspunkte, sichere neue Kopien und speichersparende UTF-8-Prüfung. Zuletzt bestätigt: Web RC6 und direktes Android-APK RC2; Desktop- und Store-Kanäle bleiben getrennt. RC7-Bereitstellung und Freigabe stehen aus.",
    items: [
      ['Sicherheitsupdates nativer Abhängigkeiten', 'Enthält rustls-webpki 0.103.16 und Tokio 1.53.3 mit Regressionstests gegen betroffene Versionen. Auch die nur für wasm32 verwendete Stammzertifikat-Abhängigkeit wird aktualisiert.'],
      ['Zuverlässigere macOS-DMG-Paketierung', 'Bei vorübergehender hdiutil-Ressourcenbelegung wird nur die Installer-Paketierung wiederholt, ohne die Anwendung erneut zu kompilieren.'],
      ['Responsives Drucklayout für lange Dokumente', 'Die Paginierung misst Manuskriptblöcke und Fußnoten in kurzen, abbrechbaren Animationsbildschritten, damit der Live-Publikationseditor auch bei langen Dokumenten bedienbar bleibt.'],
      ['Wissenschaftliches Studio und eigener Office-Dienst', 'Am 23. November 2026 wurden der eingebettete EuroOffice-Editor und seine API-Kopplung aus dem Studio-Quellcode entfernt. Der native DOCX-Import/-Export bleibt; ein neues signiertes Release ist damit nicht automatisch erschienen.'],
      ['Expliziter Office-Dokumentenaustausch', 'EuroOffice wird unabhängig bereitgestellt und aktualisiert. Für allgemeine Office-Arbeiten dient der separate Dienst; DOCX-Inhalte gelangen über den bewussten Studio-Import hinein. Eingebettete Office-Sitzungen entfallen.'],
      ['Transkribus-Erkennung und Modellauswahl', 'Öffentliche Modelle lassen sich nach Name, Sprache oder Ersteller durchsuchen. Nach ausdrücklicher Zustimmung zum Kreditverbrauch wird ein einzelnes Seitenbild erkannt. Text und Quellenrechte werden vor dem Einfügen geprüft. Bezahlte Anfragen mit unklarem Ausgang werden nicht automatisch wiederholt.'],
      ['ODT-Austausch — Vorschau', 'Unterstützte Texte, Tabellen, Anmerkungen und Bilder werden mit Archivprüfung und ausdrücklichen Warnungen bei nicht erhaltenen Quellenbeziehungen importiert und exportiert. OMI bewahrt weiterhin den vollständigen Quellengraphen und Verlauf.'],
      ['Übersetzungen und kompakte Einstellungen', 'PO-basierte Beschriftungen und das Laden von Forschungsmodulübersetzungen sind aktualisiert. Desktop-Einstellungen und Sprachauswahl nutzen kompakte umbrechende Anordnungen.'],
      ['Live-Zusammenarbeit und angenommene Einladungen', 'Laden Sie einen Studio-Autor zu einem Manuskript ein. Die Einladung erscheint im Studio-Posteingang; Zugriff entsteht erst nach der Annahme. Die Beteiligten bearbeiten den Text gleichzeitig und sehen Namen sowie eigene Farben an Live-Cursorn und Auswahlen.'],
      ['InDesign-kompatible Absatz- und Publikationsstile', 'Der Live-Publikationseditor bietet ein InDesign-orientiertes Absatzstilsystem mit Vererbung, detaillierten Steuerelementen und Live-Darstellung, während Manuskriptsemantik und Publikationsdarstellung getrennt bleiben.'],
      ['Abschnittslineal, Tabstopps und Spalten', 'Auf ausgewählte Manuskriptabschnitte lassen sich linealgesteuerte Tabstopps und mehrspaltige Layouts anwenden; zusätzlich stehen Text-zu-Tabelle-Konvertierung und kompakte Werteingaben zur Verfügung.'],
      ['Studio-nativer Redaktionsworkflow', 'DNS-verifizierte Zeitschriften und Verlage ohne OJS oder OMP können Einreichung, doppelt anonyme Begutachtung, Autorenrevision, redaktionelle Annahme und Publikation in Studio durchführen. Die Annahme ist an die exakt gespeicherte Revision gebunden und bleibt von der Publikation getrennt.'],
      ['Persönliche Literaturbibliothek und Dokumentbibliografie', 'Autoren können bibliografische Datensätze kontobezogen speichern, in mehreren Manuskripten wiederverwenden und je Dokument auswählen, welche nicht zitierten Werke im Literaturverzeichnis erscheinen. Zitierte Werke bleiben automatisch enthalten.'],
      ['HTML5- und Drucklayout-Zoom', 'Der Word-ähnliche Dokumentzoom funktioniert nun sowohl im visuellen HTML5-Publikationseditor als auch in der paginierten Drucklayoutansicht konsistent.'],
      ['Direkte OJS/OMP-Autoreneinreichung', 'Über Publikation kann eine geeignete eigenständige Studie direkt für eine konfigurierte OJS- oder OMP-Installation vorbereitet und eingereicht werden. Studio überträgt Metadaten und Dateien, bewahrt Entwurfs-/Wiederholungsstatus, validiert den Zielworkflow und verwendet die API-Anmeldedaten des Autors für das Publikationssystem.'],
      ['PKP-kompatible wissenschaftliche Metadaten', 'Einreichungsmetadaten umfassen strukturierte Mitwirkendenidentität, getrennte Vor- und Familiennamen, Affiliationen, ORCID-kompatible Felder und Interessenkonflikterklärungen für den OJS/OMP-Austausch, ohne publikationstypische Namensformatierung zu verlieren.'],
      ['Referenzmanager-Interoperabilität', 'Die Referenzschicht unterstützt RIS-, BibTeX- und CSL-JSON-Austausch, Massenimport, Deduplizierung und Aktualisierung verknüpfter Datensätze; für Mendeley-Bibliotheken steht eine OAuth-Integration zur Verfügung.'],
      ['Nativer OMP-3.5-Client', 'Studio erkennt OMP-Fähigkeiten, importiert autorisierte Quelldaten und kann Autorenrevisionen, zuweisungsgebundene Reviewer-Anhänge, Review-Formularantworten und unterstützte native Review-Ergebnisse zurückgeben, während OMP für Review-Abschluss und redaktionelle Entscheidungen maßgeblich bleibt.'],
      ['Release-Integrität und Updates', 'Desktop-, Mobil- und Review-Oberflächen können über neuere Studio-Releases informieren. Die Release-Pipeline bindet einen Tag an den exakten Build-Commit und ersetzt niemals Assets eines bereits veröffentlichten Releases.'],
      ['Einstufige responsive Navigation', 'Die Studio-Navigation öffnet sich direkt ohne zwischengeschaltetes zweites Menü. Desktop und Mobilgeräte verwenden dasselbe responsive Navigationsmodell mit einem Schließen-Steuerelement an derselben Position.'],
      ['Druck- und interaktiver PDF-Export', 'Der Publikationsexport unterscheidet Druck-/Archiv-PDF und interaktives PDF. Die Druckausgabe entfernt aktive Links, die interaktive Ausgabe behält nutzbare interne und externe Links; gesetzte Publikation und neutraler redaktioneller Inhalt bleiben getrennte Modi.'],
      ['Desktop-Manuskriptarbeitsbereich', 'Browserähnliche Dokument-Tabs, Vollfenster-Ansichten für Studio/Konto und eine einblendbare Word-ähnliche Dokumentgliederung unterstützen lange Desktop-Arbeiten; mobil bleibt der separate Struktur-Workflow erhalten.'],
      ['Große DOCX-Dateien und Rich-Text-Bedienung', 'Große Word-Importe verwenden verzögertes Editor-Mounting und öffnen direkt als OMI-Manuskript. Importierte eigenständige DOCX-Studien werden für die direkte Publikation ausdrücklich als Studien statt als Bände erkannt.'],
      ['Dynamische Register', 'Word-XE-Markierungen werden als semantische Registerziele statt als Seitenzahltext importiert. Studio kann jeden Namen einmal mit klickbaren Verweisen auf reale Vorkommen anzeigen; beim DOCX-Export werden XE- und INDEX-Felder erzeugt, damit die endgültigen Seitenzahlen aus dem exportierten Layout entstehen.'],
      ['Suchen, Ersetzen und Blockstruktur', 'Die Dokumentsuche bietet Suchen und Ersetzen direkt an und hebt Treffer hervor. Der aktuelle Absatz oder ausgewählte Blöcke können in normale Absätze, Überschriften, Blockzitate, Aufzählungen, nummerierte Listen oder Codeblöcke umgewandelt werden.'],
      ['Korrektur, Übersetzung und Agenten', 'Lokale Rechtschreibprüfung folgt der Manuskriptsprache. Optionale Grammatik-/Stildienste, DeepL, providerneutrale KI-Agenten und Integrations-Auditdaten laufen über explizite, bereichsgebundene externe Dienstflüsse.'],
      ['Sichere geräteübergreifende Konten', 'Passwort-Wiederherstellung verwendet einmalige, ablaufende Tokens und beendet nach Passwortänderung vorhandene Sitzungen. Verknüpfte Anmeldemethoden werden im Konto getrennt von Manuskriptberechtigungen verwaltet.'],
      ['Föderierte Anmeldung', 'Google, Microsoft und konfigurierbare institutionelle OpenID-Connect-Provider verwenden Authorization Code + PKCE sowie State/Nonce- und Issuer/Audience-Prüfung. Bestehende Konten werden nicht allein anhand der E-Mail automatisch verknüpft.'],
      ['Gerätebewusste Speicherung', 'Installierte Clients unterscheiden eigene von gemeinsam genutzten/fremden Geräten. Eigene Geräte können nativen lokalen/Systemspeicher verwenden; auf gemeinsam genutzten Geräten werden profilgebundene Cloud-Verbindungen bevorzugt und lokale Arbeitswege nicht behalten.'],
      ['Android-native Dateiabläufe', 'Android verwendet den systemeigenen Dokument-/Storage-Access-Framework-Dialog für Öffnen, Speichern, Speichern unter sowie OMI-Backups/Exporte statt breit angelegter Speicherberechtigungen.'],
      ['Android- und Google-Play-Betaverteilung', 'Signierte Android-AAB/APK-Builds sind funktionsfähig. Der geschlossene Google-Play-Test ist für berechtigte Tester verfügbar; das universelle APK bleibt zusätzlich als direkter Beta-Download aus dem aktuellen GitHub-Release verfügbar.'],
      ['iOS- und iPadOS-Nativziel', 'Der gemeinsame Tauri-Client wird als Apple-Silicon-iPhone/iPad-Simulator-App erzeugt und erfolgreich kompiliert. Files/UIDocumentPicker, mobile Exportausgabe und nativer Authentifizierungs-Handoff sind implementiert; für TestFlight/App Store fehlen noch Apple-Developer-Signierung, Provisioning und die endgültige Universal-Link-Zuordnung.'],
      ['Institutionelle und zentrale Administration', 'Persönliche und institutionelle Profile sind getrennt. MEMBER/ADMIN/OWNER-Rollen, Administrator-Anmeldung, zentrale OMI-Administration, bereichsgebundene Institution-Admin-API-Zugangsdaten und Admin-Auditereignisse sind implementiert, ohne Manuskriptzugriff zu verleihen.'],
      ['Verifizierte wissenschaftliche Identität', 'ORCID-Verknüpfung ist mit kryptografischer Autorensignatur verbunden: unveränderliche committed Revisionen können an eine verifizierte ORCID-Identität und portable WebAuthn/Issuer-Verifikation gebunden werden.'],
      ['Publikationssystem-Workflows', 'Konfigurierte OJS- und OMP-3.5-Workflows für Autoren, Redakteure und doppelt anonyme Gutachter sind funktionsfähig. Native End-to-End-Tests prüfen zugewiesene Dateien, Begutachtungsformulare, Korrekturen, getrenntes Feedback und signierte Rückschreibung; der eigenständige Autorenfluss unterstützt nun auch direkte Studio-Einreichungen.'],
    ],
    nativeAppsTitle: 'Native Anwendungen und Plattform-Builds',
    windowsStoreDescription: 'Microsoft Store MSIX (x64, Windows 10 ab Build 19041); getrennt von direkten EXE/MSI-Installern.',
    windowsStoreAction: 'Im Microsoft Store suchen',
    windowsStoreHint: 'Öffnet die Store-Suche, keinen verifizierten direkten Produktlink.',
    directWindowsTitle: 'Direkte EXE/MSI-Installer',
    directWindowsNotice: 'Separate 0.3.0-beta.13-Installer ohne Microsoft-Store-Signierung.',
    nativeAppsDescription: "Die RC7-Quellvorbereitung enthält #1148/#1149: geprüfte native Speicherung, Wiederherstellungspunkte, sichere neue Kopien und speichersparende UTF-8-Prüfung. Zuletzt bestätigt: Web RC6 und direktes Android-APK RC2; Desktop- und Store-Kanäle bleiben getrennt. RC7-Bereitstellung und Freigabe stehen aus.",
    androidPlayDescription: "Der Android-RC wird direkt als APK-Paket bereitgestellt. Der Google-Play-Testkanal ist getrennt; sein Installationslink identifiziert keinen RC-Build.",
    androidPlayAction: "Für den Android-Test anmelden",
    iosTitle: 'iOS / iPadOS',
    iosDescription: 'Validiertes natives iPhone/iPad-Simulatorziel mit demselben Studio-Kern. Eine öffentliche TestFlight/App-Store-Installation ist noch nicht verfügbar, da Apple-Signierung/Provisioning und die endgültige Universal-Link-Zuordnung erforderlich sind.',
    iosAction: 'Details zur iOS/iPadOS-Implementierung',
    serverDeploymentTitle: 'Selbst gehostete Serverinstallation',
    serverDeploymentDescription: 'Führen Sie die vorgefertigten Studio-API- und Web-Images mit Docker Compose unter Linux aus. Windows Server kann dieselben Linux-Container in einer Ubuntu-Server-VM unter Hyper-V ausführen. Ein Quellcode-Checkout oder lokaler Image-Build ist nicht erforderlich. Die öffentlichen Images können ohne GitHub-Konto heruntergeladen werden. Die Images sind für linux/amd64 und linux/arm64 verfügbar.',
    serverApiImage: 'API-Image auf GitHub Packages',
    serverWebImage: 'Web-Image auf GitHub Packages',
    serverPullCommands: 'Images mit Docker herunterladen:',
    serverDeploymentFiles: 'Docker-Compose-Installationsdateien',
    serverGuideEn: 'Administratorhandbuch (Englisch)',
    serverGuideHu: 'Administratorhandbuch (Ungarisch)',
    releaseNotes: 'Versionshinweise',
    androidRcAction: "Android-RC herunterladen (ZIP)",
    betaTitle: "Desktop-Pakete",
    buildTitle: "Web- und Android-RC", buildDescription: "Die RC7-Quellvorbereitung enthält #1148/#1149: geprüfte native Speicherung, Wiederherstellungspunkte, sichere neue Kopien und speichersparende UTF-8-Prüfung. Zuletzt bestätigt: Web RC6 und direktes Android-APK RC2; Desktop- und Store-Kanäle bleiben getrennt. RC7-Bereitstellung und Freigabe stehen aus.", buildNotes: "RC7-Änderungen, Nachweise und Supportumfang",
    betaText: "Die RC7-Quellvorbereitung enthält #1148/#1149: geprüfte native Speicherung, Wiederherstellungspunkte, sichere neue Kopien und speichersparende UTF-8-Prüfung. Zuletzt bestätigt: Web RC6 und direktes Android-APK RC2; Desktop- und Store-Kanäle bleiben getrennt. RC7-Bereitstellung und Freigabe stehen aus.",
    maturity: "Web und Android-APK sind RC. Linux nativ und macOS bleiben Preview; iOS/iPadOS ist experimentell. Der Reifegrad der Spezifikationen bleibt unverändert.",
  },
} as const;

const DEVELOPMENT_UPDATE_LABELS = {
  en: 'Studio development update — 25 November 2026',
  hu: 'Stúdió-fejlesztések — 2026. november 25.',
  de: 'Studio-Entwicklungsupdate — 25. November 2026',
} as const;

function developmentUpdateLabel(locale: string) {
  if (locale === 'hu' || locale === 'de') return DEVELOPMENT_UPDATE_LABELS[locale];
  return DEVELOPMENT_UPDATE_LABELS.en;
}

function getCurrentUpdate(locale: string) {
  if (locale === 'hu' || locale === 'de') return CURRENT_UPDATE[locale];
  return CURRENT_UPDATE.en;
}

export default function StudioDownloads() {
  const {i18n} = useDocusaurusContext();
  const copy = getPublicPageCopy(i18n.currentLocale);
  const t = copy.studio;
  const update = getCurrentUpdate(i18n.currentLocale);

  return (
    <Layout title="Open Manuscript Studio" description={t.lead}>
      <main className={styles.page}>
        <section className={styles.hero}>
          <img src="/img/favicon.svg" alt="Open Manuscript Initiative" className={styles.icon} />
          <p className={styles.kicker}>Open Manuscript Initiative · {STUDIO_SOURCE_VERSION}</p>
          <h1>Open Manuscript Studio</h1>
          <StudioReleaseStatus />
          <p className={styles.lead}>{t.lead}</p>
          <p><strong>{update.buildTitle}: {STUDIO_WEB_VERSION}.</strong> {update.buildDescription} <Link to={STUDIO_SOURCE_RELEASE_NOTES}>{STUDIO_SOURCE_VERSION} (source candidate)</Link></p>
          <div className={styles.actions}>
            <Link className="button button--primary button--lg" to="https://studio.openmanuscript.org">{t.browserButton}</Link>
            <Link className="button button--secondary button--lg" to="https://github.com/open-manuscript-initiative/open-manuscript-studio">{t.source}</Link>
          </div>
        </section>

        <RecentStudioDevelopments />

        <div className={styles.container} style={{padding: '0 1.5rem'}}>
          <PkpSupportStatus />
        </div>

        <section className={styles.section}>
          <div className={styles.container}>
            <h2>{t.browserTitle} · {STUDIO_WEB_VERSION}</h2>
            <p>{t.browserText}</p>
          </div>
        </section>

        <section className={styles.sectionAlt}>
          <div className={styles.container}>
            <h2>{update.title}</h2>
            <p className={styles.sectionLead}>{update.lead}</p>
            <div className={styles.grid}>
              {update.items.map(([title, description]) => (
                <article className={styles.card} key={title}>
                  <h3>{title}</h3>
                  <p>{description}</p>
                </article>
              ))}
            </div>
            <p className={styles.sectionLead}>{update.maturity}</p>
            <p className={styles.sectionLead}>
              <Link to="/docs/studio/updates/2026-12-02">{developmentUpdateLabel(i18n.currentLocale)}</Link>
            </p>
          </div>
        </section>

        <section className={styles.section}>
          <div className={styles.container}>
            <h2>{t.capabilitiesTitle}</h2>
            <div className={styles.grid}>
              {t.capabilities.map((item, index) => {
                const target = CAPABILITY_DOC_TARGETS[index];
                return (
                  <article className={styles.card} key={item}>
                    <h3>{target ? <Link to={target}>{item}</Link> : item}</h3>
                  </article>
                );
              })}
            </div>
          </div>
        </section>

        <section className={styles.sectionAlt}>
          <div className={styles.container}>
            <h2>{update.nativeAppsTitle}</h2>
            <p className={styles.sectionLead}>{update.nativeAppsDescription}</p>
            <div className={styles.grid}>
              <DownloadCard title={`${t.windows} · Microsoft Store`} description={update.windowsStoreDescription}>
                <Link className="button button--primary" to={STUDIO_WINDOWS_STORE_SEARCH_URL}>{update.windowsStoreAction}</Link>
                <p>{update.windowsStoreHint}</p>
                <p><Link to="/docs/governance/code-signing-policy">Code signing policy</Link></p>
              </DownloadCard>
              <DownloadCard title={`${t.windows} · ${STUDIO_PUBLISHED_VERSION} · ${update.directWindowsTitle}`} description={t.windowsText}>
                <DownloadButton href={downloads.windowsExe}>{t.setup}</DownloadButton>
                <DownloadButton href={downloads.windowsMsi} secondary>{t.msi}</DownloadButton>
                <p>{update.directWindowsNotice}</p>
              </DownloadCard>
              <DownloadCard title={`${t.android ?? 'Android'} · ${STUDIO_ANDROID_VERSION}`} description={t.androidText ?? 'Installable universal APK for Android devices.'}>
                <DownloadButton href={STUDIO_ANDROID_RC_DOWNLOAD_URL}>{update.androidRcAction}</DownloadButton>
                <Link className="button button--secondary" to="/android-test/">{update.androidPlayAction}</Link>
                <DownloadButton href={downloads.android} secondary>{t.apk ?? 'Download Android APK'} · {STUDIO_PUBLISHED_VERSION}</DownloadButton>
                <p>{update.androidPlayDescription}</p>
              </DownloadCard>
              <DownloadCard title={update.iosTitle} description={update.iosDescription}>
                <Link className="button button--secondary" to="/docs/foundations/ios-ipados-studio">{update.iosAction}</Link>
              </DownloadCard>
              <DownloadCard title={`${t.macArm} · ${STUDIO_PUBLISHED_VERSION} · Preview`} description={t.macArmText}>
                <DownloadButton href={downloads.macArm}>{t.arm}</DownloadButton>
              </DownloadCard>
              <DownloadCard title={`${t.macIntel} · ${STUDIO_PUBLISHED_VERSION} · Preview`} description={t.macIntelText}>
                <DownloadButton href={downloads.macIntel}>{t.intel}</DownloadButton>
              </DownloadCard>
              <DownloadCard title={`${t.linux} · ${STUDIO_PUBLISHED_VERSION} · Preview`} description={t.linuxText}>
                <DownloadButton href={downloads.linuxAppImage}>{t.appimage}</DownloadButton>
                <DownloadButton href={downloads.linuxDeb} secondary>{t.deb}</DownloadButton>
              </DownloadCard>
              <DownloadCard title={update.serverDeploymentTitle} description={update.serverDeploymentDescription}>
                <DownloadButton href={SERVER_API_PACKAGE_URL}>{update.serverApiImage}</DownloadButton>
                <DownloadButton href={SERVER_WEB_PACKAGE_URL} secondary>{update.serverWebImage}</DownloadButton>
                <p>{update.serverPullCommands}<br /><code>docker pull ghcr.io/open-manuscript-initiative/open-manuscript-studio-api:beta</code><br /><code>docker pull ghcr.io/open-manuscript-initiative/open-manuscript-studio-web:beta</code></p>
                <Link className="button button--secondary" to={SERVER_DEPLOYMENT_URL}>{update.serverDeploymentFiles}</Link>
                <Link className="button button--secondary" to="https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/deployment/ADMIN_GUIDE.md">{update.serverGuideEn}</Link>
                <Link className="button button--secondary" to="https://github.com/open-manuscript-initiative/open-manuscript-studio/blob/main/deployment/ADMIN_GUIDE.hu.md">{update.serverGuideHu}</Link>
              </DownloadCard>
            </div>
          </div>
        </section>

        <section className={styles.section}>
          <div className={styles.container}>
            <div className={styles.infoGrid}>
              <article><h2>{t.portableTitle}</h2><p>{t.portableText}</p></article>
              <article><h2>{t.formatsTitle}</h2><p>{t.formatsText}</p></article>
            </div>
          </div>
        </section>

        <section className={styles.notice}>
          <div className={styles.container}>
            <h2>{update.betaTitle}</h2>
            <p>{update.betaText}</p>
            <p><Link to={STUDIO_PUBLISHED_RELEASE_NOTES}>{update.releaseNotes} – {STUDIO_PUBLISHED_VERSION}</Link></p>
            <h3>{update.buildTitle}: {STUDIO_SOURCE_VERSION}</h3>
            <p>{update.buildDescription}</p>
            <p><Link to={STUDIO_SOURCE_RELEASE_NOTES}>{update.buildNotes}</Link></p>
            <p>{update.maturity}</p>
            <p>
              <Link to="/docs/governance/studio-implementation-status">{copy.home.status}</Link>
              {' · '}
              <Link to="/docs/integrations/studio-native-editorial-workflow">Studio-native editorial workflow</Link>
              {' · '}
              <Link to="/docs/specifications/reference-library-registry">Personal reference library</Link>
              {' · '}
              <Link to="/docs/foundations/publication-styles-and-publisher-profiles">InDesign-compatible publication styles</Link>
              {' · '}
              <Link to="/docs/integrations/ojs-profile-v1">OJS/OMP direct submission</Link>
              {' · '}
              <Link to="/docs/foundations/ios-ipados-studio">iOS/iPadOS</Link>
              {' · '}
              <Link to="/docs/integrations/implementation-status">{t.capabilities[6]}</Link>
              {' · '}
              <Link to="/docs/integrations/institutional-administration">Institutional administration</Link>
              {' · '}
              <Link to="/docs/governance/code-signing-policy">Code signing policy</Link>
            </p>
            <Link to="https://github.com/open-manuscript-initiative/open-manuscript-studio/releases">{t.releases}</Link>
          </div>
        </section>
      </main>
    </Layout>
  );
}

function DownloadCard({title, description, children}: {title: string; description: string; children: React.ReactNode}) {
  return <article className={styles.card}><h3>{title}</h3><p>{description}</p><div className={styles.cardActions}>{children}</div></article>;
}

function DownloadButton({href, secondary = false, children}: {href: string; secondary?: boolean; children: React.ReactNode}) {
  return <Link className={`button ${secondary ? 'button--secondary' : 'button--primary'}`} to={href}>{children}</Link>;
}
