"""FND envelope/raw integrity only; model validity belongs to the scientific audit."""

import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/fluid-inertance-v1.0.2'
OUT = OWNER / 'docs/results/2026/11-18'
FREEZE = 'b826705761b1413437d42d3c458e4de45c7e380a4676fdbe809dbef7fb960b10'
sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
from research_contracts import validate


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def main(check):
    sys.path.insert(0, str(STAGE)); import study
    assert sha(STAGE / 'freeze.json') == FREEZE
    study.checked(FREEZE)
    analysis = study.admission.load(OUT / 'fluid-inertance-analysis.json')
    assert analysis['status'] == 'PASS' and analysis['version'] == study.VERSION
    payloads = {'freeze': STAGE / 'freeze.json', 'source-binding': STAGE / 'source-binding.json',
                'study': STAGE / 'results/study.json', 'audit': STAGE / 'results/independent.json',
                'analysis': OUT / 'fluid-inertance-analysis.json'}
    denials = []
    for name, path in payloads.items():
        target = OUT / ('fluid-inertance-' + name + '.artifact.json')
        if check: record = study.admission.load(target)
        else:
            record = {'schema_version': '0.1.0', 'artifact_id': 'AE-08:fluid-inertance:1.0.2:' + name,
                      'project_id': 'AE-08', 'artifact_type': 'FluidInertance' + name.title().replace('-', ''),
                      'producer_version': study.VERSION, 'payload_path': str(path.relative_to(OWNER)),
                      'payload_sha256': sha(path), 'payload_schema': 'ae08/fluid-inertance-' + name + '/1.0.2',
                      'evidence_class': 'derived',
                      'units': {'mass': 'kg', 'flow': 'kg/s', 'pressure': 'Pa', 'energy': 'J', 'time': 's', 'temperature': 'K', 'mass_flow_inertance': '1/m'},
                      'provenance': {'created_at': datetime.now(timezone.utc).isoformat(),
                                     'producer_revision': 'sha256:' + FREEZE,
                                     'source_refs': ['urn:sha256:' + sha(STAGE / 'source-binding.json'),
                                                     'urn:sha256:' + sha(OWNER / 'successors/fluid-inertance-v1/results/study.json')],
                                     'parent_artifact_ids': []},
                      'limitations': ['Same exposed invented source cases. No new observations, physical units or untouched confirmation.',
                                      'Positive inertia adds explicitly counted initial kinetic energy; comparison is a mechanism sensitivity, not a control benefit.',
                                      'Finite-cutoff quantities and conditional endpoint limits are separate. Algebraic remainder bounds do not enclose accumulated ODE error.',
                                      'Acoustic applicability and line geometry/wave speed are unidentified. Proxy-domain continuation is not real pressure or device/readiness validation.',
                                      'FND checks envelope schema/semantics and raw payload integrity, not physical truth, complete numerical acceptance or source authenticity.',
                                      'No operating authority, source export, fresh installation, infrastructure or publication.']}
            errors = validate(record, 'artifact', root=OWNER)
            if errors: raise AssertionError(errors)
            with target.open('x') as handle: json.dump(record, handle, indent=2, sort_keys=True); handle.write('\n')
        errors = validate(record, 'artifact', root=OWNER)
        if errors: raise AssertionError(errors)
        assert record['producer_version'] == study.VERSION and record['payload_sha256'] == sha(path)
        for field, value in [('payload_sha256', '0' * 64), ('payload_path', '../escape.json'), ('producer_version', 'main')]:
            altered = copy.deepcopy(record); altered[field] = value
            errors = validate(altered, 'artifact', root=OWNER)
            if not errors: raise AssertionError('tampered artifact accepted: ' + field)
            denials.append({'artifact': name, 'field': field, 'rejected': True, 'codes': sorted({e['code'] for e in errors})})
    result = {'status': 'PASS', 'envelopes': len(payloads), 'tamper_rejections': len(denials), 'checks': denials,
              'scope': 'Existing FND-01 0.1.0 schema/semantics/raw integrity only; not physical acceptance.',
              'audit_sha256': sha(STAGE / 'results/independent.json'), 'fresh_installation': False}
    raw = (json.dumps(result, indent=2, sort_keys=True) + '\n').encode(); target = OUT / 'fluid-inertance-fnd.json'
    if check: assert target.read_bytes() == raw
    else:
        with target.open('xb') as handle: handle.write(raw)
    print(json.dumps({key: result[key] for key in ('status', 'envelopes', 'tamper_rejections')}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true')
    main(parser.parse_args().check)
