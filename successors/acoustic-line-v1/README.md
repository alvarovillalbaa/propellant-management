# An ideal acoustic-line contrast

Version: `ae08/acoustic-line/1.0.0`.

The [protocol](protocol.json) fixes nine closure/transit ratios and three
symbolic fixed-inertance witnesses. The [derivation](reference.md) separates
this prescribed-flow acoustic boundary from the old area-closing valve model.
The [source binding](source-binding.json) and [freeze](freeze.json) precede the
first [capture](results/study.json) and [independent audit](results/audit.json).

```sh
python3 -B -m unittest discover -s successors/acoustic-line-v1/tests
python3 -B successors/acoustic-line-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/acoustic-line-v1/audit.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

This is an exact lossless linear benchmark, with no identified physical pipe,
component pressure prediction,consumer readiness or operating authority.
All old source,protocols,trajectories and failed studies remain unchanged.
