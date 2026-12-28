import React from 'react';
import { usePluginData } from '@docusaurus/useGlobalData';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {useStudioCiStatus, StudioCiSummary, StudioCiCell, studioCiLabels} from '../StudioCiStatus';

const github = 'https://github.com/open-manuscript-initiative/omi';
const studio = 'https://github.com/open-manuscript-initiative/open-manuscript-studio';
const evidenceUrl = 'https://openmanuscript.org/evidence/';
const dictionary = {
  en: {
    title: 'Implementation and conformance evidence',
    boundary: 'Reference-suite results are bounded checks of the named OMI test files, not a certificate of Studio or full specification conformance. Implementation evidence is version- and commit-pinned; a successful test or changed file does not establish complete support.',
    spec: 'Specification', implementation: 'Documented implementation', tests: 'Reference test results', evidence: 'Studio / scoped evidence',
    partial: 'Partial, version-linked evidence', historical: 'Earlier or unversioned partial evidence', related: 'Related evidence only', unverified: 'Not verified',
    passed: 'Passed', failed: 'Failed', incomplete: 'Incomplete', error: 'Execution error', 'not-run': 'Not run', unmapped: 'No suite mapped',
    pass: 'passed', fail: 'failed', skipped: 'skipped', cancelled: 'cancelled', todo: 'todo', unknown: 'unknown',
    shared: 'shared suite', current: 'Source digest matches', different: 'Different draft/source', versionOnly: 'Version only; source digest not available', unversioned: 'Draft version not recorded',
    changed: 'Review candidate in latest accepted Studio interval', through: 'Last accepted Studio revision', run: 'Reference run', at: 'Run time (UTC)', commit: 'OMI commit', results: 'Machine-readable status (JSON)',
    bounded: 'Bounded source review', architectural: 'Architecture review', unchanged: 'No new claim', 'core-observation': 'Archived Studio cases', 'scoped-observation': 'Scoped observation',
    requirements: 'Normative requirement IDs', review: 'Evidence and test details', noEvidence: 'No accepted evidence', latest: 'Latest public CI runs',
  },
  hu: {
    title: 'Megvalósítás és megfelelőségi bizonyítékok',
    boundary: 'A referenciatesztek a megnevezett OMI-tesztfájlok korlátozott vizsgálatai, nem a Stúdió vagy a teljes specifikáció megfelelőségi tanúsítványai. A megvalósítási bizonyítékok verzióhoz és commit-hoz kötöttek; egy sikeres teszt vagy fájlváltozás nem igazol teljes támogatást.',
    spec: 'Specifikáció', implementation: 'Dokumentált megvalósítás', tests: 'Referenciatesztek eredménye', evidence: 'Stúdió- és részvizsgálati bizonyítékok',
    partial: 'Részleges, verzióhoz kötött bizonyíték', historical: 'Korábbi vagy verzió nélküli részleges bizonyíték', related: 'Csak kapcsolódó bizonyíték', unverified: 'Nincs igazolva',
    passed: 'Sikeres', failed: 'Sikertelen', incomplete: 'Hiányos', error: 'Futtatási hiba', 'not-run': 'Nem futott', unmapped: 'Nincs hozzárendelt tesztcsomag',
    pass: 'sikeres', fail: 'sikertelen', skipped: 'kihagyott', cancelled: 'megszakított', todo: 'függő', unknown: 'ismeretlen',
    shared: 'közös tesztcsomag', current: 'A forrás hash-e egyezik', different: 'Eltérő tervezet/forrás', versionOnly: 'Csak a verzió ismert; forráshash nincs', unversioned: 'A tervezet verziója nincs rögzítve',
    changed: 'Ellenőrzendő a legutóbbi elfogadott Stúdió-intervallumban', through: 'Legutóbbi elfogadott Stúdió-revízió', run: 'Referenciafuttatás', at: 'Futtatás ideje (UTC)', commit: 'OMI-commit', results: 'Géppel olvasható állapot (JSON)',
    bounded: 'Korlátozott forrásvizsgálat', architectural: 'Architekturális vizsgálat', unchanged: 'Nincs új állítás', 'core-observation': 'Archivált Stúdió-esetek', 'scoped-observation': 'Korlátozott megfigyelés',
    requirements: 'Normatív követelményazonosítók', review: 'Bizonyítékok és tesztrészletek', noEvidence: 'Nincs elfogadott bizonyíték', latest: 'Legutóbbi nyilvános CI-futások',
  },
  de: {
    title: 'Implementierungs- und Konformitätsnachweise',
    boundary: 'Die Referenztests prüfen begrenzte OMI-Testbereiche, nicht die vollständige Konformität von Studio oder der Spezifikation. Implementierungsnachweise sind an Versionen und Commits gebunden; ein bestandener Test oder eine Dateiänderung belegt keine vollständige Unterstützung.',
    spec: 'Spezifikation', implementation: 'Dokumentierte Implementierung', tests: 'Referenztestergebnisse', evidence: 'Studio- und Teilnachweise',
    partial: 'Teilnachweis mit Versionsbezug', historical: 'Älterer oder nicht versionierter Teilnachweis', related: 'Nur verwandte Nachweise', unverified: 'Nicht verifiziert',
    passed: 'Bestanden', failed: 'Fehlgeschlagen', incomplete: 'Unvollständig', error: 'Ausführungsfehler', 'not-run': 'Nicht ausgeführt', unmapped: 'Keine Tests zugeordnet',
    pass: 'bestanden', fail: 'fehlgeschlagen', skipped: 'übersprungen', cancelled: 'abgebrochen', todo: 'offen', unknown: 'unbekannt',
    shared: 'Gemeinsame Testsuite', current: 'Quellhash stimmt überein', different: 'Anderer Entwurf/Quelle', versionOnly: 'Nur Version; kein Quellhash', unversioned: 'Entwurfsversion nicht erfasst',
    changed: 'Prüfkandidat im letzten akzeptierten Studio-Intervall', through: 'Letzte akzeptierte Studio-Revision', run: 'Referenzlauf', at: 'Laufzeit (UTC)', commit: 'OMI-Commit', results: 'Maschinenlesbarer Status (JSON)',
    bounded: 'Begrenzte Quellprüfung', architectural: 'Architekturprüfung', unchanged: 'Keine neue Aussage', 'core-observation': 'Archivierte Studio-Fälle', 'scoped-observation': 'Begrenzte Beobachtung',
    requirements: 'Normative Anforderungs-IDs', review: 'Nachweise und Testdetails', noEvidence: 'Keine akzeptierten Nachweise', latest: 'Neueste öffentliche CI-Läufe',
  },
};

