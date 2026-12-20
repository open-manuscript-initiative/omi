import React from 'react';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {getSiteOrganization} from '../../i18n/siteOrganization';
export default function RecentStudioDevelopments() {
  const {i18n} = useDocusaurusContext();
  const c = getSiteOrganization(i18n.currentLocale);
  return (
    <section
      className="container margin-vert--xl"
      aria-labelledby="studio-capabilities"
    >
      <h2 id="studio-capabilities">{c.capabilities}</h2>
      <p>{c.capabilitiesIntro}</p>
      <div className="row">
        {c.guides.map(([title, description, href]) => (
          <article className="col col--6 margin-bottom--lg" key={href}>
            <div className="card padding--lg">
              <h3>
                <Link to={href}>{title}</Link>
              </h3>
              <p>{description}</p>
              {i18n.currentLocale === 'hu' && href === '/docs/studio/research-modules' && (
                <a href="/hu/kutatasi-modulok/">Modulnyilvántartás és tesztek</a>
              )}
            </div>
          </article>
        ))}
      </div>
      <Link to="/archive">{c.archive}</Link>
    </section>
  );
}
