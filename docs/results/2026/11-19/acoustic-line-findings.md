# Inertance alone does not identify acoustic closure response

Version: `ae08/acoustic-line/1.0.0`.

The lumped mass-flow inertance `J=length/area` does not identify acoustic
transit `T=length/wave_speed` or impedance `Z_m=J/T`. A new ideal line benchmark
makes this missing information explicit. It uses constant reservoir perturbation
pressure and a prescribed linear **flow** closure, with full reflected waves.
It does not correct or replace the old pressure-dependent area-closing valve,
tank forcing,consumer verdicts or 128 inertial tails.

The [protocol](../../../../successors/acoustic-line-v1/protocol.json) and
[local freeze](../../../../successors/acoustic-line-v1/freeze.json) precede the
first capture. The [derivation](../../../../successors/acoustic-line-v1/reference.md)
defines normalized position,time,pressure,flow and energy, right-continuous
wavefronts and both boundary conditions. These are nine authored mathematical
cases, with no identified pipe geometry,wave speed or physical observations.

| Closing time / transit | All-time peak absolute perturbation / (Z_m q0) | Line energy after closure / initial energy |
| --- | --- | --- |
| 0 | 1 | 1 |
| 1/4 | 1 | 11/12 |
| 1 | 1 | 2/3 |
| 2 | 1 | 1/3 |
| 3 | 2/3 | 2/27 |
| 4 | 1/2 | 0 |
| 5 | 2/5 | 2/75 |
| 8 | 1/4 | 0 |
| 16 | 1/8 | 0 |

The [case CSV](acoustic-line-cases.csv) retains exact fractions. Complete affine
time cells through one post-closure period, plus the ideal delayed recurrence,
qualify the continuous all-time valve peak for each case. Negative gauge
perturbations are retained. They are not absolute pressure or cavitation claims.
The energy ledger includes initial kinetic energy,stored pressure/flow energy
and boundary work, with exact total balance.

Exact durations of 4,8 and16 transits cancel residual waves in this lossless
model. A duration of5 transits leaves2/75 of the initial energy, despite a lower
peak than the4-transit case. Thus a smaller peak and no residual wave are
different outcomes. Cancellation does not remove the earlier pressure peak and
is not a robust physical closure recommendation.

Three symbolic alternatives keep the same J,initial flow,density and closing
time equal to a reference time. Only transit changes. Pressure below is
normalized by `J*q0/reference_time`, with the same initial kinetic energy in
all three alternatives:

| Transit / reference time | Instantaneous-closure peak | Same linear-closing-time peak | Residual energy fraction |
| --- | --- | --- | --- |
| 1/4 | 4 | 2 | 0 |
| 1 | 1 | 1 | 2/3 |
| 4 | 1/4 | 1/4 | 11/12 |

The instantaneous peaks differ by16x and finite-flow-closure peaks by8x across
this [fixed-inertance witness](acoustic-line-same-inertance.csv). These are
authored dimensionless ratios, not calibrated uncertainty bounds. No physical
wave speed or absolute pressure follows from the earlier J card alone.

The [independent audit](../../../../successors/acoustic-line-v1/results/audit.json)
reconstructs all48 boundary time cells,354 spatial affine cells and201 spatial
snapshots. It uses a delayed characteristic recurrence rather than the primary
reflection sum, and a sliding-window energy integral rather than primary
spatial quadrature. Exact whole-cell polynomial flux identities extend the
energy balance between snapshots. Private Decimal80 verifies201 serialized
balances. A separate characteristic-shift computation checks211,762 scalar
field equalities on27 aligned meshes (8/16/32 cells per case), including the
instantaneous wavefronts. All comparisons are exact at these Courant1nodes;
this is not an arbitrary-grid error or physical validation claim.

The [verification receipt](acoustic-line-verification.json) records24 authored
controls per Python3.11/3.12 runtime,four exact phase replays,12 rejected
complete-report corruptions,FND-01 checks,native main-v2 regression/replay and
preservation of all prior owner and portfolio evidence. The audit imports
neither primary module, but both implementations share the written linear PDE
and boundary assumptions; this is not a formal proof or independent physics.

The original native main-v2 compressed-byte replay refuses Python3.12 output;
recompressing the stored decoded payload changes only gzip header byte9.
The original guard remains unchanged and its refusal is retained. Native
replay and full verification pass in the previously used Python3.14 runtime.
The [separate read-only payload diagnostic](acoustic-line-native-payload-python312.json)
also recomputes all1296runs and five domain/sensor probes in3.12,matching every
uncompressed byte. Only the gzip header OS byte differs (stored255,computed19).
This agrees with the [documented gzip version change](https://docs.python.org/3.14/library/gzip.html#gzip.compress)
and does not turn the original compressed-byte guard into a passing check.
The FND validator uses the existing Python3.12 environment with its installed
dependencies; a first invocation in the dependency-free3.14 runtime is retained
as a separate outer-verification failure. No environment was installed.

[NASA TM X-53206](https://ntrs.nasa.gov/citations/19650009673) provides context
on pipeline pressure transients and characteristics. Its experimental curves,
geometry,properties and vibrating-valve law are not imported. This benchmark
is a simpler lossless linear system with locally derived SI mass-flow scaling.

To couple acoustics to the earlier model, identify a compatible line transit or
compliance and use a pressure-dependent valve boundary, then retain line loss,
baseline pressure, property ranges and consumer semantics. No such coupling,
cavitation model,hardware qualification or continuous consumer-compliance
verdict is established here. Archived-source extraction,source export and fresh
installation remain unexecuted because Storage Guard fails. No operating
authority,physical measurement or new empirical holdout is claimed.
