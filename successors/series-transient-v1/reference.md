# Finite echoes with matched transit and inertance

Last updated: 2026-11-19

The parent [reference](../series-resonance-v1/reference.md) identifies the source:
Lewandowski and Adamkowski, [Applied Sciences14(16),7173](https://doi.org/10.3390/app14167173),
Tables1–3. That study concerns two different-diameter water pipes. Four method1
cards are source-conditional estimates and four method2 cards reuse a measured
period to infer wave speeds. This successor reuses their nominal transit and
impedance ratios in place; it acquires no new data, refits no parameters and
claims no empirical prediction test. Source transcription review and original
publisher-body authentication remain unresolved. Reversed ordering and all
prescribed closure ramps are authored contrasts, not source experiments.

For theoretical context, wave reflection/transmission at pipe junctions is
treated in Wood and Chao, [1971](https://doi.org/10.1061/TPEJAN.0000170), and the
primary [hydroacoustic thesis](https://www.hdynamics.ch/Profile/Publications/pdf/EPFL_TH3751.pdf),
Section3.3, discusses pressure/flow reflections and the need to superpose all
waves. Only indexed primary excerpts were inspected for those two references;
no new full-body source capture or source-specific validation follows. All
equations used here are derived below from the stated linear model.

## Local scattering and normalization

Let `ti=Li/ai` and `Zi=rho*ai/Ai` for common constant density and volumetric
flow. Then total transit `T=t1+t2` and flow inertance
`Jv=Z1*t1+Z2*t2=rho*(L1/A1+L2/A2)`. Divide time by `T`, impedance by `Jv/T`
and pressure perturbation by `Jv*Q0/T`. The normalized quantities satisfy
`t1+t2=1` and `Z1*t1+Z2*t2=1`. The uniform comparator has `T=Jv=Z=1`.
Swapping both sections preserves these two quantities and base-flow kinetic
energy `Jv*Q0^2/2`, but changes the downstream local impedance. Density cancels
in the source ratio; no dimensional fluid property is supplied here.

Consider rightward pressure wave `a` from section1 and leftward wave `b` from
section2 arriving at the interface, with outgoing leftward `c` and rightward
`d`. Pressure and flow continuity give

```
a+c=b+d=p
(a-c)/Z1=(d-b)/Z2
p=2*(Z2*a+Z1*b)/(Z1+Z2).
```

Write `R=(Z1-Z2)/(Z1+Z2)`. Then `c=-R*a+(1+R)*b` and
`d=(1-R)*a+R*b`. Direct substitution gives the local scattering identity
`a^2/Z1+b^2/Z2=c^2/Z1+d^2/Z2`. The independent event queue checks all three
identities at every nontrivial scheduled junction event. This local flux
identity is not a full spatial-energy integral of the evolving base flow.

The reservoir reflects pressure with sign−1. At the downstream valve, write
the prescribed perturbation flow as `-g(t)`, where `g` is a unit step for
instantaneous closure or a unit linear ramp of duration `gamma`. Incoming wave
`A` and outgoing wave `B` satisfy `B=A+Z2*g`, so valve pressure is `2*A+Z2*g`.
Only pressure perturbations are considered; no absolute pressure, negative-flow
restriction or vapor-pressure criterion is present.

## Two-delay transfer and complete cells

For delay operators `E1` and `E2` of durations `2*t1` and `2*t2`, elimination
of the traveling waves yields

```
p/Z2 = (1-R*E1+R*E2-E1*E2)/(1-R*E1-R*E2+E1*E2) * g.
```

The primary algorithm expands the causal denominator on a finite nonnegative
integer lattice. If `h[n,m]` is the coefficient at delay `2*n*t1+2*m*t2`,

```
h[n,m]=R*h[n-1,m]+R*h[n,m-1]-h[n-1,m-1]+N[n,m]
N[0,0]=1,N[1,0]=-R,N[0,1]=R,N[1,1]=-1.
```

Negative indices are zero. Only delays within the registered horizon are
needed; all later terms are causally inactive. Coincident delays are summed
exactly before zero coefficients are removed. Each term multiplies a shifted
step/ramp. Breakpoints are its onset and ramp end, plus the window endpoints.
Pressure is affine on every open cell. Thus extrema over the finite closed
window follow the full set of cell one-sided endpoints and the final right
value, including jumps at the window edge. A witness records its side; no
single-valued pressure is invented at a discontinuity.

For `R=0`, interface echoes cancel and only total-transit returns remain:
`p/Z2=g(t)-2*g(t-2T)+2*g(t-4T)-...`. For unequal impedance the initial step
plateau is `Z2`; the first valve return at `2*t2` adds `2*R*Z2` before the
next return. Matching `Jv` and `T` leaves this local impedance information
undetermined. These authored ideal identities motivate the complete matrix;
their physical applicability is a separate question.

The independent implementation launches a `Z2` step change from the valve,
propagates junction/reservoir/valve events without the transfer denominator,
and integrates its step response over `[t-gamma,t]` for finite closure. It
rebuilds every impulse and affine cell, extremum and comparison. Both programs
use exact rationals and the same acoustic equations; replay verifies software
accounting, not apparatus truth or experimentally calibrated uncertainty.

The finite horizon is `gamma+4T`. A stepped line need not be4T-periodic;
no later-time peak bound is claimed. Friction, convective effects, nonlinear
valves, gas, reverse-flow limits, cavitation, wall dynamics, thermal/phase
response and hardware ratings remain outside this model. No old nonlinear
area-valve, tank, consumer or operational authority is requalified.
