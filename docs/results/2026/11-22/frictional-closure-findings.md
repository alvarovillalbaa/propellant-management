# AE08 closure bounds with friction active from command start

The former damped-tail study prescribed the old lossless closure field as its
initial condition. This successor instead bounds the state actually produced
by the full old flow command with the same constant linear friction active
during and after closing. All 34 commands, 850 point geometries, four rate
cards and 13,600 cap roles remain. The initial condition p=0,Q=1 is declared;
it is not a calibrated frictional steady flow. Sources and earlier outcomes
were exposed before registration, so this is exploratory model extension.

The [protocol](../../../../successors/frictional-closure-v1/protocol.json) and
[reference](../../../../successors/frictional-closure-v1/reference.md) were
frozen before the first complete matrix. Boundary lifting gives an integral
representation of the actual closure. Contraction bounds its difference from
the lossless reference by kappa*T. A separate bound uses the command's flow
integral. Total variation of the lifted forcing bounds the generator; its
convex dependence on constant friction makes endpoint maximization rigorous.
These closure bounds feed the accepted postclosure pressure-decay theorem.
No full damped wave evolution or time-grid upper is substituted for the proof.

| Rate interval | Positive-cap certificates | Zero-cap outcome |
| --- | ---: | --- |
| [1/100, 1/10] | 2,550 | 850 unresolved |
| [1/10, 1] | 2,550 | 850 unresolved |
| [1, 10] | 2,550 | 850 unresolved |

All 7,650 positive-friction/positive-cap roles have sufficient all-future
pressure bounds. Every zero-friction result agrees exactly with its parent:
200 identically-zero cap records, 1,272 all-time upper certificates,
734 recurrent positive-cap violations, 394 unresolved positive-cap roles and
800 nonzero-state zero-tail obstructions. The new lower bounds prove nonzero
closure for none of the 2,550 positive-friction state/rate roles. Accordingly,
their zero-cap outcomes remain unresolved; a zero lower bound proves neither
actual extinction nor its absence.

For positive caps c, the retained envelope is |p|^2<=B*exp(-rho*t), uniformly
over position, all constant rates in the card and all real postclosure times.
Choose the least integer n>=0 with B*2^-n<c^2; then every t>=n/rho passes.
The table gives outward six-decimal ranges over all 850 geometries, in
normalized elapsed time after closure. It does not identify physical or
minimum settling time, and differences between cards compare bounds.

| Rate interval | c=1/1000 | c=1/100 | c=1/10 |
| --- | --- | --- | --- |
| [1/100, 1/10] | [6000.110056, 6600.259511] | [3900.076241, 4500.176939] | [1800.036444, 2700.071069] |
| [1/10, 1] | [811.333481, 813.184902] | [600.987764, 632.477146] | [390.789750, 421.651431] |
| [1, 10] | [199.075187, 483.837219] | [167.642263, 399.165706] | [130.970518, 314.494193] |

The 50 old lossless cancellations contribute 450 positive-cap certificates
and 150 unresolved zero-cap roles under positive friction. As a posthoc
illustration, source state w0000 with rates [1/100,1/10] has closure energy
in [0,2/25] and generator energy in [0,9484617321/186660500000]. For cap
1/1000, n=20 gives a sufficient normalized horizon enclosed by
[6000.121985,6000.121986]. The old matched-state result was identically zero;
the new interval does not establish whether the actual damped state is zero.

Both complete Python 3.11/3.12 study/audit replays reproduce the first accepted
bytes. Separate interpolation, Simpson flow integration, absolute derivative
areas and binary root bounds reconstruct all 245 density cells, 170 forcing-
variation endpoint jobs, 3,400 closure bounds and 13,600 cap joins. All 850
source field identities reopen in place; old energy/gradient quadrature is a
pinned premise. Fraction arithmetic, source I/O, metadata and written theory
are shared. This is neither formal proof checking nor independent human review.

The [analysis](frictional-closure-analysis.json) binds four complete CSV tables:
17,884 rows and 212,058 cells. Thirty-one focused controls per runtime, 32
corrupted complete reports with a fresh full secondary reconstruction each,
ten derived FND artifacts with 30 generic and three graph/evidence refusals,
and seven native commands pass. Native evidence retains 17 tests per runtime,
1,296 main-v2 runs, 207,360 Decimal balance intervals, 216 convergence cases,
16 FND records and the negative observer result. See the
[development note](frictional-closure-development-note.md) and
[owner receipt](frictional-closure-verification.json) for proof and preservation.

Friction, preparation, units and valve behavior remain authored assumptions.
There is no pressure guarantee during closing, exact damped waveform or
residual energy, damped continuous-geometry-box guarantee, dimensional Pa/J/s,
physical friction calibration, hardware/consumer admission or operating
authority. Old 4,250 geometry boxes, 17,000 lossless box-cap decisions,
scientific failures and first outcomes remain unchanged. Fresh export/install
and archived pilot/main-v1 replay remain storage-gated. No new measurement,
empirical source body, environment, publication or recovered-laptop merge.

The next useful model step is to tighten actual closure bounds or explicitly
model preparation from a frictional steady initial condition. Physical transfer
also requires compatible fluid/geometry, boundary and friction metrology.
