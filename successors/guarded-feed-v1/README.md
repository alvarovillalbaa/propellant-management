# Predictive latching feed guard v1

This exploratory successor replaces an infeasible held-flow tape with a
constructive, model-conditioned delivery policy. It reuses the thirteen exposed
inputs of [interval compliance](../interval-compliance-v1/README.md). It neither
changes those first outcomes nor introduces observations or a holdout.

At each registered boundary the ideal controller knows the current enclosed
state, exact parameters and the inputs held for that interval. It proposes the
full requested flow (zero for the registered never comparator). A left-to-right
dyadic cover proves consumer and domain constraints before authorizing each
prefix. At the first unresolved leaf it closes the outlet permanently, at the
leaf's left endpoint. It then recomputes zero-flow mass and thermal evolution.
No restart, throttling, observer, delay or actuator dynamics is modeled.

The controller stops before an unproved segment; this is not an estimate of
the first physical crossing. The rejected leaf may reflect a real violation,
interval dependency or the fixed resolution budget. Only a separately signed
point bound establishes a counterfactual violation. After closure, consumer
limits apply to no delivered stream; the tank's domain limits still apply.
If a zero-flow domain interval cannot be proved, the model stops at its last
proved time. All undelivered scheduled demand remains unmet.

The [derivation](reference.md), [protocol](protocol.json), [inputs](cases.json)
and [source contract](source-contract.json) define the boundary. Two guard
resolutions are separate policy variants, not physical timestep experiments.
Independent RK4 integrations of the executed tapes check equation convergence;
exact rational ledgers and directed analytic thermal balances check accounting.
The interval kernel and derivation remain trusted, not formally verified.

From the owning repository, using existing Python 3.11+:

```sh
python3 -B -m unittest discover -s successors/guarded-feed-v1/tests/unit
python3 -B successors/guarded-feed-v1/study.py seal
python3 -B successors/guarded-feed-v1/study.py capture --freeze-sha256 FREEZE
python3 -B successors/guarded-feed-v1/study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/guarded-feed-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/guarded-feed-v1/study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

First claims and outputs are exclusively created. Never reseal or overwrite an
existing phase. Postseal corrections require a successor and retained failures.
New findings belong in the owner's results directory. Numerical success does
not qualify a real feed system, water experiment, fuel, hydrogen, ignition,
observer or hardware. Installation and copied source export remain subject to
Storage Guard; historical export receipts are not this successor's proof.
