import React, {useEffect, useState} from 'react';

const studio = 'https://github.com/open-manuscript-initiative/open-manuscript-studio';
const feed = '/evidence/studio-ci-status.json';
const validSha = value => typeof value === 'string' && /^[a-f0-9]{40}$/.test(value);
const validId = value => Number.isSafeInteger(value) && value > 0;
const labels = {
  en: {
    rowOrder: 'Can both programs tell when only the order of the selected rows changed?',
    meaning: 'Can OMI tell whether an edit to a family tree changes a published name or only a private note?', details: 'What was tested and which versions were used?',
    exchange: 'Studio and OMI publication check', otherBuild: 'Different OMI revision from this page', exchangeHint: '63 synthetic checks on eight export pairs and six shared fixture files. This is a partial self-assessment.',
    title: 'Live Studio test observations', current: 'Current Studio main', previous: 'Previous completed revision', checked: 'Observed (UTC)',
    unavailable: 'Public Studio observations are not available yet.', stale: 'The feed has not been refreshed recently; results may be stale.',
    scope: 'Bounded Studio suite verdicts; not full specification conformance. The linked CI run contains the test-count artifact.',
    passed: 'Passed', 'non-success': 'Failed or incomplete', pending: 'Pending', 'not-run': 'Not run', cancelled: 'Cancelled', skipped: 'Skipped',
    timed_out: 'Timed out', action_required: 'Action required', unknown: 'Unknown', regression: 'Regression / incomplete result',
    'lost-verification': 'Verification lost', recovered: 'Recovered', changed: 'Changed', unchanged: 'Unchanged', 'not-comparable': 'Not comparable',
    json: 'Live JSON', workflow: 'Studio CI runs', noPrevious: 'No previous observation',
  },
  hu: {
    rowOrder: 'Felismeri-e mindkét program, ha csak a kijelölt sorok sorrendje változott?',
    meaning: 'Felismeri-e az OMI, hogy egy családfa javításakor egy közölt név változott meg, vagy csak egy privát jegyzet?', details: 'Mit vizsgáltunk, és melyik verziókkal?',
    exchange: 'A Stúdió és az OMI közös exportellenőrzése', otherBuild: 'Az oldalon szereplőtől eltérő OMI-verzió', exchangeHint: '63 ellenőrzés nyolc mesterséges exportpárral és hat közös mintafájllal. Részleges önértékelés.',
    title: 'Élő Stúdió-teszteredmények', current: 'A Stúdió aktuális főági revíziója', previous: 'Előző befejezett revízió', checked: 'Megfigyelés ideje (UTC)',
    unavailable: 'Még nincs elérhető nyilvános Stúdió-tesztjelentés.', stale: 'A jelentés régen frissült; az eredmények elavulhattak.',
    scope: 'Korlátozott Stúdió-tesztcsomagok eredményei, nem teljes SPEC-megfelelőség. A hivatkozott CI-futtatás letölthető esetszámokat tartalmaz.',
    passed: 'Sikeres', 'non-success': 'Sikertelen vagy hiányos', pending: 'Folyamatban', 'not-run': 'Nem futott', cancelled: 'Megszakított', skipped: 'Kihagyott',
    timed_out: 'Időtúllépés', action_required: 'Beavatkozás szükséges', unknown: 'Ismeretlen', regression: 'Visszaesés / hiányos eredmény',
    'lost-verification': 'Az ellenőrzés igazolása elveszett', recovered: 'Helyreállt', changed: 'Változott', unchanged: 'Változatlan', 'not-comparable': 'Nem összehasonlítható',
    json: 'Élő JSON', workflow: 'Stúdió CI-futtatások', noPrevious: 'Nincs korábbi megfigyelés',
  },
  de: {
    rowOrder: 'Erkennen beide Programme, wenn sich nur die Reihenfolge der ausgewählten Zeilen ändert?',
    meaning: 'Erkennt OMI, ob eine Änderung am Stammbaum einen veröffentlichten Namen oder nur eine private Notiz betrifft?', details: 'Was wurde mit welchen Versionen geprüft?',
    exchange: 'Gemeinsame Exportprüfung von Studio und OMI', otherBuild: 'Andere OMI-Revision als auf dieser Seite', exchangeHint: '63 Prüfungen mit acht synthetischen Exportpaaren und sechs gemeinsamen Beispieldateien. Teilweise Selbstbewertung.',
    title: 'Aktuelle Studio-Testergebnisse', current: 'Aktuelle Studio-Hauptrevision', previous: 'Vorherige abgeschlossene Revision', checked: 'Beobachtet (UTC)',
    unavailable: 'Noch keine öffentlichen Studio-Testergebnisse verfügbar.', stale: 'Der Feed wurde länger nicht aktualisiert; Ergebnisse könnten veraltet sein.',
    scope: 'Begrenzte Studio-Testsuiten, keine vollständige Spezifikationskonformität. Der verlinkte CI-Lauf enthält das Testzahlen-Artefakt.',
    passed: 'Bestanden', 'non-success': 'Fehlgeschlagen oder unvollständig', pending: 'Ausstehend', 'not-run': 'Nicht ausgeführt', cancelled: 'Abgebrochen', skipped: 'Übersprungen',
    timed_out: 'Zeitüberschreitung', action_required: 'Aktion erforderlich', unknown: 'Unbekannt', regression: 'Rückschritt / unvollständiges Ergebnis',
    'lost-verification': 'Prüfnachweis verloren', recovered: 'Wiederhergestellt', changed: 'Geändert', unchanged: 'Unverändert', 'not-comparable': 'Nicht vergleichbar',
    json: 'Aktueller JSON-Feed', workflow: 'Studio-CI-Läufe', noPrevious: 'Kein früheres Ergebnis',
  },
};

