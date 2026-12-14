"""Actual full-audit report corruptions and derived FND transport records."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/recurrent-pressure-v1'
OUT = OWNER/'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import record
import audit
from analyze_recurrent_pressure import PINS


def negative():
    original = record.load(STAGE/'results/study.json')
    positive = audit.verify(original, PINS['freeze.json'], PINS['results/study.json'])
    assert record.encoded(positive) == (STAGE/'results/audit.json').read_bytes()
    positive_point = next(i for i, p in enumerate(original['points']) if p['energy'] != '0')
    forced = next(i for i, c in enumerate(original['point_caps']) if c['window_multiplier'] is not None)
    new_box = next(i for i, b in enumerate(original['boxes']) if 'REFUTED_BY_RECURRENT_ENERGY_BOUND' in b['cap_decisions'])
    mutations = [
        ('missing-state', lambda d: d['points'].pop()),
        ('duplicate-state', lambda d: d['points'].__setitem__(1, copy.deepcopy(d['points'][0]))),
        ('energy-zero', lambda d: d['points'][positive_point].update(energy='0')),
        ('weight-H', lambda d: d['points'][positive_point].update(pressure_weight_H='0')),
        ('oriented-D', lambda d: d['points'][positive_point].update(primitive_Poincare_D='0')),
        ('tail-lower-zero', lambda d: d['points'][positive_point].update(all_future_pressure_squared_lower='0')),
        ('missing-window', lambda d: d['windows'].pop()),
        ('duration-zero', lambda d: d['windows'][0].update(duration_squared='0')),
        ('least-integer-window', lambda d: d['point_caps'][forced].update(window_multiplier=1)),
        ('strict-cap-promotion', lambda d: d['point_caps'][forced].update(status='NOT_DECIDED_BY_ENERGY')),
        ('missing-box', lambda d: d['boxes'].pop()),
        ('membership-loss', lambda d: d['boxes'][new_box].update(eligible_registered_points=0)),
        ('new-refutation-loss', lambda d: d['boxes'][new_box].update(cap_decisions=['UNRESOLVED']*4)),
        ('old-upper-zero', lambda d: d['boxes'][new_box].update(pressure_fourth_upper='0')),
        ('old-closure-witness-loss', lambda d: d['boxes'][new_box].update(registered_closure_lower='0')),
        ('smoothing-pair-loss', lambda d: d['pairs'].pop()),
        ('strict-actual-peak-promotion', lambda d: d['pairs'][0].update(strict_actual_supremum_reduction_claimed=True)),
        ('damped-line-promotion', lambda d: d.update(damped_or_physical_line_recurrence_claimed=True)),
        ('physical-promotion', lambda d: d.update(physical_validation=True)),
        ('command-pressure-promotion', lambda d: d.update(pressure_during_command_bounded=True)),
        ('native-promotion', lambda d: d.update(native_admission=True)),
        ('extra-operating-claim', lambda d: d.update(hardware_ready=True)),
    ]
    checks = []
    for name, mutate in mutations:
        fake = copy.deepcopy(original)
        mutate(fake)
        try:
            audit.verify(fake, PINS['freeze.json'], PINS['results/study.json'])
        except ValueError as exc:
            checks.append({'case': name, 'rejected': True, 'structured_errors': [{'code': 'recurrent_pressure_audit_refusal', 'message': str(exc)}]})
        else:
            raise AssertionError('accepted corrupt report:'+name)
    record.write(OUT/'recurrent-pressure-negative.json', {'status': 'PASS', 'positive_complete_audit_recomputed': True,
        'every_corruption_called_complete_audit': True, 'whole_report_refusals': len(checks), 'checks': checks,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': PINS['results/study.json']})
    print(record.encoded({'status': 'PASS', 'whole_report_refusals': len(checks)}).decode(), end='')


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(PINS['freeze.json'])
    target = OUT/'recurrent-pressure-fnd.json'
    created = record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    parents = [record.load(OUT/n)['artifact_id'] for n in ['mismatch-pressure-study.artifact.json', 'box-pressure-study.artifact.json']]
    units = {'pressure_perturbation': 'J_actual*Q0/Tnominal', 'pressure_squared': '(J_actual*Q0/Tnominal)^2',
        'energy': 'J_actual*Q0^2', 'H': 'Tnominal^2/J_actual', 'D': 'Tnominal^2', 'duration': 'Tnominal', 'window_multiplier': '1'}
    artifacts, checks = [], []

    def errors(obj):
        result = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            result.append({'code': 'recurrent_pressure_normalized_units', 'path': 'units'})
        return result

    prefix = 'successors/recurrent-pressure-v1/'
    payloads = [('freeze', prefix+'freeze.json'), ('source-binding', prefix+'source-binding.json'),
        ('study', prefix+'results/study.json'), ('audit', prefix+'results/audit.json'),
        ('analysis', 'docs/results/2026/11-21/recurrent-pressure-analysis.json'),
        ('boxes', 'docs/results/2026/11-21/recurrent-pressure-boxes.csv'),
        ('windows', 'docs/results/2026/11-21/recurrent-pressure-windows.csv')]
    for name, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-08:recurrent-pressure:1.0.0:'+name,
            'project_id': 'AE-08', 'artifact_type': 'RecurrentNormalizedPressureEvidence',
            'producer_version': 'sha256:'+PINS['freeze.json'], 'payload_schema': 'ae08/recurrent-pressure/'+name+'/1.0.0',
            'payload_path': payload, 'payload_sha256': record.sha(OWNER/payload), 'units': units, 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+PINS['freeze.json'],
                'source_refs': [prefix+'reference.md', prefix+'protocol.json'], 'parent_artifact_ids': parents},
            'limitations': ['Reuses850accepted fields and4250boxes of the ideal lossless line;not new source data or empirical confirmation.',
                'Every-window pressure magnitude lower is for normalized perturbations after closure;no Pa,physical clock,thermodynamic absolute pressure or command-time guarantee.',
                'A registered allowed geometry refutes a universal box cap existentially;it does not show every geometry fails.',
                'Integer N is least sufficient for this conservative theorem,not an actual first or minimum violation time.',
                'Energy-conserving recurrence does not transfer to friction,damping,cavitation or physical valve/material qualification.',
                'Matched smoothing reduces a lower certificate,not a strict actual pressure supremum. No native admission or operating authority.']}
        assert not errors(obj), errors(obj)
        path = OUT/('recurrent-pressure-'+name+'.artifact.json')
        if check:
            assert path.read_bytes() == record.encoded(obj)
        else:
            record.write(path, obj)
        artifacts.append({'path': path.name, 'sha256': record.sha(path)})
        for kind in ['hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'hash':
                fake['payload_sha256'] = '0'*64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['pressure_perturbation'] = 'Pa'
            found = errors(fake)
            assert found
            checks.append({'artifact': name, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'checks': checks,
        'structured_tamper_refusals': len(checks), 'new_source_dataset_claimed': False, 'FND_source_changed': False,
        'physical_validation': False}
    if check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.write(target, result)
    print(record.encoded({'status': 'PASS', 'artifacts': len(artifacts), 'tamper_refusals': len(checks)}).decode(), end='')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['negative', 'contracts'])
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.mode == 'negative':
        assert not args.check, 'Full scientific refusal matrix is an exclusive capture.'
        negative()
    else:
        contracts(args.check)
