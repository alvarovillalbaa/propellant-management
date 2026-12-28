# Two-section resonance is not fixed by total transit alone

The [series-resonance successor](../../../../successors/series-resonance-v1/README.md)
reconstructs eight first-mode cards from four published water-pipe runs. Every
uniform comparator preserving total transit has a longer period than the
impedance-aware two-section model. Relative to the tabulated periods, uniform
residuals span **[14.605385, 15.019469]%**. All four method1 comparisons and all
four period-calibration reuse cards remain separate. These nominal source
comparisons establish neither an identified valve nor physical model accuracy.

The source is Mariusz Lewandowski and Adam Adamkowski,
[Applied Sciences 14(16),7173 (2024)](https://doi.org/10.3390/app14167173).
Its geometry and Tables 1-3 describe four water runs in two series-connected
copper sections. The larger upstream section has length 49.3 m and diameter 20 mm;
the downstream section has length 58.9 m and diameter 16 mm. The supporting time
series are offered on request, not acquired here. Method1 uses passage timing
in section2 and a constitutive speed-ratio assumption for section1. Method2
infers section speeds using the final oscillation period and the same ratio
assumption. Method2 residuals therefore reuse calibration data. Method1 is a
same-experiment comparison, not a separately held-out physical observation.

The [protocol](../../../../successors/series-resonance-v1/protocol.json),
[inputs](../../../../successors/series-resonance-v1/inputs.json),
[derivation](../../../../successors/series-resonance-v1/reference.md), sources,
code and controls were frozen before the first complete analysis. The published
tables and earlier ideal-line outcomes were already exposed. Printed tokens
are exact numerical inputs here, without a physical precision interpretation.
No new measurement, parameter refit or physical acceptance threshold is added.

## Root certificates and complete comparison

Let ti=Li/ai and r=Z1/Z2=a1*D2²/(a2*D1²). Continuity of pressure and
volumetric flow, upstream fixed pressure and downstream closed flow give

```
D(w)=cos(w*t1)*cos(w*t2)-r*sin(w*t1)*sin(w*t2)=0.
```

Before the first tangent pole, r*tan(w*t1)*tan(w*t2) increases strictly
from zero to infinity. Every card has a strict positive/negative bracket in
that branch, and all 328 bisection queries remain. Each final angular-frequency
bracket is at most 1e-10 rad/s wide. A uniform transit-matched section instead
has Tu=4*(t1+t2). At its candidate root the two-section determinant equals
(1-r)*sin(w*t1)*sin(w*t2). All eight source cards have 0<r<1, proving a
higher first frequency and shorter period than the uniform comparator.

| Run | Source method | Two-section period s, outward | Uniform signed period residual %, outward | Two-section signed period residual %, outward |
| --- | --- | --- | --- | --- |
| 1 | 1 | [0.312276, 0.312277] | [14.818888, 14.818889] | [0.088779, 0.088780] |
| 1 | 2 | [0.312067, 0.312068] | [14.768361, 14.768362] | [0.021602, 0.021603] |
| 2 | 1 | [0.308724, 0.308725] | [14.605385, 14.605386] | [-0.089281, -0.089280] |
| 2 | 2 | [0.309226, 0.309227] | [14.793268, 14.793269] | [0.073371, 0.073372] |
| 3 | 1 | [0.307271, 0.307272] | [15.019468, 15.019469] | [0.251715, 0.251716] |
| 3 | 2 | [0.306775, 0.306776] | [14.832366, 14.832367] | [0.089800, 0.089801] |
| 4 | 1 | [0.305006, 0.305007] | [14.964278, 14.964279] | [0.232048, 0.232049] |
| 4 | 2 | [0.304317, 0.304318] | [14.729422, 14.729423] | [0.005834, 0.005835] |

Residual means predicted period/source printed period minus 1, multiplied by 100.
Bounds enclose arithmetic for these nominal tokens; they are not confidence
intervals or measurement-error bounds. Method1 signed residuals include a
negative value and reach 0.251716% outward. Method2 uses the source comparison
period during parameter inference; smaller residuals do not supply independent
predictive evidence. Both methods share a source modeling assumption.

As a worked source example, run 1/method 1 has t1=49.3/1192 s,
t2=58.9/1222 s and r=1192*16²/(1222*20²). The uniform period is
0.358234932... s, while the first two-section root gives the enclosed
0.312276–0.312277 s period above. The source period is 0.3120 s. Interface
impedance, omitted by matching only total transit, changes this model's mode.
No pressure history or valve command is inferred from this comparison.

The [source-reduction table](series-resonance-source-reductions.csv) also
retains reductions from printed passage times and periods alongside original
reported speeds and signed percentage tokens. These reductions need not
equal the published rounded estimates. Unrounded input processing, reduction
details and source narrative/table differences are not reconstructed or
silently repaired. The [source-cell table](series-resonance-source-cells.csv)
retains all 72 numeric tokens across 12 published table rows, including repeats.

## Source, numerical proof and preserved limits

Direct local HTTP acquisition failed DNS. The retained evidence is 60,120 bytes
of normalized/extracted web text, not the original HTML/PDF body. The first
capture receipt overclaimed byte identity with the tool return: serialization
appended one LF per export. The explicit
[1.0.1 capture correction](../../../../successors/series-resonance-v1/rendered-source-capture-v1.0.1.json)
preserves both stored exports and the first receipt, records their hashes and
the exact removable-LF difference, and predates the scientific freeze.
No original publisher-body digest, raw time series or independent source
transcription review is established. The [search record](../../../../successors/series-resonance-v1/source-search.json)
retains restricted, unavailable, large and out-of-domain candidates; no request
was sent and no restricted source was accessed.

The independent audit imports neither primary kernel, study nor source
extractor. It parses the captured tables/geometry separately and evaluates a
sum/difference-cosine characteristic using degree64 cosine bounds and another
pi identity. It checks all 72 tokens, eight root brackets, 328 strict query
signs, conversions and printed-source diagnostics. The written ideal acoustic
model is shared; this is not an independent physical model or formal proof.

Twenty authored analytic/domain/source-parser controls pass per Python 3.11/3.12
runtime. Four byte-exact study/audit replays, 12 whole-report corruption refusals
and five runtime readbacks pass. Eight FND artifacts and 24 structured payload,
producer and unit tamper refusals pass. Four CSV tables match 412 rows and 2,628 cells.
The [owner receipt](series-resonance-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-19/series-resonance-verification.json)
bind complete denominators, sources and repository preservation.

Native 17-test suites pass in both runtimes. The Python 3.14 native replay
retains 1,296 main-v2 runs, 207,360 independently accounted intervals, five deliberate
domain/sensor probes and 16 FND envelopes with their linked bundle. The negative
observer result and historical Python 3.12 compressed-byte refusal remain.
Archived pilot/main-v1 source-copy replay and fresh export/installation stay
storage-gated; reproducing existing FND envelopes is not a fresh source export.

Attribution: Lewandowski and Adamkowski, Szewalski Institute of Fluid-Flow
Machinery, Polish Academy of Sciences. The captured article footer declares
CC BY4.0. This is a new derived analysis with normalized source excerpts,
documented serialization and no author endorsement. The two-section model
does not identify friction,gas,wall/support dynamics,finite valve response,
sensor transfer or actual pressure loads. Earlier uniform-line and area-valve
results, native tank/consumer states and all first outcomes remain unchanged.

Next: independently reviewed source quantities and synchronized pressure,
flow and valve traces with compatible geometry,metrology and identified
parameters before a held-out wave/valve comparison or native coupling. No
physical uncertainty,dimensional surge,material strength,fuel/cryogenic property,
hardware or operating authority follows. No installation,publication,infra or
recovered-laptop merge occurred. The full portfolio objective remains active.