export function studioCiLabels(locale) { return labels[locale] || labels.en; }

export function useStudioCiStatus(enabled) {
  const [data, setData] = useState(null);
  const [unavailable, setUnavailable] = useState(false);
  useEffect(() => {
    if (!enabled) return;
    let active = true;
    const controller = new AbortController();
    async function refresh() {
      try {
        const response = await fetch(feed, {cache:'no-store', signal:controller.signal});
        if (!response.ok) throw new Error('Feed unavailable');
        const next = await response.json();
        if (next.format !== 'omi-studio-ci-status/1' || !validSha(next.studioMain) ||
            !Array.isArray(next.models) || !Number.isFinite(Date.parse(next.observedAt))) throw new Error('Invalid Studio feed');
        if (active) { setData(next); setUnavailable(false); }
      } catch {
        if (active) setUnavailable(true);
      }
    }
    refresh();
    const timer = setInterval(refresh, 300_000);
    return () => {active = false; controller.abort(); clearInterval(timer);};
  }, [enabled]);
  return {data,unavailable};
}

function Run({run, fallback}) {
  const commit = run?.commit || fallback;
  if (!validSha(commit)) return null;
  return validId(run?.id) && validId(run?.attempt) ?
    <a href={studio + '/actions/runs/' + run.id + '/attempts/' + run.attempt}>{commit.slice(0,12)}</a> :
    <a href={studio + '/commit/' + commit}>{commit.slice(0,12)}</a>;
}

export function StudioCiSummary({result,locale}) {
  const t=studioCiLabels(locale);
  const {data,unavailable}=result;
  return <aside className="margin-bottom--md" aria-label={t.title} data-omi-studio-ci="true">
    <strong>{t.title}</strong>
    <p><small>{t.scope} {' · '}<a href={studio + '/actions/workflows/omi-spec-observations.yml'}>{t.workflow}</a>{data && <> · <a href={'https://openmanuscript.org'+feed}>{t.json}</a></>}</small></p>
    {data && <p><small>{t.current}: <Run run={data.currentRun} fallback={data.studioMain}/>
      {data.previousRun && <> · {t.previous}: <Run run={data.previousRun}/></>}
      {' · '}{t.checked}: {data.observedAt}</small></p>}
    {data && (unavailable || Date.now()-Date.parse(data.observedAt)>90*60*1000) && <p role="status">{t.stale}</p>}
    {!data && <p role="status"><small>{unavailable ? t.unavailable : '…'}</small></p>}
  </aside>;
}

