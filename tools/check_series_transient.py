"""Complete-report refusals and derived-only FND artifacts."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/series-transient-v1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE)); sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import record
import audit
from analyze_series_transient import FREEZE, STUDY


def negative(check=False):
    original = record.load(STAGE / 'results/study.json')
    mutations = [
        ('missing-case', lambda d: d['cases'].pop()),
        ('false-orientation-impedance', lambda d: d['cases'][0].update(Z2='1')),
        ('false-interface-echo', lambda d: d['cases'][0]['pressure_impulses'][1].__setitem__(1, '100')),
        ('missing-affine-cell', lambda d: d['cases'][0]['cells'].pop()),
        ('false-open-cell-end', lambda d: d['cases'][0]['cells'][0].update(end_left='100')),
        ('lost-terminal-right-jump', lambda d: d['cases'][0].update(horizon_right=d['cases'][0]['cells'][-1]['end_left'])),
        ('understated-peak', lambda d: d['cases'][0].update(absolute_peak='1')),
        ('uniform-comparator-promotion', lambda d: d['comparisons'][0].update(series_over_uniform_peak='1')),
        ('missing-order-pair', lambda d: d['order_pairs'].pop()),
        ('physical-promotion', lambda d: d['limits'].update(physical_validation=True)),
        ('all-time-promotion', lambda d: d['limits'].update(all_time_peak_certified=True)),
        ('reversal-as-observation', lambda d: d['limits'].update(reversed_order_is_authored_not_observed=False))]
    checks = []
    for name, mutate in mutations:
        fake = copy.deepcopy(original); mutate(fake)
        try:
            audit.verify(fake, FREEZE, STUDY)
        except (ValueError, KeyError, TypeError, ZeroDivisionError) as exc:
            checks.append({'case': name, 'rejected': True, 'structured_errors': [{'code': 'series_transient_refused', 'message': str(exc)}]})
        else:
            raise AssertionError('complete-report corruption admitted: '+name)
    result = {'status': 'PASS', 'complete_report_corruptions_refused': len(checks), 'checks': checks,
        'checker_sha256': record.sha(Path(__file__)), 'study_sha256': STUDY}
    target = OUT / 'series-transient-negative-reports.json'
    if check:
        assert target.read_bytes() == record.encoded(result)
    else:
        record.write(target, result)
    print({'status': 'PASS', 'complete_report_corruptions_refused': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    protocol = record.checked(FREEZE); receipt = OUT / 'series-transient-fnd.json'
    created = record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix = 'successors/series-transient-v1/'
    payloads = [('freeze', prefix+'freeze.json'), ('source-binding', prefix+'source-binding.json'), ('study', prefix+'results/study.json'),
                ('audit', prefix+'results/audit.json'), ('analysis', 'docs/results/2026/11-19/series-transient-analysis.json')]
    units = {k: '1' for k in ['time_over_total_transit', 'impedance_over_inertance_per_transit', 'pressure_over_inertance_flow_per_transit', 'normalized_inertance', 'peak_ratio']}
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            found += [{'code': 'normalized_acoustic_units', 'path': 'units'}]
        return found
    artifacts, checks = [], []
    for label, path in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-08:series-transient:1.0.0:'+label, 'project_id': 'AE-08',
            'artifact_type': 'FiniteTwoSectionAcousticTransient', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'ae08/series-transient/'+label+'/1.0.0', 'payload_path': path, 'payload_sha256': record.sha(OWNER / path),
            'units': dict(units), 'evidence_class': 'derived', 'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                'source_refs': ['urn:sha256:'+FREEZE, 'https://doi.org/10.3390/app14167173'], 'parent_artifact_ids': []},
            'limitations': [protocol['registration'], protocol['horizon'], protocol['boundary'], protocol['normalization'],
                'Eight exposed parent parameter cards from four published water-pipe runs are reused in place;four cards reuse source period calibration. No new dataset,independent specimen,raw pressure trace or empirical holdout.',
                'Reversed ordering and all closure waveforms are authored mathematical contrasts,not measured configurations or valve laws. Source transcription,metrology and physical parameter authentication remain open.',
                'Complete affine-cell extrema and independent event scattering check only the ideal finite-horizon linear model. Local scattering flux identity is not a full spatial energy integration or formal proof checker.',
                'No all-time pressure bound,dimensional surge,friction/cavitation/wall/phase dynamics,physical validation,native valve/tank/consumer admission,hardware procedure or operating authority.']}
        assert not errors(obj), errors(obj)
        target = OUT / ('series-transient-'+label+'.artifact.json')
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
                fake['units']['peak_ratio'] = 'Pa'
            found = errors(fake); assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'structured_tamper_refusals': len(checks), 'checks': checks,
        'parent_parameter_cards_reused_in_place': 8, 'new_dataset_issued': False, 'new_measurements': 0, 'physical_validation': False, 'FND_source_changed': False}
    if check:
        assert receipt.read_bytes() == record.encoded(result)
    else:
        record.write(receipt, result)
    print({'status': 'PASS', 'artifacts': len(artifacts), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=['negative', 'contracts']); parser.add_argument('--check', action='store_true')
    args = parser.parse_args(); globals()[args.mode](args.check)
