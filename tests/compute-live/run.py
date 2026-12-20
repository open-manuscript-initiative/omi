"""SPEC-311 loopback lab. No remote URL, manuscript or reusable key input."""
import argparse
import base64
import concurrent.futures as futures
import contextlib
import datetime
import http.client
import json
import os
from pathlib import Path
import secrets
import shutil
import selectors
import signal
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import time

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'proposals/open-compute-interface/conformance'))
import check as spec

CALLER = 'https://studio.example.test'
PROFILES = {'probe': 'omi-pdf-probe/1', 'institutional': 'omi-institutional-pdf/1',
            'personal': 'omi-personal-pdf/1'}
LOOPBACK = '127.0.0.1'


def expect(condition, message):
    if not condition:
        raise AssertionError(message)


def parallel(items, function):
    with futures.ThreadPoolExecutor(max_workers=len(items)) as pool:
        return list(pool.map(function, items))


class LocalTLS(http.client.HTTPSConnection):
    """Fixed loopback destination, normal TLS chain and hostname checks."""

    def connect(self):
        raw = socket.create_connection((LOOPBACK, self.port), timeout=12)
        self.sock = self._context.wrap_socket(raw, server_hostname=self.host)


def shutdown(child):
    if child.poll() is None:
        child.terminate()
        try:
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            with contextlib.suppress(ProcessLookupError):
                os.killpg(child.pid, signal.SIGKILL)
            child.wait()
    child.stdout.close()


def launch(stack, argv, directory, env, ready):
    child = subprocess.Popen(['node', *argv], cwd=directory, env=env, start_new_session=True,
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE)
    stack.callback(shutdown, child)
    with selectors.DefaultSelector() as watch:
        watch.register(child.stdout, selectors.EVENT_READ)
        expect(watch.select(30) and ready in child.stdout.readline(256), 'Service startup failed')
    return child


def runtime(args, home):
    return {'PATH': os.environ['PATH'], 'HOME': str(home), 'TMPDIR': str(home), 'LANG': 'C.UTF-8',
            'VIVLIOSTYLE_CLI_JS': str(args.cli), 'VIVLIOSTYLE_EXECUTABLE_BROWSER': str(args.browser)}


class Provider:
    def __init__(self, kind, args, base, stack):
        self.kind = kind
        self.protocol = PROFILES[kind]
        self.path = spec.PATHS[self.protocol]
        self.host = kind + '.example.test'
        self.work = base / (kind + '-worker')
        home = self.home = base / kind
        self.work.mkdir(mode=0o700)
        home.mkdir(mode=0o700)
        self.worker = None
        self.private = kind != 'probe'
        env = runtime(args, home)
        if self.private and args.transport == 'unix':
            self.worker = launch(stack, [HERE / 'worker.mjs', args.studio, 'unix'], self.work,
                                 runtime(args, self.work), b'worker ready')
            env['PDF_WORKER_SOCKET'] = str(self.work / 'worker.sock')
        cert, key = home / 'cert.pem', home / 'key.pem'
        subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
                        '-keyout', key, '-out', cert, '-subj', '/CN=' + self.host,
                        '-addext', 'subjectAltName=DNS:' + self.host], check=True, timeout=15,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.context = ssl.create_default_context(cafile=str(cert))
        with socket.socket() as reservation:
            reservation.bind((LOOPBACK, 0))
            self.port = reservation.getsockname()[1]
        self.authority = f'{self.host}:{self.port}'
        self.origin = 'https://' + self.authority
        spec.canonical_provider_origin(self.origin, CALLER)
        prefix = 'OMI_PROBE_' if not self.private else 'OMI_' + kind.upper() + '_PDF_'
        config = dict(CERT=str(cert), KEY=str(key), HOST=self.authority, BIND=LOOPBACK, ORIGIN=CALLER)
        if kind == 'institutional':
            self.signer = Ed25519PrivateKey.generate()
            public = self.signer.public_key().public_bytes(serialization.Encoding.DER,
                                                         serialization.PublicFormat.SubjectPublicKeyInfo)
            config.update(REGION='HU', VERIFY_KEY=base64.b64encode(public).decode())
        elif kind == 'personal':
            self.secret = secrets.token_hex(32)
            config.update(REGION='HU', SECRET='omipdf3_' + self.secret)
        else:
            self.token = 'omipdf1_' + secrets.token_hex(32)
            config.update(TOKEN=self.token)
        env.update({prefix + k: v for k, v in config.items()})
        if self.private and args.transport == 'stdio':
            argv = [HERE / 'stdio-provider.mjs', args.studio, kind, self.work]
        else:
            name = kind + '-pdf-provider.mjs' if self.private else 'pdf-probe-provider.mjs'
            argv = [args.studio / 'scripts' / name]
        launch(stack, argv, home, env, b'provider listening.')
        _, headers, body = self.exchange('GET', '/capabilities', {}, None, (200,))
        self.offer = spec.document('capabilities', body)
        expect(self.offer['protocol'] == self.protocol and self.offer['costMicros'] == 0, 'Offer mismatch')
        expect(dict(headers).get('access-control-allow-origin') == CALLER, 'Discovery origin mismatch')
        self.rows = []

    def exchange(self, verb, suffix, auth, payload, expected, limit=4096):
        headers = {'Host': self.authority, 'Origin': CALLER, **auth}
        if payload is not None:
            headers['Content-Type'] = 'application/json'
        with contextlib.closing(LocalTLS(self.host, self.port, context=self.context, timeout=12)) as conn:
            conn.request(verb, self.path + suffix, body=payload, headers=headers)
            response = conn.getresponse()
            expect(response.status in expected, f'{self.kind} {verb}: {response.status}, expected {expected}')
            data = response.read(limit + 1)
            expect(len(data) <= limit, 'Response limit exceeded')
            return response.status, [(k.lower(), v) for k, v in response.getheaders()], data

    def events(self):
        path = self.work / 'events'
        return path.read_text().splitlines() if path.exists() else []


