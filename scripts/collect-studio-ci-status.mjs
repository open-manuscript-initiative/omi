import { writeFile, mkdir } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { collectRequirementInventory } from './spec-requirement-inventory.mjs';

const repository = 'open-manuscript-initiative/open-manuscript-studio';
const apiRoot = 'https://api.github.com/repos/' + repository;
const workflow = 'omi-spec-observations.yml';
const sha = value => typeof value === 'string' && /^[a-f0-9]{40}$/.test(value);
const id = value => Number.isSafeInteger(value) && value > 0;
const stepPattern = /^(OMI-SPEC-\d{3}) \| ([a-z0-9-]+(?:,[a-z0-9-]+)*)$/;
const validRun = run => id(run?.id) && id(run.run_attempt) && sha(run.head_sha) &&
  run.head_branch === 'main' && run.head_repository?.full_name === repository &&
  ['push', 'workflow_dispatch'].includes(run.event);
const newest = (a, b) => b.id - a.id || b.run_attempt - a.run_attempt;

export function selectRuns(runs, studioMain) {
  const relevant = runs.filter(validRun).sort(newest);
  const current = relevant.find(r => r.head_sha === studioMain) || null;
  const previous = relevant.find(r => r.head_sha !== studioMain && r.status === 'completed' &&
    (!current || r.id < current.id)) || null;
  return {current, previous};
}

function normalizeRun(run, sourceSha) {
  if (!run) return null;
  return {
    id: run.id, attempt: run.run_attempt, commit: run.head_sha,
    workflowSourceSha: sha(sourceSha) ? sourceSha : null,
    status: run.status, conclusion: run.conclusion || null,
    createdAt: run.created_at || null, updatedAt: run.updated_at || null,
  };
}

function stepStatus(step) {
  if (!step) return 'not-run';
  if (step.status !== 'completed') return 'pending';
  if (step.conclusion === 'success') return 'passed';
  if (step.conclusion === 'failure') return 'non-success';
  if (['cancelled', 'skipped', 'timed_out', 'action_required'].includes(step.conclusion)) return step.conclusion;
  return 'unknown';
}

export function observations(jobs) {
  const seen = new Map();
  // Only accept the named, single workflow job and strictly scoped step names.
  for (const job of jobs.filter(j => j.name === 'Studio bounded SPEC suites' && id(j.id))) {
    for (const step of job.steps || []) {
      const match = stepPattern.exec(step.name);
      if (!match) continue;
      const [, spec, scope] = match;
      if (seen.has(spec)) throw new Error('Duplicate Studio suite: ' + spec);
      seen.set(spec, {scope: scope.split(',').map(name => 'tests/' + name + '.test.ts'),
        status: stepStatus(step), jobId: job.id});
    }
  }
  return seen;
}

// A distinct job measures this Studio revision against exactly one OMI
// revision. Never promote a local suite verdict to a cross-repository pass.
export function publicationExchange(run, jobs) {
  const absent = { status: run && run.status !== 'completed' ? 'pending' : 'not-run', jobId: null, omiCommit: null };
  if (!run) return absent;
  const prefix = 'SPEC-350/360 publication exchange v1 @ ';
  const found = jobs.filter(job => typeof job.name === 'string' && job.name.startsWith(prefix));
  if (!found.length) {
    const resolver = jobs.find(job => job.name === 'Resolve OMI publication reference' && id(job.id));
    if (resolver && ['failure', 'timed_out', 'cancelled'].includes(resolver.conclusion))
      return { ...absent, status: stepStatus(resolver), jobId: resolver.id };
    return absent;
  }
  const job = found[0];
  const omiCommit = job.name.slice(prefix.length);
  if (found.length !== 1 || !sha(omiCommit) || !id(job.id) || job.head_sha !== run.head_sha ||
      job.run_id !== run.id || job.run_attempt !== run.run_attempt)
    return { ...absent, status: 'unknown' };
  const checks = (job.steps || []).filter(step => step.name === 'Verify 63 synthetic publication checks');
  const status = stepStatus(job);
  const verified = checks.length === 1 && stepStatus(checks[0]) === 'passed';
  const result = { status: status === 'passed' && !verified ? 'unknown' : status, jobId: job.id, omiCommit };
  // Older runs have no row-order evidence. Neither the parent job nor a
  // similarly named suite is sufficient to fill in this optional observation.
  const order = (job.steps || []).filter(step => step.name === 'Compare selected row order with OMI v1');
  if (order.length) {
    const observed = order.length === 1 ? stepStatus(order[0]) : 'unknown';
    result.rowOrderV1 = observed === 'passed' && result.status !== 'passed' ? 'unknown' : observed;
  }
  return result;
}

