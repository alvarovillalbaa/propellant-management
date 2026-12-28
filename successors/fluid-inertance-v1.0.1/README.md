# Fluid-inertance numerical-resolution successor

Version: `ae08/fluid-inertance/1.0.1`.

The [first version](../fluid-inertance-v1/README.md) retains all 258 first rows,
including four flow-refinement failures among its 128 inertial variants. Its
mass, thermal and kinetic-work checks passed. The complete audit correctly
refused the failed capture. A separate diagnostic found three reference-coarse
flow-refinement failures; the fine reference agrees with all four stored fine
primary outcomes. Those results remain unchanged.

The [deviation](deviation.json) and [protocol](protocol.json) change only primary
resolution to 1024/2048/4096 and reference resolution to 1024/2048. All source
rows, coefficients, physical kernels and numerical thresholds remain identical.
This successor calls the original physics and scalar-check functions through
the [hash binding](source-binding.json), reading all artifacts in place. The
complete capture/audit orchestration bodies are retained with explicit runner
context; no frozen module globals are patched. Reused cases are not confirmation.

The unchanged [derivation](../fluid-inertance-v1/reference.md) defines mass-flow
inertance, initial kinetic storage, log-opening dynamics, conditional tail bounds
and terminal pressure. This [freeze](freeze.json) binds the original source,
failed capture/audit and this version's settings before its full capture. The
[study](results/study.json) retains 98 scalar inheritances, 32 quasi-steady tails
and 128 inertial tails. The [audit](results/independent.json) distinguishes shared
complete reconstruction from separate dimensional-flow ODE, scalar and Decimal
accounting checks.

From the owning repository with existing Python 3.11+:

```sh
python3 -B -m unittest discover -s successors/fluid-inertance-v1.0.1/tests
python3 -B successors/fluid-inertance-v1.0.1/study.py replay --freeze-sha256 FREEZE_SHA256
python3 -B successors/fluid-inertance-v1.0.1/study.py replay-audit --freeze-sha256 FREEZE_SHA256 --study-sha256 STUDY_SHA256
```

`seal`, `capture` and `audit` create first records exclusively. No installation,
source tree or payload copy, physical operation or publication occurs. Acoustic
applicability remains unresolved for every hypothetical line; numerical balances
are not real pressure, device, continuous-compliance or readiness validation.
Current source export and archived-source replay remain storage-gated.
