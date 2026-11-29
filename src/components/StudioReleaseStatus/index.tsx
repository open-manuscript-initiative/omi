import React from 'react';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {STUDIO_WEB_VERSION, STUDIO_ANDROID_VERSION, STUDIO_PUBLISHED_VERSION, STUDIO_SOURCE_RELEASE_NOTES,
  STUDIO_RC_EVIDENCE_URL, STUDIO_WINDOWS_STORE_VERSION, STUDIO_WINDOWS_PACKAGE_VERSION,
  STUDIO_SNAPSHOT_DATE, STUDIO_OFFICE_SEPARATION_PR_URL, STUDIO_NEXT_SOURCE_VERSION, STUDIO_NEXT_SOURCE_RELEASE_NOTES, STUDIO_NEXT_SOURCE_PR_URL} from '../../studioReleaseVersions';

const messages = {
  en: {
    next: "Web Studio RC6 is deployed (PR #1121); RC6 source also includes merged #1122, whose production rollout and long-document acceptance are not yet verified. The last verified direct Android APK is RC2; desktop and Store channels remain separate.",
    title: 'Last verified Web and Android RC',
    status: "ICC-managed PDF/X-4 and PDF/X-1a targets, configurable inks, crop/registration/bleed marks, CMYK and gray control strips, fold marks and job tickets for AM/FM/hybrid RIP screening. An eight-page PDF/X-4 proof and marks were observed in production; long documents and independent PDF/X validation remain open.",
    windows: 'Windows package', store: 'Last confirmed Store version (10 November)',
    windowsNote: 'This is the RC6 source package identity, not a signed or published Store version. Check the Store for the version currently offered.',
    downloads: 'Permanent direct desktop release',
    support: 'RC2 desktop candidates have also built successfully; see the channel table in the release notes. Linux desktop and macOS remain Preview; iOS/iPadOS Experimental.',
    notes: 'RC6 source candidate and release requirements', evidence: 'Previous RC2 build checks',
    office: 'The RC6 source candidate includes the EuroOffice separation and Studio DOCX import/export. Web RC6 / Android RC2, published desktop beta.13 and Store channels remain independently verified with independent channel acceptance.',
    officeDetails: 'Separation and rollout',
  },
  hu: {
    next: "A webes Stúdió RC6-os telepítése (#1121) sikeres. A forrásba a #1122 is beolvadt; éles telepítése és a hosszú dokumentumok elfogadása még nem igazolt. Az utoljára igazolt közvetlen Android APK RC2; az asztali és áruházi csatornák külön kezelendők.",
    title: 'Utoljára igazolt webes és Android RC',
    status: "ICC-alapú PDF/X-4 és PDF/X-1a célformátum, festékek, vágó-, passzer- és kifutójelek, CMYK- és szürkeminták, hajtásjelek, AM/FM/hibrid RIP-munkalap. Nyolcoldalas PDF/X-4 és jelei élesben igazoltak; a hosszú dokumentumok és a független PDF/X-validálás még nyitottak.",
    windows: 'Windows-csomag', store: 'Utoljára igazolt Store-verzió (november 10.)',
    windowsNote: 'Ez az RC6 forráskódjának előkészített csomagazonosítója, nem igazoltan kiadott vagy aláírt Store-verzió. A ténylegesen elérhető verziót a Store mutatja.',
    downloads: 'Állandó közvetlen asztali kiadás',
    support: 'Az RC2 asztali jelöltjei is sikeresen elkészültek; részletek a kiadási csatornák táblázatában. A natív Linux és macOS Preview, az iOS/iPadOS kísérleti.',
    notes: 'RC6 forráskódjelölt és kiadási feltételek', evidence: 'Korábbi RC2-buildellenőrzések',
    office: 'Az RC6 forráskódjelölt tartalmazza az EuroOffice szétválasztását, a Stúdió saját DOCX-importja és -exportja megmarad. A webes RC6 / Android RC2, az asztali beta.13 és a Store-csatorna változatlanul külön ellenőrzendő.',
    officeDetails: 'Szétválasztás és bevezetés',
  },
  de: {
    next: "Web Studio RC6 ist bereitgestellt (PR #1121); der Quellstand enthält auch #1122, dessen Bereitstellung und Langdokument-Abnahme noch nicht bestätigt sind. Das zuletzt bestätigte direkte Android-APK ist RC2; Desktop- und Store-Kanäle bleiben getrennt.",
    title: 'Zuletzt bestätigter Web- und Android-RC',
    status: "ICC-gestützte PDF/X-4- und PDF/X-1a-Ziele, Druckfarben, Schnitt-/Passer-/Beschnittmarken, CMYK- und Graukeile, Falzmarken und AM/FM/Hybrid-RIP-Auftrag. Achtseitige PDF/X-4-Vorschau im Betrieb beobachtet; Langdokumente und unabhängige PDF/X-Prüfung bleiben offen.",
    windows: 'Windows-Paket', store: 'Zuletzt bestätigte Store-Version (10. November)',
    windowsNote: 'Dies ist die vorbereitete RC6-Paketidentität, keine bestätigte signierte Store-Version. Das Store-Angebot ist gesondert zu prüfen.',
    downloads: 'Dauerhaftes direktes Desktop-Release',
    support: 'Auch RC2-Desktop-Kandidaten wurden erfolgreich gebaut; siehe Kanaltabelle in den Release-Notizen. Linux-Desktop und macOS bleiben Preview; iOS/iPadOS Experimental.',
    notes: 'RC6-Quellcodekandidat und Freigabevoraussetzungen', evidence: 'Frühere RC2-Build-Prüfungen',
    office: 'Der RC6-Quellcodekandidat enthält die Trennung von EuroOffice; DOCX-Import/-Export in Studio bleibt erhalten. Web RC6 / Android RC2, Desktop beta.13 und Store werden mit getrennter Kanalabnahme unabhängig verifiziert.',
    officeDetails: 'Trennung und Bereitstellung',
  },
} as const;

