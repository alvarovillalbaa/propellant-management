# AE-08 conditional interval compliance

The [sealed successor](../../../../successors/interval-compliance-v1/README.md)
demonstrates three authored cases in which both the source sampled verdict and
the continuous solution's endpoint constraints pass, but an interior constraint
fails. This closes the endpoint-only assessment gap for the declared held-tape
model. It does not establish a physically executable feed trajectory.

The thirteen registered exploratory slots produce 4 PASS, 6 FAIL and 3 indeterminate
combined results. The [first study](../../../../successors/interval-compliance-v1/results/study.json)
retains every original sampled verdict and hash. Its
[audit](../../../../successors/interval-compliance-v1/results/independent.json)
passes 3,668 checks across 59 intervals and 177 complete cell-cover refinements,
including 708 independent RK4 equation comparisons at 64 and 128 subdivisions.
Three matched relaxed controls pass; their construction is exposed and authored.
Seven older slots reuse prior inputs and are not new confirmation.

| Authored defect | Original sampled result | Continuous endpoints | Interior witness time (s) | Approximate signed margin | Combined result |
| --- | --- | --- | --- | --- | --- |
| Pressure | feasible | PASS | 0.58046875 | -0.00070911196 Pa | FAIL |
| Wetting | feasible | PASS | 0.58046875 | -7.2526877e-08 m | FAIL |
| Linear slosh domain | feasible | PASS | 1.10390625 | -5.0032752e-08 m | INDETERMINATE |

These are signed violation witnesses, not trough values or first-crossing
times. Rounded margins are illustrative; the exact directed boxes and rational
times are in the [numerical summary](interval-compliance-numerical-summary.json)
and [witness CSV](interval-compliance-witnesses.csv). The very small margins were
deliberately constructed. They do not estimate physical accuracy or robustness.
The domain-exit case remains indeterminate even though its violation is known.

The [derivation](../../../../successors/interval-compliance-v1/reference.md)
uses an analytic damped oscillator, affine mass and variable-mass thermal
solution. Every cell includes its complete time range. A passing cover proves
only those model inequalities; an inconclusive cover is not called a failure.
Failure needs a strictly signed point enclosure. Temperature, wetting, pressure,
2% inventory depletion and linear-slosh limits remain separate predicates.
The 21 retained witnesses and 354 endpoint records pass 5,883
[exact rational readback predicates](interval-compliance-exact-readback.json).

The old controller, observations and selected reference16 flow are unchanged.
The new analytic trajectory integrates that tape rather than deciding new
actions. An interior capacity violation can make the held tape infeasible;
recorded held mass is not a claim of actual delivery. Nominal time labels and
their source offsets are explicit. Continuous flow replanning, event-aware
control, observer validity and forward readiness still need separate work.

Thirty distinct development unit controls pass on existing Python 3.12.14 and
3.11.16. The [native verification](interval-compliance-native-checks.json)
also passes the original 17 unit fixtures, 207,360 independent Decimal balances,
216 unchanged convergence cases, analytic oscillator benchmarks, native output
validation and interchange checks. Original pilot and main-v1 archive replays
retain their numerical failures; the original negative observer-benefit result
remains unchanged. Historical replay temporaries were measured and removed.

The [cross-runtime receipt](interval-compliance-replay.json) records byte-exact
primary and audit replays on both existing interpreters. Twelve
[scoped malformed-report controls](interval-compliance-forgeries.json) are
refused without changing frozen inputs or first outputs. The
[FND receipt](interval-compliance-fnd.json) checks one derived envelope and three
tamper refusals on the existing3.12 environment; integrity is not physics proof.
The [canonical verification](interval-compliance-verification.json) binds the
owning files and preservation checks.

No installation, dependency change, commit, branch, publication, infrastructure
or recovered-laptop merge was performed. Storage Guard reported 20.3 GiB free
against 34 GiB required. A current copied gitless network-denied source export and
fresh installation were not executed; old archive replay and export consistency
are narrower evidence. Directed Decimal transcendental semantics, the analytic
derivation and inherited water-proxy equations remain trusted. No independent
formal checker, observation, calibration, holdout, qualified observer, hydrogen,
phase-change, engine-start or hardware operating authority is established.
