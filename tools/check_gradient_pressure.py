"""Whole-report, semantic-field and FND graph corruption refusals."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import sys
from analyze_gradient_pressure import accepted, field_graph, record, audit, OWNER, STAGE, OUT, FREEZE, STUDY, AUDIT


def negative(check):
    _, baseline, _ = accepted()
    finite_index = next(i for i, c in enumerate(baseline['cases']) if c['gamma'] == '1/4')
    original = record.read_field(baseline['cases'][finite_index]['field_binding'])
    unresolved = next((i, j) for i, c in enumerate(baseline['cases']) for j, d in enumerate(c['caps']) if d['status'] == 'INCONCLUSIVE_BOUNDS')
    def selected_cell(body):
        return body['snapshots'][2]['sections'][0]['cells'][0]
    def false_cap(r, b):
        r['cases'][unresolved[0]]['caps'][unresolved[1]]['status'] = 'ALL_TIME_BOUND_WITHIN_CAP'
    mutations = [
        ('drop_case', lambda r, b: r['cases'].pop()),
        ('false_units', lambda r, b: r['unit_roles'].update(pressure_normalized='Pa')),
        ('physical_claim', lambda r, b: r.update(physical_validation=True)),
        ('step_false_zero_F', lambda r, b: r['cases'][0].update(gradient_energy='0', all_time_postclosure_pressure_upper_bound_established=True)),
        ('admit_inconclusive_cap', false_cap),
        ('erase_lower', lambda r, b: r['cases'][finite_index].update(sampled_spatial_essential_sup_lower='0')),
        ('false_root_bracket', lambda r, b: r['cases'][finite_index].update(upper_bound_root_bracket=['0', '0'])),
        ('false_order', lambda r, b: r['comparisons'][0].update(relation='EXACT_ZERO_EQUALITY')),
        ('false_temporal_derivative', lambda r, b: selected_cell(b).update(Q_t='999')),
        ('false_spatial_pressure', lambda r, b: selected_cell(b).update(p_start_right='999')),
        ('drop_spatial_cell', lambda r, b: b['snapshots'][2]['sections'][0]['cells'].pop()),
        ('false_postclosure_time', lambda r, b: b['snapshots'][2].update(time='999'))]
    checks = []
    for name, mutate in mutations:
        report, body = deepcopy(baseline), deepcopy(original)
        mutate(report, body)
        try:
            audit.verify(report, FREEZE, STUDY, payload_overrides={finite_index: body})
        except ValueError as exc:
            checks.append({'case': name, 'rejected': True, 'structured_errors': [{'code': 'gradient_pressure_domain_refused', 'reason': str(exc)}]})
        else:
            raise ValueError('forged certificate accepted:' + name)
    result = {'status': 'PASS', 'positive_baseline_recomputed': True, 'whole_report_refusals': 8, 'semantic_field_refusals': 4,
        'checks': checks, 'exceptions_counted': ['ValueError'], 'checker_sha256': record.sha(Path(__file__)),
        'study_sha256': STUDY, 'audit_sha256': AUDIT, 'on_disk_sources_mutated': False,
        'receipt_version': '1.0.1', 'prior_receipt_sha256': record.sha(OUT / 'gradient-pressure-negative.json'),
        'reason': 'Checker subsequently gained the contact FND role;rebind unchanged negative algorithms to the final checker bytes,preserving the first receipt.'}
    target = OUT / 'gradient-pressure-negative-v1.0.1.json'
    if check:
        if target.read_bytes() != record.encoded(result):
            raise ValueError('negative control replay differs')
    else:
        record.exclusive(target, result)
    print({'status': 'PASS', 'whole_report_refusals': 8, 'semantic_field_refusals': 4, 'corruptions_reexecuted': True})


def contracts(check):
    sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
    from research_contracts import validate, verify_payloads
    p, report, _ = accepted()
    target = OUT / 'gradient-pressure-fnd.json'
    created = record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads = {'freeze': STAGE / 'freeze.json', 'source-binding': STAGE / 'source-binding.json', 'study': STAGE / 'results/study.json',
        'audit': STAGE / 'results/audit.json', 'analysis': OUT / 'gradient-pressure-analysis.json',
        'cases': OUT / 'gradient-pressure-cases.csv', 'caps': OUT / 'gradient-pressure-caps.csv',
        'contact': STAGE / 'contact-v1.0.1/results/contact.json'}
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER) + verify_payloads(obj, root=OWNER)
        if obj['units'] != p['unit_roles']:
            found.append({'code': 'gradient_pressure_units_differ'})
        if obj['payload_schema'] == 'ae08/gradient-pressure/study/1.0.0':
            found += field_graph(report, p)
        return found
    artifacts, checks = [], []
    for role, path in payloads.items():
        producer = record.sha(STAGE / 'contact-v1.0.1/freeze.json') if role == 'contact' else FREEZE
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-08:gradient-pressure:1.0.0:' + role, 'project_id': 'AE-08',
            'artifact_type': 'ConditionalPostclosurePressureBound', 'producer_version': 'sha256:' + producer,
            'payload_schema': 'ae08/gradient-pressure/' + role + '/1.0.0', 'payload_path': str(path.relative_to(OWNER)), 'payload_sha256': record.sha(path),
            'units': dict(p['unit_roles']), 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:' + producer,
                'source_refs': ['urn:sha256:' + record.sha(STAGE / 'source-binding.json')], 'parent_artifact_ids': []},
            'limitations': [
                'All85exposed ideal acoustic cases and340postclosure states retained. Same source cards,period calibration,authored reversal and prescribed ramps;no new specimen,measurement,source body or holdout.',
                'Finite-ramp spatial continuity and homogeneous postclosure derivative energy supply model pressure bounds for68cases. Four-time invariant parity supplements the written continuous argument;it does not establish the theorem by sampling.',
                'All17instantaneous steps are outside this H1 proof. Their ordinary cell slopes cannot replace distributional jump gradients. Lower and strict interior cap witnesses remain available.',
                'Bounds cover every position and time after closure only,not the closing transient. The separate contact-v1.0.1correction identifies uniform gamma2peak1 and gamma4peak0;66finite-ramp cases retain gaps. Old exact-peak flags are not exhaustive. Root brackets represent computational precision,not physical uncertainty.',
                'The study transitively reuses85old compressed/canonical field bodies in place. Generic payload hashing alone does not verify them;the adapter additionally checks complete case/path/unit/hash/length links.',
                'Caps1/2,1,2are authored normalized sensitivities,not physical operating limits. Unresolved cap/order comparisons remain unresolved. Shared source fields,theory,Fraction and transport limit independence.',
                'No dimensional surge,measured dynamic valve law,cavitation/reverse-flow,wall/friction/thermal/phase qualification,native tank/consumer admission,formal proof checker,physical validation or operating authority.',
                'All previous protocols,failed versions,negative observer result and old pressure/energy outcomes are unchanged. No installation,publication or recovered-laptop merge;archived-source extraction/export/fresh install remain storage-gated.']}
        found = errors(obj)
        if found:
            raise ValueError(found)
        path_out = OUT / ('gradient-pressure-' + role + '.artifact.json')
        if check:
            if path_out.read_bytes() != record.encoded(obj):
                raise ValueError('FND artifact differs')
        else:
            record.exclusive(path_out, obj)
        artifacts.append({'path': path_out.name, 'sha256': record.sha(path_out)})
        for kind in ['payload', 'producer', 'units']:
            fake = deepcopy(obj)
            if kind == 'payload':
                fake['payload_sha256'] = '0' * 64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['pressure_normalized'] = 'Pa'
            found = errors(fake)
            if not found:
                raise ValueError('FND tamper accepted')
            checks.append({'artifact': role, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    transitive = []
    for kind in ['drop_case', 'duplicate_path', 'canonical_digest']:
        fake = deepcopy(report)
        if kind == 'drop_case':
            fake['cases'].pop()
        elif kind == 'duplicate_path':
            fake['cases'][1]['field_binding']['path'] = fake['cases'][0]['field_binding']['path']
        else:
            fake['cases'][0]['field_binding']['canonical_sha256'] = '0' * 64
        found = field_graph(fake, p)
        if not found:
            raise ValueError('transitive field tamper accepted')
        transitive.append({'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'checks': checks, 'transitive_checks': transitive,
        'generic_tamper_refusals': 24, 'transitive_field_refusals': 3, 'field_bodies_reopened': 85,
        'new_observation_dataset_issued': False, 'FND_source_changed': False, 'physical_validation': False}
    if check:
        if target.read_bytes() != record.encoded(result):
            raise ValueError('FND result differs')
    else:
        record.exclusive(target, result)
    print({'status': 'PASS', 'FND_artifacts': 8, 'generic_refusals': 24, 'transitive_refusals': 3})


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    globals()[args.mode](args.check)
