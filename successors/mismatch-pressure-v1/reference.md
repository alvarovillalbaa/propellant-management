# Exact spatial evaluation norms for mismatch pressure after closure

Date: 2026-11-21.

Retain the [lossless two-section model](../wave-mismatch-v1/reference.md),
the [derivative-energy theorem](../gradient-pressure-v1/reference.md), and
the [Green evaluation identity](../green-pressure-v1/reference.md).
All 850 source closure fields are continuous piecewise polynomials of degree
at most two, with reservoir pressure zero and valve total flow zero. Matching
traces at the junction put these states in the generator's piecewise H1
domain. Weak derivatives may jump along characteristics; H2 smoothness and
initial compatibility of their endpoint traces are not assumed.

After closure, the homogeneous wave group preserves both

```
E = (1/2) sum integral(p^2/Z + Z Q^2) dx,
F = (1/2) sum integral(p_x^2/Z + Z Q_x^2) dx.
```

This reuses the earlier written conservation argument. Reading one closure
field checks its H1 admission and invariant values; it does not numerically
replay infinitely many future reflections. Energy E alone permits arbitrarily
large pressure peaks at fixed E; F supplies the necessary spatial regularity.
The earlier two bounds remain available:

```
sup_(x,t after closure) |p|^2 <= 2 J F,
sup_(x,t after closure) |p|^4 <= 16 Zmax^2 E F,
J = Z1*t1+Z2*t2 = 1 in the source field normalization.
```

For k>0 and s=1/k^2, the evaluation kernel of
H_s[u]=sum integral(u^2+s*u_x^2)/Z with reservoir trace u(0)=0 gives

```
|p(x,t)|^2 <= 2(E+s F) G_s(x,x).
```

The general reproducing-kernel context is
[Ilyin and Zelik 2013, section 2.3, Lemma 2.1](https://arxiv.org/html/1303.0957v1#S2.SS3).
Its abstract and HTML subsection were inspected for this extension; no physical
parameter or new empirical body is imported. The particular two-section
maximization below is derived here. The free endpoint condition of the
evaluation kernel is a variational norm condition, not a new valve law.

## The spatial maximum needs no mesh cover

Let a=t1,b=t2,r=Z1/Z2, ci=cosh(k ti), si=sinh(k ti), and
W=(c1*c2+r*s1*s2)/(k Z1)>0. The preceding Green construction gives
G=L H/W. In section 1, x in[0,a], put y=k(2x-a), A=r*s2 and B=c2.
Then

```
2 L H = B*s1 + A*c1 + B*sinh(y) - A*cosh(y),
(L H)'/k = B*cosh(y) - A*sinh(y).
```

The derivative is positive at x=0. If its endpoint value
D=B*c1-A*s1 is nonnegative, it stays nonnegative throughout the section:
when A<=B it is positive everywhere; when A>B it has exactly one possible
zero y=atanh(B/A)>0, after which it is negative. Thus the section maximum
is s1*c2 in the endpoint branch. If D<0 the unique interior maximum is

```
M1 = (B*s1 + A*c1 - sqrt(A^2-B^2))/2.
```

The branch condition itself implies A>B, positive radicand, and an interior
critical point. Interval arithmetic must separate D's sign; an unseparated
branch is a refusal, not an assumed endpoint maximum.

In section 2, y=k(2x-b) and

```
2 L H = s1*c2 + (c1/r)*s2 + s1*cosh(y) + (c1/r)*sinh(y).
```

Its derivative is k[s1*sinh(y)+(c1/r)*cosh(y)]. If c1/r>=s1 it is
positive; otherwise its only possible zero is a minimum. Its maximum is
therefore at an endpoint. The valve value Mv=s1*c2+(c1/r)*s2 is strictly
larger than the junction value. Consequently the exact spatial norm is

```
max_x G_s(x,x) = max(M1,Mv)/W,
M1=s1*c2 in the endpoint branch.
```

This is the exact maximum of a spatial evaluation norm, not the pressure
maximum of the wave trajectory. The primary bounds this algebraic expression
with positive hyperbolic series, integer root certificates and outward rounding.
The audit uses reduced exponential series, reciprocal negative exponentials,
reservoir value/flux variables h0=c1*c2+r*s1*s2 and h1=s1*c2+r*c1*s2.
In the interior branch it independently evaluates the stable form
M1=h0^2/[2(h1+sqrt(h1^2-h0^2))]. The Lorentz identity
h1^2-h0^2=A^2-B^2 proves equivalence.

Each geometry retains the nine fixed kappa=k*(a+b) values from 1/16 to16.
The minimum of their Green certificates and the two invariant bounds is a
valid all-time pressure upper. It need not be the continuous-k optimum or the
sharp trajectory supremum. Exact fourth powers decide all authored caps;
root displays enclose numerical values rather than physical uncertainty.

## Complete fields, averaging and applicability

Polynomial integration reconstructs E and F from every complete spatial
partition. An independent quadratic interpolation with exact Boole energy
and Simpson derivative-energy quadrature checks all cells and trace conditions.
Endpoint and quadratic-vertex values give the exact spatial closure pressure
maximum, which is only a lower witness for the all-time supremum.

TRIANGLE is BOX averaged over an extra uniform delay of length2. After the
longer command closes, this is a positive average of postclosure BOX states
under the same actual wave group. The derivative generator commutes with
this average. E and F both decrease strictly for a nonzero BOX residual:
equality in norm contraction would require its state or derivative state to
be stationary throughout the averaging interval; the homogeneous reservoir/
valve system has no nonzero stationary state. With common kernel constants,
all candidate pressure uppers decrease strictly, as does their finite minimum.
Pointwise time averaging also proves the actual postclosure space-time
pressure supremum cannot increase. Strict decrease of that actual supremum
is not established. Duration increases from4to6 nominal transits.

The 850 source point geometries are authored, not a calibrated uncertainty
sample. Their pressure certificates do not cover the 4,250 continuous error
boxes, whose old energy results remain. All fields choose actual inertance1,
initial flow1 and nominal transit1 as normalization references. Pressure unit
is actual inertance times initial flow divided by nominal total transit;
changing geometry normalization does not identify dimensional pressure.

No bound during the closing command, sharp positive pressure peak, physical
geometry, valve response, source authentication, dimensional surge, friction,
cavitation, phase/wall effects, native consumer admission or operating authority
is established. Frozen source solvers, protocols, failures and first outcomes
remain unchanged. Numerical agreement and shared written theory are not a
formal proof assistant, independent human review or physical validation.
