# propellant-management

<!-- project-family:start -->
> **Project family:** [Engineering Research](https://github.com/alvarovillalbaa#engineering-research) · **Area:** Aerospace
<!-- project-family:end -->

Use the [source register](SOURCES.md) for new work. Run `python3 -B successors/source-layout-v2/study.py replay` to check the [version 2 study](successors/source-layout-v2/README.md). Before running historical commands below, [stage the published layout](docs/runbooks/frozen-replay.md). Commands that need Git use the pinned revision in the guide.

Last updated: 2026-11-22

AE-08 v0.1.1: offline liquid storage/feed transient and readiness research.
Python 3.11+ standard library; no installation or service required.

The [frictional-closure successor](successors/frictional-closure-v1/README.md)
now bounds the state produced with friction active during the entire old flow
command and afterward, from the declared p=0,Q=1 initial field. Its
[findings](docs/results/2026/11-22/frictional-closure-findings.md) retain all
850 geometries, 34 commands and 13,600 cap roles. All 7,650 positive-friction/
positive-cap roles have sufficient future horizons; 2,550 zero-cap roles remain
unresolved. All 3,400 lossless cap results remain exactly equal to their parent.
The old 50 cancellations are not assumed zero under friction. Both runtime
replays and separate command/variation/norm reconstructions pass. Initial
preparation, actual waveform, command-time pressure, physical friction/time,
damped geometry boxes and native admission remain open.

The [linear-friction tail successor](successors/damped-tail-v1/README.md) now
proves conservative whole-space pressure-settling bounds from all 850 old
closure fields. Its [findings](docs/results/2026/11-22/damped-tail-findings.md)
retain 3,400 state/rate and 13,600 cap roles. All 7,200 positive-friction,
nonzero-state, positive-cap roles have sufficient future horizons; 2,202
contrast with positive-cap recurrence in the lossless model. Both complete
runtime replays and independent field/generator audits pass. The old closure
states are stipulated initial conditions for the damped dynamics; no damped
closing command, physical friction/time, whole-box transfer or native admission
is identified. Old lossless fields, boxes and results remain unchanged.

The [recurrent-pressure successor](successors/recurrent-pressure-v1/README.md)
now turns residual energy into pressure lower bounds for every sufficiently
long future window of the same lossless line. Its
[findings](docs/results/2026/11-21/recurrent-pressure-findings.md) refute 89
previously unresolved continuous-box cap roles, retaining all 2,045 certificates
and 11,595 closure refutations; 3,271 remain unresolved. All 850 source fields,
425 smoothing pairs and 17,000 box-cap roles remain. Both complete runtime
replays and independent audits pass. Physical damping, calibrated pressure/time,
command-time pressure, sharp peaks and physical valve qualification remain open.

The [continuous-box pressure successor](successors/box-pressure-v1.0.1/README.md)
now covers all4,250registered geometry-error boxes,every position and every time
after unchanged nominal closure. Its [findings](docs/results/2026/11-21/box-pressure-findings.md)
retain17,000cap roles:2,045certified,11,595refuted at registered closure points
and3,360unresolved. Derivative-density comparison adds1,519certificates over
the coarse variation bound. All old energy decisions and the first transport-
contract refusal remain. Dimensional pressure,command-time bounds,sharp positive
peaks,physical valve/material qualification and native admission remain open.

The [mismatch-pressure successor](successors/mismatch-pressure-v1/README.md)
now bounds pressure everywhere for all time after closure in all 850 accepted
point geometries. Its [findings](docs/results/2026/11-21/mismatch-pressure-findings.md)
use derivative energy and analytic spatial Green maxima, tightening 290 bounds
relative to the two basic invariant inequalities. All 425 smoothing pairs
remain, with 400 strict upper-bound reductions from the longer TRIANGLE command.
The 4,250 continuous parameter boxes retain their earlier energy scope;
sharp positive pressure peaks, command-time pressure, dimensional calibration
and physical valve qualification remain open.

The [fixed-command mismatch successor](successors/wave-mismatch-v1/README.md)
now bounds residual energy over 4,250 continuous geometry-error boxes and
retains 850 exact closure fields. Its
[findings](docs/results/2026/11-21/wave-mismatch-findings.md) record 800 positive
residuals and 400 strict energy reductions from longer triangular smoothing.
Of 17,000 budget roles, 3,389 are certified, 11,011 refuted by exact points and
2,600 unresolved. All nominal commands and older roles remain; errors are
authored sensitivities rather than measured uncertainty. No mismatch pressure
peak, physical valve qualification or native consumer admission follows.

The [geometry-matched closure successor](successors/wave-cancel-v1/README.md)
now constructs 34 nonreopening profiles that extinguish the complete ideal
wave field. Its [findings](docs/results/2026/11-21/wave-cancel-findings.md)
certify whole-line all-time pressure peaks and zero residual energy. Four-
transit BOX profiles peak at normalized 0.5, above the old retained finite-
window peaks in all 16 series geometries. Six-transit TRIANGLE profiles lower
the new peak at a longer duration. All 85 earlier roles remain frozen; exact
geometry and prescribed flow do not supply physical valve qualification,
robustness or native consumer admission.

The [Green pressure successor](successors/green-pressure-v1/clarification-v1.0.1/README.md)
now combines both conserved invariants with the two-section geometry. Its
[findings](docs/results/2026/11-20/green-pressure-findings.md) retain all85cases,
153kernel cards and612candidate bounds. Thirty-two upper bounds improve
strictly;eight old inconclusive cap roles are now certified,leaving11inconclusive.
All17steps and old finite refutations remain. A versioned documentation
clarification corrects one reversed inclusion phrase;scientific code and first
reports already use the right direction and stay unchanged. No new exact
trajectory peak,physical surge or native admission is inferred.

The [gradient-energy pressure successor](successors/gradient-pressure-v1/README.md)
now bounds pressure at every position and every time after68finite-ramp closures.
Its [findings](docs/results/2026/11-20/gradient-pressure-findings.md) retain all85
cases,17unsupported steps and255cap decisions:102within,116refuted,19inconclusive
and18without an upper certificate. Eight section-order differences are now
proved for all later time. A preserved, versioned
[contact correction](successors/gradient-pressure-v1/contact-v1.0.1/README.md)
identifies exact uniform gamma2/gamma4 postclosure suprema of1/0;the first
exact-peak flags only recognized zero. All old fields and outcomes remain.
These normalized linear-model bounds do not cover pressure during closure,
dimensional surge, physical valve response or native admission.

The [spatial energy successor](successors/series-energy-v1/README.md) now
integrates complete pressure/total-flow fields for all 80 series closures and
five uniform references. Its [findings](docs/results/2026/11-20/series-energy-findings.md)
retain 510 labelled states and 2,497 spatial cells with exact energy/work
balances. The four-transit uniform ramp cancels residual energy; all 16 series
versions retain positive energy. Reversal changes 32 residual energies while
the eight instantaneous pairs conserve the same initial energy. Total-flow and
perturbation energies have different boundary work. This closes a model balance;
it supplies no measured waveform, dimensional Joules or native admission.

The [two-section transient study](successors/series-transient-v1/README.md)
now compares80 prescribed-flow closure cases with five uniform lines preserving
both transit and inertance. Its [findings](docs/results/2026/11-19/series-transient-findings.md)
retain48 higher and32 lower finite-horizon absolute peaks;reversing the sections
changes all40 paired peaks. A separate event queue agrees on1402 impulses and
1627 complete affine cells. Source-conditional/period-calibrated cards are
reused;reversed geometry and ramps are authored. No physical waveform
validation,all-time bound,dimensional surge or native valve/tank admission.

The [two-section resonance study](successors/series-resonance-v1/README.md)
now reconstructs eight cards from four published water-pipe runs. Its
[findings](docs/results/2026/11-19/series-resonance-findings.md) show that a
uniform line preserving transit gives periods 14.605–15.020% above the source
periods. Independent arithmetic checks 328 root queries and four exact phase
replays. Four parameter cards reuse the comparison period for calibration;
normalized source text,missing raw traces and physical uncertainty remain
explicit. No native valve/tank/consumer admission or pressure-load claim follows.

The [pressure-dependent area-valve successor](successors/area-valve-line-v1/README.md)
couples the ideal acoustic line to a declared forward-orifice boundary. Its
[findings](docs/results/2026/11-19/area-valve-findings.md) retain twenty cases,
sixty continuous interval refinements and four strictly positive four-transit
residual-energy certificates. The earlier prescribed-flow cancellation does
not transfer to prescribed effective area. All peaks remain enclosures; the
h=16,eight-transit energy lower bound remains zero. No physical valve parameters,
old tank/consumer requalification or operating authority is supplied.

The [ideal acoustic-line successor](successors/acoustic-line-v1/README.md)
isolates finite pressure-wave transit and reservoir reflections under prescribed
flow closure. Its [findings](docs/results/2026/11-19/acoustic-line-findings.md)
verify nine exact normalized cases and three fixed-inertance scale witnesses.
The same inertance and closing time permit an eightfold peak-pressure range
across those authored transit alternatives. Zero residual wave energy at selected
durations does not eliminate the earlier peak. These are ideal line results;
the old area-closing valve/tank trajectories and consumer verdicts are unchanged.

The [fluid-column inertia successor](successors/fluid-inertance-v1.0.2/README.md)
adds momentum and initial kinetic energy at those same area-closing commands.
Its [findings](docs/results/2026/11-18/fluid-inertance-findings.md) retain 128
inertial tails, 32 quasi-steady tails and 98 scalar inheritances. Small initial
inertia/closing-time ratio alone does not control terminal valve-head error:
one r=0.01 example has a conditional valve-drop/head ratio of 5.434707.
All 258 numerical rows and the separate 128-tail audit pass; the two failed
versions remain preserved. Forty-eight tails stop at the known source horizon.
Acoustic applicability, physical parameters and continuous consumer compliance
remain unresolved; out-of-domain mathematical continuations are not hardware
pressure predictions or operating authority.

The [pressure-coupled effective-area successor](successors/hydraulic-area-v1.0.1/README.md)
now derives flow from changing head, series line loss and valve opening at the
same guard commands. Its [findings](docs/results/2026/11-18/hydraulic-area-findings.md)
retain 32 new tails and 98 inherited rows. The modeled area ramp produces up to
1.98949 times the prescribed-ramp mass; 12 closures are horizon-truncated,
eight tails leave the inventory domain and seven have positive-flow sampled
wetting violations. A numerical correction preserves two first-version failures.
These are conditional quasi-steady calculations, without identified valve
parameters, fluid inertia, continuous compliance or physical readiness.

The [finite closing-response successor](successors/closing-ramp-v1/README.md)
now replaces instantaneous closure with authored 1/5/20/50 ms linear outflow
ramps at the same inherited command times. Its
[findings](docs/results/2026/11-18/closing-ramp-v1-findings.md) retain all 130
scheduled rows: 32 new response tails and 98 explicit scalar inheritances.
Even 1 ms violates wetting in one fine-guard fixture and the inventory domain
in both depth variants. Twelve responses remain open at the known input
horizon; no later inputs are invented. These prescribed-flow sensitivities do
not identify a real valve, hydraulic response or safe control policy.

The additive [predictive feed guard](successors/guarded-feed-v1/README.md)
now authorizes only proved outflow prefixes and recomputes zero-flow states
after permanent closure. Its [findings](docs/results/2026/11-18/guarded-feed-v1-findings.md)
retain 4 PASS, 7 FAIL and 2 indeterminate slots at each of two resolutions.
The inventory case now completes within the model domain but leaves demand
unmet; pressure/wetting fixtures retain partial admitted delivery. The policy's
45,318 audit predicates distinguish shared reconstruction from rational
accounting and separate RK4 controls. Closure may precede any demonstrated
point violation, so these times are not first physical-event estimates.
Perfect state/model knowledge and instantaneous closing remain idealizations;
physical delivery, observers and finite valve dynamics remain unvalidated.

For the corrected sampled consumer verdict, use the additive
[consumer-compliance v2 successor](successors/consumer-compliance-v2/README.md).
It preserves the solver trajectory while distinguishing delivered mass from
consumer temperature/pressure/wetting constraints at interval boundaries.
The [conditional interval successor](successors/interval-compliance-v1/README.md)
now audits the complete time intervals under the unchanged reference action/flow
tape. Its [first findings](docs/results/2026/11-18/interval-compliance-v1-findings.md)
retain three authored cases with passing endpoints and demonstrated interior
pressure, wetting or linear-domain violations. All 13 slots retain their original
sampled verdict; the continuous combined results are 4 PASS, 6 FAIL and 3
indeterminate. The 3,668-check audit includes 177 interval-cover refinements and 708
separate RK4 equation comparisons. Those are conditional held-tape results;
the new guard constructs a different ideal policy, while observer qualification
and physical readiness remain unestablished. The commands below retain the original v0.1.1
replay semantics and its frozen first outcomes.

```sh
PYTHONPATH=src python3 -B -m propellant_management examples/case.json --model reference --policy observer --output transient.json
python3 -B -m unittest discover -s tests/unit
python3 -B scripts/study.py replay main-v2
python3 -B scripts/analyze.py main-v2 --check
python3 -B scripts/verify.py main-v2
python3 -B scripts/export.py --check
```

The CLI returns 0 for a completed simulation, including a modeled infeasible
supply, and 1 for invalid input/domain or numerical failure. The separate
`supply_status` is feasible, infeasible or indeterminate with reasons. Never
interpret a completed simulation as proof of readiness.

Start with [method and API](docs/references/method.md),
[acceptance mapping](docs/references/acceptance.md),
[frozen protocol](experiments/main-v2-protocol.json),
[thesis](reports/thesis.md), and [release status](docs/release-status.json).
The [applicability card](model_cards/applicability-v1.json) bounds every export.
FND-01 interchange envelopes are in [results/contracts-v2](results/contracts-v2).
The original pilot and main v1 failures remain preserved; main-v2 is the
corrected numerical replay on identical cases, with no new-sample claim.

Scope is an authored water-like constant-property proxy in a rigid rectangular
tank, normal gravity, small lateral acceleration and a generic consumer. It is
not a hydrogen, phase-change, engine-start, hardware or airworthiness model.
The fine-step reference solves the same equations: agreement verifies numerics,
not physical validity. Covariance radii have no demonstrated coverage. All
fixtures are T2 and all outcomes remain conditional on declared assumptions.

Reproduction reuses a frozen source/input version and includes every failed and
indeterminate slot. Do not run prepare/freeze against an existing study version.
No redistribution license is assigned to this private research release.

[References](REFERENCES.md) · [Sources](SOURCES.md) · [Evidence limits](GAPS.md)
