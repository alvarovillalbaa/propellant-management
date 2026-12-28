# From lossless recurrence to a damped pressure tail

The [parent](../recurrent-pressure-v1/reference.md) supplies a positive
two-section impedance Z, reservoir trace p(0)=0, closed-valve trace Q(L)=0,
and continuous p,Q across the junction. The same 850 accepted lossless closure
fields are now stipulated as initial states at elapsed time t=0. Add a common
constant normalized flow-friction rate kappa>=0:

    p_t=-Z Q_x,       Q_t=-p_x/Z-kappa Q.

This is a matched-state postclosure comparison. It does not compute the state
that a frictional valve-closing process would produce. Piecewise-H1 admission
and boundary/interface traces are checked from every original field body.

[Urbanowicz et al. (2023)](https://gs.elaba.lt/object/elaba:168716912/168716912.pdf),
section 2, printed page 4, equations (2)–(6), provides primary context for
continuity, momentum and quasi-steady versus memory-dependent wall friction.
That paragraph and adjacent source definitions were inspected as extracted
PDF text. No coefficient, waveform, physical time, geometry or experimental
outcome is imported. The simple normalized scalar drag below is authored;
it does not reproduce the paper's full wall-shear model.

## Energy and a bounded virial

Write P=integral p^2/Z, K=integral Z Q^2, E=(P+K)/2. Let
w(x)=integral_0^x ZQ and V=-integral w*p/Z. With the source
D=integral_0^L [integral_0^x Z]/Z, weighted Cauchy gives |V|<=sqrt(D)E.
The mixed endpoint terms vanish and interface terms cancel. Hence

    E'=-kappa K,       w_t=-p-kappa w,
    V'=P-K-kappa V.

For positive kappa set delta=kappa/(2+kappa^2 D) and L=E-delta V.
Since delta*sqrt(D)<1/2, E/2<=L<=3E/2. Young's inequality gives

    L'=-delta P-(kappa-delta)K+delta*kappa V
       <=-delta P/2-kappa K/2
       <=-delta E <=-(2delta/3)L.
    E(t)<=3 exp(-rho*t)E(0),      rho=2delta/3.

This is deliberately conservative. Delta increases then decreases with
kappa, so its minimum on a closed positive rate interval is the smaller
endpoint value. The resulting rho_min applies to every constant rate in that
interval. There is no positive rate bound uniformly down to kappa=0.

The lossless generator is skew-adjoint in the source weighted state space.
The added flow-drag projection is bounded there. The bounded perturbation
theorem therefore gives a C0 group with the same generator domain; forward
energy is contractive and finite-time states remain injective. The energy
estimate extends from smooth states by density. This also permits applying
the same decay estimate to A_kappa*x for every admitted initial generator
state, even if its derivative state does not have boundary traces initially.
No second-derivative compatibility is silently required.

## Generator energy and a spatial pressure envelope

At closure define F0=.5 integral(p_x^2/Z+Z Q_x^2),
C0=integral p_x Q and Eq0=.5 integral ZQ^2. Then

    G0(kappa)=.5 ||A_kappa*x0||^2
             =F0+kappa C0+kappa^2 Eq0.

This nonnegative convex quadratic has its maximum at a rate endpoint.
The primary expands the polynomial exactly. The audit instead integrates
.5[Z Q_x^2+(p_x+kappa Z Q)^2/Z] by Boole's rule at all five distinct
registered endpoints, and obtains C0 through -integral p Q_x. The source
boundary/interface product pQ cancels in that integration by parts.

With J=integral Z=1, reservoir pressure zero gives

    sup_x |p|^2 <= J integral p_x^2/Z
                =J integral Z(Q_t+kappa Q)^2
                <=4J(G+kappa^2 E)
                <=B exp(-rho_min*t),
    B=12J[G0_max+kappa_max^2 E0].

This controls every position and every future time. It is not a sampled
trajectory upper or a sharp peak. Pressure is the normalized perturbation,
not absolute thermodynamic pressure or a calibrated Pa reading.

## Exact sufficient horizons

For positive cap c choose the least integer n>=0 with B*2^-n<c^2.
Because exp(-n)<=2^-n, every t>=n/rho_min has |p(x,t)|<c everywhere.
Bit-length arithmetic and an independent doubling/binary search verify the
same integer and its predecessor using rationals only. The integer is least
for this sufficient dyadic-envelope rule; the time is not an actual minimum
settling time, first/last pressure violation or a calibrated physical duration.

A nonzero state cannot have an identically zero pressure tail. If p is zero
through a future interval, its equation forces Q_x=0, and Q(L)=0 forces Q=0.
Group injectivity then contradicts the nonzero initial state. This establishes
arbitrarily late nonzero pressure, without a positive-cap recurrence lower or
a uniform finite recurrence window under friction. Exact zero states remain zero.

The kappa=0 card retains parent all-time uppers and constant-energy recurrence
obstructions. Every old lossless point, continuous box, first outcome and
negative result remains unchanged. Adding arbitrarily small positive friction
changes the infinite-time question, but the sufficient decay rate tends to
zero as friction tends to zero. Limits in time and friction do not supply a
uniform settling claim across the lossless boundary.

No wall-shear calibration, memory kernel, turbulence, cavitation, viscoelastic
pipe wall, damped command, physical valve qualification, native admission or
operating authority follows. Source bytes, Fraction and the written PDE/energy
argument remain shared; no formal proof assistant or independent physical review.
