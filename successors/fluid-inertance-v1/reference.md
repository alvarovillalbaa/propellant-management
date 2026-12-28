# Column momentum, closure coordinate and evidence scope

The primary context is Neville Hogan's MIT note
[Hydraulic Ram](https://ocw.mit.edu/courses/2-141-modeling-and-simulation-of-dynamic-systems-fall-2006/815006fb290589611069f8240ea823dd_hydraulic_ram.pdf),
1994, pages 2–3, equations 5.71–5.76. It models a uniform, incompressible moving
column using pipe geometry and kinetic energy. The source supplies a primitive
model, not identification of this repository's line or experimental validation.
No data, fitted coefficient, hardware geometry or curve is imported.

## Mass-flow variables

For volumetric flow Q, pressure inertance is rho L/A. With mass flow q=rho Q,
write J=L/A, in m^-1. The added equation and stored energy are

```
J dq/dt = H - R q² - K(q/u)²
E_k = J q²/(2 rho)
dE_k/dt = H q/rho - R q³/rho - K q³/(rho u²).
```

The source's linear effective-area opening is u=1-(t-t_command)/tau. R and K
remain its positive quadratic loss coefficients; fixed downstream pressure is
the same consumer boundary. Valve-inlet pressure is
`P_back + K(q/u)²`, or `P_back + H - R q² - J dq/dt`. The earlier resistive
quantity `H-Rq²` is retained only as a named diagnostic, not actual inlet pressure.
Dissipation is a separate mechanical ledger outside the tank thermal node;
there is no modeled downstream line/valve heating or pneumatic-source accounting.

The new authored card is r=tau_I/tau, with tau_I=J q0/H0. Therefore
`J=r tau H0/q0`. Same initial flow does not mean the same stored resource:
positive J adds `E_k0=Jq0²/(2rho)`, which must enter every work balance.
This is a mechanism sensitivity across hypothetical line cards, not a claim
of improved control or free additional delivery.

## Removing the endpoint singularity

Use s=-log(u), z=q/(q0 u), h=H/H0 and coefficients
`kl=R q0²/H0`, `kv=K q0²/H0`. Then

```
dz/ds = z + (h-(kl exp(-2s)+kv) z²)/r
dt/ds = tau exp(-s)
dm/ds = -tau q0 exp(-2s) z.
```

Thermal, credit and work derivatives use the same dt/ds. Source inputs are
split at their original held boundaries. Source primitives are interpreted
as their binary64 real values, authored r/tau as rationals, and derived
coefficient algebra is exact in the certificates. Numerical kernels evaluate
rounded coefficients in binary64. Refinement and reference agreement quantify
numerics; the certificates do not enclose accumulated integration/rounding error.

For a positive terminal head h*, the stable positive endpoint root satisfies
`kv z*²-r z*-h*=0`. Thus q tends to zero but the valve-inlet left-limit pressure
is generally above `P_back+H*`. Define A=kv z*²/h*. Then

```
r/sqrt(kv h*) = (A-1)/sqrt(A).
A <= 1+epsilon  iff  r² <= epsilon² kv h*/(1+epsilon).
```

A small initial ratio r alone is not a uniform quasi-steady pressure criterion
when kv is small. Constant-normalized-head h*=1 budget cards are algebraic
diagnostics, not component ratings or a physical closure-time recommendation.

## Conditional comparison and omitted tail

On each analytic source-motion piece, let D=eta_start-target,
alpha=zeta omega, beta=omega sqrt(1-zeta²). The position-basis derivative gives
the bound

```
|eta(t)-eta_start| <= |v_start| t
    + |alpha v_start+(alpha²+beta²)D| t²/2.
```

It uses exp(-alpha t)<=1 and |sin(beta t)|<=beta t. This bounds the declared
piecewise real-extension basis, not physical slosh uncertainty. From its head
upper bound, a passive-flow barrier bounds q, mass depletion and a positive
head lower bound. A second comparison root bounds z by Z under the normalized
Riccati equation. Positivity prevents reverse-flow clipping in the admitted model.

For a complete closure, numerical integration stops at S=32. A rational
upper bound U on exp(-S) follows from the reciprocal of the positive degree-128
partial series of exp(S). Starting at the reported numerical cutoff state,

```
remaining time <= tau U
remaining outflow <= tau q0 Z U²/2
remaining kinetic <= J q0² Z² U²/(2rho)
remaining head work <= tau Hmax q0 Z U²/(2rho)
remaining line dissipation <= tau R q0³ Z³ U⁴/(4rho)
remaining valve dissipation <= tau K q0³ Z³ U²/(2rho).
```

Numerical cutoff flow and the analytic zero-flow limit are separate fields.
Mass-tail bounds and the terminal source-motion value bound the conditional
head/pressure limit through exact quadratic-root signs. Those local remainder
bounds do not turn the earlier numerical trajectory into a rigorous global
enclosure. Truncated source horizons receive no closure limit and no new forcing.

## What verification establishes

The primary method uses classical RK4 on scaled flow. The separate reference
integrates dimensional q and slosh states directly with the 3/8 RK4 rule and
independently reconstructed parameters. All checkpoints, not just endpoints,
are compared. Decimal80 balances include initial kinetic storage; a separate
rational checker verifies comparison/root/series inequalities. Complete shared
reconstruction is reported separately from these distinct computations.

There is no identified L, A or acoustic wave speed: J identifies only L/A.
Spatially distributed pressure waves, compressibility, cavitation, real valve
actuation, component limits and downstream thermal response remain absent.
Every row retains unresolved acoustic applicability. A calculated large inlet
pressure outside the proxy property card is a mathematical continuation, not
a prediction of a rated device or full physical readiness.
