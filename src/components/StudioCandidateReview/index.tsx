import React from 'react';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import status from '../../content/studio-status.json';
import {getSiteOrganization} from '../../i18n/siteOrganization';
import {STUDIO_SOURCE_RELEASE_NOTES} from '../../studioReleaseVersions';

export default function StudioCandidateReview() {
  const {i18n} = useDocusaurusContext();
  const c = getSiteOrganization(i18n.currentLocale);
  const review = status.candidateReview;
  return (
    <section>
      <h2>{c.verified} · {status.source.version}</h2>
      <p>{c.releaseFeatures} <Link to={STUDIO_SOURCE_RELEASE_NOTES}>{c.releaseNotes}</Link></p>
      <ul>
        <li>{c.nativeResult} <Link to={review.windows}>Windows EXE → MSI</Link> · <Link to={review.native}>Tauri CI</Link></li>
        <li>{c.pickerResult} <Link to={review.androidPicker}>Android · GraphML</Link></li>
        <li>{c.pkpResult} <Link to={review.pkp}>OJS / OMP CI · {review.pkpSha.slice(0, 7)}</Link></li>
        <li>{c.readinessResult} <Link to={review.readiness}>1.0 Readiness</Link></li>
      </ul>
    </section>
  );
}
