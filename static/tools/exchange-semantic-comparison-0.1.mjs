// Both inputs must first pass the published JSON Schema. No external resources or mutation.
const ids = ['block-identity-order','text','hierarchy','language','items','links'];
const profile='urn:omi:profile:exchange-semantic-snapshot:0.1.0';
const limit=2_000_000;
function inspect(s) {
  if (!s || s.profile!==profile || !s.coverage ||
      !['blocks','items','links'].every(k=>Array.isArray(s[k]) && typeof s.coverage[k]==='boolean')) return 'INVALID_STRUCTURE';
  if (['blocks','items','links'].some(k=>s[k].length>256)) return 'RESOURCE_LIMIT';
  let bytes=0;
  for (const k of ['blocks','items','links']) {
    for (const record of s[k]) {
      if (!record || typeof record!=='object') return 'INVALID_STRUCTURE';
      for (const value of Object.values(record)) {
        if (value!==null && typeof value!=='string') return 'INVALID_STRUCTURE';
        if (typeof value==='string') bytes+=value.length;
        if (bytes>limit) return 'RESOURCE_LIMIT';
      }
    }
  }
  const all=[...s.blocks,...s.items], keys=new Set(all.map(x=>x.id));
  if (keys.size!==all.length) return 'DUPLICATE_IDENTITY';
  const parents=new Map(s.blocks.map(b=>[b.id,b.parentId]));
  for (const b of s.blocks) {
    const seen=new Set([b.id]);let p=b.parentId;
    while(p!==null) {
      if(!parents.has(p)) { if(s.coverage.blocks) return 'UNRESOLVED_PARENT'; break; }
      if(seen.has(p)) return 'HIERARCHY_CYCLE';
      seen.add(p);p=parents.get(p);
    }
  }
  const items=new Map(s.items.map(i=>[i.id,i.kind]));
  const blockIds=new Set(s.blocks.map(b=>b.id));
  const targets={note:'note',citation:'bibliography',asset:'asset'};
  for(const l of s.links) {
    if(s.coverage.blocks && !blockIds.has(l.from)) return 'UNRESOLVED_LINK';
    if(l.kind==='cross-reference' && s.coverage.blocks && !blockIds.has(l.to)) return 'UNRESOLVED_LINK';
    if(l.kind!=='cross-reference' && s.coverage.items && items.get(l.to)!==targets[l.kind]) return 'UNRESOLVED_LINK';
  }
  return null;
}
export function compareExchangeSnapshots(source, returned, {normalization='exact'}={}) {
  const unavailable=code=>({outcome:'indeterminate',normalization,invariants:ids.map(id=>({id,outcome:'indeterminate'})),diagnostics:[{code}]});
  if(!['exact','unicode-nfc'].includes(normalization)) return unavailable('UNKNOWN_NORMALIZATION');
  const problem=inspect(source)||inspect(returned);
  if(problem) return unavailable(problem);
  const norm=v=>normalization==='unicode-nfc'?v.normalize('NFC'):v;
  const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const sortRows=a=>a.map(row=>JSON.stringify(row)).sort();
  const fields=[
    ['block-identity-order',['blocks'],s=>s.blocks.map(b=>b.id)],
    ['text',['blocks'],s=>s.blocks.map(b=>[b.id,norm(b.text)])],
    ['hierarchy',['blocks'],s=>s.blocks.map(b=>[b.id,b.parentId,b.kind])],
    ['language',['blocks','items'],s=>sortRows([...s.blocks,...s.items].map(b=>[b.id,b.language]))],
    ['items',['items'],s=>sortRows(s.items.map(i=>[i.id,i.kind,norm(i.value)]))],
    ['links',['blocks','items','links'],s=>sortRows(s.links.map(l=>[l.from,l.to,l.kind]))]
  ];
  const invariants=fields.map(([id,requires,project])=>({id,outcome:requires.every(k=>source.coverage[k]&&returned.coverage[k])?(equal(project(source),project(returned))?'pass':'fail'):'indeterminate'}));
  return {outcome:invariants.some(i=>i.outcome==='fail')?'fail':invariants.some(i=>i.outcome==='indeterminate')?'indeterminate':'pass',normalization,invariants,diagnostics:[]};
}
