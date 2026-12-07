import React, {useState} from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import entries from '../content/site-archive.json';
import {selectArchiveEntries} from '../content/archive.mjs';
import {getSiteOrganization} from '../i18n/siteOrganization';
export default function ArchivePage() {
  const {i18n} = useDocusaurusContext();
  const c = getSiteOrganization(i18n.currentLocale);
  const [query, setQuery] = useState('');
  const search =
    i18n.currentLocale === 'hu'
      ? 'Keresés cím, dátum vagy verzió szerint'
      : i18n.currentLocale === 'de'
        ? 'Nach Titel, Datum oder Version suchen'
        : 'Search by title, date or version';
  const none =
    i18n.currentLocale === 'hu'
      ? 'Nincs találat.'
      : i18n.currentLocale === 'de'
        ? 'Keine Treffer.'
        : 'No matching records.';
  const visible = selectArchiveEntries(entries, {
    query,
    locale: i18n.currentLocale,
  });
  return (
    <Layout title={c.archiveTitle} description={c.archiveIntro}>
      <main className="container margin-vert--xl" style={{maxWidth: 1050}}>
        <h1>{c.archiveTitle}</h1>
        <p>{c.archiveIntro}</p>
        <p>
          <Link to="/status">{c.status}</Link> ·{' '}
          <Link to="/docs/vision">{c.currentDocs}</Link>
        </p>
        <label htmlFor="archive-search">{search}</label>
        <input
          id="archive-search"
          type="search"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          style={{
            display: 'block',
            width: '100%',
            padding: '.75rem',
            marginBlock: '.5rem 2rem',
          }}
        />
        <div aria-live="polite">{!visible.length && <p>{none}</p>}</div>
        {(['updates', 'releases', 'snapshots'] as const).map((kind) => {
          const group = visible.filter((x) => x.kind === kind);
          return group.length ? (
            <section key={kind}>
              <h2>{c[kind]}</h2>
              <ul>
                {group.map((entry) => (
                  <li key={entry.id} className="margin-bottom--md">
                    <time dateTime={entry.date}>{entry.date}</time>
                    {' · '}
                    <Link to={entry.url}>
                      {entry.title[i18n.currentLocale] ?? entry.title.en}
                    </Link>
                  </li>
                ))}
              </ul>
            </section>
          ) : null;
        })}
      </main>
    </Layout>
  );
}
