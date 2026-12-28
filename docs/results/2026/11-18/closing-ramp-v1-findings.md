# AE-08 finite closing response

Date: 2026-11-18. Version: `ae08/closing-ramp/1.0.0`.

The [successor](../../../../successors/closing-ramp-v1/README.md) changes the
instantaneous closing assumption of the exposed ideal guard. At exactly the
same command time, the last admitted positive flow now decreases linearly over
an authored 1, 5, 20 or 50 ms, then stays zero. No command is advanced or
optimized. The same 13 inputs and two guard depths produce 130 scheduled rows:
32 new response tails, eight instantaneous baselines and 90 no-active-closure
inheritances. Those last two groups are explicit source scalar inheritances,
not 98 new integrations or independent observations. An initially closed valve
is never opened to invent a closing transient.

The first [capture](../../../../successors/closing-ramp-v1/results/study.json)
and [audit](../../../../successors/closing-ramp-v1/results/independent.json)
pass their registered numerical checks. The [derivation](../../../../successors/closing-ramp-v1/reference.md)
uses exact quadratic mass and an analytic reciprocal-mass thermal integral.
Whole-cell slosh, monotone mass/temperature and affine-flow bounds check the
consumer and original model domain. Separately integrated heat and outflow
enthalpy close the balance in every tail segment; maximum residual-interval
width is about `2.614e-7 J`, below the frozen `1e-4 J` width cap.

## What finite response changes

Among the eight active commands per duration:

| Closing duration | Consumer PASS / FAIL / indeterminate | Domain PASS / FAIL | Closing incomplete at known horizon |
| --- | --- | --- | ---: |
| 1 ms | 5 / 3 / 0 | 6 / 2 | 0 |
| 5 ms | 4 / 4 / 0 | 6 / 2 | 2 |
| 20 ms | 3 / 4 / 1 | 6 / 2 | 2 |
| 50 ms | 3 / 4 / 1 | 6 / 2 | 8 |

The `last-temperature-crossing` fixture has a positive-flow temperature
violation at every duration and depth. `last-inventory-domain-exit` exceeds
the unchanged 2% initial-inventory domain at every duration and depth. Later
states in those eight domain-failing responses are mathematical continuation,
not an admitted fluid trajectory; supply remains indeterminate there.

For `wetting-interior`, 1 ms remains proved at depth8 but has a signed wetting
violation at depth12. All longer ramps violate wetting at both depths. The
finer ideal guard closes later and has less of its earlier conservative lead;
this example shows that finer guard resolution alone cannot certify a finite
actuator response. It is not a universal ordering of controllers.

Pressure differs from wetting: its resistance loss falls as q squared while
the valve closes. Both `pressure-interior` depths pass the actual-flow
consumer checks at 1/5 ms; depth8 also passes at 20/50 ms. The two finer
20/50 ms pressure responses remain indeterminate at the fixed grid, without a
signed failure witness. No refinement or tolerance was changed after capture.

There are 12 right-censored responses. Their prescribed flow is still positive
at the last source time; no heat, acceleration, ambient or demand is extended
beyond that boundary. Outflow and requested-service credit have separate exact
ledgers. All 32 new tails leave some scheduled demand unmet. Across each full
26-row duration group, supply is 8 PASS / 12 FAIL / 6 indeterminate, versus
8 / 14 / 4 at zero duration. The increased indeterminacy comes from the
inventory domain exit, not newly successful supply. The eight passing rows
in each group are inherited unaffected cases.

The [130-row table](closing-ramp-cases.csv),
[52-segment table](closing-ramp-segments.csv) and
[numerical summary](closing-ramp-numerical-summary.json) retain every denominator,
bound and exact mass/time value. All 3,458 CSV cells were reopened against raw
study values; all 130 source-row hashes match their frozen parent rows.

## Verification and limits

Seventeen authored T2 controls pass on each existing Python 3.11/3.12 runtime.
The audit reconstructs all 130 rows with the shared primary kernel. Distinct
controls check 304 rational mass/service predicates, 64 exact rational
reciprocal-mass enclosures, 624 RK4 endpoint comparisons and 312 refinement
comparisons. Shared governing equations, slosh arithmetic and full-trajectory
reconstruction remain stated trust boundaries; this is not an independent
formal proof. Four exact-byte replays pass across those two runtimes.

Eight [scoped negative payloads](closing-ramp-refusals.json) are refused. Two
[FND envelopes](closing-ramp-fnd.json) pass with three tamper denials. Native
17-unit, 207,360-interval balance, all-216-case convergence, analytic oscillator
and 16-envelope bundle checks pass. The native main replay, analysis and export
checks pass on the original Python3.14 interpreter. Its observer-benefit
negative remains unchanged.

The first native [Python3.12 compressed-byte replay](closing-ramp-native-checks.json)
fails. The separate [read-only diagnostic](closing-ramp-native-payload-diagnostic.json)
recomputes exactly the same decompressed JSON SHA256, while the gzip encoding
differs. The failure remains a failure of that original byte command; neither
the frozen file nor its check was changed. The
[Python3.14 follow-up](closing-ramp-native-followup.json) passes the original
byte command. Earlier pilot/main-v1 replay receipts are preserved and reused;
their archived source copies were not rerun for this extension.

The [verification receipt](closing-ramp-verification.json) binds code, outcomes,
checks and preservation. Current copied gitless/network-denied export and
fresh-install proof were not executed because Storage Guard failed. No new
environment, dependencies, publication or recovered-data merge was performed.

Linear flow decay is an authored response, not an identified hydraulic valve.
Actual valve state/flow/pressure coupling, fluid inertia, cavitation, finite
sensor/model uncertainty, command advance, restart policy and independent
experiments remain open. These reused water-proxy fixtures establish neither
physical delivery/readiness nor operating authority. The full research goal
remains active.
