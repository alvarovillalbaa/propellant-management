# Closing area is a different acoustic boundary from closing flow

The [prescribed-flow study](../acoustic-line-v1/reference.md) gives exact
lossless-line responses but does not close the pressure-dependent valve boundary.
This successor couples that same linear acoustic line to a newly declared
forward orifice with a linear **effective-area** ramp. It does not reconstruct
the old tank forcing, identify physical pipe properties or qualify a consumer.

Use the same dimensionless time u=t/T, line position x, mass flow q and
pressure perturbation pi=delta_p/(Z_m q0). The line equations remain
pi_u+q_x=0 and q_u+pi_x=0. Initially pi=0,q=1. At the reservoir pi=0.
Let R=pi+q enter the valve and S=pi-q leave it. Reservoir reflection gives

```
R(u) = -S(u-2),       S(u)=-1 for u<0.
```

Let h=initial valve pressure drop/(Z_m q0)>0, with constant downstream
pressure and constant reservoir baseline. A quasi-steady effective-area law,
normalized at its initial state, is

```
q = a(u)*sqrt(1+pi/h),       a(u)=max(1-u/gamma,0).
```

There is no dimensional pressure or identified valve coefficient in the inputs.
The positive forward branch requires R+h>=0 when a>0. Substituting pi=R-q gives

```
h*q² + a²*q - a²*(h+R) = 0,
q = (sqrt(a⁴+4*h*a²*(h+R))-a²)/(2*h).
```

The quadratic is increasing on q>=0 and has one nonnegative root in this domain.
A fully closed valve uses q=0,pi=R,S=R without applying the open-orifice law.
An unproved incoming head during any open-cell interval is retained as a domain
refusal. It is not clipped, labeled cavitation, or extended with invented reverse
flow. The linear line and nonlinear quasi-steady boundary form an authored
mathematical hybrid; no physical small-perturbation validity is inferred.

## Whole-cell bounds rather than sampled extrema

All interval endpoints are outward multiples of 2^-40. Writing H=h*2^40,
A=a*2^40,Ri=R*2^40 and K=q*2^40 gives the integer polynomial

```
F(K)=H*K²+A²*K-A²*(H+Ri).
```

The primary integer discriminant square root brackets its root by neighboring
integers. The independent integer bisection uses F signs rather than the
discriminant. Exact roots have zero width; otherwise width is one lattice unit.
Outward rounding is propagated, not interpreted as a statistical uncertainty.

For fixed h, q increases with R and a. Pressure pi=R-q increases with R and
decreases with a. The reflected characteristic S=R-2q decreases with a and is
convex in R. In particular

```
q_R = a²/(2*h*q+a²),
S_R = (2*h*q-a²)/(2*h*q+a²),
R_at_minimum_S = 3*a²/(4*h)-h,
minimum_S     = -h-a²/(4*h).
```

The a=0 branch is S=R. For an incoming interval and an area interval, corner
roots bound q and pi. The maximum S uses the R endpoints at minimum area;
the minimum uses maximum area and either an endpoint or the interior critical
point. Including that interior point matters: endpoint-only bounds can be wrong.
The incoming interval for each time cell is the negative of its cell two
transits earlier. Thus these are complete continuous covers by method of steps,
not time-sample interpolation assumptions or a generic numerical PDE order.

The valve peak is reported as an enclosure. Certified node values give a lower
bound on the true supremum, and all covered time cells give an upper bound.
After closure S(u+2)=-S(u), so a complete four-transit postclosure period covers
all later valve-pressure extrema. No midpoint is promoted to an exact peak.
All three meshes and any unproved cells remain in the outcome.

## Line energy and the four-transit cancellation control

The characteristic field gives the same line-energy identity as the predecessor:

```
E(u) = 1/2 * integral(u-2,u) S(v)² dv,
E'(u) = (S(u)²-R(u)²)/2 = -2*pi(u)*q(u),
E(u) + 2*integral(0,u) pi(v)*q(v) dv = 1.
```

Squares of complete S intervals enclose the first integral; products of
independently bounded pi and q enclose boundary work. Their sum must contain
one. These intervals retain enclosure dependency and need not be narrow.
Closed-valve energy is constant. The ledger is perturbation/kinetic wave energy,
not a complete absolute-pressure pump/valve/tank thermal-energy account.

Prescribed **linear flow** at gamma=4 leaves exactly zero line energy in the
old study. For prescribed **linear area**, at u=2 the incoming characteristic
is still R=1 and a=1/2. The quadratic at q=1/2 equals -1/8, independently of
h. Hence q(2)>1/2 for every finite h>0. At u=4 the valve is shut and

```
S(4) = -S(2) = 2*q(2)-1 > 0.
```

The finite-duration solution is continuous; a nonzero endpoint implies a
nonzero neighborhood and positive integral energy. The code additionally
halves a final tail interval until its complete S enclosure is positive,
or retains unresolved after 24 halvings. If its duration is delta and lower
characteristic is L>0, E(4)>=delta*L²/2>0 is an explicit certificate. This
comparison does not rely on a coarse energy midpoint or on tuning h.
As h grows, pressure dependence weakens, but no finite registered h is the
prescribed-flow limit. No optimal valve command is claimed.

## Context and physical limits

[Ponder, NASA TM X-53206 (1965), printed pages 8–9](https://ntrs.nasa.gov/api/citations/19650009673/downloads/19650009673.pdf)
couples valve pressure-drop/area behavior to incoming characteristics in a more
general vibrating-valve system. Printed page 17 discusses a discrepancy between
steady-area assumptions and transient behavior. This supports separating
effective area from prescribed flow or actuator angle; no historical geometry,
coefficient,curve,measurement or vibration term is imported. Our simplified
boundary and SI normalization are derived above, not a reproduction of that
report's experiment or nonlinear line.

Calibration of transit,impedance,head,effective area and dynamic valve response
remains absent. Friction,convection,wall dynamics,reverse flow,cavitation,thermal
and phase response,uncertainty and the old tank/consumer coupling remain open.
Numerical enclosures concern these written equations only. They establish no
safe pressure,delivery,readiness,hardware procedure or operating authority.
