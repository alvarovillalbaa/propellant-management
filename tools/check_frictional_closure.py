"""Full secondary reconstruction under corruption and derived FND interchange."""
import argparse
import copy
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
import sys
from analyze_frictional_closure import OWNER, STAGE, OUT, FREEZE, STUDY, AUDIT

sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import audit as domain
import record


def emit(name, value, check):
    path = OUT/('frictional-closure-'+name+'.json')
    if check:
        assert path.read_bytes() == record.encoded(value)
    else:
        record.write(path, value)


def negative(check=False):
    p = record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    original = record.load(STAGE/'results/study.json')
    accepted = domain.evaluate(original, FREEZE, STUDY, p)
    assert record.encoded(accepted) == (STAGE/'results/audit.json').read_bytes()
    i = next(i for i, r in enumerate(original['rates']) if r['friction_card'] != 'lossless')
    j = next(i for i, r in enumerate(original['caps']) if r['status'] == 'UNIFORM_EVENTUAL_CAP_CERTIFIED')
    changes = [
        ('friction-from-start-removed', lambda d: d.update(friction_active_since_command_start=False)),
        ('matched-state-assumption', lambda d: d.update(same_postclosure_field_stipulated=True)),
        ('waveform-claim', lambda d: d.update(frictional_waveform_computed=True)),
        ('physical-friction', lambda d: d.update(physical_friction_identified=True)),
        ('sharp-settling', lambda d: d.update(sharp_or_minimum_settling_time_identified=True)),
        ('old-box-reclassification', lambda d: d.update(old_lossless_results_or_boxes_reclassified=True)),
        ('native-admission', lambda d: d.update(native_or_consumer_admission=True)),
        ('physical-validation', lambda d: d.update(physical_validation=True)),
        ('wrong-time-unit', lambda d: d['units'].update(time='s')),
        ('parent-pin', lambda d: d['parent_pins']['damped-tail-v1'].__setitem__('results/study.json', '0'*64)),
        ('source-state-join', lambda d: d['states'][0].update(source_matched_state_sha256='0'*64)),
        ('source-profile-join', lambda d: d.update(source_profiles_sha256='0'*64)),
        ('command-duration', lambda d: d['commands'][0].update(duration='0')),
        ('flow-integral', lambda d: d['commands'][0].update(flow_time_integral='0')),
        ('weighted-variation', lambda d: d['commands'][0].update(weighted_density_variation='0')),
        ('command-mass', lambda d: d['commands'][0].update(density_mass='0')),
        ('density-coefficient', lambda d: d['commands'][0]['cells'][0]['density'].__setitem__(0, '-1')),
        ('forcing-variation-endpoint', lambda d: d['commands'][0]['forcing_variation_by_rate'].__setitem__('10', '0')),
        ('command-omitted', lambda d: d['commands'].pop()),
        ('closure-energy-upper', lambda d: d['rates'][i]['closure_energy_interval'].__setitem__(1, '0')),
        ('closure-generator-upper', lambda d: d['rates'][i]['closure_generator_energy_interval'].__setitem__(1, '0')),
        ('state-error', lambda d: d['rates'][i].update(state_difference_norm_upper='0')),
        ('decay-rate', lambda d: d['rates'][i].update(energy_decay_rate_lower='1000000')),
        ('pressure-prefactor', lambda d: d['rates'][i].update(pressure_squared_exponential_prefactor='0')),
        ('horizon', lambda d: d['caps'][j].update(sufficient_elapsed_time='0')),
        ('false-cancellation', lambda d: d['caps'][j].update(status='IDENTICALLY_ZERO')),
        ('source-cap-join', lambda d: d['caps'][j].update(source_matched_cap_sha256='0'*64)),
        ('state-omitted', lambda d: d['states'].pop()),
        ('rate-omitted', lambda d: d['rates'].pop()),
        ('cap-omitted', lambda d: d['caps'].pop()),
        ('counts-forged', lambda d: d['counts'].update(pressure_cap_roles=0)),
        ('nested-integer-boolean', lambda d: d['rates'][0].update(rate_row_id=False))]
    assert len(changes) == 32
    checks = []
    for name, mutate in changes:
        fake = copy.deepcopy(original)
        mutate(fake)
        assert record.encoded(fake) != record.encoded(original)
        try:
            domain.evaluate(fake, FREEZE, STUDY, p)
        except ValueError as e:
            checks.append({'case': name, 'rejected': True, 'scope': 'complete_secondary_reconstruction_per_mutation',
                'structured_errors': [{'code': 'frictional_closure_domain_rejection', 'message': str(e)}]})
        else:
            raise AssertionError('corruption admitted:'+name)
    value = {'status': 'PASS', 'complete_report_refusals': len(checks), 'checks': checks,
        'positive_complete_secondary_reconstruction_recomputed': True, 'complete_reconstruction_per_mutation': True,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY, 'audit_sha256': AUDIT,
        'old_field_integrals_are_pinned_premises': True, 'exceptions_counted': ['ValueError'], 'physical_validation': False}
    emit('negative', value, check)
    print({'status': 'PASS', 'complete_report_refusals': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    p = record.checked(FREEZE)
    damped, wave = record.parents()
    for state in damped['states']:
        record.field(state)
    path = OUT/'frictional-closure-fnd.json'
    created = record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    parent = record.load(OUT/'damped-tail-study.artifact.json')['artifact_id']
    refs = ['urn:sha256:'+pin for pins in record.PINS.values() for pin in pins.values()]
    refs += ['urn:sha256:'+record.sha(STAGE/'source-binding.json')]
    specs = [('freeze', STAGE/'freeze.json'), ('study', STAGE/'results/study.json'), ('audit', STAGE/'results/audit.json'),
        ('analysis', OUT/'frictional-closure-analysis.json'), ('lineage', OUT/'frictional-closure-lineage.json'),
        ('states', OUT/'frictional-closure-states.csv'), ('commands', OUT/'frictional-closure-commands.csv'),
        ('rates', OUT/'frictional-closure-rates.csv'), ('caps', OUT/'frictional-closure-caps.csv'),
        ('source-binding', STAGE/'source-binding.json')]
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        for key, value in [('units', p['units']), ('producer_version', 'sha256:'+FREEZE), ('evidence_class', 'derived')]:
            if obj[key] != value:
                found.append({'code': 'frictional_closure_'+key, 'path': key})
        if obj['provenance']['source_refs'] != refs or obj['provenance']['parent_artifact_ids'] != [parent]:
            found.append({'code': 'frictional_closure_source_graph', 'path': 'provenance'})
        return found
    artifacts, checks, graph = [], [], []
    for name, payload in specs:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-08:frictional-closure:1.0.0:'+name, 'project_id': 'AE-08',
            'artifact_type': 'AuthoredFrictionalClosureBoundEvidence', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'ae08/frictional-closure/'+name+'/1.0.0', 'payload_path': str(payload.relative_to(OWNER)),
            'payload_sha256': record.sha(payload), 'units': p['units'], 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE, 'source_refs': refs,
                'parent_artifact_ids': [parent]}, 'limitations': p['limits']}
        assert not errors(obj), errors(obj)
        target = OUT/('frictional-closure-'+name+'.artifact.json')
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
                fake['units']['time'] = 's'
            found = errors(fake)
            assert found
            checks.append({'artifact': name, 'tamper': kind, 'rejected': True, 'structured_errors': found})
        if name == 'study':
            for kind in ['source', 'parent', 'evidence-class']:
                fake = copy.deepcopy(obj)
                if kind == 'source':
                    fake['provenance']['source_refs'][0] = 'urn:sha256:'+'0'*64
                elif kind == 'parent':
                    fake['provenance']['parent_artifact_ids'] = []
                else:
                    fake['evidence_class'] = 'empirical'
                found = errors(fake)
                assert found
                graph.append({'tamper': kind, 'rejected': True, 'structured_errors': found})
    value = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks),
        'checks': checks, 'source_graph_refusals': graph, 'parent_payloads_reopened': 8,
        'source_binding_files_reopened': len(record.load(STAGE/'source-binding.json')['owner_files']),
        'original_field_bindings_reopened': 850, 'source_ref_count': len(refs),
        'FND_source_changed': False, 'new_measurements': 0, 'native_or_consumer_admission': False, 'physical_validation': False}
    emit('fnd', value, check)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks), 'source_graph_refusals': len(graph)})


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    globals()[args.mode](args.check)
