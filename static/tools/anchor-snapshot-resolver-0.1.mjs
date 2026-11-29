// OMI-SPEC-110@0.2.0. Input must pass the schema and byte gate.
export function resolveAnchorSnapshot(snapshot) {
  const diagnostics = [], targets = [];
  const finish = (outcome, complete) => ({ outcome, complete, diagnostics, targets });
  if (snapshot.objects.length > 256 || snapshot.anchors.length > 256 ||
      snapshot.anchors.some(a => a.targets.length > 16) ||
      snapshot.objects.some(o => (o.text?.length ?? 0) > 16384) ||
      snapshot.anchors.some(a => a.targets.some(t => (t.selector.quote?.length ?? 0) > 16384))) {
    diagnostics.push({code:'RESOURCE_LIMIT',path:''});
    return finish('indeterminate',false);
  }
  const objects = new Map(), anchors = new Set();
  for (const [i,o] of snapshot.objects.entries()) {
    if (objects.has(o.id)) diagnostics.push({code:'DUPLICATE_OBJECT_ID',path:'/objects/'+i+'/id'});
    else objects.set(o.id,o);
  }
  for (const [i,a] of snapshot.anchors.entries()) {
    if (anchors.has(a.id)) diagnostics.push({code:'DUPLICATE_ANCHOR_ID',path:'/anchors/'+i+'/id'});
    else if (objects.has(a.id)) diagnostics.push({code:'ANCHOR_OBJECT_ID_COLLISION',path:'/anchors/'+i+'/id'});
    anchors.add(a.id);
  }
  if (diagnostics.length) return finish('invalid',true);
  const boundary = (s,n) => !(n>0 && n<s.length && s.charCodeAt(n-1)>=0xD800 &&
    s.charCodeAt(n-1)<=0xDBFF && s.charCodeAt(n)>=0xDC00 && s.charCodeAt(n)<=0xDFFF);
  const scalar = s => !/[\uD800-\uDFFF]/u.test(s);
  for (const [i,a] of snapshot.anchors.entries()) for (const [j,t] of a.targets.entries()) {
    const path = '/anchors/'+i+'/targets/'+j, o=objects.get(t.objectId), s=t.selector;
    let code;
    if (t.revisionId!==snapshot.revisionId) code='STALE_REVISION';
    else if (!o) code='MISSING_TARGET';
    else if (s.kind==='text') {
      if (typeof o.text!=='string') code='TEXT_UNAVAILABLE';
      else if (!scalar(o.text)||!scalar(s.quote)) code='INVALID_UNICODE';
      else if (s.start>s.end||s.end>o.text.length) code='INVALID_RANGE';
      else if (!boundary(o.text,s.start)||!boundary(o.text,s.end)) code='SPLIT_SURROGATE';
      else if (o.text.slice(s.start,s.end)!==s.quote) code='QUOTE_MISMATCH';
    } else if (s.kind!=='object') code='UNSUPPORTED_SELECTOR';
    if (code) diagnostics.push({code,path});
    targets.push({path,status:code?'unresolved':'resolved',...(code?{code}:{})});
  }
  return finish(diagnostics.length?'invalid':'valid-within-scope',true);
}
