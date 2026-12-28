# Held-tape continuous equations and enclosure derivation

The [source method](../../docs/references/method.md) and pinned source code own
the water-proxy equations, card limits and original controller. The new audit
changes integration and interval assessment only. Let `q` be the nonnegative
flow selected by the original reference controller at a source boundary. All
inputs are held for the source period. Set `m(t)=m0-q*t`, area `A=L*W`, mean
depth `h=m/(rho*A)`, pickup depth `d=h+eta-z_pickup`, and
`p=p_plenum+rho*g*d`. Gravity is exactly 9.80665 m/s2 in this model.

## Slosh

The source freezes `omega^2=g*pi/L*tanh(pi*h_initial/L)` and uses
`eta''+2*zeta*omega*eta'+omega^2*eta=omega^2*target`, with
`target=-L*ax/(2*g)`. Write `alpha=zeta*omega`,
`beta=omega*sqrt(1-zeta^2)` and `a=eta0-target`. Then

```
eta(t) = target + exp(-alpha*t) * [a*cos(beta*t)
                                  +(v0+alpha*a)*sin(beta*t)/beta]
v(t)   = exp(-alpha*t) * [v0*cos(beta*t)
                         -(alpha*v0+omega^2*a)*sin(beta*t)/beta]
```

Initial displacement and velocity are zero. Each analytic interval endpoint
becomes the next interval's enclosed initial state; the original discretized
plant remains separately bound. The damped derivative is zero at
`pi/beta` for constant forcing from rest. Authored defect fixtures use this
identity to put a trough between two passing boundaries. Their thresholds use
the midpoint between that trough and the smaller boundary depth, with the
declared critical-interval mass drift. The linear-domain fixture instead scales
the forcing to bracket the 15% amplitude limit. Selection uses ordinary floats;
it is an authored input construction, not the numerical proof.

## Thermal solution and independent energy integrals

The source energy is `E=m*cp*T`, with
`E'=H-UA*(T-Ta)-q*cp*T`. Combining it with `m'=-q` gives
`T'=[H-UA*(T-Ta)]/(cp*m)`. The sign cannot reverse while the held
inputs and positive inventory apply, so the complete temperature range lies in
the hull of the start and end temperature enclosures.

For `q>0, UA>0`, let `r=UA/(cp*q)`, `s=m1/m0`,
`Teq=Ta+H/UA` and `drive=H-UA*(T0-Ta)`. Then
`T1=T0+drive/UA*(1-exp(r*ln(s)))`. With
`J=m0/(r+1)*(1-exp((r+1)*ln(s)))`, the separately integrated net
heat and outflow enthalpy are

```
Qnet = drive*J/q
Hout = cp*[T0*(m0-m1) + drive/UA*((m0-m1)-J)]
```

For `UA=0, q>0`,
`T1=T0-H/(cp*q)*ln(s)`, `Qnet=H*dt` and
`Hout=cp*T0*(m0-m1)+H/q*((m0-m1)+m1*ln(s))`.
For `q=0, UA>0`, the constant-mass exponential solution is used, with
`Qnet=cp*m0*(T1-T0)` and `Hout=0`. For both zero, heating is linear.
The equilibrium case `drive=0` is evaluated exactly. The audit encloses
`Qnet-Hout-cp*(m1*T1-m0*T0)` around zero with a fixed absolute cap;
it does not tighten that cap after seeing registered cases. The zero-flow
energy identity shares its endpoint expression; distinct analytic fixtures and
independent RK4 integrations supply additional numerical controls.

## Whole-interval predicates

Every cell encloses analytic displacement for its complete closed time interval,
exact affine mass and the monotone thermal range. Repeated appearances of a
variable are conservatively independent in interval arithmetic. Bounds include
full-demand pressure `p-pmin-R*demand^2`, strict wetting `d>0`, consumer
temperature limits, fluid pressure/temperature limits, inventory depletion at
most 2%, and `abs(eta)<=0.15*min(h,Htank-h)`. The minimum-depth interval
uses monotonicity of `min` in both arguments. Actual held-flow pressure is
reported separately from full-request pressure.

A cover passes only if every non-strict margin lower bound is nonnegative and
the wetting lower bound is positive. If it does not pass, no failure follows
from that fact. Exact rational endpoints and midpoints are evaluated; a margin
upper bound below zero (at most zero for strict wetting) is a violation witness.
The first witness for each margin/grid is retained, without a first-crossing
claim. All three grids are evaluated. Across refinements a witness dominates;
otherwise any complete passing cover suffices. Across time every interval must
pass; any witnessed violation is retained. Domain uncertainty or exit makes the
combined result indeterminate. Positive inventory, valid source contracts,
short phase and fixed resource limits are required; no tolerance is widened.

## Arithmetic and trust

Eighty-digit Decimal operations use floor/ceiling rounding. Exact integers,
decimal strings and Fractions enter the boxes; raw floats are refused by the
arithmetic layer. Decimal `exp`, `ln` and `sqrt` are evaluated in a half-even
context and bracketed with adjacent representable values. Python documents
correct rounding for these functions; `Decimal.power` is not used.
See the [Python Decimal documentation](https://docs.python.org/3.12/library/decimal.html).
This relies on the installed Decimal implementation and its documented
semantics. Basic identities, signed products, exact rational inputs and
transcendental controls are tested on two existing runtimes.

Pi uses Machin's `16*atan(1/5)-4*atan(1/239)` with 80-term rational alternating
sums and the signed next-term remainder. The tangent identity is checked
exactly. Sine/cosine use forty Taylor terms with absolute Lagrange tails
`abs(x)^81/81!` and `abs(x)^80/80!`, respectively, for `abs(x)<=2`.
Clipping to [-1,1] uses the analytic trigonometric range. Positive exponential
and monotonic square-root/log operations propagate directed endpoint bounds.
The derivation, implementation and source physical approximations remain
trusted; this is not a separately checked formal proof.

The audit reconstructs the analytic report with the shared interval kernel,
checks exact mass/time/witness predicates, and separately integrates `T,eta,v,
Qnet,Hout` with floating RK4 at two fixed subdivisions. Those equation controls
use separately fixed tolerances and do not certify a time interval or identify
the real fluid. Shared source/card assumptions and a common governing model
limit their independence. No NASA handbook validation or empirical transfer
is claimed; the inherited frequency approximation is conditional here.
