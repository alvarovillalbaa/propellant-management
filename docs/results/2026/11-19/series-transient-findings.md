# Two sections retain transient information lost by a uniform line

Matching total acoustic transit and flow inertance does not preserve the
finite-horizon valve-pressure peak in these ideal two-section cases. All80
registered cases and five uniform comparators remain:48 series peaks exceed
the matched uniform peak and32 fall below it; none are equal. Reversing the
sections changes the peak in all40 pairs, with source-order peaks larger in
this matrix. This is a finite ideal-model result, not a calibrated surge bound.

## Complete comparison

Eight exposed parameter cards from four published water-pipe runs are reused:
four are source-conditional and four reuse period calibration. Each has its
source order and an authored reversal, with closure duration divided by total
transit `gamma=0,1/4,1,2,4`. All flow ramps and the reversed order are authored.
Time is scaled by total transit `T`; pressure perturbation by `Jv*Q0/T`, where
`Jv=sum(Zi*ti)` is the volumetric-flow inertance. Both `T=1` and `Jv=1` are
identical to the uniform comparator. No fluid density or dimensional pressure
is inferred. The source and calibration boundary follow the parent
[series-resonance reference](../../../../successors/series-resonance-v1/reference.md)
and the primary [Lewandowski–Adamkowski paper](https://doi.org/10.3390/app14167173).

The table reports the range across all eight parameter cards in each view of
`max(abs(p_series))/max(abs(p_uniform))` over `0<=t<=gamma+4T`. Display endpoints
are rounded outward to six decimals. These ranges are not physical uncertainty
or confidence intervals; all raw fractions are retained.

| Order | gamma | Cards | Peak ratio range | Above uniform | Below uniform |
| --- | --- | ---: | --- | ---: | ---: |
| SOURCE_ORDER | 0 | 8 | [1.848294, 1.849760] | 8 | 0 |
| SOURCE_ORDER | 1/4 | 8 | [1.705062, 1.706515] | 8 | 0 |
| SOURCE_ORDER | 1 | 8 | [1.489502, 1.490786] | 8 | 0 |
| SOURCE_ORDER | 2 | 8 | [0.951253, 0.951575] | 0 | 8 |
| SOURCE_ORDER | 4 | 8 | [0.951253, 0.951575] | 0 | 8 |
| REVERSED_AUTHORED | 0 | 8 | [1.442739, 1.443277] | 8 | 0 |
| REVERSED_AUTHORED | 1/4 | 8 | [1.353017, 1.354176] | 8 | 0 |
| REVERSED_AUTHORED | 1 | 8 | [1.225986, 1.226446] | 8 | 0 |
| REVERSED_AUTHORED | 2 | 8 | [0.949396, 0.949717] | 0 | 8 |
| REVERSED_AUTHORED | 4 | 8 | [0.949396, 0.949717] | 0 | 8 |

The five uniform normalized absolute peaks are exactly1,1,1,1,1/2, agreeing
with the unchanged uniform acoustic-line first report. A ratio below1 at
gamma4 therefore compares against peak1/2, not peak1. Negative pressure
perturbations are retained. In some cases the absolute peak is a negative
minimum; this is not an absolute-pressure or cavitation assessment. End-of-window
right-hand jumps and open-cell limits remain explicit. The stepped line is
not assumed4T-periodic, and larger later peaks are not excluded.

## Derivation and verification

The [frozen protocol](../../../../successors/series-transient-v1/protocol.json)
and [derivation](../../../../successors/series-transient-v1/reference.md)
give an exact two-delay transfer kernel. An independent event queue instead
solves pressure/flow continuity at each interface arrival, reflects waves at
the reservoir and valve, and integrates its step response for finite ramps.
It imports no primary kernel. Both share the acoustic equations, rational
arithmetic and parent cards; this is software verification, not independent
apparatus evidence or a formal proof checker.

Both calculations agree on all1402 nonzero aggregated pressure impulses and
1627 complete affine cells, including all extrema and comparison ratios.
The audit checks1331 junction events and3993 exact continuity/scattering-flux
identities. This local identity is not a full spatial-energy integration.
Twenty-four T2 controls pass per runtime, four byte-exact study/audit replays
pass on Python3.11/3.12, and all12 complete-report corruptions are refused.
Five derived FND artifacts and15 structured producer/hash/unit refusals pass.
No new dataset, source download, measurement or parameter fit is claimed.

The [citation addendum](series-transient-source-locator-addendum.json) qualifies
one frozen background-reference locator:the indexed thesis excerpt identifies
Figure3.3/equations3.36–3.43;its subsection number was not verified. The full
PDF request was refused for size. The original citation,locally derived
equations,frozen code,inputs and first outcomes are preserved.

Native checks retain the17-test suite on both runtimes, main-v2 replay of1296
runs, five deliberate probes and independent Decimal accounting of207360
intervals. All216 original cases pass their existing convergence checks.
The preregistered observer benefit remains unproven. Native replay uses the
compatible existing Python3.14 runtime; historical compressed-byte refusal and
older failed versions are preserved. Archived-source extraction, network-denied
source export and fresh installation remain unexecuted under Storage Guard.

## Evidence and next boundary

- [Exact first report](../../../../successors/series-transient-v1/results/study.json)
  and [event audit](../../../../successors/series-transient-v1/results/audit.json).
- [Analysis](series-transient-analysis.json), [85 cases](series-transient-cases.csv),
  [1627 cells](series-transient-cells.csv), [1402 impulses](series-transient-impulses.csv),
  [80 comparisons](series-transient-comparisons.csv), [40 order pairs](series-transient-order-pairs.csv)
  and [ten complete groups](series-transient-groups.csv).
- [Native checks](series-transient-native.json), [owner verification](series-transient-verification.json)
  and [portfolio checkpoint](../../../../../docs/results/2026/11-19/series-transient-verification.json).

Next is synchronized pressure/flow/valve data with reviewed section geometry,
wave speeds, sensor transfer and parameter lineage before a held-out transient
validation. Friction, convective effects, nonlinear valve response, reverse-flow
limits, gas, cavitation, wall/support and thermal/phase dynamics are absent.
No dimensional surge rating, fuel property, old tank/consumer admission,
hardware instruction or operating authority follows. All earlier sources,
protocols, outcomes, horizon truncations and negative findings remain unchanged.
