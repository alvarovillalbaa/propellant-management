# Full spatial energy of the two-section acoustic model

Version `ae08/series-energy/1.0.0`, 2026-11-20.

This successor reconstructs spatial pressure and total-flow fields for the same
80 series cases and five uniform comparators in the
[parent transient study](../series-transient-v1/README.md). Six snapshot labels
per case retain initial, closing and postclosure states. It integrates energy
over every spatial affine cell and compares it with valve work. The
[reference](reference.md) proves the continuous model balance and distinguishes
total-flow energy from perturbation energy.

See the [protocol](protocol.json), [deviation](deviation.md),
[study](results/study.json), [audit](results/audit.json),
[findings](../../docs/results/2026/11-20/series-energy-findings.md) and
[verification](../../docs/results/2026/11-20/series-energy-verification.json).
Each case binds its original compressed and canonical full-field payload.

```sh
python3 -B -m unittest discover -s successors/series-energy-v1/tests/unit
python3 -B successors/series-energy-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/series-energy-v1/audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Use verification pins. Primary and auditor share written theory, source cards
and Fraction arithmetic, with different wave construction and moment algorithms.
No physical waveform, Joule scale, nonlinear valve, tank or consumer is qualified.
No installation is needed; source export/fresh installation remain storage-gated.
