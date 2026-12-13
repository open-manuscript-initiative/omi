import React from 'react';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import status from '../../content/studio-status.json';
import {STUDIO_SOURCE_RELEASE_NOTES} from '../../studioReleaseVersions';
import {getSiteOrganization} from '../../i18n/siteOrganization';
export default function StudioReleaseStatus() {
  const {i18n} = useDocusaurusContext();
  const c = getSiteOrganization(i18n.currentLocale);
  return (
    <aside className="alert alert--info margin-vert--lg">
      <strong>
        {c.status} · <Link to={STUDIO_SOURCE_RELEASE_NOTES}>{status.source.version}</Link>
      </strong>
      <p>{c.summary} {c.releaseFeatures}</p>
      <small>
        {c.checked}: <time dateTime={status.checkedAt}>{status.checkedAt}</time>
      </small>
      <p className="margin-bottom--none">
        <Link to="/docs/studio/installation-and-updates">{c.installGuide}</Link> ·{' '}
        <Link to="/status">{c.status}</Link> ·{' '}
        <Link to="/docs/governance/roadmap-to-omi-1.0">{c.currentRoadmap}</Link> ·{' '}
        <Link to="/archive">{c.archive}</Link>
      </p>
    </aside>
  );
}
