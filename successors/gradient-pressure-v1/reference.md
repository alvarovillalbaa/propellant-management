# Finite ramps permit an all-time pressure bound after closure

The [parent reference](../series-energy-v1/reference.md) defines the same
normalized linear acoustic system, section geometry and source limitations.
Its total-flow energy E is constant after closure. An integral L2 norm alone
does not control local pressure: a continuous triangular pressure supported on
the final length 1/n, rising to sqrt(n), has E=1/6 for unit impedance and Q=0,
yet its peak grows without bound. Its derivative energy grows as n²/2.

For each strictly positive linear ramp duration gamma, the finite-time wave
histories are continuous piecewise affine. The original pressure and flow
belong to piecewise H1 with matching interface traces. After closure their
weak time derivatives satisfy the same homogeneous linear acoustic equations.
These derivatives can jump along characteristics. The parent's characteristic
energy jump identity still applies: matching impedance jump relations cancel
the quadratic energy flux on the moving wavefront. Interface derivative traces
match almost everywhere, reservoir p_t=0 and valve Q_t=0. Applying that identity
to the derivative state gives, for all later times,

```text
F = 1/2 sum integral [p_t²/Z + Z Q_t²] dr
  = 1/2 sum integral [p_r²/Z + Z Q_r²] dr = constant.
```

Finite propagation and the finite-energy homogeneous evolution preserve the
H1 state for each finite later time. No H2 smoothness or continuous derivative
trace at the corner of the closing ramp is assumed. Conservation is a written
linear-model argument; equality at four retained times independently checks
the serialized implementation but does not itself establish an all-time theorem.

Concatenate the two travel coordinates. Pressure is continuous at the interface
and vanishes at the reservoir. Weighted Cauchy gives at every position x

```text
|p(x)|² <= (integral_0^x Z dr)(integral_0^x p_r²/Z dr) <= 2 J F,
J = sum Zi ti = 1.
```

Alternatively p(x)²=2 integral_0^x p p_r dr, including the cancelling interface
terms. With Zmax=max(Z1,Z2), weighted Cauchy yields

```text
|p(x)|² <= 2 sqrt[(integral p²/Z)(integral Z p_r²)]
         <= 4 Zmax sqrt(E F),
|p(x)|⁴ <= 16 Zmax² E F.
```

These inequalities hold for all t>=gamma. The smaller root gives an upper
bound on the entire postclosure space-time pressure supremum. Neither bound
is claimed sharp. Exact rational powers decide cap equality; the reported
64bit dyadic root brackets only present an irrational bound. They are not
physical parameter or measurement uncertainty. E=F=0 implies identically zero
postclosure pressure; this reuses the parent's uniform gamma4 cancellation.

For gamma=0 the wavefront jumps have distributional spatial gradients.
Ordinary cell slopes can vanish even when pressure is nonzero. Substituting
those slopes into F would falsely give an upper bound of zero. Every such
case therefore remains outside this H1 proof, even when a particular snapshot
looks continuous. It retains its finite-time lower evidence.

For every case, the maximum endpoint magnitude over complete affine cells
at the four times is an exact spatial essential supremum at those times,
and a lower bound on the all-time essential supremum. A strict cap violation
also stores a point strictly inside a spatial cell, avoiding ambiguities in
isolated jump values. Source/reversed and series/uniform orders are certified
only if one lower bound exceeds the other case's upper bound; overlap remains
unresolved. No extrapolation of finite-horizon peak order is assumed.

All pressure, time, impedance and derivative energies here are normalized.
This does not supply measured fluid parameters, valve dynamics, a dimensional
surge, physical cavitation/reverse-flow qualification, a tank/consumer contract
or an operating limit. Positive-ramp postclosure bounds also say nothing about
the maximum during closure. Sources and theory remain shared with the parent;
separate arithmetic is not an independent physical validation or proof assistant.
