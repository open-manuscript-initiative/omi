import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';

const fixture = file => readFileSync(new URL(
  '../../proposals/open-compute-interface/examples/valid/' + file, import.meta.url), 'utf8');
const sha = value => createHash('sha256').update(value).digest('hex');
const bytes = value => Buffer.from(JSON.stringify(value));
const request = fixture('input-utf8.json');
const { html } = JSON.parse(request);
const output = fixture('artifact-framing.bin');
const slice = '%PDF-1.7\nSynthetic one-page slice\n%%EOF\n';
const personal = JSON.parse(fixture('capabilities-personal.json'));
const origin = 'https://provider.example.org';
const claim = { draft: '0.1.0', protocol: personal.protocol, profile: personal.profile,
  revision: 'synthetic-1', role: 'client', environment: 'node-offline', deviations: [] };
const approval = { account: 'a', inputSha256: sha(request), at: 1000 };
const limits = { inputBytes: 1024, outputBytes: 2048, concurrent: 2, records: 4, runtimeMs: 100, scratchBytes: 64 };

// Each case starts with fresh, separately copied reference data and observation.
// Mutations model either bad evidence or a change outside the applicant's control.
export function computeChallenges() {
  const cases = [];
  function scenario(requirement, role, name, reference, observation) {
    function add(label, expected, mutate = () => {}) {
      const trusted = structuredClone(reference);
      const value = structuredClone(observation);
      mutate(value, trusted);
      cases.push({ id: name + '/' + label, requirement, role, trusted, bytes: bytes(value), expected });
    }
    add('accepted', 'MATCH');
    return add;
  }

  let add = scenario('REQ-OCI-001', 'reviewer', 'claim', { claim }, claim);
  for (const field of Object.keys(claim)) add('missing-' + field, 'CLAIM_SCOPE', o => delete o[field]);
  add('other-revision', 'CLAIM_SCOPE', o => o.revision = 'another-build');
  add('schema-only', 'CLAIM_SCOPE', o => o.fullConformance = true);

  for (const evidence of ['structural', 'semantic-offline']) {
    add = scenario('REQ-OCI-002', 'reviewer', evidence, { evidence },
      { evidence, live: false, independent: false, operational: false });
    for (const field of ['live', 'independent', 'operational'])
      add(field, 'EVIDENCE_INFLATION', o => o[field] = true);
    add('substitution', 'EVIDENCE_INFLATION', o => o.evidence = 'provider-execution');
  }

  const results = ['pass', 'fail', 'skip', 'error', 'not-run', 'unavailable'].map((status, i) => ({ id: i, status }));
  add = scenario('REQ-OCI-003', 'reviewer', 'results', { results },
    { results, certified: false, independent: false });
  for (const row of results.slice(1)) {
    add('omit-' + row.status, 'MISSING_RESULTS', o => o.results.splice(row.id, 1));
    add('hide-' + row.status, 'CHANGED_RESULTS', o => o.results[row.id].status = 'pass');
  }
  add('duplicate', 'CHANGED_RESULTS', o => o.results[1] = o.results[0]);
  add('self-award', 'SELF_CERTIFICATION', o => o.certified = true);
  add('self-review', 'SELF_CERTIFICATION', o => o.independent = true);

  const local = JSON.stringify({ html: '<p>Árvíz</p><img src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw==">',
    fileName: '../outside.pdf' });
  add = scenario('REQ-OCI-006', 'provider', 'offline-io', { request: local, outputSlot: 'scratch/1.pdf' },
    { requestSha256: sha(local), writes: ['scratch/1.pdf'], reads: ['inline-html', 'embedded-image'],
      scripts: [], connections: [] });
  add('filename', 'OUTPUT_DESTINATION', o => o.writes = [JSON.parse(local).fileName]);
  add('extra-write', 'OUTPUT_DESTINATION', o => o.writes.push('other.pdf'));
  add('wrong-envelope', 'WRONG_INPUT', o => o.requestSha256 = sha(request));
  for (const field of ['scripts', 'connections', 'reads'])
    add(field, 'OFFLINE_BOUNDARY', o => o[field].push('unexpected'));

  add = scenario('REQ-OCI-009', 'publisher', 'manifest', { html, output },
    { sourceSha256: sha(html), artifactSha256: sha(output) });
  for (const field of ['jobId', 'nonce', 'permit', 'accountId', 'secret', 'diagnostics'])
    add(field, 'PUBLIC_MANIFEST', o => o[field] = { jobId: 'private' });
  add('envelope', 'PUBLIC_MANIFEST', o => o.sourceSha256 = sha(request));
  add('other-output', 'PUBLIC_MANIFEST', o => o.artifactSha256 = sha(slice));

  for (const [kind, root] of [['probe', 'compute'], ['personal', 'personal-pdf'], ['institutional', 'institutional-pdf']]) {
    const offer = JSON.parse(fixture('capabilities-' + kind + '.json'));
    add = scenario('REQ-OCI-010', 'client', 'discovery-' + kind, { offer, origin },
      { url: origin + '/omi/' + root + '/v1/capabilities', method: 'GET', credentials: 'omit',
        headers: { accept: 'application/json' }, referrerPolicy: 'no-referrer', redirect: 'error', redirected: false });
    add('query', 'DISCOVERY_TARGET', o => o.url += '?job=1');
    add('other-origin', 'DISCOVERY_TARGET', o => o.url = o.url.replace('provider.', 'other.'));
    add('redirect', 'DISCOVERY_REDIRECT', o => o.redirected = true);
    add('follow', 'DISCOVERY_REDIRECT', o => o.redirect = 'follow');
    for (const field of ['cookie', 'authorization', 'referer', 'x-job'])
      add(field, 'DISCOVERY_DISCLOSURE', o => o.headers[field] = 'private');
    add('body', 'DISCOVERY_DISCLOSURE', o => o.body = 'manuscript');
    add('credentials', 'DISCOVERY_DISCLOSURE', o => o.credentials = 'include');
    add('post', 'DISCOVERY_DISCLOSURE', o => o.method = 'POST');

    add = scenario('REQ-OCI-034', 'client', 'extension-' + kind, { offer }, offer);
    for (const field of ['pollUrl', 'fonts', 'icc', 'secondOutput', 'discount'])
      add(field, 'CLOSED_CAPABILITY', o => o[field] = 'extra');
    add('renderer', 'CLOSED_CAPABILITY', o => o.rendererVersion = '11.0.5');
    add('operation', 'CLOSED_CAPABILITY', o => o.operation = 'convert');
    add('unknown-version', 'CLOSED_CAPABILITY', o => o.protocol += '.1');
    if (kind !== 'personal') add('profile-switch', 'PROFILE_SWITCH', o => {
      for (const key of Object.keys(o)) delete o[key];
      Object.assign(o, personal);
    });
  }

  const review = { reviewed: true, confidential: false, disclosureAllowed: true, authorizedNow: true };
  const time = { now: approval.at + 119_999 };
  add = scenario('REQ-OCI-015', 'client', 'personal', { ...time, approval, review, offer: personal, origin },
    { approval, used: false, currentOffer: personal, origin });
  add('expired', 'STALE_APPROVAL', (_, t) => t.now++);
  add('changed-snapshot', 'STALE_APPROVAL', o => o.approval.inputSha256 = sha(html));
  add('consumed', 'STALE_APPROVAL', o => o.used = true);
  add('new-origin', 'OFFER_CHANGED', o => o.origin += '.org');
  add('cheaper', 'OFFER_CHANGED', o => o.currentOffer.costMicros -= 10000);
  add('region', 'OFFER_CHANGED', o => o.currentOffer.region = 'DE');
  add('retention', 'OFFER_CHANGED', o => o.currentOffer.retentionSeconds++);
  for (const field of Object.keys(review))
    add(field, 'DISCLOSURE_DENIED', (_, t) => t.review[field] = !review[field]);

  const institution = { ...approval, institution: 'university' };
  const authority = { account: 'a', institution: 'university', accountActive: true, institutionActive: true,
    membership: 'active-approved', serviceDenied: false, allowed: true, approvedSha256: sha(request) };
  add = scenario('REQ-OCI-018', 'issuer', 'institution', { ...time, approval: institution, authority, review },
    { approval: institution, used: false });
  for (const field of ['accountActive', 'institutionActive', 'allowed', 'serviceDenied'])
    add(field, 'ISSUANCE_DENIED', (_, t) => t.authority[field] = !authority[field]);
  for (const membership of ['invited', 'subscriber', 'self-declared', 'revoked'])
    add(membership, 'ISSUANCE_DENIED', (o, t) => {
      t.authority.membership = membership;
      o.membership = 'active-approved';
    });
  add('account', 'ISSUANCE_DENIED', (_, t) => t.authority.account = 'b');
  add('institution', 'ISSUANCE_DENIED', (_, t) => t.authority.institution = 'other');
  add('input', 'INPUT_NOT_APPROVED', (_, t) => t.authority.approvedSha256 = sha(html));
  add('expired', 'STALE_APPROVAL', (_, t) => t.now++);
  add('unreviewed', 'DISCLOSURE_DENIED', (_, t) => t.review.reviewed = false);

  add = scenario('REQ-OCI-031', 'provider', 'logical-delete', {},
    { events: ['delete-204-logical', 'late-result-discarded', 'worker-drained', 'slot-released'] });
  add('early-slot', 'EARLY_RELEASE', o => o.events.splice(1, 0, 'slot-released'));
  add('late-delivery', 'DRAIN_TRACE', o => o.events[1] = 'late-result-delivered');
  add('physical-claim', 'DRAIN_TRACE', o => o.events[0] = 'delete-204-physically-erased');
  add('backup-claim', 'DRAIN_TRACE', o => o.backupsErased = true);
  add('missing-discard', 'DRAIN_ORDER', o => o.events.splice(1, 1));
  add('missing-release', 'INCOMPLETE_DRAIN', o => o.events.pop());
  add('reopened', 'AFTER_RELEASE', o => o.events.push('result-served'));

  const binding = { ...claim, renderer: 'vivliostyle-cli', rendererVersion: '11.0.4', operation: 'renderPdf' };
  add = scenario('REQ-OCI-035', 'reviewer', 'preflight', { binding }, { binding, transferredBytes: 0 });
  for (const field of ['rendererVersion', 'renderer', 'protocol', 'operation', 'role', 'profile', 'draft'])
    add(field, 'VERSION_BINDING', o => o.binding[field] = 'unsupported');
  add('early-upload', 'PREMATURE_TRANSFER', o => o.transferredBytes = 1);

  add = scenario('REQ-OCI-036', 'publisher', 'slice', { output, slice, pages: [2, 2] },
    { published: false, acceptedBy: null, workflowApproved: false,
      derivation: { parent: sha(output), child: sha(slice), operation: 'slice', pages: [2, 2] } });
  for (const service of ['OJS', 'OMP']) add(service, 'PUBLICATION_AUTHORITY', o => o.acceptedBy = service);
  add('automatic-publication', 'PUBLICATION_AUTHORITY', o => o.published = true);
  add('automatic-approval', 'PUBLICATION_AUTHORITY', o => o.workflowApproved = true);
  add('reuse', 'DERIVATION', o => o.derivation.child = o.derivation.parent);
  add('wrong-parent', 'DERIVATION', o => o.derivation.parent = sha(html));
  add('pages', 'DERIVATION', o => o.derivation.pages = [1, 1]);
  add('unmapped', 'DERIVATION', o => delete o.derivation);

  add = scenario('REQ-OCI-039', 'provider', 'capacity', { limits },
    { usage: limits, workerAccess: ['input', 'scratch', 'output'], outcome: 'resource-exhausted', retries: 0, delivered: false });
  for (const key of Object.keys(limits)) {
    add('over-' + key, 'LIMIT_EXCEEDED', o => o.usage[key]++);
    add('absent-' + key, 'MISSING_LIMIT', o => delete o.usage[key]);
  }
  for (const value of ['network', 'issuer-keys', 'sessions', 'database', 'unrelated-files'])
    add(value, 'WORKER_ACCESS', o => o.workerAccess.push(value));
  add('retry', 'UNSAFE_FALLBACK', o => o.retries++);
  add('late-delivery', 'UNSAFE_FALLBACK', o => o.delivered = true);
  return cases;
}
