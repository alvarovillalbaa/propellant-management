# Pressure-dependent area valve on an ideal acoustic line

Read the [protocol](protocol.json), [inputs](inputs.json),
[derivation](reference.md), [source binding](source-binding.json) and
[findings](../../docs/results/2026/11-19/area-valve-findings.md).

This adds a declared nonlinear forward-orifice boundary to the earlier
lossless linear line. Twenty authored head/closure combinations retain three
continuous interval refinements each. It does not update old tank trajectories,
consumer verdicts or original negative readiness results.

Use actual pins from the [receipt](../../docs/results/2026/11-19/area-valve-verification.json):

```sh
python3.11 -B study.py capture --freeze-sha256 FREEZE
python3.11 -B audit.py capture --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
python3.11 -B -m unittest discover -s tests
```

The first capture is exclusive. Preserve unproved cells, broad enclosures and
all previous failures. No physical parameters,absolute pressure,calibrated
uncertainty,cavitation model,hardware or operating authority is supplied.
