import React from 'react';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {getSiteOrganization} from '../../i18n/siteOrganization';
export default function ArchiveNotice({date}: {date?: string}) {
  const {i18n} = useDocusaurusContext();
  const c = getSiteOrganization(i18n.currentLocale);
  return (
    <aside
      className="alert alert--warning margin-bottom--lg"
      aria-label={c.archiveNotice}
    >
      <strong>
        {c.archiveNotice}
        {date ? ` · ${date}` : ''}
      </strong>
      <p>{c.archiveWarning}</p>
      <Link to="/status">{c.status}</Link> ·{' '}
      <Link to="/archive">{c.archive}</Link>
    </aside>
  );
}
