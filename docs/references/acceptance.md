# AE-08 acceptance evidence map

Last updated: 2026-11-06

| Requirement | Authoritative implementation/evidence |
|---|---|
| R1 / T1: interpretation and consumer | method.md, fluid/geometry cards, consumer v1 in frozen cases; cryogenic/launch branches deferred |
| R2 / T2: balances, units, frames | model.py; closed-system T2 tests; verify.py Decimal mass/energy audit of every executed interval; full-grid step convergence over all 216 v2 cases |
| R3: benchmark frequency and damping | preregistered 5% gates; verify.py benchmarks against analytic damped oscillator at three geometries/depths; mathematical verification only |
| R4: flow/readiness outcomes | model.py, observer.py, contracts.py; explicit feasible/infeasible/indeterminate reasons, stale/property/domain probes |
| R5 / T4: held-out and domain tests | disjoint pilot/main family and geometry checks; three main transient families plus five domain/sensor probes; no physical validation claim |
| R6: uncertainty/failures/negative results | full ledger, paired analysis, covariance limitations, thesis and applicability restrictions |
| T3: reduced transients and state estimate | two-state RK4 slosh, lumped thermal/feed, causal observer and missing/stale handling; no LLM/provider |
| T5: reusable release | examples/transient.json, FND-01 envelopes, model/data cards, thesis, source export, private PR and publication receipt |
| Common reproducibility | immutable protocol/source/input hashes, pilot and main recomputation, independent Decimal audit, source-export network denial |

See [verification](../results/2026/11-06/verification-v2.json),
[contracts](../results/2026/11-06/contracts-v2.json),
[source export](../results/2026/11-06/source-export-v2.json), and
[thesis](../../reports/thesis.md). Human research review is deferred by the
user. Fresh installation, hosted CI, independent physical observations,
hardware readiness, property-source qualification and certification are absent;
they are explicit applicability limits, not accomplished validation gates.

V1 is superseded. Its [full-grid failed audit](../results/2026/11-06/all-case-reference-comparison.json)
retains twelve low-damping cases exceeding the original numerical error budget.
V2 preserves the inputs and scientific thresholds, refines integration and
checks convergence across every case. Both original source versions and ledgers
remain replayable; v2 is a correction of the same experiment, not new evidence.
