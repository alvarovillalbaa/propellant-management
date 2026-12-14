"""Strict bounded I/O and immutable command/field admission."""
import gzip
import hashlib
import importlib.util
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
VERSION = 'ae08/frictional-closure/1.0.0'
spec = importlib.util.spec_from_file_location('_frictional_closure_io', HERE.parent/'damped-tail-v1/record.py')
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)
sha, pack, encoded, digest, decode, load = [getattr(old, n) for n in ['sha', 'pack', 'encoded', 'digest', 'decode', 'load']]
PINS = {
    'damped-tail-v1': {
        'freeze.json': 'a5c911174a39a7485c07f3fce57127b2d1321f8721cde7390da2a3ad2d7716b2',
        'protocol.json': 'c0d032460a2a06b4e18ce9759d39e621618215c234f299f8c30bb94a9b78436d',
        'results/study.json': 'd74c346d69166f9205b08548a5922c93de98b9ddba966eb08c4f7018c3b051d3',
        'results/audit.json': '82521994b38b455f9fb36c0a10d58175672002c754cd5c69e0ceae30b4239298'},
    'wave-mismatch-v1': {
        'freeze.json': '57b18ff8e49efcc59f56a78a8d689fcde4d7c45b8d3cb74083be2bb026cbb0d9',
        'protocol.json': 'b199459a41053803f3983e008d194c7763294198f4d6bf4629522f4f729af923',
        'results/study.json': 'fb5ff1d798650edd78c71220030471b9098fc3b7adf72066c316eb4b4e4de688',
        'results/audit.json': '77f3b9a3a48a86bc7de9de3c31ea4a1173cd50d1b4fb3696d428a0ef9e393f25'}}


def child(base, name):
    path = base/name
    if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or not path.resolve().is_relative_to(base):
        raise ValueError('bound path:'+str(name))
    return path


def write(path, value):
    raw = encoded(value)
    if len(raw) > 12582912:
        raise ValueError('12MiB report cap')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw)


def checked(pin):
    if sha(HERE/'freeze.json') != pin:
        raise ValueError('external freeze identity')
    for base, mapping in [(HERE, load(HERE/'freeze.json')['files_sha256']), (OWNER, load(HERE/'source-binding.json')['owner_files'])]:
        for name, value in mapping.items():
            if sha(child(base, name)) != value:
                raise ValueError('bound source:'+name)
    return load(HERE/'protocol.json')


def parents():
    reports = []
    for stage, pins in PINS.items():
        base = OWNER/'successors'/stage
        for name, value in pins.items():
            if sha(child(base, name)) != value:
                raise ValueError('parent identity:'+stage+'/'+name)
        s, a = [load(base/n) for n in ['results/study.json', 'results/audit.json']]
        if s['status'] != a['status'] or s['status'] != 'PASS' or a['study_sha256'] != pins['results/study.json'] or a['counts'] != s['counts']:
            raise ValueError('accepted parent:'+stage)
        reports.append(s)
    damped, wave = reports
    if (len(damped['states']), len(damped['rates']), len(damped['caps']), len(wave['cohort']['profiles']), len(wave['witnesses'])) != (850, 3400, 13600, 34, 850):
        raise ValueError('complete source cohort')
    return damped, wave


def field(state):
    b = state['field_binding']
    path = child(OWNER/'successors/wave-mismatch-v1', b['path'])
    if path.stat().st_size != b['gzip_bytes'] or sha(path) != b['gzip_sha256']:
        raise ValueError('compressed field identity')
    with gzip.open(path, 'rb') as stream:
        raw = stream.read(2097153)
    if len(raw) != b['canonical_bytes'] or len(raw) > 2097152 or hashlib.sha256(raw).hexdigest() != b['canonical_sha256']:
        raise ValueError('complete canonical field identity')
    body = decode(raw)
    if encoded(body) != raw or any(body[n] != state[n] for n in ['state_id', 'profile_id', 'point_id', 'actual_geometry']):
        raise ValueError('canonical field/source join')
    return body


def counts(commands, states, rates, caps):
    return {'source_fields': len(states), 'fixed_commands': len(commands), 'state_rate_roles': len(rates), 'pressure_cap_roles': len(caps),
        'command_density_cells': sum(len(c['cells']) for c in commands),
        'lossless_cap_parities': sum(c['lossless_parent_result_reused'] for c in caps),
        'cap_statuses': dict(Counter(c['status'] for c in caps)),
        'positive_rate_states_proven_nonzero': sum(r['friction_card'] != 'lossless' and r['actual_closure_proven_nonzero_for_all_rates'] for r in rates)}
