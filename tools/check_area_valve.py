"""Specific complete-report refusals and FND integrity checks."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]; OUT = OWNER/'docs/results/2026/11-19'; STAGE = OWNER/'successors/area-valve-line-v1'
sys.path.insert(0, str(STAGE)); import records; import audit
from analyze_area_valve import FREEZE, STUDY, AUDIT


def save_or_check(name, value, check):
    if check:
        assert (OUT/name).read_bytes() == records.encoded(value), name
    else:
        records.write(OUT/name, value)


def negative(check):
    protocol = records.checked(FREEZE); inputs = records.load(STAGE/'inputs.json')
    assert records.sha(STAGE/'results/study.json') == STUDY and records.sha(STAGE/'results/audit.json') == AUDIT
    report = records.load(STAGE/'results/study.json'); checks = []
    def variant(name, change):
        forged = deepcopy(report); change(forged)
        try:
            audit.verify(forged, inputs, protocol, FREEZE, STUDY)
        except ValueError as exc:
            checks.append({'mutation': name, 'rejected': True, 'reason': str(exc)})
        else:
            raise AssertionError('forged complete report accepted: '+name)
    variant('case_removed', lambda r: r['rows'].pop())
    variant('source_binding_forged', lambda r: r.__setitem__('source_binding_sha256', '0'*64))
    variant('physical_validation_promoted', lambda r: r.__setitem__('physical_validation', True))
    variant('baseline_head_changed', lambda r: r['rows'][0].__setitem__('head_ratio_exact', '1'))
    variant('incoming_characteristic_changed', lambda r: r['rows'][0]['finest_cells'][0]['R'].__setitem__(0, 0))
    variant('closed_root_changed', lambda r: r['rows'][0]['finest_cells'][0]['corner_q'][0].__setitem__(1, 1))
    variant('reflected_enclosure_changed', lambda r: r['rows'][0]['finest_cells'][0]['S'].__setitem__(0, 0))
    variant('pressure_enclosure_changed', lambda r: r['rows'][0]['finest_cells'][0]['p'].__setitem__(0, 0))
    variant('all_time_peak_changed', lambda r: r['rows'][0]['meshes'][0]['all_time_peak_interval_exact'].__setitem__(1, '0'))
    variant('stored_energy_changed', lambda r: r['rows'][0]['meshes'][0]['closure_energy_interval_exact'].__setitem__(1, '0'))
    variant('closed_energy_period_erased', lambda r: r['rows'][0]['meshes'][0].__setitem__('postclosure_energy_enclosures_equal', False))
    variant('positive_residual_bound_changed', lambda r: r['rows'][3]['four_transit_positive_residual'].__setitem__('residual_energy_lower_bound_exact', '999'))
    assert not {'model', 'study'}.intersection(sys.modules)
    save_or_check('area-valve-negative-reports.json', {'status': 'PASS', 'complete_report_tamper_rejections': len(checks),
                  'checks': checks, 'source_sha256': records.sha(Path(__file__)), 'primary_numerical_modules_imported': False,
                  'scope': 'Twelve specific full-report mutations checked against independent bisection roots,continuous covers and metadata;not exhaustive or formal.'}, check)
    print({'status': 'PASS', 'complete_report_tamper_rejections': len(checks)})


def contracts(check):
    records.checked(FREEZE); sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate, verify_payloads
    envelopes = []; controls = []
    for role, path in [('freeze', STAGE/'freeze.json'), ('source-binding', STAGE/'source-binding.json'), ('inputs', STAGE/'inputs.json'),
                       ('study', STAGE/'results/study.json'), ('audit', STAGE/'results/audit.json'), ('analysis', OUT/'area-valve-analysis.json')]:
        name = 'area-valve-'+role+'.artifact.json'; created = records.load(OUT/name)['provenance']['created_at'] if check else datetime.now(timezone.utc).isoformat()
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-08:area-valve-line:1.0.0:'+role, 'artifact_type': 'AreaValveLine'+role.title(),
               'project_id': 'AE-08', 'producer_version': 'sha256:'+FREEZE, 'evidence_class': 'derived', 'payload_path': str(path.relative_to(OWNER)),
               'payload_sha256': records.sha(path), 'payload_schema': 'ae08/area-valve-line-'+role+'/1.0.0',
               'units': {'time': 'transit_time', 'mass_flow': 'initial_mass_flow', 'pressure_perturbation': 'impedance*initial_mass_flow',
                         'head_ratio_and_effective_area': '1', 'line_energy_and_boundary_work': 'initial_column_kinetic_energy'},
               'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                              'source_refs': ['urn:sha256:'+FREEZE, 'urn:sha256:'+STUDY, 'urn:sha256:'+AUDIT],
                              'parent_artifact_ids': [] if role == 'freeze' else ['AE-08:area-valve-line:1.0.0:freeze']},
               'limitations': ['Authored nonlinear quasi-steady forward-orifice boundary on a lossless linear1Dline,constant reservoir baseline/downstream pressure and prescribed linear effective area. Not actuator angle or the older tank/series-resistance trajectory.',
                               'All-time peak and line-energy intervals cover the written equations only. Coarse bounds may remain broad;certified local positive tails are separate from the grid-energy lower bound. No interval midpoint is an exact peak or uncertainty estimate.',
                               'Four-transit residual positivity contrasts different boundary laws at matched nominal duration,not a real valve control improvement or an optimum. Closed-line periodicity is an ideal lossless effect.',
                               'Finite h/transit/impedance/area levels are assumptions,not calibrated properties. No dimensional absolute-pressure margin,reverse flow,cavitation,friction,convection,wall dynamics,valve inertia,thermal/phase response or parameter uncertainty.',
                               'Independent bisection and Decimal90 checks share the written PDE,boundary law and extrema logic. No formal proof assistant or independent physical model. FND checks structure and raw integrity,not physics.',
                               'All old sources,failed versions,negative observer outcome and compressed-byte replay refusal remain unchanged. No new measurement,empirical holdout,physical validation,consumer requalification,source export,fresh installation,hardware or operating authority.']}
        assert not validate(obj, 'artifact', root=OWNER), validate(obj, 'artifact', root=OWNER)
        assert not verify_payloads(obj, root=OWNER)
        save_or_check(name, obj, check); envelopes.append({'role': role, 'path': name, 'sha256': records.sha(OUT/name)})
        for key, value in [('payload_sha256', '0'*64), ('payload_path', '../escape.json'), ('schema_version', '99')]:
            forged = deepcopy(obj); forged[key] = value; errors = validate(forged, 'artifact', root=OWNER)
            assert errors; controls.append({'role': role, 'mutation': key, 'rejected': True, 'errors': errors})
    save_or_check('area-valve-fnd.json', {'status': 'PASS', 'envelopes': envelopes, 'tamper_rejections': len(controls),
                  'checks': controls, 'FND_source_changed': False, 'physical_validation': False, 'operating_authority': 'none'}, check)
    print({'status': 'PASS', 'envelopes': len(envelopes), 'tamper_rejections': len(controls)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('negative', 'contracts')); parser.add_argument('--check', action='store_true'); args = parser.parse_args()
    if args.mode == 'negative':
        negative(args.check)
    else:
        contracts(args.check)
