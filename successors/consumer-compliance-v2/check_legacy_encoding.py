"""Diagnose gzip byte replay separately from recomputed scientific JSON, read only."""

import argparse
import base64
import gzip
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def compare(checkout, stage):
    sys.path[:0] = [str(checkout/"scripts"), str(checkout/"src")]
    import common
    evidence = {}

    def compare_encoded(path, value, check=False):
        if not check:
            raise ValueError("diagnostic may not write a legacy result")
        stored = (checkout/path).read_bytes()
        decoded = gzip.decompress(stored)
        regenerated_json = common.encoded(value)
        if decoded != regenerated_json:
            raise ValueError("recomputed scientific JSON differs")
        regenerated_gzip = gzip.compress(regenerated_json, mtime=0)
        evidence.update(stage=stage, scheduled_runs=len(value["runs"]),
                        deliberate_probes=len(value["out_of_domain"]),
                        decoded_json_byte_equality=True,
                        decoded_json_sha256=hashlib.sha256(decoded).hexdigest(),
                        gzip_byte_equality=stored == regenerated_gzip,
                        gzip_bytes_equal_except_header_os=(stored[:9]+stored[10:] == regenerated_gzip[:9]+regenerated_gzip[10:]),
                        stored_header_os=stored[9], regenerated_header_os=regenerated_gzip[9],
                        stored_gzip_sha256=hashlib.sha256(stored).hexdigest(),
                        regenerated_gzip_sha256=hashlib.sha256(regenerated_gzip).hexdigest())
    # Replace only the in-process writer before study imports it. No source or
    # archived result is patched; all original source/input freeze checks run.
    common.write = compare_encoded
    import study
    study.run(stage, True)
    return evidence


def diagnostic():
    def child(checkout, stage):
        process = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()),
                                  "--checkout", str(checkout), "--stage", stage],
                                 env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
                                 capture_output=True, text=True, check=True, timeout=180)
        return json.loads(process.stdout.splitlines()[-1])
    rows = [child(ROOT, "main-v2")]
    archive_path = ROOT/"source_exports/pilot-v1-source.json.gz"
    archive = json.loads(gzip.decompress(archive_path.read_bytes()))
    with tempfile.TemporaryDirectory(prefix="ae08-pilot-encoding-") as temporary:
        checkout = Path(temporary)
        for name, data in archive["files"].items():
            path = checkout/name
            if not path.resolve().is_relative_to(checkout.resolve()):
                raise ValueError("unsafe archive path")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(base64.b64decode(data))
        target = checkout/"results/pilot/ledger.json.gz"
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT/"results/pilot/ledger.json.gz", target)
        rows.append(child(checkout, "pilot"))
    assert not checkout.exists()
    return {"python_version": platform.python_version(), "rows": rows,
            "pilot_archive_sha256": hashlib.sha256(archive_path.read_bytes()).hexdigest(),
            "harness_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "legacy_source_or_result_changed": False, "temporary_resources_removed": True,
            "scope": "Exact decoded serialized scientific records; gzip byte identity remains interpreter-specific",
            "physical_validation": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", type=Path)
    parser.add_argument("--stage", choices=("main-v2", "pilot"))
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.checkout:
        if args.stage is None or args.write:
            parser.error("internal checkout requires stage and refuses writes")
        print(json.dumps(compare(args.checkout, args.stage), sort_keys=True, allow_nan=False))
    else:
        if args.stage:
            parser.error("stage requires checkout")
        result = diagnostic()
        if args.write:
            target = HERE/"results/legacy-encoding.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("x") as stream:
                stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n")
        print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
