// Structural JSON Schema validation is a prerequisite. This checks report consistency only.
export function validateExchangeReview(report) {
  const diagnostics = [];
  const add = code => { if (!diagnostics.some(d => d.code === code)) diagnostics.push({code}); };
  if (!report || typeof report !== 'object' || !report.mapping || !report.policy || !report.source || !report.target || !report.validation ||
      !Array.isArray(report.diagnostics) || !Array.isArray(report.identityMap) || !Array.isArray(report.invariants) || !Array.isArray(report.mapping.requiredInvariants)) {
    return {outcome:'invalid', diagnostics:[{code:'STRUCTURE_REQUIRED'}]};
  }
  const {source,target,mapping,policy,validation,status,coverage,operation,invariants,identityMap} = report;
  if ([report.diagnostics,identityMap,invariants,mapping.requiredInvariants].some(a=>a.length>128)) return {outcome:'indeterminate',diagnostics:[{code:'REVIEW_LIMIT'}]};
  if (mapping.operation!==operation || mapping.sourceFormat!==source.format || mapping.sourceVersion!==source.version ||
      mapping.targetFormat!==target.format || mapping.targetVersion!==target.version) add('MAPPING_MISMATCH');
  const complete = status==='completed' || status==='completed-with-loss';
  if (!policy.originalRetained) add('ORIGINAL_NOT_RETAINED');
  if (complete && (policy.authorization!=='granted' || policy.privateData==='unknown' || policy.externalResources!=='blocked' || policy.activeContent!=='blocked')) add('POLICY_UNRESOLVED');
  if (complete && source.versionDetection==='unknown') add('SOURCE_VERSION_UNKNOWN');
  if (complete && !target.digest) add('OUTPUT_MISSING');
  if (validation.outcome!=='not-run' && !validation.evidenceDigest) add('VALIDATION_EVIDENCE_MISSING');
  if (complete && validation.outcome==='fail') add('VALIDATION_FAILED');
  const byId = new Map();
  for (const invariant of invariants) {
    if (byId.has(invariant.id)) add('DUPLICATE_INVARIANT');
    byId.set(invariant.id,invariant);
    if (invariant.outcome!=='indeterminate' && !invariant.evidenceDigest) add('INVARIANT_EVIDENCE_MISSING');
  }
  if (complete && mapping.requiredInvariants.some(id=>byId.get(id)?.outcome!=='pass' || !byId.get(id)?.evidenceDigest)) add('MANDATORY_INVARIANT_UNPROVEN');
  const sources = new Set(), targets = new Set();
  for (const entry of identityMap) {
    if (sources.has(entry.sourceId) || targets.has(entry.targetId)) add('IDENTITY_COLLISION');
    sources.add(entry.sourceId); targets.add(entry.targetId);
  }
  const losses = report.diagnostics.some(d=>['degraded','omitted','unknown','unverifiable'].includes(d.disposition));
  const error = report.diagnostics.some(d=>d.severity==='error');
  if (complete && error) add('ERROR_IN_COMPLETED_REPORT');
  if (status==='completed' && (losses || coverage!=='complete' || validation.outcome!=='pass' || invariants.some(i=>i.outcome!=='pass'))) add('UNQUALIFIED_COMPLETION');
  if (status==='completed-with-loss' && !losses && coverage==='complete') add('LOSS_DISPOSITION_MISSING');
  if (operation==='round-trip' && !report.roundTrip) add('ROUND_TRIP_EVIDENCE_MISSING');
  if (operation!=='round-trip' && report.roundTrip) add('ROUND_TRIP_SCOPE_MISMATCH');
  if (report.roundTrip && report.roundTrip.exclusions.some(id=>mapping.requiredInvariants.includes(id))) add('MANDATORY_INVARIANT_EXCLUDED');
  if (report.roundTrip && (report.roundTrip.fixtureDigest!==source.digest || (complete && report.roundTrip.returnedDigest!==target.digest))) add('ROUND_TRIP_DIGEST_MISMATCH');
  return {outcome:diagnostics.length?'invalid':'valid-within-scope',diagnostics};
}
