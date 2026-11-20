# propellant-management

<!-- project-family:start -->
> **Project family:** [Engineering Research](https://github.com/alvarovillalbaa#engineering-research) · **Area:** Aerospace
<!-- project-family:end -->

Last updated: 2026-11-06

AE-08 v0.1.1: offline liquid storage/feed transient and readiness research.
Python 3.11+ standard library; no installation or service required.

```sh
PYTHONPATH=src python3 -B -m propellant_management examples/case.json --model reference --policy observer --output transient.json
python3 -B -m unittest discover -s tests/unit
python3 -B scripts/study.py replay main-v2
python3 -B scripts/analyze.py main-v2 --check
python3 -B scripts/verify.py main-v2
python3 -B scripts/export.py --check
```

The CLI returns 0 for a completed simulation, including a modeled infeasible
supply, and 1 for invalid input/domain or numerical failure. The separate
`supply_status` is feasible, infeasible or indeterminate with reasons. Never
interpret a completed simulation as proof of readiness.

Start with [method and API](docs/references/method.md),
[acceptance mapping](docs/references/acceptance.md),
[frozen protocol](experiments/main-v2-protocol.json),
[thesis](reports/thesis.md), and [release status](docs/release-status.json).
The [applicability card](model_cards/applicability-v1.json) bounds every export.
FND-01 interchange envelopes are in [results/contracts-v2](results/contracts-v2).
The original pilot and main v1 failures remain preserved; main-v2 is the
corrected numerical replay on identical cases, with no new-sample claim.

Scope is an authored water-like constant-property proxy in a rigid rectangular
tank, normal gravity, small lateral acceleration and a generic consumer. It is
not a hydrogen, phase-change, engine-start, hardware or airworthiness model.
The fine-step reference solves the same equations: agreement verifies numerics,
not physical validity. Covariance radii have no demonstrated coverage. All
fixtures are T2 and all outcomes remain conditional on declared assumptions.

Reproduction reuses a frozen source/input version and includes every failed and
indeterminate slot. Do not run prepare/freeze against an existing study version.
No redistribution license is assigned to this private research release.
