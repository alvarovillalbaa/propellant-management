# Positive flow friction changes the infinite-time pressure conclusion

Version `ae08/damped-tail/1.0.0`, 2026-11-22. The portfolio goal remains
active. This study retains all 850 old closure fields: 800 have positive
energy and 50 are exactly zero. There is no new physical observation or
independent confirmation cohort.

The [derivation](../../../../successors/damped-tail-v1/reference.md) stipulates
those accepted lossless closure states as initial conditions at elapsed t=0,
then adds one common constant flow-drag rate kappa:

    p_t=-Z Q_x,       Q_t=-p_x/Z-kappa Q,
    p(0,t)=0,         Q(end,t)=0.

This is a matched-state postclosure comparison. The state that a frictional
closing command would produce is not computed or assumed equal without this
explicit stipulation. Pressure, time, energy and rate remain normalized;
no Pa, seconds, calibrated friction or thermodynamic absolute pressure follows.

A bounded primitive virial and Young's inequality give

    E(t)<=3 exp(-rho*t)E0,
    rho=2/3 * min_kappa [kappa/(2+kappa^2 D)].

The minimum over a positive rate interval occurs at an endpoint. Applying
the same estimate to the damped generator state and using the reservoir
pressure trace gives the whole-space pressure envelope

    sup_x|p(x,t)|^2 <= B exp(-rho*t),
    B=12J [max_kappa G0(kappa)+kappa_max^2 E0],
    G0(kappa)=F0+kappa*C0+kappa^2*Eq0,       J=1.

All geometry, energy, gradient and signed pressure/flow cross integrals are
reconstructed from the complete original field bodies. No sampled pressure
history supplies these upper bounds. Acoustic dissipation is not a model of
propellant heating or recovered thermal energy.

All four old caps, 0, 0.001, 0.01 and 0.1, remain. Each rate card has
3,400 state/cap roles:

| Normalized kappa interval | Exactly zero state | No identically zero future pressure tail | Positive-cap settling certified | Lossless all-time cap | Lossless recurrent positive-cap violation | Unresolved |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 200 | 800 | 0 | 1272 | 734 | 394 |
| [0.01, 0.1] | 200 | 800 | 2400 | 0 | 0 | 0 |
| [0.1, 1] | 200 | 800 | 2400 | 0 | 0 | 0 |
| [1, 10] | 200 | 800 | 2400 | 0 | 0 | 0 |

For each strictly positive rate family, every positive cap has a uniform
sufficient future horizon for every nonzero source state. The 734 positive-cap
recurrence roles of the lossless model therefore have 2,202 corresponding
settling certificates across the three positive-rate cards. These are different
dynamics with matched initial states; no earlier lossless result is corrected
or reclassified. Parameter-card boundaries overlap and are not independent trials.

A nonzero state cannot have an identically zero pressure tail, even with drag:
zero pressure on a future interval forces Q_x=0 and the closed-valve trace
forces Q=0; injectivity of the bounded-perturbation wave group excludes finite
extinction. This does not give a positive-cap recurrence window under friction.
The 50 zero states remain zero in every family.

For a positive cap c, the least integer n>=0 with B*2^-n<c^2 supplies the
sufficient horizon t=n/rho. Since exp(-n)<=2^-n, every later position/time
stays strictly below the cap. These are conservative sufficient horizons,
not actual minimum settling times or first/last violations. The table gives
the largest sufficient horizon over the 800 nonzero source fields, rounded
upward to six decimals. Every group's smallest sufficient horizon is zero.

| Normalized kappa interval | Cap | Maximum sufficient normalized horizon |
| --- | --- | --- |
| [0.01, 0.1] | 0.001 | 5700.224123 |
| [0.01, 0.1] | 0.01 | 3900.102654 |
| [0.01, 0.1] | 0.1 | 1800.070776 |
| [0.1, 1] | 0.001 | 601.579290 |
| [0.1, 1] | 0.01 | 391.026539 |
| [0.1, 1] | 0.1 | 180.707756 |
| [1, 10] | 0.001 | 290.302332 |
| [1, 10] | 0.01 | 205.630818 |
| [1, 10] | 0.1 | 133.055236 |

The first source-ordered positive-cap recurrence example is state w0006 at
cap 0.001. In the [0.01,0.1] rate family, n=15 gives a sufficient elapsed
time enclosed by [4500.089668,4500.089669]. This posthoc illustration uses
normalized time only. The exact rational B, rho and inequalities remain in
the analysis. No true trajectory or physical waiting recommendation is inferred.

There is no positive uniform decay rate as kappa tends to zero. Eventual
settling for each positive constant rate does not justify a common horizon
for a family including the lossless boundary. All 4,250 continuous geometry
boxes and their 17,000 old cap outcomes retain their lossless scope; this
point-geometry study supplies no damped whole-box robustness or command-time cap.

Both complete Python 3.11.16/3.12.14 study/audit replays match canonical bytes.
Thirty-two controls per runtime include exact field normalization, mixed-boundary
traces, virial signs, under/critical/overdamped oscillator checks and a family
touching zero rate. Independent Boole/Simpson integration reopens all 850
compressed/canonical field hashes, checks 18,186 spatial cells and directly
integrates 4,250 generator norms over five distinct rate endpoints/90,930 cells.
The cross integral is checked by integration by parts; a separate doubling/
binary search proves every least sufficient dyadic step. Source, Fraction and
written PDE/Lyapunov theory remain shared; no formal proof assistant or
independent physical review is asserted.

Twenty-nine corrupted complete records are refused against one recomputed
secondary reconstruction, transparently reused across mutations. Eight derived
FND artifacts pass 24 hash/producer/unit refusals and three source-graph/
evidence-class refusals. Three CSV tables retain 17,850 rows and 192,100 cells.
Seven native checks retain 17 tests per runtime, 1,296 main-v2 runs, 207,360
independent Decimal intervals, 216 convergence cases, 16 FND records and the
negative observer result. Old source fields, protocols, failures and first
outcomes remain unchanged.

The [primary friction paragraph](https://gs.elaba.lt/object/elaba:168716912/168716912.pdf),
section 2, equations (2)–(6), provides context only. No physical wall-shear
coefficient, memory kernel, turbulence, cavitation, viscoelastic wall response,
valve/material qualification, native admission or operating authority follows.
Physical transfer still requires compatible geometry, pressure/time metrology,
identified dynamic friction and an actual closing-process state.

Storage Guard fails without exception. New evidence is capped at 24 MiB;
original bodies are reused in place. No environment, dependency, worktree,
database, source-tree copy, empirical acquisition, hardware, publication or
recovered-laptop merge. Source export/fresh installation and archived pilot/
main-v1 replay remain storage-gated.

Canonical [study](../../../../successors/damped-tail-v1/results/study.json),
[audit](../../../../successors/damped-tail-v1/results/audit.json),
[analysis](damped-tail-analysis.json), [owner receipt](damped-tail-verification.json)
and [workspace receipt](../../../../../docs/results/2026/11-22/damped-tail-verification.json).
