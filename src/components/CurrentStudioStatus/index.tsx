import React from 'react';
import StudioCandidateReview from '../StudioCandidateReview';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import support from '../../pkpSupport.json';
import status from '../../content/studio-status.json';
import {getSiteOrganization} from '../../i18n/siteOrganization';
import {getGooglePlayCopy} from '../../i18n/googlePlay';
import styles from './styles.module.css';
export default function CurrentStudioStatus() {
  const {i18n} = useDocusaurusContext();
  const c = getSiteOrganization(i18n.currentLocale);
  const play = getGooglePlayCopy(i18n.currentLocale);
  const supportedVersions = (platform: string) =>
    support.targets.find(target => target.platform === platform)!.versions.join(' / ');
  const rows = [
    [
      c.source,
      status.source.version,
      status.source.url,
      `${c.sourceDetail} (${status.source.sha})`,
    ],
    [
      c.web,
      status.web.version,
      status.web.url,
      `${c.webDetail} Build ${status.web.build} · ${status.web.sha} · ${status.web.builtAt}`,
    ],
    [
      'Android · Google Play',
      play.button,
      status.googlePlay.url,
      `${play.detail} (${status.googlePlay.checkedAt})`,
    ],
    [
      c.playInternal,
      `${status.googlePlay.internal.version} (${status.googlePlay.internal.versionCode})`,
      status.googlePlay.internal.buildUrl,
      'Google Play · AAB',
    ],
    [
      c.android,
      `${status.android.version} (${status.android.versionCode})`,
      status.android.artifactUrl,
      c.androidDetail,
    ],
    [
      c.candidateBuilds,
      status.desktop.candidate.version,
      status.desktop.candidate.buildUrl,
      'Windows · Linux · macOS',
    ],
    [
      c.desktop,
      status.desktop.version,
      status.desktop.releaseUrl,
      c.desktopDetail,
    ],
    [c.store, c.storeVersion, status.windowsStore.url, c.storeDetail],
    [
      c.ojs,
      status.plugins.ojs.packageVersion,
      status.plugins.ojs.url,
      `OJS ${supportedVersions('OJS')}`,
    ],
    [
      c.omp,
      status.plugins.omp.packageVersion,
      status.plugins.omp.url,
      `OMP ${supportedVersions('OMP')} · Preview`,
    ],
  ];
  return (
    <>
      <p>
        <strong>{c.summary}</strong>
      </p>
      <p>{c.intro}</p>
      <p>
        {c.checked}: <time dateTime={status.checkedAt}>{status.checkedAt}</time>
      </p>
      <h2 id="versions">{c.channels}</h2>
      <div
        className={styles.tableScroll}
        role="region"
        aria-label={c.channels}
        tabIndex={0}
      >
        <table className={styles.table}>
          <thead>
            <tr>
              <th scope="col">{c.channel}</th>
              <th scope="col">{c.version}</th>
              <th scope="col">{c.detail}</th>
            </tr>
          </thead>
          <tbody>
            {rows.map(([name, version, url, detail]) => (
              <tr key={name}>
                <th scope="row">{name}</th>
                <td>
                  <Link to={url}>{version}</Link>
                </td>
                <td>{detail}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <StudioCandidateReview />
      <h2 id="support">{c.scope}</h2>
      <ul>
        {c.limits.map((x) => (
          <li key={x}>{x}</li>
        ))}
      </ul>
      <h2 id="next">{c.next}</h2>
      <ol>
        {c.priorities.map((x) => (
          <li key={x}>{x}</li>
        ))}
      </ol>
      <p>
        <Link to="/studio">{c.downloads}</Link> ·{' '}
        <Link to="/docs/governance/roadmap-to-omi-1.0">{c.roadmap}</Link> ·{' '}
        <Link to="/archive">{c.archive}</Link>
      </p>
    </>
  );
}
