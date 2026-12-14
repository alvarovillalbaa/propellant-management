# Hydraulic boundary and derivation

NASA's [GUNNS incompressible-flow derivation](https://github.com/nasa/gunns/wiki/Standard_Flow_Equation)
relates mass flow to effective area and the square root of density times
pressure difference. Its discussion also warns that a fixed quadratic loss
law performs poorly in the laminar regime. We use only that incompressible
Bernoulli relation as mathematical context, not GUNNS code, tuning, experiments
or its compressible and momentum derivations. The
[Modelica valve description](https://doc.modelica.org/Modelica%204.0.0/Resources/helpWSM/Modelica/Modelica.Fluid.Valves.ValveIncompressible.html)
provides additional context for incompressible valves and nominal operating
points. No standards compliance or Modelica numerical equivalence is claimed.

Let q be mass outflow in kg/s, rho constant density, R the inherited line
resistance in Pa s²/kg², a the effective opening fraction, and K a positive
full-open valve resistance with the same units. The authored series circuit is

```
H(m,eta) = Pplenum + rho*g*(m/(rho*A) + eta - pickup) - Pback
H = R*q² + K*(q/a)²
q = a*sqrt(max(H,0)/(R*a² + K)),           0 <= a <= 1
a(t) = max(0,1-(t-command)/tau).
```

Pback is fixed to the generic consumer's minimum pressure. It is a new imposed
boundary, not a measured load curve. Reverse flow is excluded by an ideal check
valve assumption. At a=0, q=0 exactly. At the inherited command state, infer
`K=H0/q0²-R`. A nonpositive K cannot match q0 with this finite passive series
valve and is retained as a model-admission refusal. No negative K is clipped.
Only the tiny numerical source boxes are replaced by their exact midpoints,
with a predeclared maximum width; unknown physical state uncertainty is not
collapsed or characterized. The same q0 is recovered at full opening.

For constant positive H and a full closure, integrating q gives

```
Marea = tau*sqrt(H)/(sqrt(R+K)+sqrt(K))
Mlinear = tau*q0/2
Marea/Mlinear = 2/(1+sqrt(K/(R+K))).
```

Thus a linear effective area generally does not give linear flow when a series
line loss is present. The ratio lies between one and two for R>=0,K>0, with
one attained at R=0 and two approached as K tends to zero from above. This exact
constant-head result does not bound trajectories with changing head.

The finite source tails couple mass and temperature through
`m'=-q` and `T'=(heat-UA*(T-Ta))/(cp*m)`. The inherited fixed-frequency damped
oscillator supplies eta and velocity; acceleration, heat, ambient and demand
are held only until their next known boundary. The primary propagates the
oscillator analytically and integrates the remaining states with RK4. A
separately written explicit-midpoint reference integrates the oscillator too.
Both share the written equations, binary64 math library and initial conditions.
They are numerical checks of an authored model, not independent physics.

Separate quadratures record mass, credited service min(q,demand), heat,
outflow enthalpy, head work, line dissipation and valve dissipation. Thermal
balance is `Q-Hout-cp*(m1*T1-m0*T0)`. Head work is split into line and valve
loss using volumetric flow q/rho. These mechanical losses are downstream of the
tank thermal boundary; they are not silently added as tank heat. Regulator
energy, kinetic storage, line inertia, water hammer and valve actuator work
are absent. Mechanical closure is an algebraic circuit accounting identity.

Every tail stops at closure or the known source horizon, whichever comes first.
Positive flow at a truncated horizon stays incomplete. No postclosure states
or full-horizon compliance are computed. Reported minimum margins are sampled
diagnostics, not continuous extrema or PASS certificates. Any sampled domain
exit makes subsequent mathematical states unadmitted. Downstream pressure is
imposed by construction and is not an independent readiness test. Wetting,
temperature, property domains and service remain separate diagnostics.

Effective area is not stem displacement; discharge coefficient, geometry,
backpressure, Reynolds dependence and cavitation are unidentified. A quasi-steady
quadratic model through a rapid closure does not establish a real transient,
especially near zero flow. No safe controller, maintenance or physical limits
follow from a successful numerical check.

