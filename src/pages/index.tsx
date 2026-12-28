import React from 'react';
import Head from '@docusaurus/Head';
import Link from '@docusaurus/Link';
import {usePluginData} from '@docusaurus/useGlobalData';
import Layout from '@theme/Layout';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {getPublicPageCopy} from '../i18n/publicPages';
import {getSiteOrganization} from '../i18n/siteOrganization';
import {getTechnicalTestCopy} from '../i18n/technicalTests.mjs';
import {getGooglePlayCopy} from '../i18n/googlePlay';
import {OMI_OFFICIAL_CONTACT_EMAIL} from '../model/officialContact';
import StudioReleaseStatus from '../components/StudioReleaseStatus';
import OMIEcosystem from '../components/OMIEcosystem';
import RecentStudioDevelopments from '../components/RecentStudioDevelopments';
import status from '../content/studio-status.json';
import styles from './index.module.css';
export default function Home() {
  const {i18n} = useDocusaurusContext();
  const t = getPublicPageCopy(i18n.currentLocale).home;
  const labels = usePluginData('omi-documentation-menu') as Record<string, string>;
  const whyOmi = i18n.currentLocale === 'en'
    ? 'Why do we need OMI?'
    : labels['sidebar.tutorialSidebar.doc.Why do we need OMI?'];
  const c = getSiteOrganization(i18n.currentLocale);
  const technicalTests = getTechnicalTestCopy(i18n.currentLocale);
  const play = getGooglePlayCopy(i18n.currentLocale);
  const localizedUrl = `https://openmanuscript.org/${i18n.currentLocale === 'en' ? '' : `${i18n.currentLocale}/`}`;
  const structuredData = {
    '@context': 'https://schema.org',
    '@graph': [
      {
        '@type': 'Organization',
        '@id': 'https://openmanuscript.org/#organization',
        name: 'Open Manuscript Initiative',
        url: 'https://openmanuscript.org/',
        email: OMI_OFFICIAL_CONTACT_EMAIL,
        logo: 'https://openmanuscript.org/android-chrome-512x512.png',
        sameAs: [
          'https://github.com/open-manuscript-initiative',
          'https://www.facebook.com/share/19AmDMBVoe/',
        ],
      },
      {
        '@type': 'WebSite',
        '@id': 'https://openmanuscript.org/#website',
        url: localizedUrl,
        name: 'Open Manuscript Initiative',
        description: t.description,
        inLanguage: i18n.currentLocale,
        publisher: {'@id': 'https://openmanuscript.org/#organization'},
      },
    ],
  };
  return (
    <Layout title="Open Manuscript Initiative" description={t.description}>
      <Head>
        <script type="application/ld+json">
          {JSON.stringify(structuredData)}
        </script>
      </Head>
      <main className={styles.page}>
        <section className={styles.hero}>
          <div className={styles.logoWrap}>
            <img
              src="/img/omi-hero-light.svg"
              alt="Open Manuscript Initiative"
              className={styles.logo}
            />
          </div>
          <h1>Open Manuscript Initiative</h1>
          <p className={styles.kicker}>{t.kicker}</p>
          <p className={styles.tagline}>{t.tagline}</p>
          <p className={styles.heroDescription}>
            {t.description}
            {whyOmi && <> <Link to="/docs/why-omi"><strong>{whyOmi}</strong></Link></>}
          </p>
          <div className={styles.buttons}>
            <Link className="button button--primary button--lg" to="/studio">
              {c.downloads} · {status.desktop.version}
            </Link>
            <Link className="button button--secondary button--lg" to={status.googlePlay.url}>
              {play.button}
            </Link>
            <Link className="button button--secondary button--lg" to={status.windowsStore.url}>
              {c.store}
            </Link>
            <Link
              className="button button--secondary button--lg"
              to="/docs/vision"
            >
              {t.vision}
            </Link>
          </div>
        </section>
        <section className="container margin-vert--lg" style={{maxWidth: 1050}}>
          <StudioReleaseStatus />
          <p className="margin-top--md"><Link to="/technical-tests">{technicalTests.title}</Link></p>
        </section>
        <section className={styles.introduction}>
          <div className={styles.container}>
            <h2>{t.introTitle}</h2>
            <p className={styles.highlightText}>{t.intro}</p>
          </div>
        </section>
        <OMIEcosystem />
        <RecentStudioDevelopments />
        <section className={styles.principles}>
          <div className={styles.container}>
            <h2>{t.featuresTitle}</h2>
            <div className={styles.principleGrid}>
              {t.features.map((feature) => (
                <article className={styles.principleCard} key={feature}>
                  <h3>{feature}</h3>
                </article>
              ))}
            </div>
          </div>
        </section>
        <section className={styles.cta}>
          <h2>{c.support}</h2>
          <p>{c.free}</p>
          <div className={styles.buttons}>
            <Link className="button button--primary" to="/support">
              {c.support}
            </Link>
            <Link className="button button--secondary" to="/archive">
              {c.archive}
            </Link>
          </div>
        </section>
      </main>
    </Layout>
  );
}
