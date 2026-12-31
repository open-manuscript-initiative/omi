import React from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import status from '../content/studio-status.json';
import {getSiteOrganization} from '../i18n/siteOrganization';
import evidence from '../content/technical-test-results.json';
import {getTechnicalTestCopy} from '../i18n/technicalTests.mjs';
import styles from './technical-tests.module.css';

const repo = 'https://github.com/open-manuscript-initiative/open-manuscript-studio';
const runUrl = (run: number) => `${repo}/actions/runs/${run}`;

export default function TechnicalTestsPage() {
  const {i18n} = useDocusaurusContext();
  const locale = ['hu', 'de'].includes(i18n.currentLocale) ? i18n.currentLocale : 'en';
  const t = getTechnicalTestCopy(locale);
  const c = getSiteOrganization(locale);
  const review = status.candidateReview;
  const store = status.windowsStore.package;
  const checks = [
    [t.webBuild, status.web.deploymentUrl, `Build ${status.web.build}`],
    ['Web + API · amd64 / arm64', review.containers, status.web.sha.slice(0, 7)],
    ['Windows · Linux · macOS', review.native, c.nativeResult],
    ['Windows · MSIX x64', store.buildUrl, `${store.version} · ${t.msixChecks} · ${store.checks.packaging} / ${store.checks.receiver} / ${store.checks.native}`],
    ['Android · APK', review.android, String(review.apkVersionCode)],
    ['Android · AAB', status.googlePlay.bundle.buildUrl, `${status.googlePlay.bundle.versionCode} · ${c.internalTest}`],
    [t.workflows.readiness[0], review.strictReadiness, review.sha.slice(0, 7)],
    ['DOCX · Chromium', review.manuscripts, c.manuscriptChecks],
    ['iOS / iPadOS · WebKit', status.ios.webkitUrl, `${status.ios.webkitChecks} · iPhone 13 · iPad (7) · Linux`],
    ['OJS / OMP', review.pkp, c.pkpResult],
    [t.tools, review.localTools, c.toolsResult],
    [t.workflows.press[0], review.press, t.workflows.press[1]],
    ['OMI-SPEC-320', review.spec320, t.workflows.spec320[1]],
    ['CodeQL', review.codeql, t.workflows.codeql[1]],
  ];
  const number = new Intl.NumberFormat(locale);
  const decimal = new Intl.NumberFormat(locale, {minimumFractionDigits: 2, maximumFractionDigits: 2});
  const fmt = (n: number) => number.format(n);
  const ms = (n: number) => decimal.format(n);
  const {candidate, e02, workflows, docx, pagination, pkp, msix, glib} = evidence;
  const tauriRun = workflows.find(w => w.id === 'tauri')!.run;
  const counts = [
    [e02.workflowPassed, e02.workflowTotal, t.workflowCount],
    [e02.archivesVerified, e02.archivesTotal, t.archiveCount],
    [e02.installerHashesMatched, e02.installerHashesTotal, t.installerCount],
  ] as const;
  const runLink = (run: number) => <a href={runUrl(run)}>{t.run} #{run}</a>;

  return (
    <Layout title={t.title} description={t.intro}>
      <main className={styles.page} lang={locale}>
        <header className={styles.header}>
          <div className={styles.container}>
            <h1>{t.title}</h1>
            <p className={styles.lead}>{t.intro}</p>
            <dl className={styles.identity}>
              <div><dt>{c.version}</dt><dd>{status.source.version}</dd></div>
              <div><dt>{c.checked}</dt><dd><time dateTime={status.checkedAt}>{status.checkedAt}</time></dd></div>
              <div><dt>{t.commit}</dt><dd><a href={status.source.url}><code>{review.sha}</code></a></dd></div>
            </dl>
          </div>
        </header>

        <div className={styles.container}>
          <section aria-labelledby="latest" className={styles.section}>
            <h2 id="latest">{t.current} · {status.source.version}</h2>
            <div className={styles.tableScroll} role="region" aria-labelledby="latest" tabIndex={0}>
              <table className={styles.table}>
                <thead><tr><th scope="col">{t.workflow}</th><th scope="col">{t.result}</th><th scope="col">{c.detail}</th></tr></thead>
                <tbody>
                  {checks.map(([name, url, detail]) => (
                    <tr key={name}>
                      <th scope="row"><a href={url}>{name}</a></th>
                      <td className={styles.pass}>{t.pass}</td>
                      <td>{detail}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <aside className={styles.notice}>
              <p>{c.readinessResult}</p>
              <a href={review.readiness}>1.0 Readiness</a> · <Link to="/status">{t.status}</Link>
              <p>
                <a href={status.desktop.releaseUrl}>{c.desktopTitle} · {status.desktop.version}</a>
                {' · '}<a href={status.desktop.e02}>E02 · {status.desktop.sha.slice(0, 7)}</a>
                {' · '}<a href={status.desktop.publication}>{c.publication} · {status.desktop.publishedAt.slice(0, 10)}</a>
                <br />{c.e02Summary}
              </p>
            </aside>
          </section>

          <section className={styles.section} aria-labelledby="previous">
            <h2 id="previous">{t.earlier} · {candidate.version}</h2>
            <p>{t.earlierDetail}</p>
            <dl className={styles.identity}>
              <div><dt>{t.candidate}</dt><dd>{candidate.version}</dd></div>
              <div><dt>{t.date}</dt><dd><time dateTime={candidate.date}>{candidate.date}</time></dd></div>
              <div><dt>{t.commit}</dt><dd><a href={`${repo}/commit/${candidate.sha}`}><code>{candidate.sha}</code></a></dd></div>
            </dl>
          </section>

          <section aria-labelledby="e02" className={styles.section}>
            <h2 id="e02">{t.e02} · {candidate.version}</h2>
            <div className={styles.metrics}>
              {counts.map(([passed, total, label]) => (
                <div className={styles.metric} key={label}>
                  <strong>{passed}/{total}</strong>
                  <span>{label}</span>
                </div>
              ))}
            </div>
            <div className={styles.notice}>
              <strong>{t.review} — <code>{e02.status}</code></strong>
              <p>{t.reviewNote}</p>
              {runLink(e02.run)}
            </div>
            <div className={styles.tableScroll} role="region" aria-labelledby="e02" tabIndex={0}>
              <table className={styles.table}>
                <thead><tr><th scope="col">{t.workflow}</th><th scope="col">{t.result}</th><th scope="col">{t.source}</th></tr></thead>
                <tbody>
                  {workflows.map(w => {
                    const [label, detail] = t.workflows[w.id as keyof typeof t.workflows];
                    return <tr key={w.id}><th scope="row">{label}<small className={styles.detail}>{detail}</small></th><td className={styles.pass}>{t.pass}</td><td><a href={runUrl(w.run)}>#{w.run}</a></td></tr>;
                  })}
                </tbody>
              </table>
            </div>
          </section>

          <section className={styles.section} aria-labelledby="docx">
            <h2 id="docx">{t.docx} · {candidate.version}</h2>
            <p>{t.docxIntro} <code>{docx.environment}</code></p>
            <div className={styles.tableScroll} role="region" aria-labelledby="docx" tabIndex={0}>
              <table className={styles.table}>
                <thead><tr>{[t.words, t.fileSize, t.importing, t.firstModel, t.rss, t.roundtrip].map(s => <th key={s} scope="col">{s}</th>)}</tr></thead>
                <tbody>{docx.rows.map(r => <tr key={r.targetWords}>
                  <th scope="row">{fmt(r.targetWords)}</th><td>{fmt(r.bytes)}</td><td>{ms(r.importMs)}</td><td className={styles.emphasis}>{ms(r.firstModelMs)}</td><td>{ms(r.rssMiB)}</td><td className={styles.pass}>{r.semanticRoundtrip ? t.pass : '—'}</td>
                </tr>)}</tbody>
              </table>
            </div>
            <p className={styles.muted}>{t.modelLimits}</p>
            <p>{runLink(docx.run)} · <a href={`${repo}/blob/${candidate.sha}/scripts/benchmark-docx-import.ts`}>{t.script}</a></p>
            <aside className={styles.note}>
              <h3>{t.wordTitle}</h3>
              <p>{t.wordNote}</p>
              <a href="https://support.benchmarks.ul.com/support/solutions/articles/44002171213-word-test">{t.wordSource}</a>
            </aside>
          </section>

          <section className={styles.section} aria-labelledby="pagination">
            <h2 id="pagination">{t.pagination} · {candidate.version}</h2>
            <p>{t.paginationIntro}</p>
            <div className={styles.tableScroll} role="region" aria-labelledby="pagination" tabIndex={0}>
              <table className={styles.table}>
                <thead><tr>{[t.blocks, t.notes, t.pages, t.cold, t.warm, t.incremental].map(s => <th key={s} scope="col">{s}</th>)}</tr></thead>
                <tbody>{pagination.rows.map(r => <tr key={`${r.blocks}-${r.notes}`}>
                  <th scope="row">{fmt(r.blocks)}</th><td>{r.notes ? t.yes : t.no}</td><td>{fmt(r.pages)}</td><td>{ms(r.coldMs)}</td><td>{ms(r.warmMs)}</td><td>{ms(r.incrementalMs)}</td>
                </tr>)}</tbody>
              </table>
            </div>
            <p className={styles.muted}>{t.paginationLimits}</p>
            <p>{runLink(pagination.run)} · <a href={`${runUrl(pagination.run)}/artifacts/${pagination.artifact}`}>{t.artifact}</a></p>
          </section>

          <section className={styles.section} aria-labelledby="pkp">
            <h2 id="pkp">{t.integrations} · {candidate.version}</h2>
            <div className={styles.tableScroll} role="region" aria-labelledby="pkp" tabIndex={0}>
              <table className={styles.table}>
                <thead><tr>{[t.versions, t.ojs, t.writeback, t.omp].map(s => <th scope="col" key={s}>{s}</th>)}</tr></thead>
                <tbody>{pkp.versions.map(v => <tr key={v}><th scope="row">{v}</th><td className={styles.pass}>{pkp.ojsChecks}/{pkp.ojsChecks}</td><td className={styles.pass}>{pkp.reviewWritebackChecks}/{pkp.reviewWritebackChecks}</td><td className={styles.pass}>{t.pass}</td></tr>)}</tbody>
              </table>
            </div>
            <p>{t.pkpNote}</p>
            <p>{t.plugin}: <a href={`https://github.com/open-manuscript-initiative/omi-ojs-plugin/commit/${pkp.pluginSha}`}><code>{pkp.pluginSha}</code></a></p>
            <p>{runLink(pkp.run)}</p>
          </section>

          <section className={styles.section} aria-labelledby="dependencies">
            <h2 id="dependencies">{t.security} · {candidate.version}</h2>
            <div className={styles.cards}>
              <article className={styles.card}>
                <h3>{t.glib}</h3>
                <p><code>glib {glib.lockedVersion}</code> · <a href={`https://rustsec.org/advisories/${glib.advisory}.html`}>{glib.advisory}</a></p>
                <p>{t.glibNote}</p>
                <p><a href={`${repo}/issues/${glib.issue}`}>#{glib.issue}</a> · <a href={`${runUrl(tauriRun)}/job/${glib.linuxJob}`}>Linux CI</a></p>
              </article>
              <article className={styles.card}>
                <h3>{t.msix}</h3>
                <p><code>{msix.packageVersion} · x64</code></p>
                <p className={styles.pass}>{msix.packagingChecks}/{msix.packagingChecks} · {msix.receiverChecks}/{msix.receiverChecks} · {msix.nativeChecks}/{msix.nativeChecks}</p>
                <p>{t.msixChecks}</p>
                <p>{t.msixNote}</p>
                <p>{runLink(msix.run)}</p>
              </article>
            </div>
          </section>

          <section className={styles.section} aria-labelledby="limits">
            <h2 id="limits">{t.boundaries} · {candidate.version}</h2>
            <ul>{t.limits.map(item => <li key={item}>{item}</li>)}</ul>
            <Link to="/status" className="button button--secondary">{t.status}</Link>
          </section>
        </div>
      </main>
    </Layout>
  );
}
