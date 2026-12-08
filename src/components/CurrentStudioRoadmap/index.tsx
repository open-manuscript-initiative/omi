import React from 'react';
import StudioCandidateReview from '../StudioCandidateReview';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {getSiteOrganization} from '../../i18n/siteOrganization';
import status from '../../content/studio-status.json';
export default function CurrentStudioRoadmap() {
  const {i18n} = useDocusaurusContext();
  const c = getSiteOrganization(i18n.currentLocale);
  return (
    <>
      <p>
        <strong>{c.summary}</strong>
      </p>
      <p>
        {c.checked}: {status.checkedAt}
      </p>
      <StudioCandidateReview />
      <h2>{c.next}</h2>
      <ol>
        {c.priorities.map((x) => (
          <li key={x}>{x}</li>
        ))}
      </ol>
      <h2>{c.standards}</h2>
      <p>{c.standardsState}</p>
      <p>
        <Link to="/docs/governance/implementation-status-matrix">{c.matrix}</Link> ·{' '}
        <Link to="/docs/governance/specification-lifecycle">
          {c.lifecycle}
        </Link>{' '}
        ·{' '}
        <Link to="/docs/governance/specification-registry">
          {c.registry}
        </Link>
      </p>
      <p>
        <Link to="/docs/governance/studio-1.0-architecture/refactoring-pr-plan">
          {c.implementationPlan}
        </Link>{' '}
        ·{' '}
        <Link to="/docs/governance/studio-1.0-architecture/pkp-support-2026-11-07">
          {c.pkpAcceptance}
        </Link>
      </p>
      <p>
        <Link to="/status">{c.status}</Link> ·{' '}
        <Link to="/docs/archive/roadmap-to-omi-1.0-2026-12-02">
          {c.preserved}
        </Link>{' '}
        · <Link to="/archive">{c.archive}</Link>
      </p>
    </>
  );
}