function Counts({ counts, t }) {
  if (!counts) return null;
  return <span> · {Object.entries(counts).filter(([key]) => key !== 'tests')
    .map(([key, n]) => n + ' ' + (t[key] || key)).join(', ')}</span>;
}
function studioLabel(entry) {
  return entry.studioVersion ? 'Studio ' + entry.studioVersion : 'Studio PR #' + entry.pullRequest;
}
function StudioTests({ model, t }) {
  return model.evidence.filter(e => e.studioVersion || e.pullRequest).map(entry =>
    <div key={entry.file}><small>
      <a href={studio + '/actions/runs/' + entry.run + '/job/' + entry.job}>{studioLabel(entry)}</a>
      {' · '}{entry.cases.pass}/{entry.cases.tests} {t.pass}
    </small></div>);
}
function Evidence({ model, t, locale }) {
  return model.evidence.length ? <ul>{model.evidence.map((entry, i) =>
    <li key={entry.file + ':' + i}>
      <a href={evidenceUrl + entry.file}>{entry.kind === 'partial' ? t.historical : t[entry.kind] || entry.kind}</a>
      {' · '}{entry.date || '—'}{' · '}{entry.version || '—'}{' · '}
      <a href={studio + '/commit/' + entry.commit}>{entry.commit.slice(0, 8)}</a>
      {' · '}{entry.sourceMatch === true ? t.current : entry.sourceMatch === false ? t.different :
        entry.version ? t.versionOnly : t.unversioned}
      {entry.scope && <> · {entry.scope}</>}
      {entry.studioVersion || entry.pullRequest ? <>
        <div>{studioLabel(entry)} · {entry.files.map((file, i) =>
          <React.Fragment key={file}>{i > 0 && ', '}<a href={studio + '/blob/' + entry.commit + '/' + file}>{file.slice(6)}</a></React.Fragment>)}</div>
        {entry.requirements.length > 0 && <div>{entry.requirements.join(', ')}</div>}
      </> : <Counts counts={entry.cases} t={t} />}
      {entry.note && <div>{entry.note[locale] || entry.note.en}</div>}
    </li>)}</ul> : <p>{t.noEvidence}</p>;
}
function ReferenceChanges({snapshot, model, t, locale}) {
  const prior = snapshot.referenceComparison;
  const row = prior?.models?.find(m => m.identifier === model.identifier);
  if (!prior || !/^[a-f0-9]{40}$/.test(prior.previousCommit)) return null;
  const labels = studioCiLabels(locale);
  const title = locale === 'hu' ? 'Változások az előző publikált referenciafuttatáshoz képest' :
    locale === 'de' ? 'Änderungen gegenüber dem vorherigen veröffentlichten Referenzlauf' : 'Changes since the previous published reference run';
  if (!row?.changes?.length) return <p><small>{title}: {row?.comparable ? labels.unchanged : labels['not-comparable']} · <a href={github + '/commit/' + prior.previousCommit}>{prior.previousCommit.slice(0,12)}</a></small></p>;
  return <details><summary>{title}</summary>
    <p><small><a href={github + '/commit/' + prior.previousCommit}>{prior.previousCommit.slice(0,12)}</a> · {prior.previousGeneratedAt}</small></p>
    <ul>{row.changes.map(c => <li key={c.path}><strong className={['regression','lost-verification'].includes(c.kind)?'text--danger':undefined}>{labels[c.kind]}</strong>
      {' · '}{c.path}: {t[c.previousStatus]} → {t[c.status]}
      <div><small>{t[ c.previousStatus ]}<Counts counts={c.previousCounts} t={t}/> → {t[c.status]}<Counts counts={c.counts} t={t}/></small></div>
    </li>)}</ul>
  </details>;
}
function Tests({ model, t, commit }) {
  return model.suites.length ? <ul>{model.suites.map(suite =>
    <li key={suite.path}>
      <a href={github + '/blob/' + (commit || 'main') + '/' + suite.path}>{suite.path.replace(/^tests\//, '')}</a>
      {': '}<strong>{t[suite.status]}</strong><Counts counts={suite.counts} t={t} />
      {suite.shared && <> · {t.shared}</>}
    </li>)}</ul> : <p>{t.unmapped}</p>;
}
export default function SpecStatus({ permalink }) {
  const snapshot = usePluginData('omi-spec-status');
  const {i18n: {currentLocale: locale, defaultLocale}} = useDocusaurusContext();
  const t = dictionary[locale] || dictionary.en;
  const route = (permalink || '').replace(/\/?$/, '/');
  const all = /\/docs\/governance\/(specification-registry|implementation-status-matrix)\/$/.test(route);
  const model = snapshot.models.find(m => route.endsWith(m.url));
  const live = useStudioCiStatus(Boolean(all || model));
  const liveLabels = studioCiLabels(locale);
  if (!all && !model) return null;
  const localUrl = url => (locale === defaultLocale ? '' : '/' + locale) + url;
  return <section aria-label={t.title} className="margin-bottom--lg" data-omi-spec-status={all ? 'all' : model.identifier}>
    <h2>{t.title}</h2>
    <p>{t.boundary}</p>
    <p><small>
      {snapshot.generatedAt && <>{t.at}: {snapshot.generatedAt} · </>}
      {snapshot.commit && <>{t.commit}: <a href={github + '/commit/' + snapshot.commit}>{snapshot.commit.slice(0, 12)}</a> · </>}
      {snapshot.studioThrough && <>{t.through}: <a href={studio + '/commit/' + snapshot.studioThrough}>{snapshot.studioThrough.slice(0, 12)}</a> · </>}
      {snapshot.run && <><a href={github + '/actions/runs/' + snapshot.run}>{t.run}</a> · </>}
      <a href={github + '/actions/workflows/website-build.yml'}>{t.latest}</a>
      {snapshot.generatedAt && <> · <a href={evidenceUrl + 'current-spec-status.json'}>{t.results}</a></>}
    </small></p>
    <StudioCiSummary result={live} locale={locale}/>
    {all ? <div style={{overflowX: 'auto'}}><table>
      <thead><tr><th>{t.spec}</th><th>{t.implementation}</th><th>{t.tests}</th><th>{liveLabels.title}</th></tr></thead>
      <tbody>{snapshot.models.map(m => <tr key={m.identifier}>
        <td><a href={localUrl(m.url)}>{m.identifier}</a><br />{m.title}<br /><small>{m.status} {m.version} · {m.requirementCount} {t.requirements}</small></td>
        <td>{t[m.implementation]}{m.changedInLatestInterval && <p><small>{t.changed}</small></p>}
          <StudioTests model={m} t={t}/>
          <details><summary>{t.review}</summary><Evidence model={m} t={t} locale={locale}/></details></td>
        <td><Tests model={m} t={t} commit={snapshot.commit}/><ReferenceChanges snapshot={snapshot} model={m} t={t} locale={locale}/></td>
        <td><StudioCiCell pageCommit={snapshot.commit} data={live.data} identifier={m.identifier} locale={locale}/></td>
      </tr>)}</tbody>
    </table></div> : <>
      <p><strong>{model.identifier} · {model.status} {model.version}</strong> · {model.requirementCount} {t.requirements}<br />
        {t.implementation}: <strong>{t[model.implementation]}</strong>{model.changedInLatestInterval && <> · {t.changed}</>}</p>
      <StudioTests model={model} t={t}/>
      <h3>{liveLabels.title}</h3><StudioCiCell pageCommit={snapshot.commit} data={live.data} identifier={model.identifier} locale={locale}/>
      <h3>{t.tests}</h3><Tests model={model} t={t} commit={snapshot.commit}/><ReferenceChanges snapshot={snapshot} model={model} t={t} locale={locale}/>
      <details><summary>{t.evidence}</summary><Evidence model={model} t={t} locale={locale}/></details>
    </>}
  </section>;
}