export function composeStudioReport(inventory, main, current, previous, currentJobs, previousJobs, currentSource, previousSource, observedAt) {
  if (!sha(main)) throw new Error('Invalid Studio main revision');
  if (current && (!validRun(current) || current.head_sha !== main)) throw new Error('Current run is not Studio main');
  if (previous && (!validRun(previous) || previous.head_sha === main || previous.status !== 'completed' || current && previous.id >= current.id))
    throw new Error('Invalid prior Studio run');
  const currentRun = normalizeRun(current, currentSource);
  const previousRun = normalizeRun(previous, previousSource);
  const now = observations(currentJobs);
  const before = observations(previousJobs);
  return {
    format: 'omi-studio-ci-status/1', observedAt, studioMain: main,
    currentRun, previousRun, scope: 'bounded Studio test command conclusions (not normative conformance)',
    publicationExchange: {
      current: publicationExchange(current, currentJobs),
      previous: publicationExchange(previous, previousJobs),
    },
    models: inventory.map(({identifier}) => {
      const latest = now.get(identifier) || {scope: [], status: current && current.status !== 'completed' ? 'pending' : 'not-run', jobId: null};
      const prior = before.get(identifier) || null;
      let comparison = 'not-comparable';
      if ((currentRun?.status === 'completed' || currentJobs.some(j => j.name === 'Studio bounded SPEC suites' && j.status === 'completed')) && currentRun && prior && prior.scope.length &&
          currentRun.workflowSourceSha && currentRun.workflowSourceSha === previousRun?.workflowSourceSha) {
        const same = JSON.stringify(latest.scope) === JSON.stringify(prior.scope);
        if (same) {
          comparison = latest.status === prior.status ? 'unchanged' :
            prior.status === 'passed' ? (latest.status === 'non-success' ? 'regression' : 'lost-verification') :
            latest.status === 'passed' ? 'recovered' : 'changed';
        } else if (latest.scope.length === 0 && prior.status === 'passed') comparison = 'lost-verification';
      }
      return {identifier, current: latest, previous: prior, comparison};
    }),
  };
}

async function github(path, { optional404 = false } = {}) {
  const token = process.env.GH_TOKEN;
  const call = auth => fetch(apiRoot + path, { headers: {
    Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28',
    ...(auth && token ? {Authorization: 'Bearer ' + token} : {}),
  }, redirect: 'error', signal: AbortSignal.timeout(30_000) });
  let response = await call(Boolean(token));
  // An installation token may not have cross-repository Actions permission.
  // Read only public API resources; no secret is needed for the fallback.
  if (token && [403, 404].includes(response.status)) response = await call(false);
  if (optional404 && response.status === 404) return null;
  if (!response.ok) throw new Error('Public Studio API ' + response.status + ' for ' + path);
  return response.json();
}

async function jobs(run) {
  if (!run) return [];
  const result = await github('/actions/runs/' + run.id + '/attempts/' + run.run_attempt + '/jobs?per_page=100');
  if (!Array.isArray(result.jobs) || result.total_count > result.jobs.length) throw new Error('Incomplete jobs collection');
  return result.jobs;
}

async function workflowSource(run) {
  if (!run) return null;
  const item = await github('/contents/.github/workflows/' + workflow + '?ref=' + run.head_sha);
  if (!sha(item.sha)) throw new Error('Workflow source not pinned');
  return item.sha;
}

export async function collectStudioReport() {
  const inventory = await collectRequirementInventory();
  const head = await github('/commits/main');
  if (!sha(head.sha)) throw new Error('Studio main revision missing');
  const list = await github('/actions/workflows/' + workflow + '/runs?branch=main&per_page=50', {optional404: true});
  if (list && !Array.isArray(list.workflow_runs)) throw new Error('Malformed workflow run list');
  if (!list) throw new Error('Studio observation workflow is not available yet; preserve the previous feed');
  const {current, previous} = selectRuns(list.workflow_runs, head.sha);
  const [currentJobs, previousJobs, currentSource, previousSource] = await Promise.all([
    jobs(current), jobs(previous), workflowSource(current), workflowSource(previous),
  ]);
  // Main may advance while querying. Retry on the next schedule instead of
  // publishing a mixed snapshot labelled as current.
  if ((await github('/commits/main')).sha !== head.sha) throw new Error('Studio main advanced during collection');
  return composeStudioReport(inventory, head.sha, current, previous, currentJobs, previousJobs,
    currentSource, previousSource, new Date().toISOString());
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const output = resolve(process.argv[2] || '.generated/studio-ci-status.json');
  const report = await collectStudioReport();
  await mkdir(dirname(output), {recursive: true});
  await writeFile(output, JSON.stringify(report, null, 2) + '\n');
}
