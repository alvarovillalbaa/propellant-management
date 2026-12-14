"""Read-only admission of the pinned earlier closing study and its closure."""
import importlib.util
from fractions import Fraction as F
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.parent / 'closing-ramp-v1'
sys.path.append(str(PARENT))
spec = importlib.util.spec_from_file_location('hydraulic_parent_study', PARENT / 'study.py')
parent = importlib.util.module_from_spec(spec)
spec.loader.exec_module(parent)


def checked():
    contract = parent.load(HERE / 'source-contract.json')
    for name, meta in contract['files'].items():
        path = OWNER / name
        if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink():
            raise ValueError('unconfined source path')
        if not path.resolve().is_relative_to(OWNER):
            raise ValueError('source escapes owner')
        if parent.sha(path) != meta['sha256'] or path.stat().st_size != meta['bytes']:
            raise ValueError('source drift: ' + name)
    settings, slots, guards = parent.checked(contract['parent_freeze_sha256'])
    report = parent.load(PARENT / 'results/study.json')
    audit = parent.load(PARENT / 'results/independent.json')
    if report['status'] != 'PASS' or audit['status'] != 'PASS':
        raise ValueError('parent study or audit did not pass')
    if audit['study_sha256'] != parent.sha(PARENT / 'results/study.json'):
        raise ValueError('parent audit hash differs')
    rows = report['cases']
    if len(rows) != 130 or len(slots) != 13 or len(guards) != 26:
        raise ValueError('source denominator differs')
    expected = [(g['slot_id'], g['guard_depth'], str(t))
                for g in guards for t in map(F, settings['closing_durations_s_exact'])]
    if [(r['slot_id'], r['guard_depth'], r['closing_duration_s_exact'])
            for r in rows] != expected:
        raise ValueError('parent source order differs')
    return slots, guards, rows

