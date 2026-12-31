import { readFile, appendFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { snapshot, summary } from './studio-spec-impact.mjs';

const repo = 'open-manuscript-initiative/omi';
const prefix = 'Sync Studio review through ';
const commitId = /^[a-f0-9]{40}$/;
class PullRequestPolicyError extends Error {}

export async function github(path, body, method = body ? 'POST' : 'GET') {
  const response = await fetch('https://api.github.com/repos/' + repo + '/' + path, {
    method, redirect: 'error', body: JSON.stringify(body),
    headers: { authorization: 'Bearer ' + process.env.GH_TOKEN, 'content-type': 'application/json' },
    signal: AbortSignal.timeout(30000),
  });
  if (!response.ok) {
    const failure = method + ' ' + path + ' returned ' + response.status;
    // Permission errors, secondary rate limits and policy refusals can all be 403.
    // Never echo the response body or treat an unrecognized denial as a prepared PR.
    if (method === 'POST' && path === 'pulls' && response.status === 403 &&
        !response.headers.has('retry-after') && response.headers.get('x-ratelimit-remaining') !== '0') {
      const details = await response.json().catch(() => null);
      if (/^GitHub Actions is not permitted to create or approve pull requests\.?$/i.test(details?.message))
        throw new PullRequestPolicyError(failure);
    }
    throw new Error(failure);
  }
  return response.json();
}

// One branch per accepted cursor. Only update the generated file, using its current blob as a precondition.
export async function publish(api, base, accepted, content, { scheduled = false, summaryFile } = {}) {
  const report = JSON.parse(content);
  if (![base, accepted, report.through].every(s => commitId.test(s)) ||
      report.from !== accepted || report.through === accepted) throw new Error('Invalid Studio interval');
  const branch = 'automation/studio-spec-' + accepted.slice(0, 16);
  const target = 'contents/' + snapshot;
  const main = await api('git/ref/heads/main');
  if (!commitId.test(main.object.sha)) throw new Error('Invalid OMI main revision');
  if (main.object.sha !== base) {
    if (scheduled) return { outcome: 'superseded' };
    throw new Error('OMI main advanced. Retry with current main.');
  }
  const refs = await api('git/matching-refs/heads/' + branch);
  const existing = refs.find(r => r.ref === 'refs/heads/' + branch);
  if (!existing) await api('git/refs', { ref: 'refs/heads/' + branch, sha: base });
  const file = await api(target + '?ref=' + branch);
  const blob = createHash('sha1').update('blob ' + Buffer.byteLength(content) + '\0').update(content).digest('hex');
  if (file.sha !== blob) {
    if (existing) {
      const latest = await api('commits/' + branch);
      if (latest.sha !== existing.object.sha ||
          (latest.sha !== base && (!latest.commit.message.startsWith(prefix) ||
           latest.files.length !== 1 || latest.files[0].filename !== snapshot))) {
        throw new Error('Automation branch was edited. Review before continuing.');
      }
    }
    await api(target, { branch, sha: file.sha, message: prefix + report.through,
      content: Buffer.from(content).toString('base64') }, 'PUT');
  }
  const pulls = await api('pulls?state=open&base=main&head=open-manuscript-initiative:' + branch);
  const current = pulls.find(p => p.head.repo?.full_name === repo && p.head.ref === branch);
  const title = 'OMI-SPEC · Studio ' + accepted.slice(0, 8) + '…' + report.through.slice(0, 8);
  const body = summary(report) + '\nA frissítés az állapotmátrix adatait érinti. ' +
    'A normatív szöveg, a verzió és az érettségi szint változatlan.\n';
  if (current) {
    if (current.title === title && current.body === body) return current;
    return api('pulls/' + current.number, { title, body }, 'PATCH');
  }
  try {
    return await api('pulls', { base: 'main', head: branch, title, body });
  } catch (error) {
    const compare = 'https://github.com/' + repo + '/compare/main...' + branch;
    if (error instanceof PullRequestPolicyError) return { outcome: 'manual', compare };
    if (summaryFile) await appendFile(summaryFile, 'PR creation failed. [Inspect the prepared branch](' + compare + ')\n');
    throw error;
  }
}

export function publicationSummary(result) {
  if (result.outcome === 'superseded') {
    return 'OMI main advanced during assessment. No changes were written. The next scheduled run will reassess main.\n';
  }
  if (result.outcome === 'manual') {
    return 'GitHub Actions cannot open pull requests under the current policy. The review branch is ready. ' +
      '[Open the review PR manually](' + result.compare + '). The accepted Studio revision is unchanged.\n';
  }
  if (!Number.isInteger(result.number) || !result.html_url) throw new Error('Invalid review PR response');
  return '[OMI-SPEC PR #' + result.number + '](' + result.html_url + ')\n';
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const content = await readFile(process.argv[2], 'utf8');
  if (createHash('sha256').update(content).digest('hex') !== process.env.REPORT_SHA256)
    throw new Error('Unexpected artifact');
  const accepted = JSON.parse(await readFile(snapshot, 'utf8')).through;
  const result = await publish(github, process.env.GITHUB_SHA, accepted, content, {
    scheduled: process.env.GITHUB_EVENT_NAME === 'schedule',
    summaryFile: process.env.GITHUB_STEP_SUMMARY,
  });
  const message = publicationSummary(result);
  if (result.outcome === 'manual') console.log('::warning::' + message.trim());
  if (result.outcome === 'superseded') console.log('::notice::' + message.trim());
  await appendFile(process.env.GITHUB_STEP_SUMMARY, message);
}
