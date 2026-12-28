# Constructive guarded delivery retains unmet demand

The [sealed predictive latching policy](../../../../successors/guarded-feed-v1/README.md)
now constructs admitted outflow prefixes instead of assuming that the old
potentially infeasible held-flow tape was delivered. Each of the two resolutions
retains **4 PASS, 7 FAIL and 2 INDETERMINATE** outcomes across the same thirteen
exposed inputs. A PASS denotes only a complete model-domain trajectory and
accounted scheduled service under this ideal policy.

The inventory-limit case changes from the parent's conditional INDETERMINATE
to FAIL: the new policy closes before the mass-domain limit, completes the
zero-flow trajectory, and leaves demand unmet. This resolves continuation by
changing control; it does not overturn the old tape's domain failure. The
remaining twelve supply labels agree with their parent labels.

Depth-12 results are below. Delivered mg round down and unmet mg round up to
six decimal places. These are presentation bounds on exact serialized mass,
not physical uncertainty bounds. The [CSV](guarded-feed-cases.csv) retains
exact fractions for all 26 policy rows; the [executed segments](guarded-feed-segments.csv)
retain all 125 segments and their accounting.

| Slot | Parent conditional supply | Guarded supply | Delivered mg, down | Unmet mg, up |
| --- | --- | --- | --- | --- |
| nominal | PASS | PASS | 350.000000 | 0.000000 |
| warm-consumer | FAIL | FAIL | 0.000000 | 350.000000 |
| last-temperature-crossing | FAIL | FAIL | 199.694824 | 150.305176 |
| insufficient-pressure | FAIL | FAIL | 0.000000 | 350.000000 |
| outside-fluid-domain | INDETERMINATE | INDETERMINATE | 0.000000 | 350.000000 |
| last-inventory-domain-exit | INDETERMINATE | FAIL | 11963.867187 | 36.132813 |
| zero-delivery-comparator | FAIL | FAIL | 0.000000 | 350.000000 |
| pressure-interior | FAIL | FAIL | 79.956054 | 20.043946 |
| pressure-relaxed | PASS | PASS | 100.000000 | 0.000000 |
| wetting-interior | FAIL | FAIL | 79.956054 | 20.043946 |
| wetting-relaxed | PASS | PASS | 100.000000 | 0.000000 |
| linear_slosh-interior | INDETERMINATE | INDETERMINATE | 0.000000 | 0.000000 |
| linear_slosh-relaxed | PASS | PASS | 0.000000 | 0.000000 |

The pressure and wetting defect slots deliver exactly `131/1638400 kg` each
before closing at `4751/8192 s`; each leaves `821/40960000 kg` unmet. Both
counterfactual point probes in each rejected leaf still have no signed
violation. Whole-cell dependency prevents admission before a point failure
is demonstrated. These are conservative policy closure times, not localized
first crossing times. The rejected leaf width is not a bound on that bias.
Increasing depth from 8 to 12 adds `139/40960000 kg` in each slot, while all
thirteen supply labels remain unchanged. No maximum-delivery claim follows.

The linear-slosh defect has zero scheduled flow. Closing an outlet cannot fix
its autonomous forced-motion domain limit: continuation stops at a proved
prefix and remains INDETERMINATE. Its relaxed control also has zero demand,
so its PASS supplies no evidence of positive-flow capability. Likewise,
consumer pressure/temperature/wetting are enforced on delivered positive
flow; they are not asserted throughout intervals with a closed outlet.

## What was verified

The [first audit](../../../../successors/guarded-feed-v1/results/independent.json)
passes 45,318 predicates: 38,363 reconstruct policy/report fields with the
shared interval kernel; separate checks cover 1,221 rational ledger predicates,
3,770 accepted margins, 250 energy predicates, 15 signed hypothetical witnesses,
1,552 RK4 equation/coverage comparisons and 144 RK4 refinement predicates.
Three frame predicates complete the count. The 377 accepted cover cells
authorize only executed prefixes, with no outflow assigned to rejected leaves.
The independent controls share governing assumptions and are not a formal
proof or an independent experimental model.

Twenty-five artificial controls pass on existing Python 3.12.14 and 3.11.16.
Four [byte-exact phase replays](guarded-feed-replay.json) pass across these
runtimes. Twelve [altered full reports](guarded-feed-forgeries.json) are refused
without narrowing the registered case provider. One
[FND envelope and three tamper controls](guarded-feed-fnd.json) pass using the
existing 3.12 environment; this checks structure/integrity, not physics.
The [native verification](guarded-feed-native-checks.json) independently
accounts 207,360 old intervals and all 216 main-v2 convergence cases.
[Historical replay](guarded-feed-legacy-replay.json) separately preserves the
original pilot/main-v1 outcomes, current main-v2 bytes and negative observer
finding. The [canonical receipt](guarded-feed-verification.json) binds these
checks and prior-file preservation.

## Applicability and remaining work

This is an exploratory constructive policy for the inherited constant-property
water proxy, with perfect state/parameters and current-interval held inputs.
Instantaneous closure, no restart and no sensing/actuator delay are explicit.
The source slosh approximation, directed arithmetic and derivation remain
trusted. There is no physical delivered-mass, sensor, observer, valve, plenum,
fuel, cryogenic, phase-change, ignition or hardware qualification.

The next substantive gap is attainable service with realistic state uncertainty
and finite closing dynamics, followed by separately identified physical data.
Conservative latching is neither an optimum nor a general impossibility proof.
All inputs are exposed; future tuning cannot become independent confirmation.
Old conditional intervals, failed versions and observer negatives remain
unchanged. No new dependencies or environments were installed. Storage Guard
reported 16.0 GiB free against 34.0 GiB required; current copied source export
and fresh installation remain unexecuted. Historical source replay does not
replace either check. No publication, commit, operating authority or recovered-
laptop merge follows.
