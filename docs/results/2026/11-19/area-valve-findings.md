# A pressure-dependent area valve changes acoustic cancellation

AE-08 now couples a declared forward-orifice boundary to the earlier ideal
acoustic line. Linear effective-area closure is different from linear flow
closure: all four authored four-transit area closures retain strictly positive
wave energy, whereas the previous prescribed-flow benchmark cancels it exactly.
This is a boundary-model comparison, not a calibrated valve or tank result.

The [protocol](../../../../successors/area-valve-line-v1/protocol.json),
[inputs](../../../../successors/area-valve-line-v1/inputs.json),
[derivation](../../../../successors/area-valve-line-v1/reference.md),
[source binding](../../../../successors/area-valve-line-v1/source-binding.json)
and scientific code were locally frozen before the complete matrix. Previous
models and outcomes were exposed; this is neither external preregistration
nor a new empirical holdout. A prefreeze source-map invocation refused a
nonexistent derivation path; its [receipt](area-valve-freeze-source-path-refusal.json)
is retained. The path was corrected before freezing, with no scientific change.

## Boundary law and scope

The line remains lossless and linear, with normalized transit time, initial
flow one, zero initial pressure perturbation and fixed reservoir perturbation
pressure. At the valve the incoming characteristic R=pi+q is the negative
of the outgoing S=pi-q two transits earlier. For effective area a and head
ratio h>0, the newly declared forward law is

```
q = a*sqrt(1+pi/h),
h*q²+a²*q-a²*(h+R)=0.
```

Here h is the initial valve pressure drop divided by impedance times initial
mass flow. It is not absolute pressure. The ramp a=max(1-u/gamma,0) is effective
area, not actuator angle. All twenty combinations of h={1/4,1,4,16} and
gamma={0,1,2,4,8} remain, with three interval meshes per case. The instantaneous
gamma=0 limit closes the valve at zero. No old tank forcing, series resistance,
consumer trajectory or observer result is recomputed under this new boundary.

An open-valve interval must prove R+h>=0 throughout. Otherwise its first
unproved cell and incomplete status would remain, without clipping or inventing
reverse flow. All 60 scheduled mesh slots certify this domain here. That is
not a cavitation, absolute-pressure or physical applicability certificate.

## Four-transit cancellation no longer transfers

Pressure below is absolute perturbation magnitude normalized by impedance times
initial mass flow. Energy is normalized by initial column kinetic energy.
The intervals enclose continuous extrema and integrals of the written model;
they are not sampled maxima, population ranges or physical uncertainty bounds.
Decimals are rounded outward from retained exact rational endpoints.

| h | All-time valve peak, N=32 | Grid closure energy, N=32 | Separate local positive energy lower bound | Combined closure-energy enclosure |
| --- | --- | --- | --- | --- |
| 1/4 | [0.449745, 0.462790] | [0.064479898, 0.075994872] | 0.001987708 | [0.064479898, 0.075994872] |
| 1 | [0.406929, 0.414606] | [0.010968915, 0.016608961] | 0.000362521 | [0.010968915, 0.016608961] |
| 4 | [0.471360, 0.479167] | [0.000643339, 0.002674880] | 0.000020910 | [0.000643339, 0.002674880] |
| 16 | [0.492365, 0.500179] | [0.000000000, 0.000628801] | 0.000000434 | [0.000000434, 0.000628801] |

The matched old prescribed-linear-flow result at gamma=4 is peak 1/2 and
residual energy zero. It remains unchanged. Smaller pressure and smaller
residual energy are separate objectives; no optimal or safe valve command
follows from comparing these boundary laws.

The positivity argument is not a grid-midpoint inference. At u=2, incoming
R=1 and area=1/2. The quadratic at q=1/2 equals -1/8 for every h, so the
positive root exceeds 1/2 for every finite h>0. At closure S(4)=2*q(2)-1>0.
Continuity implies positive wave energy. Four local tail covers, with durations
1/2,1/4,1/16 and1/64 transit respectively, provide explicit positive integral
lower bounds. The h=16 grid-only lower bound still equals zero and is preserved;
the separate local certificate strengthens the combined lower bound.

