# AE-08: closing effective area with pressure-coupled flow

Date: 2026-11-18. The [corrected successor](../../../../successors/hydraulic-area-v1.0.1/README.md)
adds a quasi-steady hydraulic flow law to the same exposed source command
states. A linear decrease in effective valve area produces more closing-tail
outflow than the previous prescribed linear-flow ramp in all 32 calculations.
The comparison changes no guard command time or source forcing.

## Model and interpretation

The source already supplies a quadratic line resistance R. We add a series
valve resistance K/a², with a the effective opening fraction. At each inherited
command, `K=H0/q0²-R` matches the original positive q0. All eight command states
admit positive K; none needs a negative resistance or clipped coefficient.
The downstream boundary is newly fixed at the generic consumer minimum
pressure. This is a conditional boundary assumption, not a measured consumer.

Mass flow then follows `q=a*sqrt(max(H,0)/(R*a²+K))`, with hydrostatic head H
depending on changing mass and the inherited slosh displacement. Effective
area closes linearly over the same 1/5/20/50 ms durations. The
[reference derivation](../../../../successors/hydraulic-area-v1.0.1/reference.md)
records its mathematical context from the official
[NASA GUNNS flow discussion](https://github.com/nasa/gunns/wiki/Standard_Flow_Equation).
This implementation does not reproduce or validate a GUNNS network.

For constant positive head, the exact full-closure mass ratio relative to a
linear-flow ramp is `2/(1+sqrt(K/(R+K)))`. It lies between one and two for a
passive valve and nonnegative line resistance. Changing-head trajectories
require their own calculation; this identity is not a universal transient bound.

## Results and retained exclusions

All 130 registered rows remain: 32 newly calculated hydraulic tails and 98
explicit scalar inheritances. Those inheritances retain their earlier supply
statuses; they are not new hydraulic simulations.

| Quantity | Result |
|---|---:|
| Area / prescribed-flow tail mass | 1.0000127–1.9894904 |
| New tails with greater mathematical outflow | 32 / 32 |
| Closures incomplete at the known source horizon | 12 / 32 |
| Tails with sampled inventory-domain exit | 8 / 32 |
| Tails with sampled wetting violation while q > 0 | 7 / 32 |
| New physical observations or untouched holdouts | 0 |

The largest ratio occurs in `pressure-interior`, guard depth 12, at 1 ms.
There K is only about 0.0027644% of total full-open resistance. Closing area
therefore initially changes flow little; most of the decrease occurs near
closure. The smallest ratios occur in horizon-truncated inventory fixtures
where the valve has barely closed. These different windows are not equivalent
full-closure experiments or independent units.

The eight inventory exits invalidate later physical interpretation of their
mathematical continuation. Wetting diagnostics require an actual positive-flow
checkpoint; the zero-flow endpoint is not used as a consumer violation witness.
All extrema are sampled diagnostics. No continuous compliance PASS or new
full-horizon supply verdict is issued. Fixed downstream pressure is imposed
by the circuit and cannot serve as independent evidence of pressure readiness.

## Numerical failure and versioned correction

[Version 1.0.0](../../../../successors/hydraulic-area-v1/README.md) remains frozen
with two failed 128-vs-512 enthalpy-refinement checks in the depth-12 pressure
fixture at 5 and 20 ms. Differences were approximately 0.00014865 and
0.00059481 J, exceeding the unchanged 0.0001 J tolerance. Its separate midpoint
audit passed. Neither result was overwritten.

Version 1.0.1 registers primary grids of 512/1024/2048 before its own capture.
The physical kernel, reference implementation, parameters, source cases and
tolerances remain byte-identical. All new numerical gates pass. This is a
numerical correction on reused exposed inputs, not new confirmation.

Twenty-two authored T2 controls pass per Python 3.11/3.12 runtime. Controls
include the constant-head integral, an exact changing-head mass solution,
dimensional covariance, passive-valve refusals, horizon handling and separate
thermal/oscillator integration. The audit reconstructs 130 complete rows using
the primary kernel and separately performs 768 ODE/refinement comparisons,
544 pressure-root controls and 320 parameter/Decimal accounting predicates.
The independent midpoint integrator does not import the primary integrator;
the written equations, binary64 library and initial state remain shared.

Eight exact socket/DNS-denied phase replays cover both versions on both
runtimes, including reproduction of the original negative result. Analysis
checks 970 grouped predicates and reads back 608 CSV fields. Ten in-memory
source/use-claim forgeries are refused. Six derived FND-01 envelopes and three
envelope tamper refusals check local structure and integrity.

Native Python 3.14 checks reproduce the pilot failure, superseded main-v1,
current 1,296-run ledger, analysis and export envelopes. Seventeen native tests,
207,360 Decimal-accounted intervals and 16 FND envelopes pass. The earlier
Python 3.12 compressed-byte replay failure remains preserved; this successor's
3.11/3.12 results do not upgrade that legacy gate. Historical archive replay
uses the existing bounded archives and removes its temporary materialization;
no new current-source export or fresh installation is claimed.

See [analysis](hydraulic-area-analysis.json), [all new tails](hydraulic-area-tails.csv)
and the [verification receipt](hydraulic-area-verification.json).

## Physical limits and next evidence

This is a constant-density, constant-coefficient quasi-steady circuit. Real
effective area, discharge coefficient, backpressure and valve response are not
identified. Line inertia, water hammer, actuator work, cavitation and the
transition to laminar flow near closure are absent. Downstream mechanical
losses are accounted separately and are not silently returned as tank heat.
The NASA method discussion itself identifies the limitations of a fixed
quadratic law for laminar flow. No hardware or operational advice follows.

The next physical boundary requires synchronized, rights-cleared pressure,
flow and effective-opening measurements, a declared consumer load curve and
an independently justified transient/flow-regime model. Source numerical boxes
are narrow arithmetic intervals, not calibrated physical uncertainty.
Storage Guard reports 14.5 GiB free versus 34.0 GiB required. No dependency
installation, large build, new source export, publication or recovered-laptop
merge was performed. The broader research objective remains active.

