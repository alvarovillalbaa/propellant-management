# Conditional interval compliance v1

This successor asks whether the AE-08 water-proxy constraints hold throughout
each interval under the original reference controller's held flow tape. The
sampled [consumer successor](../consumer-compliance-v2/README.md), original
studies and their negative findings remain immutable. This is an exploratory
mathematical audit, with no new observations, fitted parameters or holdout.

The [protocol](protocol.json) fixes thirteen slots, three proof grids, numerical
controls and refusal limits before the first capture. Seven slots reuse exposed
parent cases. Six inputs are three analytic interior-defect constructions and
their matched relaxed controls. These constructions deliberately place an
oscillator trough inside a source interval; they are not prevalence estimates.
Their floating input-selection formulas are frozen in [fixtures.py](fixtures.py).

The continuous state is a different integration of the same declared held-input
equations. It does not equal the source's discretized endpoints. The original
16-substep reference controller is run first; its actions, flow, observations,
sampled verdict and complete return hash remain the source tape. No action is
recomputed from a continuous state. Canonical decimal inputs and nominal
`i*dt` times define the continuous problem; source label offsets are reported.
An interior capacity violation makes this a conditional, potentially infeasible
tape. It does not establish that the held mass was physically delivered.

An underdamped analytic solution bounds slosh, and an analytic variable-mass
solution bounds temperature and energy. Directed Decimal intervals enclose
every uniform time cell. A passing cover proves the stated model inequalities;
a failed cover alone does not prove a violation. Failure requires a signed
point enclosure, with its exact time retained. Unresolved margins remain
indeterminate. The [derivation and trust boundary](reference.md) explain this
distinction and the separately implemented RK4 equation controls.

The combined `conditional_supply_status` requires a complete source tape,
whole-interval domain validity, consumer compliance and requested mass. A known
consumer violation is retained even when a domain exit makes the combined
status indeterminate. Strict pickup wetting requires depth greater than zero.
No event time, observer expiry, causal benefit, operating readiness, hydrogen,
phase change, ignition or hardware applicability is established.

Using an existing Python 3.11+ interpreter, from this repository:

```sh
python3 -B -m unittest discover -s successors/interval-compliance-v1/tests/unit
python3 -B successors/interval-compliance-v1/study.py seal
python3 -B successors/interval-compliance-v1/study.py capture --freeze-sha256 FREEZE
python3 -B successors/interval-compliance-v1/study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/interval-compliance-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/interval-compliance-v1/study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

`seal`, `capture` and `audit` use exclusive creation and refuse existing claims.
Replays read the externally supplied hashes and compare complete output bytes.
Do not rerun a first capture into an existing directory or alter frozen files.
Any postseal correction needs a successor version and retained first outcomes.
The [source contract](source-contract.json) binds the original native closure and
all parent successor artifacts. [Development](development.json) and
[deviations](deviation.json) describe only work preceding the first seal.

The frozen README does not predeclare successful outcomes. The first
[study](results/study.json), [audit](results/independent.json) and later owning
repository findings record them. A passing audit means its numerical and
provenance checks passed. It is not physical validation or an independent
formal proof. A current gitless network-denied source export and fresh install
remain separate checks subject to the Storage Guard.
