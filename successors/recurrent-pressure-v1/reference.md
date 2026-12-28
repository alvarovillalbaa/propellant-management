# Recurrent pressure from the residual energy of a lossless line

The [accepted field model](../mismatch-pressure-v1/reference.md) supplies positive
piecewise-constant impedance Z, reservoir trace p(0)=0, closed-valve trace Q(L)=0
and continuous p,Q at the junction. After nominal closure, its homogeneous
group preserves E=(1/2) integral(p^2/Z+Z Q^2). The 850 accepted fields are
piecewise H1 states of that generator. No new trajectory is assumed or computed.

General wave-energy integration by parts is illustrated in
[Simon, Lectures on PDE, lecture 1, pages 6–7](https://math.stanford.edu/~lms/lecs-on-pde.pdf).
The indexed/extracted energy passage was inspected as mathematical context;
its unweighted Dirichlet example is not this mixed two-section model. The
specialized primitive/virial inequality below is derived here and imports no
physical parameter or experimental evidence.

## A bounded virial for the weighted mixed boundary problem

Define w(x,t)=integral_0^x Z(s)Q(s,t) ds. The source equations give
w_x=ZQ and w_t=-p: the integration constant vanishes because p(0)=0.
In particular w(0)=0 and w_x(L)/Z(L)=Q(L)=0. At the interface, w and
w_x/Z=Q are continuous. Put

```text
P(t) = integral p^2/Z,     K(t) = integral Z Q^2,     P+K = 2E,
A(x) = integral_0^x Z(s) ds,
H = integral_0^L 1/Z(x) dx,     D = integral_0^L A(x)/Z(x) dx.
```

Weighted Cauchy gives |w(x)|^2 <= A(x) K and hence integral w^2/Z <= D K.
The virial V=integral w w_t/Z=-integral w p/Z obeys

```text
V' = integral w_t^2/Z + integral w (w_x/Z)_x
   = P-K = 2(P-E),
|V| <= sqrt(D K P) <= E sqrt(D).
```

The endpoint term wQ vanishes at both boundaries and cancels across the
interface. These identities first hold for smooth generator states. Finite
spectral approximations, or the integrated weak identity, pass them to the
source generator domain: the wave group preserves energy/graph norms, the
primitive is bounded into weighted H1, and V is continuous in the state norm.
No pointwise compatibility of second derivatives is required. Pressure/flow
trace admission is checked independently from each original spatial partition.

## Every future window, rather than one registered closure point

For any s after closure and any window length T>0,

```text
(1/T) integral_s^(s+T) P(t) dt
  = E + (V(s+T)-V(s))/(2T)
 >= E (1-sqrt(D)/T).
```

Since P(t)<=H sup_x|p(x,t)|^2, the space-time supremum on that window has
squared lower max(0,E/H*(1-sqrt(D)/T)). The starting phase is unrestricted.
For two sections of lengths a,b and ratio r=Z1/Z2,

```text
H = a/Z1+b/Z2,     D = a^2/2 + r*a*b + b^2/2.
```

At T=N sqrt(D), the lower is rational: E/H*(1-1/N), N>=1. Three registered
N values give complete finite-window bounds. Letting N grow proves that E/H
is a necessary squared-pressure supremum lower for every future tail. This
does not identify a sharp supremum or a time at which the asymptotic lower is
attained. No periodicity, mode independence or statistical equipartition is
needed. Nonzero energy cannot remain forever as a quiet flow-only state in
this ideal boundary problem.

For a nonnegative cap c, if E/H>c^2, choose the smallest integer N>=2 with
E(N-1)>H c^2 N. Then every postclosure window of length N sqrt(D) must
contain a position/time with |p|>c; otherwise its pressure integral could
not exceed H c^2 T. The primary floor formula and the audit's doubling/binary
search independently check strictness and the preceding integer. This is a
sufficient horizon from a conservative inequality, not the actual first or
minimum physical violation time. At E/H=c^2 no strict refutation is inferred.
For E=0, the accepted energy norm and unitary group imply an identically zero
state, as already retained in the parent.

## Geometry boxes and smoothing

A registered actual geometry inside a continuous error box is a valid
existential counterexample to an all-geometry/all-time cap. It is not evidence
that every geometry fails. We retain old universal pressure uppers and old
closure-point refutations, then test this new lower only on previously
unresolved cap roles. All registered memberships are reconstructed, and a
lower contradicting any accepted upper is a failure. A null incremental result
must remain a null result, even though recurrent timing is a stronger question.

At matched BOX/TRIANGLE geometries, H and D agree and the accepted smoothing
contraction reduces E. The new energy lower therefore decreases, strictly
when the source energy reduction is strict. This concerns the lower certificate;
it does not prove strict reduction of the actual pressure supremum. BOX and
TRIANGLE still have different nominal durations, four and six transits.

## Applicability

All quantities use actual J=1, initial flow=1 and nominal total transit=1.
Pressure is the normalized perturbation and |p| its magnitude, not absolute
thermodynamic pressure. No calibrated Pa, Joules or physical clock follows.
The theorem requires the source lossless line. Adding physical damping or
friction can remove persistent oscillation and invalidates this energy-constant
recurrence argument. No command-time bound, physical valve/material evidence,
native/consumer admission, hardware or operating authority is supplied.

The audit independently reads all retained fields, integrates energy by exact
Boole and gradient energy by Simpson, checks traces, and rebuilds every row.
Source bytes, Fraction and the written theorem are shared; it is not a formal
proof assistant or independent empirical validation. All prior protocols,
point states, failed attempts and energy/pressure outcomes remain unchanged.
