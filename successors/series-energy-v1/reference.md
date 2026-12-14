# A spatial energy balance needs the total-flow state

Keep the [parent acoustic model and source boundaries](../series-transient-v1/reference.md).
The older [uniform-line energy derivation](../acoustic-line-v1/reference.md)
uses energy divided by the initial energy. Here energy is divided by Jv Q0²,
so the initial value is 1/2; multiplication by two converts to that convention.
The same normalized source cards, authored reversals and closure ramps remain.
No physical density, Jv, Q0 or dimensional pressure/energy scale is supplied.

Let r in section i be the local travel coordinate, of length ti. The equations
are p_t+Zi Q_r=0 and Zi Q_t+p_r=0, with initial p=0,Q=1. Q is total normalized
volumetric flow. The reservoir fixes perturbation pressure p=0; the valve fixes
Q=1−g(t). Its g is the inherited step or unit linear closure ramp. There is no
convective base-flow term, friction, compliant wall, phase change or valve-area
law. The quadratic energy below belongs to this linear PDE, not a complete
thermodynamic energy budget for a physical installation.

## Two interface histories and all interior fields

At the interface let a,b be incoming right/left pressure waves and c,d outgoing
left/right waves. Continuity gives p=2(Z2 a+Z1 b)/(Z1+Z2), c=p−a,d=p−b.
The reservoir returns a(t)=−c(t−2t1). The valve returns
b(t)=d(t−2t2)+Z2 g(t−t2). With R=(Z1−Z2)/(Z1+Z2), E_i the delay by 2ti,
and denominator D=1−R(E1+E2)+E1E2, elimination gives

```text
c = (1+R) Z2 delay(t2) g / D,
d = Z2 (R−E1) delay(t2) g / D.
```

The primary expands this causal denominator; the auditor solves a separate
time-ordered junction queue. Both retain every interface arrival up to the
horizon, including events whose next valve arrival falls outside it. Those
events can already change interior fields, so the older valve-visible cutoff
is unsuitable for this spatial question.

For section 1, 0≤r≤t1, the right/left waves are
u1=−c(t−t1−r), v1=c(t−t1+r). For section 2, 0≤r≤t2, they are
u2=d(t−r), v2=d(t−2t2+r)+Z2 g(t−t2+r). In both sections
p=u+v and Q=1+(u−v)/Zi. Every active history is a finite sum of delayed
steps/ramps. Spatial breakpoints follow all onsets and ramp ends; p and Q are
affine on every open cell. One-sided endpoints and exact square integrals
therefore give complete spatial integrals, without quadrature. Isolated
wavefront or boundary-point values contribute no extra integrated energy.

## Continuous energy and work

Multiply the PDEs by p/Zi and Q. On each smooth piece,

```text
partial_t[ p²/(2Zi) + Zi Q²/2 ] + partial_r(p Q) = 0.
E(t) = 1/2 sum_i integral_0^ti [p²/Zi + Zi Q²] dr.
```

The same identity holds across traveling linear characteristics: their pressure
and flow jumps have the matching impedance relation. Interface pressure and
flow are continuous, so its two energy fluxes cancel. The local scattering
identity a²/Z1+b²/Z2=c²/Z1+d²/Z2 independently checks the quadratic part.
At the reservoir the flux is zero. Thus

```text
dE/dt = −p_valve(t) [1−g(t)],
Wout(t) = integral_0^t p_valve(s) [1−g(s)] ds,
E(t)+Wout(t)=E(0)=1/2.
```

This is a continuous model theorem, not an inference from six snapshot times.
The recorded snapshots independently check full spatial moments against the
exact boundary-work integral. Primary moments use midpoint squares plus slope
terms; the auditor integrates affine endpoint squares. Boundary work is a
quadratic polynomial on each parent pressure/time cell; separate exact Simpson
integration gives the same result. Local PDE identities are checked on every
retained spatial cell, including exact temporal derivatives in the audit.

After closure Q_valve=0 and reservoir p=0 for all later time, so E is constant
forever in this lossless model. Instantaneous closure does no finite-time work
and retains E=1/2 for every section order. A linear-ramp solution is the average
of time-shifted instantaneous-stop states (using the initial state before each
step). Every such state has squared weighted norm 2E=1. Convexity of that norm
gives 0≤E≤1/2 for every time. This integral-energy bound gives no all-time local
pressure maximum without additional spatial regularity/bandwidth information.
The parent finite-horizon peak labels therefore stay unchanged.

## Why perturbation energy has another work balance

Put deltaQ=Q−1 and define Wpert=1/2 Σ∫[p²/Zi+Zi deltaQ²]dr and
M=Σ∫Zi deltaQ dr. Exact expansion yields E=1/2+M+Wpert.
Wpert has boundary derivative p_valve*g, since the imposed perturbation flow is
−g. Substituting Wpert for E while retaining total-flow valve work invents an
energy mismatch. At the uniform instantaneous-stop state t=2, for example,
the interior has p=0,Q=−1: E=1/2, M=−2 and Wpert=2. Negative flow is permitted
by this ideal mathematical model; this is not a physically qualified flow state.

The registered matrix retains all 80 series cases and five uniform references,
with initial, half-closure, closure and +1/+2/+4-transit snapshots. Coincident
times for instantaneous closure remain separate labelled views, not independent
observations. Compressed full-field payloads bind every cell/history individually.
The source parameters, acoustic theory and Fraction implementation are shared;
separate reconstruction is not a formal proof checker or physical validation.
Dimensional surge, measured valve response, cavitation/reverse-flow limits,
wall/thermal/phase dynamics and native tank/consumer admission remain open.
