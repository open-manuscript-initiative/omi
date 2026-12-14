import { createHash } from 'node:crypto';
import { resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseUniqueJson } from './parse-unique-json.mjs';
import { limitedFile } from './read-limited-file.mjs';

const planLimit = 128 * 1024;
const totalLimit = 32 * 1024 * 1024;
const maxFiles = 128;
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const digest = value => typeof value === 'string' && /^[a-f0-9]{64}$/.test(value);
const id = value => Number.isSafeInteger(value) && value > 0;
const signature = value => typeof value === 'string' && /^[a-z0-9._:-]{1,192}$/i.test(value);
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const same = (a, b) => Array.isArray(a) && a.length === b.length && a.every((value, i) => value === b[i]);

function parse(bytes) {
  const plan = parseUniqueJson(bytes, { maxInputBytes: planLimit });
  if (!object(plan) || plan.profile !== 'urn:omi:profile:ojs-jats-delivery-observation:0.1.0' ||
      !signature(plan.installationId) || !id(plan.issueId) || !Array.isArray(plan.articles) ||
      !plan.articles.length || plan.articles.length > 32) throw new Error('INVALID_PLAN');
  const seen = new Set();
  let needed = 0;
  for (const article of plan.articles) {
    if (!object(article) || !id(article.submissionId) || !id(article.publicationId) || !signature(article.buildId) ||
        typeof article.fileName !== 'string' || !/^[a-z0-9][a-z0-9._-]{0,191}\.xml$/i.test(article.fileName) ||
        !digest(article.sha256) || !Array.isArray(article.imageDigests) || article.imageDigests.length > 64 ||
        !article.imageDigests.every(digest) || !(article.receipt === null || object(article.receipt)) ||
        (article.attempted !== undefined && typeof article.attempted !== 'boolean') ||
        (article.attempted === false && article.receipt !== null))
      throw new Error('INVALID_PLAN');
    const key = article.submissionId + ':' + article.publicationId;
    if (seen.has(key)) throw new Error('DUPLICATE_ARTICLE_SCOPE');
    seen.add(key);
    needed += 1 + article.imageDigests.length;
  }
  if (needed > maxFiles) throw new Error('INPUT_LIMIT');
  return { plan, needed };
}

export function reviewOjsJatsDelivery(planBytes, files) {
  if (!(planBytes instanceof Uint8Array) || !Array.isArray(files) || !files.every(x => x instanceof Uint8Array))
    throw new TypeError('Expected plan and file byte arrays');
  if (planBytes.length > planLimit || files.length > maxFiles ||
      files.reduce((total, file) => total + file.length, 0) > totalLimit)
    return { outcome: 'indeterminate', code: 'INPUT_LIMIT' };
  const binding = { planSha256: hash(planBytes) };
  let input;
  try { input = parse(planBytes); }
  catch (error) {
    const code = ['DUPLICATE_ARTICLE_SCOPE', 'INPUT_LIMIT'].includes(error.message) ? error.message : 'INVALID_PLAN';
    return { ...binding, outcome: 'indeterminate', code };
  }
  if (input.needed !== files.length || files.some(bytes => !bytes.length))
    return { ...binding, outcome: 'indeterminate', code: 'INCOMPLETE_ARTIFACT_SET' };

  let index = 0;
  const nativeIds = { galleyId: new Map(), submissionFileId: new Map(), nativeJatsFileId: new Map() };
  const { plan } = input;
  const results = plan.articles.map((article, i) => {
    const xmlMatches = hash(files[index++]) === article.sha256;
    const assetDigests = article.imageDigests.map(() => hash(files[index++]));
    const findings = [];
    if (!xmlMatches) findings.push('XML_DIGEST_MISMATCH');
    if (!same(assetDigests, article.imageDigests)) findings.push('IMAGE_DIGEST_OR_ORDER_MISMATCH');
    const r = article.receipt;
    if (r !== null) {
      if (r.protocol !== 'omi-publication-artifact/1' || r.format !== 'jats' ||
          r.submissionId !== article.submissionId || r.publicationId !== article.publicationId ||
          r.issueId !== plan.issueId || r.buildId !== article.buildId || r.sha256 !== article.sha256 ||
          r.artifactFileName !== article.fileName || r.mediaType !== 'application/xml' ||
          r.provenanceVerified !== true || r.published !== false || !id(r.galleyId) ||
          !id(r.submissionFileId) || !id(r.nativeJatsFileId) ||
          !same(r.jatsImageDigests ?? (article.imageDigests.length ? null : []), article.imageDigests)) {
        findings.push('RECEIPT_BINDING_MISMATCH');
      } else {
        for (const field of Object.keys(nativeIds)) {
          const prior = nativeIds[field].get(r[field]);
          if (prior !== undefined && prior !== i) {
            if (!findings.includes('NATIVE_ID_REUSED_ACROSS_ARTICLES')) findings.push('NATIVE_ID_REUSED_ACROSS_ARTICLES');
          } else nativeIds[field].set(r[field], i);
        }
      }
    }
    return { article: i + 1, outcome: findings.length ? 'conflict' : r === null ? (article.attempted === false ? 'not-attempted' : 'unconfirmed') : 'matched', findings };
  });
  const conflicts = results.some(a => a.outcome === 'conflict');
  return { ...binding, outcome: conflicts ? 'conflict'
    : results.some(a => a.outcome !== 'matched') ? 'indeterminate' : 'matched', articles: results };
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const [path, ...paths] = process.argv.slice(2);
  let result;
  try {
    if (!path || !paths.length) throw new Error('INPUT_UNAVAILABLE');
    if (paths.length > maxFiles) throw new Error('INPUT_LIMIT');
    const plan = await limitedFile(path, planLimit);
    const files = [];
    let left = totalLimit;
    for (const file of paths) {
      const bytes = await limitedFile(file, left);
      left -= bytes.length;
      files.push(bytes);
    }
    result = reviewOjsJatsDelivery(plan, files);
  } catch (error) {
    result = { outcome: 'indeterminate', code: error.message === 'INPUT_LIMIT' ? 'INPUT_LIMIT' : 'INPUT_UNAVAILABLE' };
  }
  console.log(JSON.stringify(result, null, 2));
  process.exitCode = { matched: 0, conflict: 1, indeterminate: 2 }[result.outcome];
}
