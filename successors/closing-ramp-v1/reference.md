# Closing-ramp mass, thermal state and service

The [parent](../guarded-feed-v1/reference.md) owns the water-like equations,
source geometry, fixed initial slosh frequency and ideal prefix guard. Its
exactly same command time is now followed by `q(s)=q0*(1-s/tau)` until tau,
then zero. The inherited prefix state is an interval, not a new measurement.
Heat, ambient, acceleration and demand remain piecewise held on the existing
source boundaries. The model does not infer how pressure determines valve flow.

## A ramp segment

For local positive `q(t)=q_start-r*t`, with `0<=t<=q_start/r`, mass is

```
m(t) = m0 - q_start*t + r*t^2/2
T'   = [H-UA*(T-Ta)]/(cp*m(t)).
```

Outflow enthalpy remains `q*cp*T`; no extra thermal source arises merely from
changing q. Let `J(t)=integral(1/m(s),s=0..t)`. For positive
`D=2*m0*r-q_start^2`, completing the square and subtracting arctangents gives

```
J(t) = 2/sqrt(D) * atan(t*sqrt(D)/(2*m0-q_start*t)).
T(t) = T0 + H*J(t)/cp                         (UA=0)
T(t) = T0 + [H-UA*(T0-Ta)]/UA * (1-exp(-UA*J(t)/cp))  (UA>0).
```

The new short-ramp arithmetic domain requires positive D, at most 5% local
mass removal and atan argument at most 1/4. These numerical restrictions do not
replace the unchanged physical-model inventory limit of 2% from initial mass.
The primary uses directed Decimal80 elementary operations and a degree97
alternating atan polynomial with the next absolute term as remainder. The
inherited Decimal sqrt/exp correctness assumptions remain trusted. A zero-flow
segment uses the unchanged parent constant-mass thermal solution.

An independent rational check writes `x(s)=(q_start*s-r*s^2/2)/m0`. Since
0<=x(s)<=x(t)<=1/20, integrate `sum(x(s)^n,n=0..32)/m0` exactly. Its remaining
positive tail is bounded by `t/m0*x(t)^33/(1-x(t))`. Polynomial binomial
integration uses exact fractions and does not call atan, sqrt or primary
temperature code. Overlap of narrow intervals checks numerical agreement at
two points per ramp segment; it is not a proof of the entire implementation.

Temperature is monotone towards its fixed segment equilibrium for each initial
temperature. Endpoint hulls therefore cover a whole cell. Affine flow and
quadratic mass are monotone on a closing segment. Combined with the inherited
analytic slosh boxes, they enclose actual-flow pressure `p-R*q(t)^2`, wetting,
temperature and all original domain predicates. Each fixed constraint cell is
checked continuously. Point witnesses require q>0 for consumer failures;
domain checks continue at zero flow. Including the closing endpoint in strict
wetting covers can conservatively yield INDETERMINATE at an equality there.

## Independent accounting and known horizon

On each energy cell, integrate affine q exactly and multiply by a monotone
temperature hull to enclose `Hout=integral(q*cp*T)`. Separately sum
`Qnet=integral(H-UA*(T-Ta))` with those hulls. Report the residual interval
`Qnet-Hout-cp*(m1*T1-m0*T0)`, requiring zero containment and the frozen width.
This uses separate heat/enthalpy quadrature, not an outflow inferred by forcing
the balance to close. A separate RK4 implementation integrates mass, temperature,
displacement, velocity, heat and enthalpy at 128/256 subdivisions.

Service credit is `integral(min(q,current demand))`. For decreasing q, split at
`clamp((q_start-demand)/r,0,duration)` and integrate the two affine pieces.
Outflow beyond requested service stays in a distinct ledger. End mass equals
initial mass minus inherited prefix outflow minus new ramp outflow exactly.

The last known source time bounds the computation. If closure ends later,
report positive final q and incomplete closure; do not invent later forcing.
No-active-closure cases and instantaneous responses inherit original source
scalars with explicit hashes rather than relabeling them as new calculations.
If a domain exit is witnessed, later mathematical states cannot be called an
admitted fluid trajectory. Supply stays indeterminate on non-PASS domain even
when a service deficit or a counterfactual consumer violation is known.

The audit reconstructs full rows with the shared kernel, independently checks
rational mass/service and reciprocal-mass integrals, and runs the distinct
RK4 controls. Shared slosh derivation, interval arithmetic and source assumptions
limit independence. No full formal checker or physical valve, observer, sensor,
fluid-inertia, cavitation or actuator-delay calibration is supplied.

