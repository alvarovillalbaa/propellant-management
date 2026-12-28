"""Whole-report/field refusals and transitive normalized-wave FND interchange."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/wave-cancel-v1'
OUT = OWNER / 'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import audit
import record
from analyze_wave_cancel import FREEZE, STUDY, AUDIT, UNITS


def negative(check=False):
    p = record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    d = record.load(STAGE / 'results/study.json')
    assert record.load(STAGE / 'results/audit.json')['study_sha256'] == STUDY
    mutations = [
        ('missing-parent-role', lambda x: x['parent_ledger'].pop()),
        ('physical-qualification-promotion', lambda x: x['limits'].update(physical_validation=True)),
        ('wrong-source-geometry', lambda x: x['geometries'][0].update(t1='1/3')),
        ('missing-new-profile', lambda x: x['profiles'].pop()),
        ('wrong-geometry-shape-binding', lambda x: x['profiles'][0]['shape'].update(geometry_sha256='0' * 64)),
        ('false-pulse-mass', lambda x: x['profiles'][0]['shape']['pulses'][0].__setitem__(1, '1')),
        ('false-command-admissibility', lambda x: x['profiles'][0]['command'].update(nonreopening=False)),
        ('zero-pressure-from-zero-residual-forgery', lambda x: x['profiles'][0].update(global_pressure_peak='0')),
        ('false-rest-energy', lambda x: x['profiles'][0].update(residual_energy='1/2')),
        ('false-snapshot-energy', lambda x: x['profiles'][0]['snapshots'][0].update(energy='0')),
        ('false-pressure-cap-decision', lambda x: x['profiles'][0]['pressure_caps'][0].update(within_model_cap=False)),
        ('finite-parent-peak-comparison-forgery', lambda x: x['matched_box_comparisons'][0].update(peak_relation='BELOW')),
        ('field-container-hash-forgery', lambda x: x['profiles'][0]['field_binding'].update(gzip_sha256='0' * 64)),
        ('unproved-robustness-promotion', lambda x: x['limits'].update(robust_to_geometry_error=True))]
    checks = []
    for label, mutate in mutations:
        fake = copy.deepcopy(d)
        mutate(fake)
        try:
            audit.verify(fake, p)
        except (AssertionError, ValueError, KeyError, IndexError, TypeError) as e:
            checks.append({'case': label, 'rejected': True, 'structured_errors': [{'code': 'Wave_cancel_report_refused', 'message': str(e)}]})
        else:
            raise AssertionError('forgery admitted: ' + label)
    r = d['profiles'][0]
    g = next(g for g in d['geometries'] if g['geometry_id'] == r['geometry_id'])
    body = record.read_container(STAGE, r['field_binding'])
    body_mutations = [
        ('incomplete-all-time-kernel', lambda x: x['finite_interface_kernels']['C'][0].__setitem__(1, '0')),
        ('missing-temporal-cell', lambda x: x['time_cells'].pop(0)),
        ('false-full-field-energy', lambda x: x['snapshots'][0]['sections'][0]['cells'][0].update(energy='0')),
        ('false-continuous-pressure-moment', lambda x: x['pressure_certificate']['regions'][0]['kernel_mass'].__setitem__(0, '1'))]
    field_checks = []
    for label, mutate in body_mutations:
        fake = copy.deepcopy(body)
        mutate(fake)
        try:
            audit.verify_profile(r, fake, g, p)
        except (AssertionError, ValueError, KeyError, IndexError, TypeError) as e:
            field_checks.append({'case': label, 'rejected': True, 'structured_errors': [{'code': 'Wave_cancel_field_certificate_refused', 'message': str(e)}]})
        else:
            raise AssertionError('field forgery admitted: ' + label)
    result = {'status': 'PASS', 'complete_report_refusals': len(checks), 'field_certificate_refusals': len(field_checks),
        'checks': checks, 'field_checks': field_checks, 'checker_sha256': record.sha(Path(__file__)),
        'study_sha256': STUDY, 'audit_sha256': AUDIT, 'pinned_positive_complete_audit': True}
    path = OUT / 'wave-cancel-negative.json'
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print({'status': 'PASS', 'report_refusals': len(checks), 'field_refusals': len(field_checks)})


def graph(catalogue):
    d = record.load(STAGE / 'results/study.json')
    assert record.sha(STAGE / 'results/study.json') == STUDY
    assert catalogue['version'] == 'ae08/wave-cancel/field-catalogue/1.0.0' and catalogue['units'] == UNITS and catalogue['study_sha256'] == STUDY
    new = [{'profile_id': r['profile_id'], **r['field_binding']} for r in d['profiles']]
    old = [{'parent_case_id': r['parent_case_id'], **r['field_binding']} for r in d['parent_ledger']]
    assert catalogue['new_fields'] == new and catalogue['accepted_old_fields'] == old, 'complete pinned field graph'
    for entry in new:
        assert record.read_container(STAGE, entry)['profile_id'] == entry['profile_id']
    for entry in old:
        assert record.read_container(OWNER / 'successors/series-energy-v1', entry)['case_id'] == entry['parent_case_id']
    return {'new_field_bodies': len(new), 'accepted_old_field_bodies': len(old), 'canonical_and_container_hashes_reopened': True}


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE)
    path = OUT / 'wave-cancel-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    catalogue = record.load(OUT / 'wave-cancel-field-catalogue.json')
    reopened = graph(catalogue)
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER) + verify_payloads(obj, root=OWNER)
        if obj['units'] != UNITS:
            found.append({'code': 'Wave_cancel_normalized_units_refused', 'path': 'units'})
        return found
    prefix = 'successors/wave-cancel-v1/'
    payloads = [('freeze', prefix + 'freeze.json'), ('source-binding', prefix + 'source-binding.json'),
        ('study', prefix + 'results/study.json'), ('audit', prefix + 'results/audit.json'),
        ('analysis', 'docs/results/2026/11-21/wave-cancel-analysis.json'), ('field-catalogue', 'docs/results/2026/11-21/wave-cancel-field-catalogue.json')]
    artifacts, checks = [], []
    for label, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-08:wave-cancel:1.0.0:' + label, 'project_id': 'AE-08',
            'artifact_type': 'ConditionalIdealWaveClosureCertificate', 'producer_version': 'sha256:' + FREEZE,
            'payload_schema': 'ae08/wave-cancel/' + label + '/1.0.0', 'payload_path': payload,
            'payload_sha256': record.sha(OWNER / payload), 'units': dict(UNITS), 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:' + FREEZE,
                'source_refs': ['urn:sha256:' + FREEZE], 'parent_artifact_ids': []},
            'limitations': ['All 17 geometries and 85 prior step/ramp roles are exposed and reused. Every old field body is hash-checked in place; old numerical proofs are accepted, not globally recomputed. No new measurement, source body, physical serial or independent source review.',
                'These are exact-geometry normalized prescribed-flow shapes in a lossless linear PDE. Finite kernels prove all-time rest and whole-line pressure for these shapes only. No physical valve law, dimensional pressure/Joules, robustness to geometry error or waveform optimality.',
                'Command monotonicity is checked on complete intervals; signed delay weights alone are not a failure. All earlier transient pressure and residual-energy findings remain. Same-duration BOX contrasts use old finite-horizon valve peaks, not old all-time global peaks. TRIANGLE lasts longer.',
                'Exact interpolation/quadrature, finite scattering recurrence identities and continuous positive-kernel moments share written acoustic theory and Fraction/IO, not the primary numerical kernel. This is not a formal proof checker or independent physical validation.',
                'No native valve/tank/consumer admission, operation, hardware, publication, installation, archived-source extraction or recovered-laptop merge. Physical geometry/boundary delivery/metrology, losses, wall/phase/cavitation and qualified reverse-flow behavior remain unestablished. FND verifies structure and bytes, not physical truth.']}
        assert not errors(obj), errors(obj)
        target = OUT / ('wave-cancel-' + label + '.artifact.json')
        if check:
            assert target.read_bytes() == record.encoded(obj)
        else:
            record.write(target, obj)
        artifacts.append({'path': target.name, 'sha256': record.sha(target)})
        for kind in ['hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'hash':
                fake['payload_sha256'] = '0' * 64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['pressure_over_JvQ0_over_T'] = 'Pa'
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    graph_checks = []
    for kind in ['missing-new-field', 'forged-canonical-hash', 'old-field-identity-swap']:
        fake = copy.deepcopy(catalogue)
        if kind == 'missing-new-field':
            fake['new_fields'].pop()
        elif kind == 'forged-canonical-hash':
            fake['new_fields'][0]['canonical_sha256'] = '0' * 64
        else:
            fake['accepted_old_fields'][0]['parent_case_id'] = fake['accepted_old_fields'][1]['parent_case_id']
        try:
            graph(fake)
        except (AssertionError, ValueError, KeyError) as e:
            graph_checks.append({'case': kind, 'rejected': True, 'structured_errors': [{'code': 'Wave_cancel_transitive_field_graph_refused', 'message': str(e)}]})
        else:
            raise AssertionError('transitive forgery admitted')
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks), 'checks': checks,
        'transitive_field_graph': reopened, 'transitive_refusals': len(graph_checks), 'graph_checks': graph_checks,
        'FND_source_changed': False, 'physical_validation': False, 'new_measurements': 0}
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'generic_refusals': len(checks), 'transitive_refusals': len(graph_checks)})


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    a = cli.parse_args()
    globals()[a.mode](a.check)
