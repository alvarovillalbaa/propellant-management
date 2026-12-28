# Finite closing response at frozen guard commands

The [instantaneous guard](../guarded-feed-v1/README.md) supplies exposed commands
and continuously admitted prefixes. This successor changes the closing response
to an authored linear outflow ramp at the same command time. It preserves all
13 inputs and 26 depth variants and schedules five durations, including the
instantaneous baseline. Only eight commands follow actual admitted opening;
their four nonzero durations form 32 new tail computations. All other rows
inherit their source scalars explicitly. No initially closed valve is opened
to manufacture a ramp.

The [protocol](protocol.json) fixes durations, constraint/energy grids, arithmetic,
controls and failure semantics before the first new source matrix. The
[derivation](reference.md) gives quadratic mass, thermal evolution, conservation
and exact service credit. The response may remain positive at the source
horizon; those rows are right censored without extrapolating later inputs.

This is a prescribed-flow counterfactual, not a calibrated valve or a solved
hydraulic actuator. It tests dependence on the instantaneous-closing assumption.
Failed or uncertain domain intervals make later mathematical continuation
unadmitted. Net outflow and service credit are distinct; extra outflow is never
silently counted as successful requested service. No physical readiness,
optimal command timing, restart policy, fuel/hydrogen operation or authority
follows. Earlier sources and all first negative outcomes remain unchanged.

Run from the owner repository with existing standard-library Python 3.11/3.12:

```sh
python3.12 -B -m unittest discover -s successors/closing-ramp-v1/tests/unit
python3.12 -B successors/closing-ramp-v1/study.py seal
python3.12 -B successors/closing-ramp-v1/study.py capture --freeze-sha256 FREEZE
python3.12 -B successors/closing-ramp-v1/study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python3.12 -B successors/closing-ramp-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.12 -B successors/closing-ramp-v1/study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Exclusive first artifacts and external hashes prevent silent overwrites.
Postfreeze scientific corrections require a successor version. Current source
export and fresh installation remain storage-gated.

