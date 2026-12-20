import React from 'react';
import report from '../../../static/evidence/studio-spec-sync.json';

const labels = {
  en: ['Reviewed models', 'Studio commits', 'Unclassified file changes', 'Unknown references', 'Specification', 'Files', 'Test files', 'References', 'Via dependency', 'Full report (JSON)', 'No matches', 'Prior review'],
  hu: ['Vizsgált modellek', 'Stúdió-commitok', 'Besorolatlan fájlváltozások', 'Ismeretlen hivatkozások', 'Specifikáció', 'Fájlok', 'Tesztfájlok', 'Hivatkozások', 'Függőség révén', 'Teljes jelentés (JSON)', 'Nincs találat', 'Korábbi vizsgálat alapján'],
  de: ['Geprüfte Modelle', 'Studio-Commits', 'Nicht zugeordnete Dateiänderungen', 'Unbekannte Verweise', 'Spezifikation', 'Dateien', 'Testdateien', 'Verweise', 'Über Abhängigkeit', 'Vollständiger Bericht (JSON)', 'Keine Treffer', 'Frühere Prüfung'],
};

const site = 'https://github.com/open-manuscript-initiative/open-manuscript-studio';
export default function StudioSpecChanges({ locale }) {
  const t = labels[locale];
  const { from, through, revisions, models } = report;
  const sum = key => revisions.reduce((n, r) => n + r[key].length, 0);
  const rows = models.filter(m => m.hits.length);
  return <>
    <p><a href={site + '/compare/' + from + '...' + through}>{from.slice(0, 8)}…{through.slice(0, 8)}</a>
      {' · '}<a href="/evidence/studio-spec-sync.json">{t[9]}</a></p>
    <ul>{[models.length, revisions.length, sum('unmatched'), sum('unknown')].map((n, i) =>
      <li key={t[i]}>{t[i]} <strong>{n}</strong></li>)}</ul>
    {!rows.length ? <p>{t[10]}</p> :
      <table>
        <thead><tr>{t.slice(4, 9).map(label => <th key={label}>{label}</th>)}</tr></thead>
        <tbody>{rows.map(({ identifier, version, url, hits }) => {
          const values = key => [...new Set(hits.flatMap(hit => hit[key] ?? []))];
          return <tr key={identifier}>
            <td><a href={'https://openmanuscript.org' + url}>{identifier}</a> v{version}</td>
            <td>{values('paths').length}</td><td>{values('tests').length}</td>
            <td>{values('references').join(', ') || '—'}
              {values('candidates').length > 0 && <div><small>{t[11]} · {values('candidates').join(', ')}</small></div>}
            </td>
            <td>{values('via').join(', ') || '—'}</td>
          </tr>;
        })}</tbody>
      </table>}
    <details><summary>{t[1]}</summary>
      <ul>{revisions.map(({commit}) => <li key={commit}>
        <a href={site + '/commit/' + commit}>{commit.slice(0, 12)}</a>{' '}
        {models.filter(m => m.hits.some(h => h.commit === commit && !h.via)).map(m => m.identifier).join(', ') || t[10]}
      </li>)}</ul>
    </details>
  </>;
}
