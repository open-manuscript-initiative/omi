import React from 'react';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import status from '../../content/studio-status.json';
import {getSiteOrganization} from '../../i18n/siteOrganization';
import {STUDIO_PUBLISHED_RELEASE_NOTES} from '../../studioReleaseVersions';

export default function StudioCandidateReview() {
  const {i18n} = useDocusaurusContext();
  const c = getSiteOrganization(i18n.currentLocale);
  const review = status.candidateReview;
  return (
    <section>
      <h2>{c.verified} · {status.source.version} · {review.sha.slice(0, 7)}</h2>
      <p>{c.releaseFeatures} {c.wordExchange} <Link to={STUDIO_PUBLISHED_RELEASE_NOTES}>{c.releaseNotes}</Link></p>
      <ul>
        <li>{c.nativeResult} <Link to={review.windows}>Windows EXE → MSI</Link> · <Link to={review.native}>Tauri CI</Link></li>
        <li>{c.androidResult} <Link to={review.android}>APK · {status.android.versionCode}</Link> · <Link to={status.googlePlay.production.submissionUrl}>Google Play · {status.googlePlay.production.versionCode}</Link></li>
        <li>{c.toolsResult} <Link to={review.localTools}>Docker · TeX</Link></li>
        <li>{c.pkpResult} <Link to={review.pkp}>OJS / OMP CI · {review.sha.slice(0, 7)}</Link></li>
        <li>{c.readinessResult} <Link to={review.readiness}>1.0 Readiness</Link> · <Link to={review.e02}>E02 · {review.sha.slice(0, 7)}</Link></li>
        <li><Link to="/technical-tests">{c.testResults}</Link></li>
      </ul>
    </section>
  );
}
