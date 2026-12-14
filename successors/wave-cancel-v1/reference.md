# Finite waves, nonreopening closures and whole-line pressure

Use the [parent model and source limits](../series-energy-v1/reference.md).
Travel lengths a,b are positive with a+b=T=1; impedances are positive and
Z1*a+Z2*b=1. The quadratic initial energy is 1/2 in the inherited normalization.
Pressure is a perturbation divided by Jv*Q0/T; no dimensional scale is supplied.

## A finite delay factor cancels the waves

Let r=Z1/Z2, R=(r-1)/(r+1), K=Z2/[2(1-R)], and Ej delay by 2*tj.
The old interface equations have denominator D=1-R(E1+E2)+E1E2.
For any base cumulative density B, prescribe the closing fraction

    g = W*B,    W=D/[2(1-R)].

W has delays 0,2a,2b,2 and weights (1+r)/4,(1-r)/4,(1-r)/4,(1+r)/4.
Its weights sum to one, but may be signed. Exact substitution gives finite
leftgoing/rightgoing interface waves

    C=(Z1/2)*delay(b)B,
    Dwave=K*[R*delay(b)-delay(b+2a)]B.

The independent queue does not use that quotient. It starts from shaped boundary
events, propagates pressure/flow scattering, and must empty. Its resulting finite
dictionaries are then checked against all-time junction recurrences, including
all delays beyond the last nonzero event. This proves a finite kernel identity;
queue samples or a finite observation horizon alone would not prove cancellation.

With local coordinate x, the complete fields are

    p1=Z1/2*[B(t-T+x)-B(t-T-x)],
    Q1=1-1/2*[B(t-T+x)+B(t-T-x)],
    u2=K*[R*B(t-b-x)-B(t-2a-b-x)],
    v2=K*[B(t-b+x)-R*B(t-2a-b+x)],
    p2=u2+v2,    Q2=1+(u2-v2)/Z2.

Every field delay lies in [0,2]. Once the base cumulative equals one beyond its
support, p=0,Q=0 everywhere after support(B')+2, for every later time. This is a
rest-to-rest result of the prescribed-flow model, not a measured cancellation.

## Closing-rate positivity is separate from signed delay weights

For BOX, B' is uniform on [0,L], L=2. The resulting rate is a sum of rectangular
pulses. Complete interval checks retain any reopening. Its prefix sums show
nonreopening exactly when r<=3; negative internal weights alone do not refute it.

For TRIANGLE, B' is symmetric triangular on [0,2L], height 1/L. Define
J(t)=sum_j Wj*(t-dj)_+. It is piecewise linear, nonnegative, and J(t)=t-T for
t>=2T. For r>1 this follows by checking its four knots; for r<=1 all weights
are nonnegative. The shaped rate is

    [J(t)-2J(t-L)+J(t-2L)]/L^2.

By symmetry it suffices to check t<=L+T. Up to L it equals J(t)/L^2. With
t=L+u, 0<=u<=T, its numerator is L+u-T-2J(u). Checking the knots gives

    max_[0,2T] [T-u+2J(u)] = T+max(0,r-1)*min(a,b).

Thus the registered L=max(2T,T+max(0,r-1)*min(a,b)) makes the entire rate
nonnegative. Unit mass then gives valve flow from one to zero without reopening.
All bounds concern the mathematical closing window; the rate is zero outside it.

## A continuous pressure maximum, without a space/time grid

Pressure is convolution of B' with a nonnegative even kernel centered at T.
In section 1 the kernel has mass m0=Z1*x and first absolute moment
m1=Z1*x^2/2. In section 2 it is

    K*[1_{|u|<=a+x}+R*sign(a-x)*1_{|u|<=|a-x|}],
    m0=Z1*a+Z2*x,
    m1=K*[(a+x)^2+R*(a-x)*abs(a-x)].

The inner interval is nested inside the outer interval and |R|<1, so this
kernel is nonnegative. Its support half-width is at most T. With BOX, L>=2T
allows the entire kernel to lie inside the constant density interval: the
pointwise time maximum is m0/L, attained at t=L/2+T.

For TRIANGLE, write the displacement from the base center as delta. For
|delta| up to the kernel half-width, L>=2T removes clipping and the convolution
equals m0/L-integral(k(u)*abs(delta-u))/L^2. That absolute-value integral is
convex and even, hence minimized at zero. Beyond the half-width every density
argument has the same sign and the response decreases outward. Therefore the
time maximum is m0/L-m1/L^2 at t=L+T.

Both pointwise maxima increase along section 1. In section 2, m0'=Z2 and
m1'/Z2 is increasing, with maximum T+(r-1)*min(a,b), bounded by the chosen L.
Thus the TRIANGLE radial derivative is nonnegative too. Interface values agree.
The whole-line all-time maximum is consequently attained at the valve. BOX
gives exactly 1/2. TRIANGLE gives 1/L-m1(valve)/L^2, at most 1/2.
This proves each shape's peak; it does not optimize over all possible closures.

The independent audit derives radial partitions from affine delay crossings,
checks positive/even kernel levels, reconstructs their exact mass/moment
polynomials, and checks radial derivatives on complete intervals. Actual valve
polynomials supply the attaining witness. Point samples alone are not used as
global bounds. The written theorem, exact Fraction library and acoustic model
are shared; no formal proof checker is claimed.

## Complete energy accounting

The same PDE gives E'= -p_valve*Q_valve, with zero reservoir work and cancelling
interface fluxes. The primary integrates exact degree<=4 polynomial products;
the auditor uses exact five-node Boole quadrature on complete cells. Spatial
PDE identities, all-time boundary identities, source/canonical/container hashes,
all snapshot fields and work balances are checked. Closure work equals 1/2 and
all postclosure fields vanish. Normalized quadratic energy is not physical
Joules, and this construction supplies no robustness or physical qualification.
