# All-time pressure bounds for fixed-command mismatch fields

Date: 2026-11-21. Owner: AE-08.

This additive study reopens all850accepted mismatch closure fields in place,
computes their derivative energy and bounds pressure everywhere for every
time after closure. An analytic maximum of the two-section Green diagonal
replaces spatial mesh-cover slack. It computes no future wave trajectory.

Read the [protocol](protocol.json), [derivation](reference.md),
[source review](source-review.json), [source binding](source-binding.json),
[freeze](freeze.json), [study](results/study.json) and [audit](results/audit.json).
The [findings](../../docs/results/2026/11-21/mismatch-pressure-findings.md)
separate all-time pressure certificates at source point geometries from
continuous parameter-box guarantees, sharp peaks and physical calibration.

```sh
python3 -B -m unittest discover -s successors/mismatch-pressure-v1/tests
python3 -B successors/mismatch-pressure-v1/study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3 -B successors/mismatch-pressure-v1/audit.py replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

Every old field,outcome and negative finding stays immutable. No new physical
measurement,pressure during closure,hardware or native operating authority.