function Verdict({item,run,t}) {
  const value = t[item?.status] || t.unknown;
  return validId(run?.id) && validId(item?.jobId) ?
    <a href={studio + '/actions/runs/' + run.id + '/job/' + item.jobId}>{value}</a> : <span>{value}</span>;
}
function Exchange({data, t, pageCommit}) {
  const result = data.publicationExchange;
  const pinned = (item, run) => validSha(item?.omiCommit) && validSha(run?.commit) &&
    validId(run?.id) && validId(run?.attempt) && validId(item?.jobId);
  const verdict = (item, run) => !item || (item.status === 'passed' && !pinned(item, run))
    ? t['not-run'] : <Verdict item={item} run={run} t={t}/>;
  const versions = (item, run) => pinned(item, run) && <small>
    Studio <Run run={run}/> · OMI <a href={'https://github.com/open-manuscript-initiative/omi/commit/'+item.omiCommit}>{item.omiCommit.slice(0,12)}</a>
  </small>;
  const current = result?.current;
  const rowOrderStatus = current?.rowOrderV1;
  const rowOrder = rowOrderStatus && (rowOrderStatus !== 'passed' || current.status === 'passed')
    ? {...current, status: rowOrderStatus} : null;
  const other = pinned(current, data.currentRun) && validSha(pageCommit) && pageCommit !== current.omiCommit;
  return <div data-omi-publication-exchange="true">
    <strong>{t.exchange}</strong>
    <div>{t.meaning}</div>
    <div>{verdict(current, data.currentRun)}</div>
    <div data-omi-row-order="v1">{t.rowOrder} {verdict(rowOrder, data.currentRun)}</div>
    {other && <div><small>{t.otherBuild}</small></div>}
    <details><summary>{t.details}</summary>
      <p><small>{t.exchangeHint}</small></p>
      {versions(current, data.currentRun)}
      <div>{t.previous} · {verdict(result?.previous, data.previousRun)}</div>
      {versions(result?.previous, data.previousRun)}
    </details>
  </div>;
}

export function StudioCiCell({data,identifier,locale,pageCommit}) {
  const t=studioCiLabels(locale);
  const model=data?.models?.find(item=>item.identifier===identifier);
  if (!model) return <small>{t.unknown}</small>;
  const comparison=model.comparison;
  const alert=['regression','lost-verification'].includes(comparison);
  const scope=Array.isArray(model.current?.scope) ? model.current.scope : [];
  return <div>
    <strong><Verdict item={model.current} run={data.currentRun} t={t}/></strong>
    {scope.length>0 && <details><summary>{scope.length} · {t.title}</summary>
      <ul>{scope.filter(s=>typeof s==='string' && /^tests\/[a-z0-9-]+\.test\.ts$/.test(s)).map(s=>
        <li key={s}>{validSha(data.currentRun?.commit)?<a href={studio+'/blob/'+data.currentRun.commit+'/'+s}>{s}</a>:s}</li>)}</ul>
    </details>}
    <small>{t.previous}: {model.previous?<Verdict item={model.previous} run={data.previousRun} t={t}/>:t.noPrevious}</small>
    <div><strong className={alert?'text--danger':undefined}>{t[comparison] || t['not-comparable']}</strong></div>
    {['OMI-SPEC-350','OMI-SPEC-360'].includes(identifier) && <Exchange data={data} t={t} pageCommit={pageCommit}/>}
  </div>;
}
