import React from 'react';
import StudioCandidateReview from '../StudioCandidateReview';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import support from '../../pkpSupport.json';
import status from '../../content/studio-status.json';
import {getSiteOrganization} from '../../i18n/siteOrganization';
import {getGooglePlayCopy} from '../../i18n/googlePlay';
import {studioDownload, windowsStoreVersion} from '../../studioReleaseVersions';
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
      `Build ${status.web.build} · ${status.web.sha.slice(0, 7)} · ${status.web.deployedAt}`,
    ],
    [
      'Android · Google Play',
      status.googlePlay.production.version,
      status.googlePlay.url,
      `${c.playProduction} · ${play.detail} (${status.googlePlay.checkedAt})`,
    ],
    [
      c.android,
      `${status.android.version} (${status.android.versionCode})`,
      studioDownload('androidApk'),
      c.androidDetail,
    ],
    [
      'iOS / iPadOS',
      `${status.ios.marketingVersion} (${status.ios.build})`,
      status.ios.webkitUrl,
      c.iosDetail,
    ],
    [
      c.desktop,
      status.desktop.version,
      status.desktop.releaseUrl,
      `${status.desktop.publishedAt.slice(0, 10)} · MSI ${status.desktop.windowsVersion} · ${c.desktopDetail}`,
    ],
    [
      c.store + ' · Windows 11 x64',
      windowsStoreVersion,
      status.windowsStore.url,
      `${c.storeUpdate} · ${c.storeDetail}`,
    ],
    [
      c.server,
      status.web.version,
      status.candidateReview.containers,
      `Web + API · amd64 / arm64 · sha-${status.web.sha}`,
    ],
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
                <td>
                  {name === c.web && <><Link to={status.web.deploymentUrl}>{c.webDetail}</Link>{' '}</>}
                  {detail}
                  {url === status.windowsStore.url && <> <Link to={status.windowsStore.package.buildUrl}>{c.storePackage}</Link></>}
                  {name === c.desktop && <> <Link to={studioDownload('checksums')}>SHA256SUMS.txt</Link></>}
                </td>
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