class Job:
    def __init__(self, p, source=None):
        self.p = p
        self.job = secrets.token_hex(16)
        self.path = '/jobs/' + self.job
        self.marker = p.kind.upper() + secrets.token_hex(4)
        if p.private:
            html = source or ('<!doctype html><html lang="hu"><head><meta charset="utf-8">'
                              '<style>h2{break-before:page}</style></head><body><h1>' + self.marker +
                              '</h1><p>Árvíztűrő tükörfúrógép</p><h2>Második fejezet</h2></body></html>')
            self.body = spec.compact_json({'html': html, 'fileName': 'manuscript.pdf'})
        else:
            self.body = spec.PROBE_BODY
            self.marker = 'OMI PDF 1'
        self.digest = spec.sha256(self.body)
        spec.request_body(self.body, self.digest, p.protocol, p.offer['maxInputBytes'])
        issued = int(time.time())
        if p.kind == 'institutional':
            nonce = secrets.token_bytes(32)
            message = spec.institutional_message(p.origin, 'HU', self.job, self.digest, spec.sha256(nonce), issued)
            signature = base64.urlsafe_b64encode(p.signer.sign(message)).rstrip(b'=').decode()
            token = f'omipdf2_{issued}.{signature}.{nonce.hex()}'
        elif p.kind == 'personal':
            self.proof = (CALLER, p.origin, p.offer, self.job, self.digest, issued)
            token = f'omipdf3_{issued}.' + spec.personal_mac(p.secret, 'job', *self.proof)
        else:
            token = p.token
        self.auth = {'Authorization': 'Bearer ' + token, 'X-OMI-Compute-Input': self.digest}
        self.receipts = []

    def send(self, method, *statuses, artifact=False):
        status, headers, data = self.p.exchange(
            method, self.path + ('/artifact' if artifact else ''), self.auth,
            self.body if method == 'PUT' else None, statuses,
            self.p.offer['maxOutputBytes'] if artifact else 4096)
        if method == 'HEAD' and status == 204 and self.p.kind == 'personal':
            spec.verify_personal_mac(dict(headers)['x-omi-compute-admission'], self.p.secret, 'admit', *self.proof)
        if artifact and status == 200:
            meta = {'status': status, 'redirected': False, 'headers': [
                {'name': k, 'value': v} for k, v in headers if k in spec.PUBLIC_HEADERS]}
            spec.artifact(meta, data, self.job, self.digest, self.p.offer['maxOutputBytes'], self.receipts[-1])
            return data
        if method in ('PUT', 'GET') and status in (200, 202):
            self.receipts.append(spec.document('job-receipt', data))
            spec.receipts(self.receipts, self.p.protocol, self.job, self.digest)
        return status

    def finish(self):
        for _ in range(160):
            if self.receipts[-1]['status'] not in ('running', 'queued'):
                break
            time.sleep(.25)
            self.send('GET', 200)
        expect(self.receipts[-1]['status'] == 'completed', self.p.kind + ' render incomplete')
        pdf = self.send('GET', 200, artifact=True)
        text = subprocess.run(['pdftotext', '-enc', 'UTF-8', '-', '-'], input=pdf, capture_output=True,
                              check=True, timeout=10).stdout.decode()
        pages = [page for page in text.split('\f') if page.strip()]
        second = 'Második fejezet' if self.p.private else 'OMI PDF 2'
        expect(len(pages) == 2 and self.marker in pages[0] and 'Árvíztűrő tükörfúrógép' in pages[0]
               and second in pages[1], self.p.kind + ' incorrect PDF content')
        self.send('DELETE', 204)
        self.send('GET', 410, artifact=True)
        return len(pdf), text


