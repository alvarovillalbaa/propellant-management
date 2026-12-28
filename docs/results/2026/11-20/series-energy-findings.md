# Matching transit and inertance does not preserve residual wave energy

Date: 2026-11-20. Version `ae08/series-energy/1.0.0`.

The [complete study](../../../../successors/series-energy-v1/results/study.json)
reconstructs pressure and total volumetric-flow fields for the same 80 series
closure cases and five uniform references. All 510 labelled snapshots and 2,497
spatial affine cells remain. Exact spatial model energy plus valve work equals
the initial energy in every snapshot. The
[audit](../../../../successors/series-energy-v1/results/audit.json) reconstructs
the fields through a separate junction queue and moment calculation.

All 16 two-section configurations retain strictly positive residual energy for
the authored four-transit ramp, whereas the uniform line has exactly zero.
Across all 80 series/uniform comparisons, residual energy is higher in 40,
lower in 24 and equal in 16. Reversing the sections changes 32 of 40 residual
energies. The eight instantaneous-stop pairs retain the same energy despite
the parent's unequal pressure peaks. Matching total transit, inertance and
initial energy therefore preserves neither peak pressure nor ramp cancellation
in this stated ideal model.

## Normalization and worked uniform reference

Pressure uses Jv Q0/T, flow uses Q0, time uses total transit T and energy uses
Jv Q0². Initial model energy is **1/2** in this convention. The older uniform
acoustic stage divides by initial energy, so its normalized energy is twice
the value here. No dimensional Jv, Q0, pressure, time or Joules are identified.

| Closure duration / total transit | Residual energy / initial energy |
| --- | --- |
| 0 | 1 |
| 1/4 | 11/12 |
| 1 | 2/3 |
| 2 | 1/3 |
| 4 | 0 |

These are exact fractions for the authored uniform line and prescribed total
flow. They are not qualified valve ratings or measured energy losses. Of all
85 cases, 84 retain positive model energy; only `uniform:4` has exact zero.

## The full model balance

With local travel coordinate r and normalized impedance Zi, the equations are
p_t+Zi Q_r=0 and Zi Q_t+p_r=0. Initially p=0 and **Q=1**; at the reservoir p=0,
and at the valve Q=1−g(t). The [reference](../../../../successors/series-energy-v1/reference.md)
derives the continuous identity

```text
E = (1/2) sum integral[p²/Zi + Zi Q²] dr,
Wout = integral p_valve(t) [1−g(t)] dt,
E + Wout = 1/2.
```

After closure the boundary fluxes vanish, so E stays constant for all later
time in this lossless model. A linear ramp averages time-shifted instantaneous
states; convexity of the squared weighted norm gives 0≤E≤1/2 at every time.
These are written continuum consequences. The finite snapshot audits verify
the spatial moments/work calculations; the six times alone are not offered as
an all-time numerical proof. An integral energy bound does not supply an
all-time local pressure maximum. The earlier finite-horizon peak claims stay
unchanged.

Perturbation flow is deltaQ=Q−1. Its energy Wpert differs:

```text
E = 1/2 + M + Wpert,
M = sum integral Zi*deltaQ dr.
```

For the uniform instantaneous stop at two transits, the interior has p=0,Q=−1:
E=1/2, M=−2, Wpert=2. The large perturbation norm does not represent new total
model energy; it has a different work relation. Reverse flow is permitted by
the equations and remains physically unqualified.

## Reconstruction and verification

The primary expands a two-delay interface transfer. The auditor propagates a
separate chronological scattering queue. Both retain all interface arrivals
through the horizon: an event can already change interior fields before its
next arrival at the valve. The [deviation](../../../../successors/series-energy-v1/deviation.md)
explains why the parent's valve-visible event cutoff is insufficient for this
new spatial question. No old pressure result is corrected or replaced.

Midpoint square moments and separate endpoint-square moments agree. The auditor
also obtains temporal derivatives from exact differences inside each affine
piece, and integrates boundary work through the exact Simpson quadratic
identity. It checks 4,994 local PDE equalities, 1,523 junction events / 4,569
exact junction identities and 1,020 energy/work/decomposition identities.
Every one of the parent's 1,627 pressure cells is preserved and rejoined.

The [field catalogue](series-energy-fields.csv) binds all 85 original gzip and
canonical payloads: 1,435,402 canonical bytes and 352,101 compressed bytes. Each
payload retains complete one-sided spatial cells and interface step histories.
The source cards, written theory and Fraction implementation are shared. The
separate algorithms are not a formal proof checker or physical validation.

The [verification](series-energy-verification.json) binds 16 focused controls
per runtime, four exact study/audit replays on existing Python 3.11/3.12 runtimes,
12 report/field corruptions refused, seven derived FND artifacts with 21 generic
and three transitive-field tamper refusals, and 800 CSV rows / 9,995 cells read
back. Seven native checks pass using the existing native replay runtime; all
1,296 runs, 207,360 independent Decimal balance intervals, 16 FND envelopes and
the old negative observer result remain separate from this acoustic successor.
The [pre-freeze driver failure](series-energy-preflight-failure.json) records a
missing dated output directory, corrected before scientific capture.

## Applicability remains unchanged

The eight source cards reuse four reported water-pipe runs. Four method-2 cards
reuse period calibration; reversed order and all flow ramps are authored.
Publisher-body authentication, independent transcription review and synchronized
wave/flow/valve observations remain pending. A current DOI request timed out;
no new source body or physical measurement was acquired.

There is no dimensional surge or Joule prediction, physical uncertainty,
nonlinear valve-area response, friction, convection, wall/thermal/phase dynamics,
qualified reverse flow/cavitation, hardware or native tank/consumer admission.
All earlier sources, frozen outcomes, failures and horizon limits remain.
Archived pilot/main-v1 extraction, source export and fresh installation remain
storage-gated; no environment was installed. Recovered laptop data has not been
inspected or merged. The portfolio goal remains active.
