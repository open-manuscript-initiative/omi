// Callers must validate the pinned JSON Schema before using this helper.
// No converter capability or target-format impossibility is inferred.
const formats=['docx','odt','jats','html','epub','idml'];
const evidence=['projected','observed','candidate','unassessed'];
const profile='urn:omi:profile:exchange-representability-matrix:0.1.0';
export function validateRepresentabilityMatrix(matrix) {
  const fail=code=>({outcome:'invalid',diagnostics:[code]});
  if (!matrix || matrix.profile!==profile || matrix.specVersion!=='0.4.0' || matrix.status!=='unapproved' ||
      !Array.isArray(matrix.features) || !Array.isArray(matrix.formats)) return fail('STRUCTURE_REQUIRED');
  if (matrix.features.length<1 || matrix.features.length>64 || matrix.formats.length!==6) return fail('MATRIX_LIMIT');
  const ids=new Set(matrix.features.map(x=>x?.id));
  if (ids.size!==matrix.features.length || [...ids].some(x=>typeof x!=='string' || !/^[a-z][a-z-]{0,63}$/.test(x))) return fail('FEATURE_ID_COLLISION');
  const seen=new Set();
  for (const f of matrix.formats) {
    if (!f || !formats.includes(f.format) || seen.has(f.format)) return fail('FORMAT_COVERAGE_INVALID');
    seen.add(f.format);
    if (f.import!=='unverified' || f.export!=='unverified') return fail('UNVERIFIED_ADAPTER_REQUIRED');
    if (!Array.isArray(f.features) || f.features.length!==ids.size) return fail('FEATURE_COVERAGE_INVALID');
    const used=new Set();
    for (const row of f.features) {
      if (!row || !ids.has(row.feature) || used.has(row.feature)) return fail('FEATURE_COVERAGE_INVALID');
      used.add(row.feature);
      if (!evidence.includes(row.evidence) || (row.evidence!=='unassessed' && (typeof row.construct!=='string'||!row.construct.trim())) ||
          typeof row.limitation!=='string' || !row.limitation.trim()) return fail('EVIDENCE_INVALID');
    }
  }
  return {outcome:'valid-within-scope',diagnostics:[]};
}
export function planExchangeReview(matrix,{format,direction,required=[],optional=[]}={}) {
  const fail=code=>({outcome:'indeterminate',coverage:'incomplete',features:[],diagnostics:[code]});
  const valid=validateRepresentabilityMatrix(matrix);
  if (valid.outcome!=='valid-within-scope') return fail(valid.diagnostics[0]);
  if (!formats.includes(format)||!['import','export'].includes(direction)) return fail('INVALID_TARGET_OR_DIRECTION');
  if (!Array.isArray(required)||!Array.isArray(optional)||required.length+optional.length<1||required.length+optional.length>64) return fail('INVALID_FEATURE_REQUEST');
  const requested=[...required,...optional], ids=new Set(matrix.features.map(x=>x.id));
  if (new Set(requested).size!==requested.length||requested.some(x=>!ids.has(x))) return fail('INVALID_FEATURE_REQUEST');
  const rows=new Map(matrix.formats.find(f=>f.format===format).features.map(r=>[r.feature,r]));
  const features=requested.map(id=>{
    const row=rows.get(id);
    return {feature:id,priority:required.includes(id)?'required':'optional',evidence:row.evidence,
      construct:row.construct,limitation:row.limitation,adapterStatus:'unverified',
      action:row.evidence==='projected'?'independent-semantic-check':
        row.evidence==='observed'?'extend-semantic-projection':
        row.evidence==='candidate'?'verify-mapping-and-adapter':'investigate-feature'};
  });
  return {outcome:'indeterminate',coverage:'incomplete',format,direction,features,
    diagnostics:['ADAPTER_UNVERIFIED','NO_CONVERSION_OR_LOSS_CLAIM']};
}
