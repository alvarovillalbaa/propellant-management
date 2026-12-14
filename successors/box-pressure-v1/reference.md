# Pressure robustness from derivative-density mismatch

Date: 2026-11-21. This is a local derivation for the same positive,lossless
two-section wave model and unchanged nominal closing commands. All earlier
source states and outcomes are exposed. No novelty or physical validation claim.

## BV smoothing of the homogeneous wave group

The state norm is ||y||²=integral(p²/Z+ZQ²)=2E. The homogeneous reservoir/closed-
valve generator A(p,Q)=(-ZQ_x,-p_x/Z) is skew-adjoint in that weighted space,
with p(0)=0,Q(end)=0 and continuous p,Q at the interface. Hence its group U(t)
is unitary and ||Ay||²=integral(p_x²/Z+ZQ_x²)=2F on its piecewise H1domain.
The initial instantaneous-stop state v has p=0,Q=1 in the energy space and
||v||²=J. It need not itself satisfy the generator's boundary traces.

For compact piecewise-constant or piecewise-linear f,extended by zero outside
its support,put Y(t)=integral f(s)U(t-s)v ds. The integral is in D(A),with

    A Y(t) = integral U(t-s)v Df(ds).

The sign follows by integrating -d_s U(t-s);the distributional derivative
includes endpoint atoms. One justification starts with finite step densities:
the semigroup integral belongs to D(A),and A integral_a^b U(r)v dr equals
U(b)v-U(a)v. Approximate each continuous affine piece by steps. Their state
integrals converge in norm,and their generator expressions converge to the
Riemann-Stieltjes integral against Df,using uniform continuity of U(r)v on
compact intervals. Closedness of A gives the identity. Thus

    ||A Y|| <= sqrt(J) ||Df||_TV.

This argument avoids assuming v is H1or overlooking the jumps of a BOX base.
Generator-domain integration and closedness context was read in
[Lu,lemmas7.1.2–7.1.3](https://zhiqinluuci.github.io/Math_240BC/Semi_group_and_generator.html).
The specialized BV argument above is supplied locally,not asserted as a
physical valve theorem or formal proof-assistant result.

## Compare the unchanged and actual cancelling densities

Let k0be the fixed nominal density and k1the algebraic cancelling density
for actual geometry,using the same BOX or TRIANGLE base and L=2. The parent
characteristic identity makes its final state zero after k1ends. k1may be
signed;it is not a candidate physical command. Compare at the later endpoint.
The k0state is already homogeneous after its own closure,so E,Fare unchanged
by waiting to that time. The BV identity implies

    F/E0 <= min(V0²,D1²), V0=||Dk0||_TV,
    D1 >= ||D(k0-k1)||_TV, E0=J/2.

V0is computed exactly from every nominal density's full partition,including
both exterior zero values. Source nonnegative/unit-mass admission is checked.
The ordinary-energy upper e=min(1,D0²) is retained from the earlier L1density
mismatch theorem,then independently reconstructed in this audit.

For a BOX base b=1/L on(0,L),Db=(delta0-deltaL)/L. Its derivative translation
distance is exactly0at zero shift and4/Lfor every nonzero shift,including the
coincident middle atom at shift L. It must not be treated as an ordinary zero
derivative a.e. For triangular b=uniform_L*uniform_L,b'=+1/L² on(0,L),-1/L²
on(L,2L),and zero elsewhere. Its exact derivative L1translation distance is

    S1(d)=4min(d,L)/L², d>=0.

Integrating the three signed-step overlap regions proves this expression.
The audit integrates all shifted break intervals rather than calling it.
Both bases have ||Db||_TV=2/L. All these translation distances are monotone
in |shift|;the BOX distance jumps at zero rather than tending to zero.

Use source theta0,r0and independent radii eT,eTheta,er. The inherited delays
have upper deviations2da,2db,2eT,where

    da=theta0 eT+eTheta(1+eT),
    db=(1-theta0)eT+eTheta(1+eT).

Total-transit delay keeps its correlation;da+db is not substituted. Coefficient
variation contributes r0 er*(2/L). Nominal absolute weights give

    D1=r0 er*2/L + |1-r0|/4 [S1(2da)+S1(2db)]
                      +(1+r0)/4 S1(2eT).

Therefore TRIANGLE's derivative mismatch tends to zero continuously as these
geometric radii vanish,while the BOX derivative-measure bound can jump. This
is a distinction between these particular sufficient bounds,not proof of a
discontinuous physical pressure peak or superiority at equal command duration.

## Uniform geometry and spatial pressure

At actual J=1,T>0,0<theta<1,r>0,

    Z2=1/[T(r theta+1-theta)], Z1=r Z2.

For r>=1,Zmax=Z1increases with r and decreases with theta;for r<=1,Zmax=Z2
decreases with r and increases with theta. Both decrease with T. These branch
derivatives show the exact box maximum lies at one of eight corners. The audit
uses the two monotone branches and separately checks the carried maximizing
corner. There is no geometry mesh or vertex-sample assumption about pressure.

The inherited pointwise invariant inequalities follow from p(0)=0and weighted
Cauchy-Schwarz:

    |p|² <= 2JF,
    |p|⁴ <= 16 Zmax² E F.

The second uses p²(x)=2integral_0^x p p_x,unweighted Cauchy-Schwarz,and
integral p²<=2Zmax E,integral p_x²<=2Zmax F. Reopened
[Ilyin/Zelik,section2.3](https://arxiv.org/html/1303.0957v1#S2.SS3) supplies
general evaluation-norm context;no new Green optimization is used here.
With E0=1/2,e=E/E0upper and v=F/E0upper,the new all-position,all-postclosure
certificate is simply

    pressure^4 <= min(v²,4Zmax² e v).

All terms are rational. Cap decisions compare fourth powers without rounded
root decisions. Existing exact closure pressures at registered points only
provide lower witnesses inside containing boxes. If neither upper nor lower
decides the universal cap,the role stays UNRESOLVED.

## Smoothing,quantifiers and limits

For the same geometry,TRIANGLE is BOX convolved with an extra positive uniform
delay. This contracts E,Fand actual postclosure space-time supremum. No strict
actual supremum decrease is asserted. New analytic uppers are compared on all
2125matched continuous-box pairs separately from that theorem. Duration rises
from4to6nominal transit units. No command,geometry card or old outcome is tuned.

The 4250boxes are authored stress sets,not calibrated physical uncertainty.
ActualJ=1,initialflow=1,nominaltransit=1remain normalization choices. Pressure
reference is actual inertance times initial flow divided by nominal total
transit;no Pa,tank/valve/material qualification,native consumer admission or
operating authority follows. This covers times after command closure only.
Friction,cavitation,phase/wall effects,sharp positive peaks and physical
metrology remain outside the theorem. All oldfields and first outcomes stay.
