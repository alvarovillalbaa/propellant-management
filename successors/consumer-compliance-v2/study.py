"""Public consumer-audit CLI and exclusively recorded authored diagnostics."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT/"src"), str(HERE)]
from consumer_compliance import simulate
from fixtures import cases


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def encoded(value):
    return json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+"\n"


def sources():
    paths = [*sorted(HERE.glob("*.py")), HERE/"protocol.json", HERE/"README.md",
             *sorted((HERE/"tests").glob("*.py")), ROOT/"examples/case.json",
             ROOT/"experiments/main-v2-freeze.json"]
    return {str(path.relative_to(ROOT)): sha(path) for path in paths}


def verify_frozen_baseline():
    frozen = json.loads((ROOT/"experiments/main-v2-freeze.json").read_text())
    for relative, expected in frozen["sha256"].items():
        if sha(ROOT/relative) != expected:
            raise ValueError("frozen baseline drift: "+relative)
    return len(frozen["sha256"])


def freeze():
    verify_frozen_baseline()
    value = {"protocol_id": "ae08-consumer-compliance-v2-exploratory", "source_sha256": sources(),
             "first_outcomes_not_yet_recorded": True, "physical_validation": False}
    with (HERE/"freeze.json").open("x") as stream:
        stream.write(encoded(value))


def diagnostic():
    baseline_count = verify_frozen_baseline()
    frozen = json.loads((HERE/"freeze.json").read_text())
    if frozen["source_sha256"] != sources():
        raise ValueError("successor source changed; retain evidence and create a successor")
    protocol = json.loads((HERE/"protocol.json").read_text())
    rows = []
    fixtures = cases()
    for slot in protocol["slots"]:
        result = simulate(fixtures[slot["case"]], policy=slot["policy"])
        if result["supply_status"] != slot["expected_sampled_supply_status"]:
            raise ValueError("unexpected authored diagnostic disposition: "+slot["slot_id"])
        rows.append({"slot_id": slot["slot_id"], "case": fixtures[slot["case"]],
                     "options": {"model": "reference", "policy": slot["policy"], "substeps": None,
                                 "uncertainty_scale": 3.}, "result": result})
    return {"protocol_id": protocol["protocol_id"], "stage": "exploratory_authored_counterexamples",
            "scheduled_slots": len(protocol["slots"]), "attempted_slots": len(rows),
            "sampled_supply_status_counts": dict(Counter(row["result"]["supply_status"] for row in rows)),
            "source_sha256": sources(), "freeze_sha256": sha(HERE/"freeze.json"),
            "baseline_frozen_bindings_verified": baseline_count, "rows": rows,
            "new_measurements": 0, "independent_holdout": False, "physical_validation": False,
            "continuous_interval_readiness": "not_established", "hardware_or_operating_authority": "none"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--model", choices=("quasi-static", "dynamic", "reference"), default="reference")
    parser.add_argument("--policy", choices=("always", "fixed", "observer", "never"), default="always")
    parser.add_argument("--substeps", type=int)
    parser.add_argument("--freeze", action="store_true")
    parser.add_argument("--record", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if sum((bool(args.input), args.freeze, args.record, args.check)) != 1:
        parser.error("choose exactly one input, freeze, record or check action")
    if not args.input and (args.model != "reference" or args.policy != "always" or args.substeps is not None):
        parser.error("options apply only to --input")
    if args.input:
        print(encoded(simulate(json.loads(args.input.read_text()), model=args.model,
                               policy=args.policy, substeps=args.substeps)), end="")
    elif args.freeze:
        freeze()
        print("Exploratory successor sources frozen; no outcomes written")
    else:
        result = diagnostic()
        target = HERE/"results/diagnostic.json"
        if args.record:
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("x") as stream:
                stream.write(encoded(result))
        elif target.read_text() != encoded(result):
            raise SystemExit("diagnostic differs; retain first evidence and use a successor")
        print(encoded({"status": "PASS", "slots": result["attempted_slots"],
                       "sampled_supply_status_counts": result["sampled_supply_status_counts"],
                       "physical_validation": False}), end="")
