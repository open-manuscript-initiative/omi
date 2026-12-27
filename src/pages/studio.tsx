import React from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {getPublicPageCopy} from '../i18n/publicPages';
import {getSiteOrganization} from '../i18n/siteOrganization';
import {getTechnicalTestCopy} from '../i18n/technicalTests.mjs';
import {getGooglePlayCopy} from '../i18n/googlePlay';
import status from '../content/studio-status.json';
import {STUDIO_PUBLISHED_DOWNLOAD_BASE} from '../studioReleaseVersions';
import StudioReleaseStatus from '../components/StudioReleaseStatus';
import PkpSupportStatus from '../components/PkpSupportStatus';
import styles from './studio.module.css';
const RELEASE_BASE = STUDIO_PUBLISHED_DOWNLOAD_BASE;
const SERVER_API_PACKAGE_URL =
  'https://github.com/open-manuscript-initiative/open-manuscript-studio/pkgs/container/open-manuscript-studio-api';
const SERVER_WEB_PACKAGE_URL =
  'https://github.com/open-manuscript-initiative/open-manuscript-studio/pkgs/container/open-manuscript-studio-web';
const SERVER_DEPLOYMENT_URL =
  `https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/${status.web.sha}/deployment`;
const candidate = status.desktop.candidate;
const candidatePackages = [
  ['Windows x64 · EXE / MSI', candidate.artifacts.windows],
  ['Linux x64 · AppImage / DEB', candidate.artifacts.linux],
  ['macOS · Apple Silicon', candidate.artifacts.macArm],
  ['macOS · Intel', candidate.artifacts.macIntel],
] as const;
const downloads = {
  windowsExe: `${RELEASE_BASE}/Open-Manuscript-Studio-Windows-x64-Setup.exe`,
  windowsMsi: `${RELEASE_BASE}/Open-Manuscript-Studio-Windows-x64.msi`,
  macArm: `${RELEASE_BASE}/Open-Manuscript-Studio-macOS-Apple-Silicon.dmg`,
  macIntel: `${RELEASE_BASE}/Open-Manuscript-Studio-macOS-Intel.dmg`,
  linuxAppImage: `${RELEASE_BASE}/Open-Manuscript-Studio-Linux-x64.AppImage`,
  linuxDeb: `${RELEASE_BASE}/Open-Manuscript-Studio-Linux-x64.deb`,
};

function MicrosoftStoreBadge({locale}: {locale: string}) {
  const attributes = {
    productid: status.windowsStore.productId,
    productname: 'Open Manuscript Studio',
    'window-mode': 'direct',
    theme: 'auto',
    size: 'large',
    language: locale === 'pt' ? 'pt-pt' : locale,
    animation: 'on',
  };
  return (
    <>
      <script async type="module" src="https://get.microsoft.com/badge/ms-store-badge.bundled.js" />
      {React.createElement('ms-store-badge', {
        ...attributes,
        className: styles.storeBadge,
        // On return visits React can set properties, but the badge observes attributes.
        ref: (badge: HTMLElement | null) => {
          if (!badge) return;
          for (const [name, value] of Object.entries(attributes)) {
            if (badge.getAttribute(name) !== value) badge.setAttribute(name, value);
          }
        },
      })}
    </>
  );
}