All twenty case peak/energy enclosures are nested across N=8/16/32. This is
observed tightening for this registered library, not a generic solver order or
an accuracy threshold selected after outcomes. Two finest grid-energy lower
bounds equal zero. The local four-transit certificate resolves one; h=16,
gamma=8 remains with a zero lower bound. This neither demonstrates zero energy
nor resolves whether its exact residual is positive. Every broad interval
remains in the [case](area-valve-cases.csv), [mesh](area-valve-meshes.csv) and
[positive-tail](area-valve-positive-tails.csv) tables and
[analysis](area-valve-analysis.json).

## Numerical evidence and physical limits

The [first capture](../../../../successors/area-valve-line-v1/results/study.json)
retains all 20 cases, 60 mesh slots and 4,480 complete finest time cells. Integer
discriminant square roots enclose every nonlinear corner root on a 2^-40 lattice.
Pressure/flow monotonicity and reflected-characteristic convexity cover whole
cells, including the possible interior minimum. Node witnesses give peak lower
bounds and complete cell covers give upper bounds through one postclosure
period. No fine-grid midpoint is promoted to an exact peak.
At the instantaneous-closure wavefronts, time cells are half-open with right
limits assigned to the following cell; isolated endpoints add no integral
energy. The full periodic cover and node witnesses retain those right limits.

The [independent audit](../../../../successors/area-valve-line-v1/results/audit.json)
imports neither primary model nor study. Integer bisection independently
reconstructs 26,994 nonzero-area root brackets using 1,129,477 exact bisections,
and 15,857 boundary covers. Forty separate Decimal90 node paths meet the frozen
1e-70 quadratic residual gate and their exact characteristic enclosures.
Sixty continuous line-energy/boundary-work balances contain initial energy one;
closed-valve energy enclosures repeat unchanged after two and four transits.
Both implementations share the written equations and extrema logic; no formal
proof assistant or independent physical model is claimed.

Thirty authored development controls per Python3.11/3.12 runtime and four
complete byte-exact phase replays pass. Twelve specific complete-report
corruptions and eighteen FND payload/path/schema corruptions are refused;
six new FND artifacts validate. Native checks preserve seventeen unit controls
per runtime, all 1,296 main-v2 runs and five probes, analytic oscillator/full-grid
convergence checks and 207,360 independent interval balances. Sixteen old FND
envelopes and three tamper refusals pass. The observer improvement remains
undemonstrated; the earlier compressed-byte Python3.12 refusal and its separate
payload diagnostic remain unchanged. Native byte reproduction uses Python3.14.7.
The [owner receipt](area-valve-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-19/area-valve-verification.json)
bind these checks and source/presentation preservation.

[NASA TM X-53206, pages 8–9 and17](https://ntrs.nasa.gov/api/citations/19650009673/downloads/19650009673.pdf)
provides context for pressure/area boundary coupling and the limits of steady
effective-area assumptions. No historical curve,fluid property,geometry,valve
coefficient or experimental observation is imported. The present law is a much
simpler locally derived benchmark.

Storage Guard fails at start (11.8 GiB free versus34.0 GiB required). No
installations,archived source extractions,source-tree copies or fresh gitless
network-denied export/install proof is created. Archived pilot/main-v1 replay
and fresh export remain pending,distinct from unchanged old bytes or current
main-v2 numerical replay. New evidence is bounded and all computations offline.

Next, independently identify compatible transit,impedance,head,effective-area
and valve dynamics before coupling the old tank/consumer forcing. Friction,
reverse flow,cavitation,wall dynamics,thermal/phase response and parameter
uncertainty remain absent. No physical pressure,delivery,readiness,hardware,
cryogenic property or operating authority is established. Recovered laptop
data is unmerged and the broader research goal remains active.
