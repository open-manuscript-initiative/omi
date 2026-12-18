import React from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {getSiteOrganization} from '../i18n/siteOrganization';
import {getTechnicalTestCopy} from '../i18n/technicalTests.mjs';
import CurrentStudioStatus from '../components/CurrentStudioStatus';
export default function StatusPage() {
  const {i18n} = useDocusaurusContext();
  const c = getSiteOrganization(i18n.currentLocale);
  const technicalTests = getTechnicalTestCopy(i18n.currentLocale);
  return (
    <Layout title={c.status} description={c.intro}>
      <main className="container margin-vert--xl" style={{maxWidth: 1050}}>
        <h1>{c.status}</h1>
        <CurrentStudioStatus />
        <p className="margin-top--lg"><Link to="/technical-tests" className="button button--secondary">{technicalTests.title}</Link></p>
      </main>
    </Layout>
  );
}