def wave(p, width, barrier):
    jobs = [Job(p) for _ in range(width)]
    if p.private:
        parallel(jobs, lambda job: job.send('HEAD', 204))


    def upload(job):
        barrier.wait()
        start = time.monotonic()
        status = job.send('PUT', 202, 429)
        return status, round((time.monotonic() - start) * 1000, 1), start

    results = parallel(jobs, upload)
    start = min(row[2] for row in results)
    admitted = [job for job, (status, _, _) in zip(jobs, results) if status == 202]
    expect(len(admitted) == 1, p.kind + ' expected a single dispatch under contention')
    winner, = admitted
    size, text = winner.finish()
    if p.private:
        expect(all(j.marker not in text for j in jobs if j != winner), 'Unexpected job marker')
        expect(not list(p.work.glob('omi-vivliostyle-*')), 'PDF staging data remained')
    else:
        expect(not list(p.home.glob('omi-workstation-job-*')), 'Probe workspace remained')
    p.rows.append({'width': width, 'accepted': 1, 'busy429': width - 1, 'bytes': size,
                   'putMs': sorted(t for _, t, _ in results), 'waveMs': round((time.monotonic() - start) * 1000)})
    return winner.marker, text


def isolate(p):
    before = len(p.events())
    for source in ['<script></script>', '<img src="https://assets.example.test/sample.png">']:
        job = Job(p, source)
        job.send('HEAD', 204)
        job.send('PUT', 422)
        job.send('DELETE', 204)
    expect(len(p.events()) == before, 'Rejected input reached worker')
    job = Job(p)
    job.send('HEAD', 204)
    job.send('PUT', 202)
    deadline = time.monotonic() + 40
    while len(p.events()) == before and time.monotonic() < deadline:
        time.sleep(.025)
    expect(p.events()[before:] == ['started'], 'Missing in-flight observation')
    job.send('DELETE', 204)
    job.send('GET', 410, artifact=True)
    Job(p).send('HEAD', 429)
    while 'drained' not in p.events()[before:] and time.monotonic() < deadline:
        time.sleep(.1)
    expect(p.events()[before:] == ['started', 'rendered', 'drained'], 'No late result to test')
    job.send('GET', 410, artifact=True)
    probe = Job(p)
    for _ in range(50):
        if probe.send('HEAD', 204, 429) == 204:
            break
        time.sleep(.1)
    else:
        raise AssertionError('Capacity did not recover')
    if p.worker:
        p.worker.terminate()
        p.worker.wait(timeout=5)
        expect(not (p.work / 'worker.sock').exists(), 'Worker socket remained')
        Job(p).send('HEAD', 503)
    expect(not list(p.work.glob('omi-vivliostyle-*')), 'PDF staging data remained')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('studio', 'cli', 'browser'):
        parser.add_argument('--' + name, type=lambda s: Path(s).resolve(), required=True)
    parser.add_argument('--transport', choices=['unix', 'stdio'], default='unix')
    args = parser.parse_args()
    for tool in ('node', 'openssl', 'pdftotext'):
        expect(shutil.which(tool), 'Missing runtime: ' + tool)
    expect(args.cli.is_file() and args.browser.is_file(), 'Missing Vivliostyle CLI or browser')
    pin = json.loads((HERE / 'studio.json').read_text())
    for name, digest in pin['files'].items():
        expect(spec.sha256((args.studio / name).read_bytes()) == digest, 'Studio source drift: ' + name)
    started = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
    with tempfile.TemporaryDirectory(prefix='oci-') as tmp, contextlib.ExitStack() as stack:
        services = [Provider(k, args, Path(tmp), stack) for k in PROFILES]
        for width in (1, 4, 8, 16):
            barrier = threading.Barrier(width * len(services), timeout=30)
            outputs = parallel(services, lambda p: wave(p, width, barrier))
            for marker, text in outputs:
                expect(all(other not in text for other, _ in outputs if other != marker), 'Cross-provider marker')
            print(f'Passed {width} submissions per profile', file=sys.stderr)
        parallel(services[1:], isolate)
        for p in services[1:]:
            expect(p.events() == ['started', 'rendered', 'drained'] * 5, 'Unexpected worker dispatches')
        checks = [HERE / name for name in ('run.py', 'worker.mjs', 'stdio-provider.mjs', 'studio.json')]
        checks += [Path(spec.__file__), ROOT / 'docs/specifications/open-compute-interface.md']
        print(json.dumps({'format': 'omi-311-loopback/1', 'transport': args.transport,
                          'studioRevision': pin['revision'], 'startedUtc': started, 'specification': 'OMI-SPEC-311', 'draft': '0.1.0',
                          'sources': {path.name: spec.sha256(path.read_bytes()) for path in checks},
                          'versions': {'python': sys.version.split()[0],
                                       'node': subprocess.check_output(['node', '-v'], text=True).strip(),
                                       'browser': subprocess.check_output([args.browser, '--version'], text=True,
                                                                          timeout=10).strip(),
                                       'renderer': 'vivliostyle-cli/11.0.4'},

                          'externalDeployment': False, 'independentConformance': False,
                          'waves': {p.kind: p.rows for p in services},
                          'privateChecks': {'rejectedBeforeDispatch': 4, 'cancelledDuringRender': 2,
                                            'lateResultsWithheld': 2, 'workerLoss503': 2 if args.transport == 'unix' else None}},
                         indent=2))


if __name__ == '__main__':
    main()
