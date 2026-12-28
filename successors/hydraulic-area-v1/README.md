# Pressure-coupled closing area

This AE-08 successor asks whether a linear effective-area closure produces the
same outflow as the earlier linear-flow ramp at unchanged guard command times.
It uses the same exposed water-proxy cases and infers one conditional open-valve
resistance from each inherited command state. This is a matched mathematical
initial condition, not identification of a physical valve.

Read the [equations and limits](reference.md), [protocol](protocol.json),
[source audit](source-audit.json) and [deviation](deviation.json).
The old guard, prescribed ramps, negative results and compressed-byte replay
failure remain immutable. No independent observation, holdout, hardware,
cryogenic property, full-horizon readiness or operating authority is added.

Python 3.11+ standard library only. `study.py seal` exclusively records the
scientific freeze before capture. Capture and audit require its external hash;
replays also require the first result hashes. Results are exclusive writes.
Tests are authored T2 controls under `tests/unit`.

