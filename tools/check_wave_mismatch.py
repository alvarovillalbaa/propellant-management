"""Report, field, budget-decision refusals and transitive FND field graph."""
import argparse
import copy
from datetime import datetime, timezone
from fractions import Fraction as F
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/wave-mismatch-v1'
OUT = OWNER / 'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import audit
import record
from analyze_wave_mismatch import FREEZE, STUDY, AUDIT, UNITS


def refused(label, call):
    try:
        call()
    except (AssertionError, ValueError, KeyError, IndexError, TypeError) as e:
        return {'case': label, 'rejected': True, 'structured_errors': [{'code': 'Wave_mismatch_certificate_refused', 'message': str(e)}]}
    raise AssertionError('forgery admitted: ' + label)


def box_check(box, g, shape, lower, budgets):
    expected = audit.audit_bound(g, shape, box['radii'])
    assert all(box[k] == v for k, v in expected.items())
    upper = F(expected['energy_ratio_upper'])
    assert 0 <= lower <= upper <= 1
    assert box['decisions'] == ['CERTIFIED_CONTINUOUS_BOX' if upper <= F(cap) else
        'REFUTED_BY_POINT_WITNESS' if lower > F(cap) else 'UNRESOLVED' for cap in budgets]


def negative(check=False):
    p = record.checked(FREEZE)
    assert record.sha(STAGE / 'results/study.json') == STUDY and record.sha(STAGE / 'results/audit.json') == AUDIT
    d = record.load(STAGE / 'results/study.json')
    assert record.load(STAGE / 'results/audit.json')['study_sha256'] == STUDY
    mutations = [
        ('false-status', lambda x: x.update(status='QUALIFIED')),
        ('false-version', lambda x: x.update(version='main')),
        ('physical-qualification-promotion', lambda x: x['limits'].update(physical_validation=True)),
        ('wrong-nominal-geometry', lambda x: x['cohort']['geometries'][0].update(t1='1/3')),
        ('missing-older-role', lambda x: x['cohort']['old_ledger'].pop()),
        ('missing-nominal-profile', lambda x: x['cohort']['profiles'].pop()),
        ('missing-point-role', lambda x: x['points'].pop()),
        ('missing-witness-role', lambda x: x['witnesses'].pop()),
        ('missing-pair-role', lambda x: x['pairs'].pop()),
        ('missing-box-role', lambda x: x['boxes'].pop()),
        ('wrong-state-identity', lambda x: x['witnesses'][0].update(state_id='w9999')),
        ('wrong-actual-geometry', lambda x: x['witnesses'][0]['actual_geometry'].update(total_transit='2')),
        ('pressure-bound-promotion', lambda x: x['witnesses'][0].update(mismatch_pressure_bound=True)),
        ('forged-field-container', lambda x: x['witnesses'][0]['field_binding'].update(gzip_sha256='0'*64))]
    checks = []
    for label, mutate in mutations:
        fake = copy.deepcopy(d)
        mutate(fake)
        checks.append(refused(label, lambda: audit.verify(fake, p)))
    r = next(r for r in d['witnesses'] if F(r['residual_energy_fraction']) > 0)
    profile = next(v for v in d['cohort']['profiles'] if v['profile_id'] == r['profile_id'])
    body = record.read_container(STAGE, r['field_binding'])
    fields = []
    for label, mutate in [
        ('false-pressure-polynomial', lambda x: x['sections'][0]['cells'][0]['p'].__setitem__(0, '1')),
        ('false-flow-polynomial', lambda x: x['sections'][0]['cells'][0]['Q'].__setitem__(0, '9')),
        ('false-residual-energy', lambda x: x.update(energy='1/2')),
        ('forged-time-work-tape', lambda x: x.update(time_coefficients_and_work_sha256='0'*64)),
        ('missing-spatial-cell', lambda x: x['sections'][0]['cells'].pop()),
        ('missing-causal-interface-event', lambda x: x['interface_histories_through_time']['C'].pop())]:
        fake = copy.deepcopy(body)
        mutate(fake)
        fields.append(refused(label, lambda: audit.verify_field(fake, r['actual_geometry'], profile['shape'], 4096)))
    budgets = p['energy_budgets_over_initial']
    unresolved = next(b for b in d['boxes'] if 'UNRESOLVED' in b['decisions'])
    by_state = {r['state_id']: r for r in d['witnesses']}
    prof = next(v for v in d['cohort']['profiles'] if v['profile_id'] == unresolved['profile_id'])
    g = next(g for g in d['cohort']['geometries'] if g['geometry_id'] == prof['geometry_id'])
    lower = F(by_state[unresolved['witness_lower_state_id']]['residual_energy_fraction'])
    box_check(unresolved, g, prof['shape'], lower, budgets)
    boxes = []
    for label, mutate in [
        ('false-zero-upper', lambda x: x.update(energy_ratio_upper='0')),
        ('false-L1-bound', lambda x: x.update(rate_L1_upper='0')),
        ('lost-total-transit-correlation', lambda x: x['component_delay_errors'].__setitem__(2, '9')),
        ('upper-failure-as-refutation', lambda x: x['decisions'].__setitem__(x['decisions'].index('UNRESOLVED'), 'REFUTED_BY_POINT_WITNESS')),
        ('false-budget-certificate', lambda x: x['decisions'].__setitem__(x['decisions'].index('UNRESOLVED'), 'CERTIFIED_CONTINUOUS_BOX'))]:
        fake = copy.deepcopy(unresolved)
        mutate(fake)
        boxes.append(refused(label, lambda: box_check(fake, g, prof['shape'], lower, budgets)))
    result = {'status': 'PASS', 'complete_report_refusals': len(checks), 'field_certificate_refusals': len(fields),
        'scalar_box_decision_refusals': len(boxes), 'checks': checks, 'field_checks': fields, 'box_checks': boxes,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'pinned_positive_complete_audit': True, 'scalar_refusals_are_not_repeated_complete_audits': True}
    path = OUT / 'wave-mismatch-negative.json'
    if check:
        assert path.read_bytes() == record.encoded(result)
    else:
        record.write(path, result)
    print({'status': 'PASS', 'report_refusals': len(checks), 'field_refusals': len(fields), 'box_refusals': len(boxes)})


