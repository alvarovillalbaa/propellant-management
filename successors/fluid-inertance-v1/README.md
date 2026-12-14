# Fluid inertia during the inherited closing tails

Version: `ae08/fluid-inertance/1.0.0`.

The [protocol](protocol.json) keeps all 130 hydraulic-area source cases in view:
98 scalar inheritances, 32 retained quasi-steady tails and 128 new inertial tails
using four authored initial-time/closing-time ratios. Command states, area
ramps, known horizons and source tank/thermal/slosh/loss parameters stay fixed.
The [source binding](source-binding.json) binds 128 earlier files in place.
All earlier failures and outcomes remain unchanged; reused cases are not new
confirmation or physical observations.

The [derivation](reference.md) adds a uniform-column momentum equation and its
initial kinetic resource, uses a logarithmic opening coordinate at complete
closure, and distinguishes finite-cutoff samples from conditional endpoint
limits. Inlet pressure, consumer pressure and the earlier resistance-only budget
are separate quantities. Positive-head admission, conditional remainder bounds,
full numerical refinement and a separate dimensional-flow reference have
different proof scopes. No global numerical-error enclosure is claimed.

Before freeze, an authored constant-head refinement control refused the initial
128/256/512 mesh. The corrected 512/1024/2048 mesh retains all thresholds and
cases; its [development record](development.json) preserves that refusal.

With an existing Python 3.11+ runtime from the owning repository:

```sh
python3 -B -m unittest discover -s successors/fluid-inertance-v1/tests
python3 -B successors/fluid-inertance-v1/study.py replay --freeze-sha256 FREEZE_SHA256
python3 -B successors/fluid-inertance-v1/study.py replay-audit --freeze-sha256 FREEZE_SHA256 --study-sha256 STUDY_SHA256
```

`seal`, `capture` and `audit` exclusively create first records. The
[freeze](freeze.json), [complete study](results/study.json) and
[audit](results/independent.json) own their evidence. Numerical errors and
out-of-domain continuations stay explicit; no tuning after first outcomes is
allowed without a successor. No real line geometry/wave speed is identified,
so acoustic applicability is unresolved for every variant. This is not a
distributed water-hammer, cavitation, hardware, consumer-readiness or operating
authority claim. Source export and archived-source extraction remain storage-gated.
