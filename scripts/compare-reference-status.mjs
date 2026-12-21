const sha = value => typeof value === 'string' && /^[a-f0-9]{40}$/.test(value);
const statuses = new Set(['passed','failed','incomplete','error','not-run']);
const counterNames = ['tests','pass','fail','cancelled','skipped','todo'];
function validCounts(counts) {
  return counts === null || (counts && counterNames.every(key=>Number.isSafeInteger(counts[key]) && counts[key]>=0) &&
    counts.tests===counterNames.slice(1).reduce((sum,key)=>sum+counts[key],0));
}
function safe(suite) { return suite && statuses.has(suite.status) && validCounts(suite.counts); }
function safeCounts(c) { return c === null ? null : Object.fromEntries(counterNames.map(key=>[key,c[key]])); }
function countsKey(c) {return c === null ? null : counterNames.map(k=>c[k]).join(':');}

export function compareReferenceStatus(current, previous) {
  if (previous?.format !== 'omi-spec-status/1' || !sha(previous.commit) ||
      typeof previous.generatedAt !== 'string' || !Number.isFinite(Date.parse(previous.generatedAt)) ||
      Date.parse(previous.generatedAt)>Date.parse(current.generatedAt) || !Array.isArray(previous.models)) return null;
  const models=[];
  for (const model of current.models) {
    const matches=previous.models.filter(m=>m?.identifier===model.identifier && m.sourceSha256===model.sourceSha256);
    if(matches.length!==1) continue;
    const older=matches[0];
    if(!Array.isArray(older.suites)) continue;
    const changes=[];
    let comparable=0;
    for (const suite of model.suites) {
      const prior=older.suites.filter(s=>s?.path===suite.path);
      if(prior.length!==1 || !safe(prior[0]) || !safe(suite) || prior[0].status==='not-run' || suite.status==='not-run') continue;
      const before=prior[0];
      comparable++;
      if(before.status===suite.status && countsKey(before.counts)===countsKey(suite.counts)) continue;
      const kind=before.status==='passed' && suite.status==='failed'?'regression':
        before.status==='passed' && suite.status!=='passed'?'lost-verification':
        before.status!=='passed' && suite.status==='passed'?'recovered':'changed';
      changes.push({path:suite.path,previousStatus:before.status,status:suite.status,previousCounts:safeCounts(before.counts),counts:safeCounts(suite.counts),kind});
    }
    models.push({identifier:model.identifier,comparable,changes});
  }
  return {previousCommit:previous.commit,previousGeneratedAt:previous.generatedAt,models};
}
