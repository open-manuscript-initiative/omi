import React from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {getPublicPageCopy} from '../i18n/publicPages';
import {getSiteOrganization} from '../i18n/siteOrganization';
import {getTechnicalTestCopy} from '../i18n/technicalTests.mjs';
import {getGooglePlayCopy} from '../i18n/googlePlay';
import status from '../content/studio-status.json';
import {studioDownload, windowsStoreVersion} from '../studioReleaseVersions';
import StudioReleaseStatus from '../components/StudioReleaseStatus';
import PkpSupportStatus from '../components/PkpSupportStatus';
import styles from './studio.module.css';
const SERVER_API_PACKAGE_URL =
  'https://github.com/open-manuscript-initiative/open-manuscript-studio/pkgs/container/open-manuscript-studio-api';
const SERVER_WEB_PACKAGE_URL =
  'https://github.com/open-manuscript-initiative/open-manuscript-studio/pkgs/container/open-manuscript-studio-web';
const SERVER_DEPLOYMENT_URL =
  `https://github.com/open-manuscript-initiative/open-manuscript-studio/tree/${status.web.sha}/deployment`;

// Google-hosted badge artwork; unsupported locales fall back to English.
const GOOGLE_PLAY_BADGE_LOCALES = new Set([
  'bg', 'cs', 'da', 'de', 'el', 'en', 'es', 'et', 'fi', 'fr', 'hr', 'hu',
  'it', 'lt', 'lv', 'nl', 'pl', 'pt', 'ro', 'sk', 'sl', 'sv',
]);

function GooglePlayBadge({locale, label}: {locale: string; label: string}) {
  const badgeLocale = GOOGLE_PLAY_BADGE_LOCALES.has(locale) ? locale : 'en';
  return (
    <Link to={status.googlePlay.url} className={styles.googlePlayBadge}>
      <img
        src={`https://play.google.com/intl/en_us/badges/static/images/badges/${badgeLocale}_badge_web_generic.png`}
        alt={label}
        width={646}
        height={250}
        referrerPolicy="no-referrer"
      />
    </Link>
  );
}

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
              'The EXE and MSI installers do not include an Authenticode signature.',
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
          <h1>Open Manuscript Studio {status.source.version}</h1>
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
                title={`Android · Google Play · ${status.googlePlay.production.version}`}
                description={`${c.playProduction} · ${play.detail}`}>
                <GooglePlayBadge locale={i18n.currentLocale} label={play.button} />
                <Link to={status.googlePlay.url}>{play.button}</Link>
                <small>{c.checked}: <time dateTime={status.googlePlay.checkedAt}>{status.googlePlay.checkedAt}</time></small>
                <Link to="/android-test">{extra.test}</Link>
              </DownloadCard>
              <DownloadCard
                title={`${c.store} · ${windowsStoreVersion}`}
                description={`${c.storeUpdate} · Windows 11 x64. ${c.storeDetail}`}>
                <MicrosoftStoreBadge locale={i18n.currentLocale} />
                <Link to={status.windowsStore.url}>{c.storeButton}</Link>
                <Link to={status.windowsStore.package.buildUrl}>{c.storePackage}</Link>
                <Link to="/docs/governance/code-signing-policy">
                  {c.signing}
                </Link>
              </DownloadCard>
            </div>
          </div>
        </section>
        <section className={styles.section}>
          <div className={styles.container}>
            <h2>
              {c.desktopTitle} · GitHub · {status.desktop.version}
            </h2>
            <p>{c.desktopDetail}</p>
            <p>{c.checksumHint} <Link to={studioDownload('checksums')}>SHA256SUMS.txt</Link></p>
            <div className={styles.grid}>
              <DownloadCard
                title={`Windows 11 x64 · EXE / MSI ${status.desktop.windowsVersion}`}
                description={extra.unsigned}
              >
                <DownloadButton href={studioDownload('windowsExe')}>
                  {t.setup}
                </DownloadButton>
                <DownloadButton href={studioDownload('windowsMsi')} secondary>
                  {t.msi}
                </DownloadButton>
              </DownloadCard>
              <DownloadCard
                title={`Android 10+ · APK (${status.android.versionCode})`}
                description={c.androidDetail}
              >
                <DownloadButton href={studioDownload('androidApk')}>Android · APK</DownloadButton>
              </DownloadCard>
              <DownloadCard
                title="macOS · Preview"
                description="Intel / Apple Silicon"
              >
                <DownloadButton href={studioDownload('macArm')}>
                  Apple Silicon DMG
                </DownloadButton>
                <DownloadButton href={studioDownload('macIntel')} secondary>
                  Intel DMG
                </DownloadButton>
              </DownloadCard>
              <DownloadCard
                title="Ubuntu 22.04 / 24.04 · Preview"
                description="x64 · AppImage / DEB"
              >
                <DownloadButton href={studioDownload('linuxAppImage')}>
                  AppImage
                </DownloadButton>
                <DownloadButton href={studioDownload('linuxDeb')} secondary>
                  DEB
                </DownloadButton>
              </DownloadCard>
            </div>
            <p className="margin-top--lg">
              <Link to={status.desktop.releaseUrl}>{c.releaseNotes} · {status.desktop.version}</Link> ·{' '}
              <Link to="/archive">{c.archive}</Link>
            </p>
          </div>
        </section>
        <section className={styles.sectionAlt}>
          <div className={styles.container}>
            <h2>{extra.ios}</h2>
            <p>{c.iosDetail}</p>
            <p>
              <Link to={status.ios.webkitUrl}>WebKit CI · {status.ios.marketingVersion} ({status.ios.build})</Link> ·{' '}
              <Link to="/docs/foundations/ios-ipados-studio">{c.currentDocs}</Link>
            </p>
            <h2 className="margin-top--xl">{c.server} · {status.web.version}</h2>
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
