# Complete capture launcher correction

Version: `ae08/fluid-inertance/1.0.2`.

The [first numerical-resolution successor](../fluid-inertance-v1.0.1/README.md)
stopped at its first progress message because its launcher omitted `import json`.
Its frozen source and first failure remain unchanged, and it created no complete
capture. This [deviation](deviation.json) adds that import and an authored
capture-flow test covering serialization, complete schedules and retained errors.
Production source data and physical results are not mocked.

The [protocol](protocol.json) keeps the same primary 1024/2048/4096 mesh,
reference 1024/2048 mesh, all 258 rows, physical kernels and numerical thresholds.
The [source binding](source-binding.json) preserves both earlier versions and
their failures. The original [physical derivation](../fluid-inertance-v1/reference.md)
and [resolution correction](../fluid-inertance-v1.0.1/deviation.json) still apply.
Capture/audit function bodies are unchanged; no frozen globals are patched.

The [freeze](freeze.json) precedes this version's first complete
[study](results/study.json) and [audit](results/independent.json). Reproduction
uses the same source hashes and existing Python 3.11+:

```sh
python3 -B -m unittest discover -s successors/fluid-inertance-v1.0.2/tests
python3 -B successors/fluid-inertance-v1.0.2/study.py replay --freeze-sha256 FREEZE_SHA256
python3 -B successors/fluid-inertance-v1.0.2/study.py replay-audit --freeze-sha256 FREEZE_SHA256 --study-sha256 STUDY_SHA256
```

All 128 new inertial variants, 32 retained quasi-steady tails and 98 scalar
inheritances remain visible. These exposed invented cases are not confirmation.
No acoustic applicability, physical pressure/device/readiness qualification,
operating authority, source export, installation or publication is established.
