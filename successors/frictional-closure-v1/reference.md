# Friction active during closing and after it

Retain the [two-section lossless model](../wave-mismatch-v1/reference.md)
and [damped tail theorem](../damped-tail-v1/reference.md). At command start
the declared field is p=0,Q=1. The reservoir has p(0)=0, the prescribed valve
flow is b(t), and pressure/flow remain continuous across the interface.
The accepted commands have b(0)=1,b(T)=0,k=-b'>=0 and integral k=1.
One common constant normalized kappa>=0 is now active during the whole
closure and thereafter. The initial field is not a frictional steady flow;
its preparation and physical pressure gradient are not identified.

In the weighted state Hilbert space, ||x||^2=integral(p^2/Z+ZQ^2), the
homogeneous closed-boundary generator is A_k=A_0-kappa B, where B is the
flow projection, ||B||=1. Its forward propagator S_k is contractive by
energy dissipation; S_0 is isometric. Bounded perturbation preserves the
generator domain. [Engel and Nagel](https://www.math.uni-tuebingen.de/de/forschung/agfa/members/engel-nagel_one-parameter-semigroups.pdf/@@download/file/engel-nagel_one-parameter-semigroups.pdf),
Theorem III.1.3 and Corollary III.1.7, give the bounded-perturbation and
variation-of-parameters results; Lemma II.1.3 gives the integrated-generator
identity. Those portions were inspected. The application below is derived
here, without a claim that the whole book or a physical friction model was
reviewed. No source body is copied locally.

## Boundary lifting gives the actual closing state

Let v=(p0,Q1), so ||v||=sqrt(J)=1 and Bv=v. This lift is not in the
homogeneous generator domain because its valve flow is one. Its interior
lossless differential expression is zero. For y_k=x_k-bv, the boundary
conditions are homogeneous and direct substitution gives

    y_k'=A_k y_k+(k-kappa b)v, y_k(0)=0,
    x_k(T)=integral_0^T S_k(T-s)(k(s)-kappa b(s))v ds.

The last identity uses b(T)=0. It computes a mathematical representation
of the actual frictional closure state from the same initial/command data;
we bound it rather than solve its complete waveform. The former matched-state
study instead stipulated x_k(T)=x_0(T), which is not assumed here.

For the lossless solution at any command time,

    x_0(t)=b(t)v+integral_0^t S_0(t-s)k(s)v ds,
    ||x_0(t)||<=b(t)+integral_0^t k=1.

The same boundary data cancel in the difference equation. Variation of
parameters and contraction give

    ||x_k(T)-x_0(T)||<=kappa*integral_0^T ||B x_0(s)||ds<=kappa T.

Separately the lifted integral gives ||x_k(T)||<=1+kappa I, where
I=integral b=integral s k(s)ds. Thus the upper is the smaller of
||x_0(T)||+kappa T and 1+kappa I; the reverse-triangle lower is
max(0,||x_0(T)||-kappa T). No new state equality or energy-conservation
assumption is imposed during frictional closing.

## Generator bounds without extra boundary compatibility

Write f_k=k-kappa b. The source commands make it piecewise quadratic with
finitely many jumps. The integrated-generator identity, polynomial
integration by parts on each cell, and closedness of A_k show x_k(T) belongs
to D(A_k), with

    A_k x_k(T)=S_k(T)f_k(0+)v-f_k(T-)v
               +integral_(0,T) S_k(T-s)v Df_k(s).

The last integral includes interior jumps. No assertion that v or the
derivative state belongs to the homogeneous domain is needed. Consequently

    ||A_k x_k(T)||<=V(kappa)=TV(f_k extended by zero).

In concrete terms V includes |k(0+)-kappa|, |k(T-)|, every interior |jump k|,
and integral |k'+kappa k| over each smooth cell. V is a norm of an affine
function of kappa, hence convex; its maximum on a closed rate interval is
at an endpoint, even when interior derivative zeros change.

Subtract the same integration-by-parts formula at kappa=0. Since
||S_k(t)-S_0(t)||<=kappa t and integral k=1, one obtains

    ||A_k x_k(T)-A_0 x_0(T)||<=kappa(W+2),
    W=T|k(0+)|+integral_(0,T)(T-s)|Dk|(s).

The two additional units come from the changed initial f endpoint and the
term kappa integral S_k k. Interior density jumps are included in W; the
terminal jump has zero weight. This avoids assuming B preserves D(A_0)
or commuting it with a generator.

For a rate card [a,b], the uniform graph upper is

    min(max(V(a),V(b)), ||A_0 x_0(T)||+b(W+2)).

The minimum is taken after both separate uniform upper bounds are formed.
We do not claim that the maximum of a pointwise minimum lies at an endpoint.
The reverse-triangle graph lower is max(0,||A_0 x_0(T)||-b(W+2)).
Old E0,F0 supply squared reference norms 2E0,2F0 as pinned field-audit
premises. Outward 80-bit root intervals keep these new bounds rigorous.

## Pressure after the actual closure

Let Ebar and Gbar be the resulting upper energies of x_k(T) and A_k x_k(T).
The source decay theorem applies to both states, for all constant rates in
the positive card. Its uniform rho is the smaller endpoint value of
2 kappa/[3(2+kappa^2 D)]. The spatial reservoir-pressure inequality gives

    sup_x |p(T+t)|^2<=B exp(-rho t),
    B=12 J (Gbar+b^2 Ebar), J=1.

All real t>=n/rho meet a positive cap c when n is the least nonnegative
integer with B*2^-n<c^2. Primary bit lengths and secondary doubling/binary
search reconstruct the integer and its predecessor. These are sufficient
normalized horizons after actual closure, not physical or minimal times.

At zero friction the actual process is exactly the old lossless one, so all
3,400 old lossless cap records are retained. At positive friction a strictly
positive state or generator lower proves nonzero closure; source group
injectivity then excludes an identically zero future pressure tail. A zero
lower is only inconclusive. In particular the 50 old exactly cancelled
lossless states are not declared exactly cancelled under positive friction.

## Exact command arithmetic and controls

The primary uses hinge coefficients on all delay/density knots. The secondary
uses exact interior interpolation of the BOX/triangular density. Both verify
unit mass and nonnegative density over whole affine cells. I is a first
density moment in the primary and a Simpson integral of quadratic flow in
the secondary. Weighted variation is reconstructed with jumps. For V the
primary splits quadratic forcing at derivative roots; the secondary integrates
absolute affine derivative areas, including sign crossings. All five distinct
rate endpoints are retained, not sampled as a substitute for convexity.

For the authored uniform BOX command k=1/2 on [0,2], I=1 and W=1.
V(kappa)=1 for 0<=kappa<=1/2 and 2kappa thereafter. This T2 algebraic
control exercises the endpoint kink, not physical valve behavior. A scalar
contractive lifted control checks the variation and perturbation inequalities;
it is not an independent pipeline experiment.

All 850 original canonical/compressed field identities are reopened in place;
their energy/gradient integrals remain accepted premises, not newly repeated
field quadrature. Scalar root caches, Fraction, source I/O, metadata counts
and this argument are shared. No formal or independent human proof review,
dimensional pressure/time, wave peak during closing, damped continuous-box
transfer, fluid/valve qualification or operating authority follows.