def graph(cat):
    d = record.load(STAGE / 'results/study.json')
    assert record.sha(STAGE / 'results/study.json') == STUDY
    assert cat['version'] == 'ae08/wave-mismatch/field-catalogue/1.0.0' and cat['units'] == UNITS and cat['study_sha256'] == STUDY
    new = [{'state_id': r['state_id'], **r['field_binding']} for r in d['witnesses']]
    nominal = [{'profile_id': r['profile_id'], **r['parent_field_binding']} for r in d['cohort']['profiles']]
    old = [{'parent_case_id': r['parent_case_id'], **r['field_binding']} for r in d['cohort']['old_ledger']]
    assert (cat['new_fields'], cat['accepted_nominal_fields'], cat['accepted_older_fields']) == (new, nominal, old)
    for entries, base, key in [(new, STAGE, 'state_id'), (nominal, record.PARENT, 'profile_id'),
            (old, OWNER / 'successors/series-energy-v1', 'parent_case_id')]:
        for entry in entries:
            assert record.read_container(base, entry)['case_id' if key == 'parent_case_id' else key] == entry[key]
    return {'new_fields': len(new), 'accepted_nominal_fields': len(nominal), 'accepted_older_fields': len(old),
        'canonical_and_container_hashes_reopened': True, 'older_proofs_regenerated': False}


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE)
    path = OUT / 'wave-mismatch-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    catalogue = record.load(OUT / 'wave-mismatch-field-catalogue.json')
    reopened = graph(catalogue)
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER) + verify_payloads(obj, root=OWNER)
        if obj['units'] != UNITS:
            found.append({'code': 'Wave_mismatch_normalized_units_refused', 'path': 'units'})
        return found
    prefix = 'successors/wave-mismatch-v1/'
    payloads = [('freeze', prefix+'freeze.json'), ('source-binding', prefix+'source-binding.json'),
        ('study', prefix+'results/study.json'), ('audit', prefix+'results/audit.json'),
        ('analysis', 'docs/results/2026/11-21/wave-mismatch-analysis.json'),
        ('field-catalogue', 'docs/results/2026/11-21/wave-mismatch-field-catalogue.json')]
    artifacts, checks = [], []
    for label, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-08:wave-mismatch:1.0.0:'+label, 'project_id': 'AE-08',
            'artifact_type': 'ConditionalGeometryMismatchEnergyCertificate', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'ae08/wave-mismatch/'+label+'/1.0.0', 'payload_path': payload,
            'payload_sha256': record.sha(OWNER / payload), 'units': dict(UNITS), 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                'source_refs': ['urn:sha256:'+FREEZE], 'parent_artifact_ids': []},
            'limitations': [
                'All earlier geometry/source/results exposed; 34 nominal and 85 older fields hash-checked in place. Prior proofs accepted, not globally regenerated. No new source body, measurement or independent source transcription.',
                'Three-parameter error boxes are authored sensitivities, not measured tolerances. Conservative continuous upper and registered point lower do not identify a sharp global mismatch maximum or physical optimum.',
                'Lossless prescribed-flow model; residual energy conserved after nominal closure. No mismatch all-time local pressure bound, dimensional pressure/Joules, actuator law, native valve/tank/consumer admission or hardware authority.',
                'Smoothing compares fixed base L=2 and longer duration6 versus4 nominal transits. Strict model energy reduction is not a same-duration or physical performance comparison.',
                'Primary reuses frozen lattice/polynomial numerics; separate audit reuses older independent interpolation/quadrature. Shared rational arithmetic, IO and written theory; no formal proof checker or empirical validation.',
                'FND verifies structure and bytes, not physical truth. No publication, installation, archived-source extraction, recovered-laptop merge or operating authority.']}
        assert not errors(obj), errors(obj)
        target = OUT / ('wave-mismatch-'+label+'.artifact.json')
        if check:
            assert target.read_bytes() == record.encoded(obj)
        else:
            record.write(target, obj)
        artifacts.append({'path': target.name, 'sha256': record.sha(target)})
        for kind in ['hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'hash':
                fake['payload_sha256'] = '0'*64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['residual_energy_over_actual_initial_energy'] = 'J'
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    graph_checks = []
    for kind in ['missing-new-field', 'forged-canonical-hash', 'nominal-identity-swap']:
        fake = copy.deepcopy(catalogue)
        if kind == 'missing-new-field':
            fake['new_fields'].pop()
        elif kind == 'forged-canonical-hash':
            fake['new_fields'][0]['canonical_sha256'] = '0'*64
        else:
            fake['accepted_nominal_fields'][0]['profile_id'] = fake['accepted_nominal_fields'][1]['profile_id']
        graph_checks.append(refused(kind, lambda: graph(fake)))
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'checks': checks,
        'structured_tamper_refusals': len(checks), 'transitive_field_graph': reopened,
        'transitive_refusals': len(graph_checks), 'graph_checks': graph_checks,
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
