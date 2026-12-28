"""Bounded current-source export of the successor and its exact legacy dependencies."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT/"src"), str(HERE)]
from consumer_compliance import simulate, _SOURCE_SHA256


def verify():
    relative_here = HERE.relative_to(ROOT)
    paths = [Path(name) for name in _SOURCE_SHA256]
    paths += [path.relative_to(ROOT) for path in sorted(HERE.glob("*.py"))]
    paths += [relative_here/"tests/test_compliance.py", relative_here/"protocol.json",
              relative_here/"README.md", Path("examples/case.json")]
    request = json.loads((ROOT/"examples/case.json").read_text())
    expected = simulate(request)
    with tempfile.TemporaryDirectory(prefix="ae08-consumer-export-") as temporary:
        workspace = Path(temporary)
        exported, deny = workspace/"source", workspace/"deny"
        exported.mkdir()
        deny.mkdir()
        for relative in paths:
            target = exported/relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT/relative, target)
        (deny/"sitecustomize.py").write_text(
            "import socket\n"
            "def denied(*args, **kwargs):\n    raise RuntimeError('AE08 consumer export network denied')\n"
            "class DeniedSocket(socket.socket):\n"
            "    def __new__(cls, *args, **kwargs):\n        return denied()\n"
            "socket.socket=DeniedSocket\n"
            "socket.getaddrinfo=denied\n"
            "socket.gethostbyname=denied\n")
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(map(str, (deny, exported/"src", exported/relative_here))),
                   PYTHONDONTWRITEBYTECODE="1")
        for probe in ("import socket; socket.socket()", "import socket; socket.getaddrinfo('example.invalid',443)"):
            result = subprocess.run([sys.executable, "-B", "-c", probe], cwd=exported,
                                    env=env, capture_output=True, text=True, timeout=10)
            assert result.returncode != 0 and "AE08 consumer export network denied" in result.stderr
        tests = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", str(relative_here/"tests")],
                               cwd=exported, env=env, capture_output=True, text=True, check=True, timeout=30)
        match = re.search(r"Ran (\d+) tests", tests.stderr)
        assert match and int(match.group(1)) == 11
        cli = subprocess.run([sys.executable, "-B", str(relative_here/"study.py"), "--input", "examples/case.json"],
                             cwd=exported, env=env, capture_output=True, text=True, check=True, timeout=30)
        assert json.loads(cli.stdout) == expected
        assert not (exported/".git").exists()
        assert sorted(str(path.relative_to(exported)) for path in exported.rglob("*") if path.is_file()) == sorted(str(p) for p in paths)
    assert not workspace.exists()
    return {"status": "PASS", "scope": "successor runtime/CLI/tests and pinned solver/card dependencies; no old archive reissued",
            "python_version": platform.python_version(), "exported_file_count": len(paths),
            "exported_bytes": sum((ROOT/path).stat().st_size for path in paths), "unit_test_methods": 11,
            "source_sha256": {str(path): hashlib.sha256((ROOT/path).read_bytes()).hexdigest() for path in paths},
            "socket_construction_probe_denied": True, "dns_probe_denied": True,
            "exported_cli_equals_local_output": True, "gitless": True,
            "temporary_resources_removed": True, "fresh_installation": False, "physical_validation": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.write and args.check:
        parser.error("choose --write or --check")
    result = verify()
    target = HERE/"results/source-export.json"
    if args.write:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("x") as stream:
            stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n")
    if args.check and result != json.loads(target.read_text()):
        raise SystemExit("source export differs; retain evidence and version the successor")
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
