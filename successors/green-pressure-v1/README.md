# Two-section Green evaluation bounds after finite closure

Last updated: 2026-11-20

This additive successor combines the retained energy and derivative-energy
invariants through a weighted Green evaluation kernel. All85source cases
remain:68finite ramps receive nine fixed spectral-scale candidates;17steps
remain outside the H1 proof. Each spatial upper covers continuous cells and
all later postclosure times. No histories,source inputs or native cases change.

Read [protocol](protocol.json),[derivation](reference.md),
[source review](source-review.json),[source binding](source-binding.json) and
[freeze](freeze.json). The [complete report](results/study.json) retains all
153kernel cards,612candidate bounds,255caps and120contrasts. The
[audit](results/audit.json) uses independent hyperbolic arithmetic,weighted
flux matrices and finer continuous spatial covers. See
[findings](../../docs/results/2026/11-20/green-pressure-findings.md).

```sh
python3 -B -m unittest discover -s successors/green-pressure-v1/tests/unit
python3 -B successors/green-pressure-v1/study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3 -B successors/green-pressure-v1/audit.py replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

Parent energy conservation is a shared written model theorem,not inferred
from finite snapshots. This finite catalogue is not a continuous optimization
or an exact physical/trajectory pressure supremum. No preclosure/step bound,
dimensional surge,new measurement,physical calibration,native tank/consumer
admission or operating authority follows. Old fields,failures,protocols and
negative outcomes remain immutable.
