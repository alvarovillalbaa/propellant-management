# Conditional energy bounds for fixed nominal commands

Use travel coordinate x within each section and the same lossless linear PDE
as the parent: p_t + Z Q_x = 0 and Z Q_t + p_x = 0. Pressure and total flow
are continuous at the junction. The reservoir has p=0; after command closure
the valve has Q=0. Initial Q=1,p=0 and inertance J=Z1*t1+Z2*t2 give E0=J/2.
The physical state norm squared is integral(p²/Z+Z Q²) dx=2E.

The actual homogeneous-boundary propagator U(t) is an isometry in that norm:
boundary power vanishes, and pressure/flow continuity cancels junction power.
For a closing density k of unit mass, Duhamel superposition expresses the
closed state as a weighted time integral of U(t-s)v, where v is the
instantaneous-stop state and ||v||=sqrt(J). Compare the fixed nominal density
k0 with the cancelling density k1 calculated for actual geometry. After both
commands finish, the k1 state is zero by the parent's characteristic-factor
identity. It follows from the norm triangle inequality that

    Eres/E0 <= ||k0-k1||_1².

The comparison density k1 may be signed; it is an algebraic reference rather
than an issued command. The accepted nominal k0 is nonnegative of unit mass,
so the separate contraction bound Eres/E0<=1 also holds. Time horizons of
k0 and k1 may differ: the energy of k0 is already constant after its own
closure, so comparison at the later of their endpoints gives the same Eres.

Write actual total transit T=1+dT, section fraction theta=theta0+dtheta and
impedance ratio r=r0(1+dr). The box radii eT,etheta,er are independent bounds
on these errors; etheta is an absolute fraction, not relative percent.
All T,theta,1-theta,r remain strictly positive. Actual delays are
0,2Ttheta,2T(1-theta),2T; weights are (1+r)/4,(1-r)/4,(1-r)/4,(1+r)/4.
Changing the weights has total L1 cost at most r0*er. Nominal weights times
the shifted-base L1 distances bound the remaining cost:

    da = theta0*eT + etheta*(1+eT)
    db = (1-theta0)*eT + etheta*(1+eT)
    D = r0*er + |1-r0|/4*(S(2da)+S(2db)) + (1+r0)/4*S(2eT)
    Eres/E0 <= min(1,D²).

The final delay depends on total transit alone. Using da+db there would lose
the section correlation. For a BOX density uniform on [0,L], S(d)=2min(1,d/L).
For a TRIANGLE density formed by convolving two such uniforms,
S(d)=2d/L-d²/(2L²) for 0<=d<=2L and 2 thereafter. These are exact translation
distances, though the resulting three-parameter energy bound is conservative.
The auditor integrates absolute piecewise linear density differences with
all zero crossings rather than calling these closed formulas.

Each registered point lower bound belongs only to boxes containing its exact
signed errors. An upper within budget certifies the entire box. A point above
budget refutes the universal budget. Every other role remains UNRESOLVED.
The largest registered point is not a sharp maximum over a continuous box.

For each inherited pair, L=2 and the delay weights coincide. TRIANGLE equals
BOX convolved with uniform[0,L]. Its postclosure state is the average over
that interval of the BOX state under the same actual U. Jensen's inequality
gives Etriangle<=Ebox. Equality for a nonzero BOX state would require U(s)v
constant throughout an interval. A stationary state must have constant p,Q
through the line, hence p=Q=0 at the two boundaries; no nonzero stationary
state exists. Thus reduction is strict whenever Ebox>0. Duration rises from
4 to 6 nominal transits. This is neither a same-duration comparison nor a
physical valve performance claim.

Uniform impedance r0=1 removes section-split dependence; a split-only box has
D=0. Swapping t1,t2 also leaves the characteristic factor unchanged at fixed
T,r. These algebraic aliases are unit controls, not metrology validation.
A common positive multiplier of both actual impedances scales E and E0
equally. The fraction is invariant, while dimensional pressure and Joules
remain unspecified. Positive postclosure E disproves extinction for all later
time in this model; it supplies no pointwise all-time pressure upper bound.

Primary fields use the frozen transfer-lattice histories, convolved with fixed
nominal delays, and coefficient-event polynomial sweeps. Every closure p,Q
cell and interface history is carried. The separate auditor uses a causal
scattering priority queue, prefix power moments, interior interpolation and
exact five-node Boole integration. It reconstructs temporal derivatives,
checks both PDE identities, all boundary/interface coefficients through
closure, every spatial energy and every valve-work interval. The complete
time polynomial/work tape is hashed as newline-delimited canonical JSON
cells with start,end,p,Q,work_before,work_increment; its count and hash must
agree. This is numerical and written mathematical evidence, not a formal
proof checker or empirical validation.
