// SPEC-340 §13.66: structured, scoped loss event review.
// The earlier opaque loss binding remains unchanged for its original callers.
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import Ajv2020 from 'ajv/dist/2020.js';
import {reviewTransformation,parseBoundedContractJSON as parse} from './review-transformation-contract.mjs';

const schema=JSON.parse(readFileSync(new URL('../static/schemas/omi-transformation-loss-report-0.1.schema.json',import.meta.url),'utf8'));
const structural=new Ajv2020({strict:true}).compile(schema);
const digest=v=>'sha256:'+createHash('sha256').update(v).digest('hex');
const material=new Set(['degraded','omitted','opaque','rejected']);
const uncertain=new Set(['unknown','unverifiable']);
const unique=a=>new Set(a).size===a.length;
const locatorKey=l=>JSON.stringify([l.kind,l.id]);
const validLocator=l=>l.kind==='unknown'?l.id===null:l.id!==null;
const result=(outcome,codes,summary=null)=>({outcome,coverage:'incomplete',evidenceStatus:'unverified',
  diagnostics:[...new Set(codes)].sort().map(code=>({code})),reportedSummary:summary});

export function reviewStructuredTransformation(input={}){
  const base=reviewTransformation(input);
  if(base.outcome!=='consistent-within-scope')return result('invalid',base.diagnostics.map(d=>d.code));
  const p=parse(input.profileBytes),q=parse(input.requestBytes),r=parse(input.resultBytes);
  if(r.loss.state!=='reported')
    return result('indeterminate',['STRUCTURED_LOSS_REPORT_NOT_BOUND','NO_ZERO_LOSS_CLAIM']);
  let report;
  try{report=parse(input.lossReportBytes);}
  catch{return result('invalid',['INVALID_OR_AMBIGUOUS_LOSS_JSON']);}
  if(!structural(report))return result('invalid',['LOSS_REPORT_SCHEMA_INVALID']);
  const codes=[];
  const add=code=>codes.push(code);
  const completed=['completed','completed-with-loss'].includes(r.status);
  if(report.requestId!==q.requestId||report.requestDigest!==digest(input.requestBytes)||
     report.mappingDigest!==q.mappingDigest||report.sourceDigest!==q.sourceArtifact.digest||
     report.targetDigest!==(r.candidate?.digest??null))add('LOSS_REPORT_SUBJECT_MISMATCH');
  if(report.coverage!==r.coverage)add('LOSS_COVERAGE_MISMATCH');

  const rules=new Map(p.rules.map(rule=>[rule.id,rule]));
  const coverage=new Map();
  for(const s of report.ruleCoverage){
    if(coverage.has(s.ruleId))add('DUPLICATE_RULE_COVERAGE');
    if(!rules.has(s.ruleId))add('UNDECLARED_RULE_COVERAGE');
    coverage.set(s.ruleId,s.coverage);
  }
  if(coverage.size!==rules.size||[...rules.keys()].some(id=>!coverage.has(id)))add('RULE_COVERAGE_MISSING');
  if(report.coverage==='complete'&&(report.unknownConstructCoverage!=='complete'||
      [...coverage.values()].some(v=>v!=='complete')))add('FALSE_COMPLETE_LOSS_COVERAGE');

  const invariantIds=new Set([...p.invariants.required,...p.invariants.optional]);
  const required=new Set([...p.invariants.required,...q.negotiation.requiredInvariants]);
  const observed=new Map(r.invariants.map(i=>[i.id,i.outcome]));
  const ids=new Set(),occurrences=new Set(),explained=new Set();
  const summary={materialEvents:0,uncertaintyEvents:0,policyExclusions:0,normalizedEvents:0,totalMaterialEvents:null};
  for(const e of report.events){
    if(ids.has(e.id))add('DUPLICATE_LOSS_EVENT');
    ids.add(e.id);
    // One disposition for each declared source occurrence and feature.
    const occurrence=JSON.stringify([e.feature,locatorKey(e.sourceLocator)]);
    if(occurrences.has(occurrence))add('CONFLICTING_LOSS_DISPOSITION');
    occurrences.add(occurrence);
    const rule=e.ruleId===null?null:rules.get(e.ruleId);
    if(e.ruleId!==null&&(!rule||rule.feature!==e.feature))add('LOSS_RULE_MISMATCH');
    if(!rule&&!['unknown','unverifiable','omitted','opaque','rejected'].includes(e.disposition))
      add('LOSS_RULE_REQUIRED');
    if(rule&&e.affectedInvariants.some(id=>!rule.invariants.includes(id)))add('LOSS_RULE_INVARIANT_MISMATCH');
    if(e.affectedInvariants.some(id=>!invariantIds.has(id)))add('UNDECLARED_LOSS_INVARIANT');
    // Conservative rule-level attribution: no partial invariant-impact claim
    // for a mapped occurrence until independent finer-grained evidence exists.
    if(rule&&(material.has(e.disposition)||uncertain.has(e.disposition)||e.disposition==='policy-excluded')&&
       rule.invariants.some(id=>!e.affectedInvariants.includes(id)))add('LOSS_RULE_IMPACT_INCOMPLETE');
    if(!validLocator(e.sourceLocator)||e.targetLocators.some(l=>!validLocator(l)||l.kind==='unknown')||
       !unique(e.targetLocators.map(locatorKey)))add('INVALID_LOSS_LOCATOR');
    if(e.sourceLocator.kind==='unknown'&&!uncertain.has(e.disposition))add('LOSS_SOURCE_LOCATOR_REQUIRED');
    if(['omitted','rejected','policy-excluded'].includes(e.disposition)&&e.targetLocators.length)
      add('ABSENT_DISPOSITION_HAS_TARGET');
    if(['normalized','degraded','opaque'].includes(e.disposition)&&!e.targetLocators.length)
      add('LOSS_TARGET_LOCATOR_REQUIRED');
    if(e.disposition==='normalized'){
      summary.normalizedEvents++;
      if(rule?.disposition!=='normalized'||e.severity!=='info'||e.reversibility==='irreversible')
        add('NORMALIZATION_DECLARATION_MISMATCH');
    }else if(e.disposition==='policy-excluded'){
      summary.policyExclusions++;
      if(!['excluded','redacted'].includes(q.privateData)||e.policyDecisionDigest===null||
         q.negotiation.policy.authorization!=='granted'||e.severity==='error')
        add('POLICY_EXCLUSION_UNSUPPORTED');
    }else if(material.has(e.disposition)){
      summary.materialEvents++;
      if(e.severity==='info')add('MATERIAL_IMPACT_SEVERITY');
      if(e.disposition==='rejected'&&e.severity!=='error')add('REJECTION_SEVERITY');
      if(e.disposition==='opaque'&&p.unsupportedPolicy!=='opaque')add('OPAQUE_POLICY_MISMATCH');
      if(e.disposition==='omitted'&&p.unsupportedPolicy==='reject'&&completed)add('REJECT_POLICY_MISMATCH');
    }else if(uncertain.has(e.disposition)){
      summary.uncertaintyEvents++;
      if(e.severity==='info'||e.reversibility!=='unknown')add('UNCERTAINTY_DECLARATION_INVALID');
      if(report.coverage==='complete'||(rule&&coverage.get(rule.id)==='complete')||
         (!rule&&report.unknownConstructCoverage==='complete'))add('UNCERTAINTY_WITH_COMPLETE_COVERAGE');
    }
    if(!uncertain.has(e.disposition)&&e.evidenceDigest===null)add('LOSS_EVIDENCE_REFERENCE_REQUIRED');
    if(e.disposition!=='policy-excluded'&&e.policyDecisionDigest!==null)add('UNEXPECTED_POLICY_DECISION');
    if(completed&&e.severity==='error')add('ERROR_IN_COMPLETED_RESULT');
    if(material.has(e.disposition)||uncertain.has(e.disposition)||e.disposition==='policy-excluded'){
      for(const id of e.affectedInvariants){
        if(material.has(e.disposition))explained.add(id);
        if(completed&&required.has(id))add('MANDATORY_INVARIANT_IMPACT');
        if(observed.get(id)==='pass')add('PASS_CONTRADICTS_REPORTED_IMPACT');
      }
    }
  }
  if(report.coverage==='complete')summary.totalMaterialEvents=summary.materialEvents;
  for(const key of Object.keys(summary))if(report.summary[key]!==summary[key])add('LOSS_SUMMARY_MISMATCH');
  for(const i of r.invariants){
    if(completed&&i.outcome==='fail'&&!explained.has(i.id))add('FAILED_INVARIANT_WITHOUT_LOSS_EVENT');
  }
  if(r.status==='completed-with-loss'&&report.coverage==='complete'&&!summary.materialEvents)
    add('MATERIAL_LOSS_REQUIRED');
  if(codes.length)return result('invalid',codes);
  return result('consistent-within-scope',['LOSS_EVENT_BINDINGS_CONSISTENT',
    'COUNTS_ARE_REPORTED_EVENTS_NOT_VERIFIED_LOST_OBJECTS',
    'INVENTORY_AND_EVIDENCE_NOT_INDEPENDENTLY_VERIFIED','NO_COMMIT_AUTHORIZATION'],summary);
}
