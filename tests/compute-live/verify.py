"""Verify report scope, input bindings and counts. No external service calls."""
import hashlib
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify(data, transport):
    require(transport in ('stdio', 'unix') and data['transport'] == transport, 'Worker transport')
    require(data['format'] == 'omi-311-loopback/1' and data['specification'] == 'OMI-SPEC-311'
            and data['draft'] == '0.1.0', 'Unexpected contract')
    require(data['externalDeployment'] is False and data['independentConformance'] is False, 'Scope drift')
    require(data['versions']['renderer'] == 'vivliostyle-cli/11.0.4', 'Renderer')
    require(data['studioRevision'] == json.loads((HERE / 'studio.json').read_text())['revision'], 'Studio revision')
    sources = [HERE / p for p in ('run.py', 'worker.mjs', 'stdio-provider.mjs', 'studio.json')]
    sources += [ROOT / 'proposals/open-compute-interface/conformance/check.py',
                ROOT / 'docs/specifications/open-compute-interface.md']
    require(data['sources'] == {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sources}, 'Source drift')
    require(set(data['waves']) == {'probe', 'institutional', 'personal'}, 'Missing profile')
    for profile, waves in data['waves'].items():
        require([row['width'] for row in waves] == [1, 4, 8, 16], profile + ' load steps')
        for row in waves:
            require(row['accepted'] == 1 and row['busy429'] == row['width'] - 1, profile + ' admission count')
            require(row['bytes'] > 0 and row['waveMs'] > 0, 'Missing PDF or elapsed time')
            require(len(row['putMs']) == row['width'] and all(
                math.isfinite(ms) and 0 <= ms <= row['waveMs'] + 1 for ms in row['putMs']), 'PUT measurements')
    require(data['privateChecks'] == {
        'rejectedBeforeDispatch': 4, 'cancelledDuringRender': 2,
        'lateResultsWithheld': 2, 'workerLoss503': 2 if transport == 'unix' else None,
    }, 'Isolation checks')


if __name__ == '__main__':
    verify(json.loads(Path(sys.argv[1]).read_text()), sys.argv[2])
    print('SPEC-311: three local profiles, 87 load submissions, 12 verified PDFs and 75 busy responses.')
