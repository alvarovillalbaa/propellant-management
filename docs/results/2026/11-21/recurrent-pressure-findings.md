# Energy forces pressure to recur in the ideal line

Version `ae08/recurrent-pressure/1.0.0`, 2026-11-21. The whole portfolio goal
remains active. This is a new derived bound on exposed source fields, without
new measurements or an independent confirmation cohort.

The [frozen derivation](../../../../successors/recurrent-pressure-v1/reference.md)
turns conserved residual energy into a lower bound on pressure in every future
window, at any starting phase after nominal closure. It reuses all 850 accepted
fields, 425 smoothing pairs and 4,250 continuous geometry boxes. No later wave
trajectory, peak position, attaining time or physical parameter is computed.

For the unchanged mixed reservoir/closed-valve boundary problem, define
E=(1/2) integral(p^2/Z+ZQ^2), H=integral(1/Z),
A(x)=integral_0^x Z, and D=integral A/Z. The bounded virial
V=-integral[(integral_0^x ZQ) p/Z] obeys V'=2(P-E) and |V|<=E sqrt(D).
Consequently every window of duration T has squared pressure-magnitude
supremum at least max(0,E/H*(1-sqrt(D)/T)). At T=N sqrt(D) the lower
is rational: E/H*(1-1/N). The future-tail supremum has squared lower E/H.
The proof requires energy conservation and the accepted trace conditions.

The 2,550 registered N=2,4,16 window roles and 3,400 point-cap roles are
complete. The latter comprise 1,534 strict recurrence certificates, 200
identically-zero roles from 50 zero fields, and 1,666 roles not decided by
this energy lower. There are 800 positive-energy fields; the tail lower
strictly improves the squared closure-point lower in 192 fields.
For certified positive caps, the least sufficient integer N ranges from
2 to 38. This minimizes only the integer multiplier for this conservative
inequality, not the actual violation time. Equality E/H=c^2 gives no strict
refutation. Positive energy alone does not identify an exact pressure maximum.

All 17,000 continuous-box cap roles retain the earlier universal uppers and
closure witnesses. Exactly 89 old unresolved roles gain refutations; all old
certificates and refutations remain. The matched transitions are checked
directly, rather than inferred from aggregate counts.

| Kind | Normalized cap | Certified | Closure refutation | New recurrent refutation | Unresolved |
| --- | --- | --- | --- | --- | --- |
| BOX | 0 | 21 | 2104 | 0 | 0 |
| BOX | 1/1000 | 34 | 2046 | 5 | 40 |
| BOX | 1/100 | 55 | 1563 | 84 | 423 |
| BOX | 1/10 | 259 | 425 | 0 | 1441 |
| TRIANGLE | 0 | 21 | 2104 | 0 | 0 |
| TRIANGLE | 1/1000 | 71 | 1913 | 0 | 141 |
| TRIANGLE | 1/100 | 270 | 1240 | 0 | 615 |
| TRIANGLE | 1/10 | 1314 | 200 | 0 | 611 |

Totals are 2,045 certified, 11,595 closure-refuted, 89 recurrence-refuted and
3,271 unresolved. A registered geometry within a box is an existential
counterexample to an all-geometry cap; this does not show every geometry fails.
All 55,250 memberships and point/box lower-versus-upper consistency predicates
are checked. The 425 matched BOX/TRIANGLE pairs retain 400 strict lower-bound
reductions and 25 equal zeros. A smaller lower certificate does not prove a
strictly smaller actual supremum. Their command durations still differ, 4 vs 6.

The posthoc first new refutation is box b0020, profile
`run1:method1:SOURCE_ORDER:BOX`, cap 1/100 and allowed point w0030/p15.
Its whole closure-point maximum is about 0.009682464, below the cap, whereas
the future-tail pressure lower lies in [0.010396, 0.010397]. The least
sufficient N is 14, with exact duration squared
268560161562386251/3315705589356875 and duration in [8.999799, 8.999800].
Every postclosure window of that exact length contains some position/time
with |p|>0.01. These intervals are outward display enclosures in normalized
units; they do not locate a first violation or demonstrate a physical clock.
The example does not change the registered cohort or any input.

The separate auditor imports no new primary kernel or future wave solver.
It reopens every original compressed and canonical field hash, checks complete
spatial partitions, reservoir/valve/interface traces and H1 admission, and
integrates all 18,186 quadratic-field cells: exact Boole for energy and Simpson
for derivative energy. It obtains H,D by sectionwise integration and finds
least sufficient N by doubling/binary search, independently of the primary
floor formula. Every matrix row and decision is reconstructed. Fraction,
source fields and written theory are shared; this is not a formal proof
checker or independent empirical validation.

The first capture/audit and both complete Python 3.11.16/3.12.14 replays pass
with identical canonical records. The 32 authored controls per runtime,
22 actual full-audit corrupt-report refusals, seven derived FND artifacts
and 21 structured hash/producer/unit refusals pass. Five complete CSV tables
carry 11,475 rows and 127,925 cells with exact readbacks. Seven native checks
retain 17 tests per runtime, 1,296 main-v2 runs, 207,360 independent Decimal
interval balances, all 216 convergence cases, 16 FND records and the negative
observer finding. No old scientific result, protocol, failure or energy
decision is rewritten.

Pressure is the magnitude of the normalized perturbation under actual J=1,
initial Q=1 and nominal transit=1, not absolute thermodynamic pressure.
No calibrated Pa, Joules, physical time, measured uncertainty, command-time
bound, physical valve/material qualification, native admission or operating
authority follows. Friction, damping, cavitation, wall dynamics and phase
effects are outside this lossless recurrence theorem. Physical transfer needs
compatible geometry, pressure/time and dynamic-valve metrology first.

The Storage Guard fails and has no reserve exception. The prospective 24 MiB
evidence cap is retained; no new environment, dependency, worktree, database,
source-tree copy, archived pilot/main-v1 replay, fresh export/install, publication,
hardware operation or recovered-laptop merge was performed. Recovered data
must follow the workspace reconciliation process when available.

Canonical evidence: [study](../../../../successors/recurrent-pressure-v1/results/study.json),
[audit](../../../../successors/recurrent-pressure-v1/results/audit.json),
[analysis](recurrent-pressure-analysis.json), [owner receipt](recurrent-pressure-verification.json)
and [workspace receipt](../../../../../docs/results/2026/11-21/recurrent-pressure-verification.json).