export default function StudioDownloads() {
  const {i18n} = useDocusaurusContext();
  const t = getPublicPageCopy(i18n.currentLocale).studio;
  const c = getSiteOrganization(i18n.currentLocale);
  const technicalTests = getTechnicalTestCopy(i18n.currentLocale);
  const play = getGooglePlayCopy(i18n.currentLocale);
  const extra =
    i18n.currentLocale === 'hu'
      ? {
          ios: 'iOS és iPadOS — kísérleti',
          serverText:
            'Konténerképek és telepítési útmutató intézményi üzemeltetéshez.',
          api: 'API-konténer',
          web: 'Webkonténer',
          guide: 'Telepítési útmutató',
          unsigned: 'A közvetlen Windows-telepítők nincsenek kódaláírva.',
          test: 'Android-tesztelés',
        }
      : i18n.currentLocale === 'de'
        ? {
            ios: 'iOS und iPadOS — Experimental',
            serverText:
              'Container-Images und Installationsanleitung für Einrichtungen.',
            api: 'API-Container',
            web: 'Web-Container',
            guide: 'Installationsanleitung',
            unsigned: 'Direkte Windows-Installer sind nicht codesigniert.',
            test: 'Android-Test',
          }
        : {
            ios: 'iOS and iPadOS — Experimental',
            serverText:
              'Container images and deployment instructions for institutional operation.',
            api: 'API container',
            web: 'Web container',
            guide: 'Deployment guide',
            unsigned:
              'Direct Windows installers are not codesignature verified.',
            test: 'Android testing',
          };
  return (
    <Layout title="Open Manuscript Studio" description={c.downloadIntro}>
      <main className={styles.page}>
        <section className={styles.hero}>
          <img
            src="/img/favicon.svg"
            alt="Open Manuscript Initiative"
            className={styles.icon}
          />
          <p className={styles.kicker}>Open Manuscript Initiative</p>
          <h1>Open Manuscript Studio</h1>
          <p className={styles.lead}>{c.downloadIntro}</p>
          <div className={styles.actions}>
            <Link
              className="button button--primary button--lg"
              to={status.web.url}
            >
              {t.browserButton} · {status.web.version}
            </Link>
            <Link className="button button--secondary button--lg" to="/status">
              {c.status}
            </Link>
            <Link className="button button--secondary button--lg" to="/technical-tests">
              {technicalTests.title}
            </Link>
          </div>
          <StudioReleaseStatus />
        </section>
        <section className={styles.sectionAlt}>
          <div className={styles.container}>
            <h2>{c.channels}</h2>
            <div className={styles.grid}>
              <DownloadCard
                title={`Android · Google Play · ${status.googlePlay.production.version} (${status.googlePlay.production.versionCode})`}
                description={`${c.playProduction}. ${play.detail}`}>
                <DownloadButton href={status.googlePlay.url}>{play.button}</DownloadButton>
                <small>{c.checked}: <time dateTime={status.googlePlay.checkedAt}>{status.googlePlay.checkedAt}</time></small>
                <Link to={status.googlePlay.internal.buildUrl}>
                  {c.playInternal} · {status.googlePlay.internal.version} ({status.googlePlay.internal.versionCode})
                </Link>
                <small>{c.internalDetail} · <time dateTime={status.googlePlay.internal.uploadedAt}>{status.googlePlay.internal.uploadedAt}</time></small>
              </DownloadCard>
              <DownloadCard
                title={`${c.store} · ${status.windowsStore.production.version}`}
                description={c.storeDetail}>
                <MicrosoftStoreBadge locale={i18n.currentLocale} />
                <Link to={status.windowsStore.url}>{c.storeButton}</Link>
                <small>{c.checked}: <time dateTime={status.windowsStore.production.checkedAt}>{status.windowsStore.production.checkedAt}</time></small>
                <Link to={status.windowsStore.package.buildUrl}>{c.storePackage} · {status.windowsStore.package.version}</Link>
                <Link to="/docs/governance/code-signing-policy">
                  Code signing policy
                </Link>
              </DownloadCard>
              <DownloadCard
                title={`${c.androidTitle} · ${status.android.version} (${status.android.versionCode})`}
                description={c.androidDetail}
              >
                <DownloadButton href={status.android.artifactUrl}>
                  {c.buildArchive}
                </DownloadButton>
                <small>{c.expires} · <time dateTime={status.android.expiresAt}>{status.android.expiresAt}</time></small>
                <Link to="/android-test">{extra.test}</Link>
              </DownloadCard>
              <DownloadCard title={extra.ios} description={c.iosDetail}>
                <Link to={status.ios.webkitUrl}>WebKit CI · {status.ios.marketingVersion} ({status.ios.build})</Link>
                <Link to="/docs/foundations/ios-ipados-studio">
                  {c.currentDocs}
                </Link>
              </DownloadCard>
              <DownloadCard title={`${c.candidateBuilds} · ${candidate.version}`} description={c.candidateDetail}>
                {candidatePackages.map(([label, id]) => (
                  <DownloadButton key={id} href={`${candidate.buildUrl}/artifacts/${id}`}>{label}</DownloadButton>
                ))}
                <small>{c.expires} · <time dateTime={candidate.expiresAt}>{candidate.expiresAt}</time></small>
                <Link to={candidate.buildUrl}>Tauri CI · Windows MSI {candidate.windowsVersion}</Link>
              </DownloadCard>
            </div>
          </div>
        </section>
        <section className={styles.section}>
          <div className={styles.container}>
            <h2>
              {c.desktopTitle} · {status.desktop.version}
            </h2>
            <p>{c.desktopDetail}</p>
            <div className={styles.grid}>
              <DownloadCard
                title="Windows · EXE / MSI"
                description={extra.unsigned}
              >
                <DownloadButton href={downloads.windowsExe}>
                  {t.setup}
                </DownloadButton>
                <DownloadButton href={downloads.windowsMsi} secondary>
                  {t.msi}
                </DownloadButton>
              </DownloadCard>
              <DownloadCard
                title="macOS · Preview"
                description="Intel / Apple Silicon"
              >
                <DownloadButton href={downloads.macArm}>
                  Apple Silicon DMG
                </DownloadButton>
                <DownloadButton href={downloads.macIntel} secondary>
                  Intel DMG
                </DownloadButton>
              </DownloadCard>
              <DownloadCard
                title="Linux · Preview"
                description="x64 · AppImage / DEB"
              >
                <DownloadButton href={downloads.linuxAppImage}>
                  AppImage
                </DownloadButton>
                <DownloadButton href={downloads.linuxDeb} secondary>
                  DEB
                </DownloadButton>
              </DownloadCard>
            </div>
            <p className="margin-top--lg">
              <Link to={status.desktop.releaseUrl}>{t.releases}</Link> ·{' '}
              <Link to="/archive">{c.archive}</Link>
            </p>
          </div>
        </section>
        <section className={styles.sectionAlt}>
          <div className={styles.container}>
            <h2>{c.server} · {status.web.version}</h2>
            <p>{extra.serverText}</p>
            <p><Link to={status.candidateReview.containers}>Web + API · amd64 / arm64</Link> · <code>sha-{status.web.sha}</code></p>
            <div className={styles.actions}>
              <DownloadButton href={SERVER_API_PACKAGE_URL}>
                {extra.api}
              </DownloadButton>
              <DownloadButton href={SERVER_WEB_PACKAGE_URL}>
                {extra.web}
              </DownloadButton>
              <DownloadButton href={SERVER_DEPLOYMENT_URL} secondary>
                {extra.guide}
              </DownloadButton>
            </div>
          </div>
        </section>
        <section className={styles.section}>
          <div className={styles.container}>
            <PkpSupportStatus />
            <p>{c.docsIntro}</p>
            <Link to="/docs/studio/visual-tour">{c.currentDocs}</Link>
          </div>
        </section>
      </main>
    </Layout>
  );
}
function DownloadCard({
  title,
  description,
  children,
}: {
  title: string;
  description: string;
  children: React.ReactNode;
}) {
  return (
    <article className={styles.card}>
      <h3>{title}</h3>
      <p>{description}</p>
      <div className={styles.cardActions}>{children}</div>
    </article>
  );
}
function DownloadButton({
  href,
  secondary = false,
  children,
}: {
  href: string;
  secondary?: boolean;
  children: React.ReactNode;
}) {
  return (
    <Link
      className={`button ${secondary ? 'button--secondary' : 'button--primary'}`}
      to={href}
    >
      {children}
    </Link>
  );
}
