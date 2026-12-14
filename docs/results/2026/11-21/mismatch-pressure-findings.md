# Geometry mismatch: pressure bounded for every time after closure

Date: 2026-11-21. Owner: AE-08. Whole portfolio goal: active.

All **850 accepted fixed-command mismatch fields** now have pressure bounds
valid at every position for every time after closure in the same positive,
lossless two-section wave model. The study reopens their complete frozen
spatial fields; it does not regenerate future wave histories or modify the
older energy study. All 50 zero states remain zero; the other 800 have
strictly positive derivative energy.

The [derivation](../../../../successors/mismatch-pressure-v1/reference.md)
reuses conservation of ordinary energy E and derivative energy F. It adds an
analytic spatial maximum of the Green evaluation norm: only the valve value
and a possible interior critical point in section1 can maximize the diagonal.
This removes spatial mesh-cover slack from that evaluation norm. It does not
identify a sharp pressure maximum of the wave trajectory.

All **3,825 kernel cards** retain nine fixed dimensionless kappa choices for
425 actual geometries. There are 616 first-section interior-maximum branches
and 3,209 endpoint branches. The resulting Green bound improves the two basic
invariant inequalities in **290 cases**. Certified lower estimates of relative
upper-bound reduction span [0.003431,0.003432]% to [20.944985,20.944986]%,
outward rounded. These are bound improvements, not measured peak reductions
or physical pressure tolerances. The finite kappa catalogue is not a
continuous-parameter optimum.

All 3,400 authored normalized-pressure cap roles remain:

| Pressure cap | Certified for all time after closure | Refuted at closure | Unresolved |
| --- | ---: | ---: | ---: |
| 0 | 50 | 800 | 0 |
| 0.001 | 192 | 559 | 99 |
| 0.01 | 464 | 253 | 133 |
| 0.1 | 766 | 25 | 59 |
| Total | 1,472 | 1,637 | 291 |

Every refutation is an exact spatial closure maximum exceeding the cap.
Every certification uses an all-time upper. A noncertifying upper alone
does not refute a cap. The largest certified upper in the finite cohort is
within [0.237351,0.237352], at w0164; the largest closure lower is within
[0.130369,0.130370], at w0614. They belong to different cases and neither
identifies a positive trajectory's exact peak.

All **425 BOX/TRIANGLE pairs** retain the same actual geometry. In 400
nonzero pairs, the longer triangular command strictly reduces E, F and the
common-catalogue pressure upper. The other 25 pairs remain equal zeros.
Positive time averaging also proves the actual postclosure pressure supremum
is nonincreasing; strict actual-peak reduction and its equality cases remain
unestablished. Nominal duration increases from4to6, so this is not a
same-duration comparison or a physical valve-performance result.

The normalization is the inherited one: actual inertance1, initial flow1,
nominal transit time1. Pressure unit is actual inertance times initial flow
divided by nominal total transit. All caps are authored model sensitivities.
The old **4,250 continuous geometry-error boxes and 17,000 energy decisions**
remain unchanged. The new pressure certificates cover the 850 exact point
geometries; they do not extend continuously over those boxes.

The [protocol](../../../../successors/mismatch-pressure-v1/protocol.json),
[freeze](../../../../successors/mismatch-pressure-v1/freeze.json),
[study](../../../../successors/mismatch-pressure-v1/results/study.json) and
[audit](../../../../successors/mismatch-pressure-v1/results/audit.json) retain
the first complete pressure matrix. Parent fields and outcomes were already
exposed; this is an exploratory extension, without a protected holdout or
external preregistration. The general evaluation identity is contextualized
by [Ilyin and Zelik 2013, section2.3](https://arxiv.org/html/1303.0957v1#S2.SS3);
the two-section spatial extremum calculation is derived locally.

Verification:

- 28 authored controls per Python3.11/3.12 runtime and four exact study/audit
  replays. Independent reduced-exp/reservoir-flux arithmetic checks all3,825
  analytic maximum cards. Quadratic interpolation with exact Boole/Simpson
  rules checks all18,186 spatial cells, energy, derivative energy, H1 traces,
  boundary conditions and closure pressure witnesses.
- 16 whole-report corruptions and six field corruptions refused, including
  a coherently reduced kernel with recomputed pressure bounds and decisions.
- Six derived FND-01 artifacts and18hash/producer/unit tamper refusals.
- Four CSV tables retain8,500rows and76,500data cells, all reopened exactly:
  [cases](mismatch-pressure-cases.csv), [kernels](mismatch-pressure-kernels.csv),
  [pairs](mismatch-pressure-pairs.csv), [caps](mismatch-pressure-caps.csv).
- Seven native checks retain17tests/runtime,1,296main-v2runs,207,360independent
  Decimal intervals,16FNDrecords and the negative observer finding. Earlier
  failed studies and convergence evidence remain unchanged.

The first development controls had two rational-string-to-float conversion
errors. The [original controls](mismatch-pressure-development-controls-v0.txt)
and [failure reproduction](mismatch-pressure-development-failure.json) remain.
Only those reference conversions changed before the freeze; no scientific
calculation or tolerance was altered after outcomes.

The [analysis](mismatch-pressure-analysis.json),
[owner receipt](mismatch-pressure-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-21/mismatch-pressure-verification.json)
bind the complete evidence. Source IO, Fraction arithmetic, written invariants,
Green identity and extremum theory are shared. These checks are not a formal
proof assistant, independent human review or physical validation.

Next: separately support compatible geometry, dynamic valve delivery and
pressure/time metrology before dimensional transfer, or register a continuous
parameter pressure-bound study. Pressure during closure, sharp positive peaks,
friction, convection, wall/phase/cavitation dynamics and native tank/consumer
admission remain open. No new physical source body, measurement, installation,
build, publication, hardware, operating authority or recovered-laptop merge.
Archived-source extraction, fresh gitless export and fresh installation remain
gated by Storage Guard. Other repositories and all earlier scientific outcomes
remain preserved.
