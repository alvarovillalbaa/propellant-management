# Transit, reflection and energy in an ideal line

The [inertance predecessor](../fluid-inertance-v1/reference.md) uses mass flow
`q_mass` and `J=length/area`. It explicitly lacks identified geometry and wave
speed. Adding an acoustic line requires transit `T=length/a` and characteristic
impedance `Z_m=a/area=J/T`. Thus J alone does not identify either T or Z_m.
For fixed J and initial mass flow q0, the instantaneous closure pressure scale
`Z_m*q0=J*q0/T` changes with the unspecified transit. No physical time or wave
speed is selected by the old lumped card.

This successor isolates a lossless linear line with constant effective wave
speed, fixed reservoir perturbation pressure and a prescribed valve **flow**.
It does not couple the original nonlinear area-closing valve to this line.
Use `x=position/length`, `u=time/T`, normalized flow `q=q_mass/q0` and pressure
`pi=delta_p/(Z_m*q0)`. The equations are

`pi_u + q_x = 0`, `q_u + pi_x = 0`.

Initially pi=0 and q=1. The reservoir has pi(0,u)=0; the valve has q(1,u)=f(u),
where f=1 before time zero and decreases linearly to zero over gamma transits.
Gamma zero means an instantaneous stop. The first-order model omits convection,
loss,phase change,variable properties and fluid/structure coupling.

Let b be the left-running characteristic at the valve, with b(u)=-1 before
zero. The reservoir reflection and valve flow give

`b(u) = -b(u-2)-2*f(u)`.

Writing `r=1-f`, the equivalent finite reflection series is
`b(u)=-1+2*sum((-1)^k*r(u-2k),k>=0)`. Terms with negative arguments vanish.
The full fields are

`pi(u,x)=(b(u-1+x)-b(u-1-x))/2`,

`q(u,x)=-(b(u-1+x)+b(u-1-x))/2`.

Wavefront values use right continuity. Affine cells carry both one-sided
limits; an isolated wavefront value contributes no extra integrated energy.
At the closed valve, pi=b and b(u+2)=-b(u), so the pressure is periodic after
closure with period four transits. A finite cover through gamma+4 therefore
qualifies the all-time valve peak for this ideal model. It does not extend an
unknown physical forcing tape.

The pressure rise before the first reservoir return reaches
`min(1,2/gamma)` for positive gamma, and one for instantaneous closure.
Complete affine pieces and the periodic tail check that no later pressure
exceeds that magnitude for the registered cases. In dimensional units this is
`min(J*q0/T,2*J*q0/closing_time)` for positive prescribed linear-flow closure.
This formula is not applicable to the predecessor's pressure-dependent
area-closing flow without changing its boundary model.

The dimensional energy scale is the initial column kinetic energy
`E0=J*q0^2/(2*rho)`. The normalized line energy and boundary work satisfy

`E(u)=integral(0,1)[pi^2+q^2]dx`,

`W(u)=2*integral(0,u)pi(valve,v)*f(v)dv`, `E+W=1`.

The spatial-field expression reduces independently to
`E(u)=onehalf*integral(u-2,u)b(v)^2dv`. Its derivative is
`[b(u)^2-b(u-2)^2]/2=-2*pi(valve,u)*f(u)`. This exact quadratic flux identity
checks whole time cells, not only listed snapshots. After closure, energy
remains constant in this lossless model. A selected duration can cancel the
remaining waves; a different duration may retain a standing wave despite a
small first peak. Neither behavior is a measured valve or robustness result.

Primary calculations use the reflection sum and spatial polynomial integrals.
The independent calculation uses the delayed boundary recurrence and the
sliding energy integral, plus characteristic shifts on three meshes. Since
Courant number is exactly one and all boundaries lie on these meshes, nodal
transport is exact here. This is not a claim about a generic acoustic solver.

As context, [Ponder's NASA TM X-53206 (1965)](https://ntrs.nasa.gov/citations/19650009673)
studies pipeline pressure transients and boundary characteristics, including a
vibrating valve and experimental work. This benchmark imports no experimental
curve,property,geometry or valve law from that report and does not reproduce
its more general nonlinear system. The local SI mass-flow scaling is derived
above rather than transcribing historical unit conventions.
