"""Complete-record corruption refusals and standard FND-derived wrappers."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/box-pressure-v1.0.1'
OUT = OWNER/'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import record
import audit
from analyze_box_pressure import PINS


def negative(check=False):
    protocol = record.checked(PINS['freeze.json'])
    original = record.load(STAGE/'results/study.json')
    expected, proof = audit.reconstruct(protocol, PINS['freeze.json'])
    audit.equal(original, expected)
    proof['study_sha256'] = record.sha(STAGE/'results/study.json')
    assert record.encoded(proof) == (STAGE/'results/audit.json').read_bytes()
    positive = next(i for i, c in enumerate(original['cases']) if c['pressure_fourth_upper'] != '0')
    lower_positive = next(i for i, c in enumerate(original['cases']) if c['registered_closure_lower'] != '0')
    shifted = next(i for i, c in enumerate(original['cases']) if c['derivative_translation_bounds'][0] != '0')
    pid = next(iter(original['densities']))
    mutations = [
        ('missing-box', lambda d: d['cases'].pop()),
        ('duplicate-box', lambda d: d['cases'].__setitem__(1, copy.deepcopy(d['cases'][0]))),
        ('derivative-zero', lambda d: d['cases'][positive].update(gradient_energy_ratio_upper='0')),
        ('endpoint-atoms-dropped', lambda d: d['cases'][shifted].update(derivative_translation_bounds=['0', '0', '0'])),
        ('delay-scale', lambda d: d['cases'][shifted].update(component_delay_errors=['0', '0', '0'])),
        ('energy-promotion', lambda d: d['cases'][positive].update(energy_ratio_upper='0')),
        ('impedance-corner', lambda d: d['cases'][positive].update(Zmax_box_upper='0')),
        ('pressure-zero', lambda d: d['cases'][positive].update(pressure_fourth_upper='0')),
        ('closure-witness-loss', lambda d: d['cases'][lower_positive].update(registered_closure_lower='0')),
        ('point-membership-loss', lambda d: d['cases'][positive].update(eligible_registered_points=0)),
        ('density-variation-zero', lambda d: d['densities'][pid].update(extended_derivative_TV='0')),
        ('density-partition-loss', lambda d: d['densities'][pid]['segments'].pop()),
        ('pair-loss', lambda d: d['pairs'].pop()),
        ('same-duration-promotion', lambda d: d['pairs'][0].update(same_duration=True)),
        ('strict-actual-peak-promotion', lambda d: d['pairs'][0].update(strict_actual_peak_reduction_claimed=True)),
        ('physical-promotion', lambda d: d.update(physical_validation=True)),
        ('command-time-promotion', lambda d: d.update(pressure_during_command_bounded=True)),
        ('native-promotion', lambda d: d.update(native_admission=True)),
        ('old-energy-reclassification', lambda d: d.update(old_energy_decisions_reclassified=True)),
        ('extra-operating-claim', lambda d: d.update(hardware_ready=True)),
    ]
    checks = []
    for name, change in mutations:
        fake = copy.deepcopy(original)
        change(fake)
        try:
            audit.equal(fake, expected)
        except ValueError as exc:
            checks.append({'case': name, 'rejected': True, 'structured_errors': [{'code': 'box_pressure_complete_record_mismatch', 'message': str(exc)}]})
        else:
            raise AssertionError('accepted corruption:'+name)
    result = {'status': 'PASS', 'complete_independent_positive_audit': True, 'complete_report_refusals': len(checks),
              'checks': checks, 'checker_sha256': record.sha(Path(__file__)), 'study_sha256': PINS['results/study.json'],
              'same_immutable_complete_reconstruction_reused_for_corruptions': True}
    path = OUT/'box-pressure-negative.json'
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print(record.encoded({'status': 'PASS', 'scientific_refusals': len(checks)}).decode(), end='')


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(PINS['freeze.json'])
    target = OUT/'box-pressure-fnd.json'
    created = record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    parents = [record.load(OUT/n)['artifact_id'] for n in ['wave-mismatch-study.artifact.json', 'mismatch-pressure-study.artifact.json']]
    units = {'pressure': 'J_actual*Q0/Tnominal', 'energy_ratio': '1', 'gradient_energy_ratio': '1/Tnominal^2',
             'time': 'Tnominal', 'flow': 'Q0', 'inertance': 'J_actual'}
    artifacts, checks = [], []

    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            found.append({'code': 'box_pressure_normalized_unit_contract', 'path': 'units'})
        return found

    prefix = 'successors/box-pressure-v1.0.1/'
    payloads = [('freeze', prefix+'freeze.json'), ('source-binding', prefix+'source-binding.json'),
                ('study', prefix+'results/study.json'), ('audit', prefix+'results/audit.json'),
                ('analysis', 'docs/results/2026/11-21/box-pressure-analysis.json'),
                ('cases', 'docs/results/2026/11-21/box-pressure-cases.csv'),
                ('profiles', 'docs/results/2026/11-21/box-pressure-density-segments.csv')]
    for name, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-08:box-pressure:1.0.1:'+name,
               'project_id': 'AE-08', 'artifact_type': 'ContinuousNormalizedPressureEvidence',
               'producer_version': 'sha256:'+PINS['freeze.json'], 'payload_schema': 'ae08/box-pressure/'+name+'/1.0.1',
               'payload_path': payload, 'payload_sha256': record.sha(OWNER/payload), 'units': units, 'evidence_class': 'derived',
               'provenance': {'created_at': created, 'producer_revision': 'sha256:'+PINS['freeze.json'],
                   'source_refs': ['successors/box-pressure-v1/reference.md', 'successors/box-pressure-v1.0.1/deviation.md'],
                   'parent_artifact_ids': parents},
               'limitations': ['Authored continuous geometry sets in the same ideal lossless line. No calibrated physical uncertainty,Pa,Joules or valve/material qualification.',
                   'All-position/all-time bounds start after unchanged nominal closure;no pressure during command or sharp positive trajectory maximum.',
                   'Registered closure witnesses refute a universal cap at some allowed geometry,not every geometry. Unresolved is not physical refusal.',
                   'BOX/TRIANGLEduration differs4to6;strict analytic upper reduction is not strict actual supremum reduction or operating authority.',
                   'Original one-way/two-way output-field refusal remains;only that transport-scale field is corrected. No new source body or physical measurement.']}
        assert not errors(obj), errors(obj)
        path = OUT/('box-pressure-'+name+'.artifact.json')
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
                fake['units']['pressure'] = 'Pa'
            found = errors(fake)
            assert found
            checks.append({'artifact': name, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'checks': checks,
              'structured_tamper_refusals': len(checks), 'new_source_dataset_claimed': False,
              'FND_source_changed': False, 'physical_validation': False}
    if check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.write(target, result)
    print(record.encoded({'status': 'PASS', 'artifacts': len(artifacts), 'tamper_refusals': len(checks)}).decode(), end='')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    globals()[args.mode](args.check)