export default function StudioReleaseStatus() {
  const {i18n} = useDocusaurusContext();
  const copy = messages[i18n.currentLocale as keyof typeof messages] ?? messages.en;
  return (
    <aside className="alert alert--info margin-vert--md" aria-label={copy.title}>
      <p><strong>{copy.title}</strong>{' · '}<time dateTime={STUDIO_SNAPSHOT_DATE}>{STUDIO_SNAPSHOT_DATE}</time></p>
      <p>Web: <strong>{STUDIO_WEB_VERSION}</strong>{' · '}Android APK: <strong>{STUDIO_ANDROID_VERSION}</strong></p>
      <p>{copy.status}</p>
      <p>{copy.windows}: <strong>{STUDIO_WINDOWS_PACKAGE_VERSION}</strong>{' · '}{copy.store}: <strong>{STUDIO_WINDOWS_STORE_VERSION}</strong>. {copy.windowsNote}</p>
      <p>{copy.downloads}: <strong>{STUDIO_PUBLISHED_VERSION}</strong>. {copy.support}</p>
      <p><Link to={STUDIO_NEXT_SOURCE_RELEASE_NOTES}>{STUDIO_NEXT_SOURCE_VERSION}</Link>{' · '}{copy.next}{' '}<Link to={STUDIO_NEXT_SOURCE_PR_URL}>PR #1122</Link></p>
      <p>{copy.office}{' '}<Link to="/docs/studio/updates/2026-11-23">{copy.officeDetails}</Link>{' · '}<Link to={STUDIO_OFFICE_SEPARATION_PR_URL}>PR #971</Link></p>
      <p><Link to={STUDIO_SOURCE_RELEASE_NOTES}>{copy.notes}</Link>{' · '}
        <Link to={STUDIO_RC_EVIDENCE_URL}>{copy.evidence}</Link></p>
    </aside>
  );
}
