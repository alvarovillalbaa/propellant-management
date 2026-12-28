"""Bounded original-source replay; historical exports do not qualify a new export."""
import base64
import gzip
import json
from pathlib import Path
import subprocess
import sys
import tempfile

O = Path(__file__).resolve().parents[4]; E = Path(__file__).resolve().parent

def main():
    estimates = {}
    for tag in ['pilot', 'main']:
        archive = json.loads(gzip.decompress((O / ('source_exports/' + tag + '-v1-source.json.gz')).read_bytes()))
        size = sum(len(base64.b64decode(value)) for value in archive['files'].values())
        for folder in ['results/' + ('pilot' if tag == 'pilot' else 'main'), 'reports/' + ('pilot' if tag == 'pilot' else 'main')]:
            size += sum(p.stat().st_size for p in (O / folder).rglob('*') if p.is_file())
        assert size < 32 * 1024 ** 2
        estimates[tag] = size
    base = Path(tempfile.gettempdir()); before = {str(p) for pattern in ['ae08-pilot-v1-*', 'ae08-main-v1-*'] for p in base.glob(pattern)}
    commands = [
        ['-m', 'unittest', 'discover', '-s', 'tests/unit'],
        ['scripts/replay_pilot.py'],
        ['scripts/replay_main_v1.py'],
        ['scripts/study.py', 'replay', 'main-v2'],
        ['scripts/analyze.py', 'main-v2', '--check'],
        ['scripts/export.py', '--check'],
        ['successors/consumer-compliance-v2/study.py', '--check'],
    ]
    checks = []
    for args in commands:
        result = subprocess.run([sys.executable, '-B', *args], cwd=O, env={**__import__('os').environ, 'PYTHONPATH': str(O / 'src'), 'PYTHONDONTWRITEBYTECODE': '1'}, text=True, capture_output=True)
        checks.append({'command': args, 'runtime': sys.version.split()[0], 'exit_code': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
        print(args, result.returncode, flush=True)
        if result.returncode:
            break
    after = {str(p) for pattern in ['ae08-pilot-v1-*', 'ae08-main-v1-*'] for p in base.glob(pattern)}
    assert after == before, 'new historical-replay temporary residue remains'
    status = 'PASS' if len(checks) == len(commands) and all(c['exit_code'] == 0 for c in checks) else 'FAIL'
    with (E / 'guarded-feed-legacy-replay.json').open('x') as f:
        json.dump({'status': status, 'checks': checks, 'bounded_historical_replay_bytes': estimates, 'historical_replay_cap_bytes': 32 * 1024 ** 2, 'new_temporary_residue': [], 'current_gitless_network_denied_source_export': 'NOT_EXECUTED_storage_guard_failed', 'fresh_installation': False, 'new_dependencies_or_environments': 0}, f, sort_keys=True, indent=2); f.write('\n')
    assert status == 'PASS'

if __name__ == '__main__':
    main()
