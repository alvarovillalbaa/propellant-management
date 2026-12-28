# Fluid inertia in the inherited closing tails

Version: `ae08/fluid-inertance/1.0.2`. Wider research goal: active.

The accepted numerical study adds fluid-column momentum to the same closing
commands and initial flows. It retains all 130 source cases as **128 inertial
tails, 32 quasi-steady tails and 98 scalar inheritances**. All 258 rows and the
separate 128-tail audit pass their numerical gates. Of the new tails, 80 reach
their declared complete-closure limit and 48 stop at the original known horizon.
No future forcing or physical observation is added.

The main structural result is that a small initial inertia time relative to
closing time is insufficient for a uniform quasi-steady pressure approximation.
For `r=tau_I/tau`, valve coefficient `kv=K q0²/H0`, terminal normalized head h*,
and terminal valve-drop/head ratio A,

```
r/sqrt(kv h*) = (A-1)/sqrt(A)
A <= 1+epsilon  iff  r² <= epsilon² kv h*/(1+epsilon).
```

In the reused pressure-interior/depth12 example, **r=0.01 yields A=5.434707**:
the valve pressure drop above the fixed backpressure is over five times the
terminal driving head. This is not a fivefold absolute consumer pressure. Its
24 constant-normalized-head budget cards include an r threshold of about
**0.0000523168** for a 1% valve-head error at that seed's coefficient and h*=1.
Those are conditional algebraic diagnostics, not component limits or a physical
closure-time recommendation.

| Initial inertia/closing time r | Cutoff/quasi mass ratio range | Largest conditional valve-drop/head ratio | Conditional limits above proxy pressure card |
| --- | ---: | ---: | ---: |
| 1/100 | [0.999998, 1.004961] | 5.434707 | 0/20 |
| 1/10 | [0.999996, 1.046518] | 363.868173 | 0/20 |
| 1 | [1.000072, 1.293457] | 36189.092491 | 6/20 |
| 10 | [1.000112, 1.718753] | 3618711.261389 | 12/20 |

Each r has 32 computed tails, including 20 complete and 12 horizon-truncated
ones. Values are descriptive rounded outputs, not population estimates.
Cutoff mass exceeds the retained quasi-steady value by the fixed 1e-9 kg
descriptive guard in 125 rows; three lie within that guard and none lies below
it by more than the guard. No strict direction is assigned to those three rows.

The largest mass ratio, 1.718753, belongs to last-inventory-domain-exit/depth8
at the 1 ms command with r=10: approximately 17.1954 mg versus 10.0046 mg in
the mathematical tail. That row leaves the inventory domain and inherits an
indeterminate supply outcome. Positive inertia also adds initial kinetic energy,
which is explicitly included in the balances. Extra outflow is not a control
benefit or free additional energy.

## Model and applicability

Mass-flow inertance J=L/A, in m^-1, obeys
`J dq/dt=H-Rq²-K(q/u)²`, with stored kinetic energy `Jq²/(2rho)`.
The primary theoretical context is the uniform incompressible column in
[Hogan's MIT note](https://ocw.mit.edu/courses/2-141-modeling-and-simulation-of-dynamic-systems-fall-2006/815006fb290589611069f8240ea823dd_hydraulic_ram.pdf),
pages 2–3. The [frozen derivation](../../../../successors/fluid-inertance-v1/reference.md)
defines the coordinate change, source interpretation, work ledgers and conditional
endpoint comparison. No experimental parameter or curve is imported.

The same source tank, thermal, slosh, loss, command and forcing values are used.
Only the hypothetical inertia cards vary. Every initial kinetic resource is
reported separately. Valve-inlet pressure is distinguished from downstream
consumer pressure and from the old resistance-only pressure diagnostic.
Line/valve dissipation is booked outside the tank thermal node; actual downstream
fluid heating and consumer temperature are not modeled.

There are 18 conditional endpoint pressures above the authored proxy fluid's
130,000 Pa upper card. The largest extrapolation reaches 108.626873 MPa and is
outside that model's applicability. It is not a predicted hardware pressure,
component rating, acoustic water-hammer peak or validated fluid response.

| r | Negative stored wetting margin | Negative stored supply-temperature margin | Sampled proxy-domain exit |
| --- | ---: | ---: | ---: |
| 1/100 | 7/32 | 8/32 | 8/32 |
| 1/10 | 7/32 | 8/32 | 8/32 |
| 1 | 7/32 | 8/32 | 14/32 |
| 10 | 7/32 | 8/32 | 20/32 |

These are raw checkpoint-sign counts from the
[constraint readback](fluid-inertance-constraint-readback.json). Constraints may
overlap, so counts cannot be added. They are not continuous-time guarantees,
numerical sign enclosures or real delivery classifications. Every variant retains
unresolved acoustic applicability because line length, area and wave speed are
unidentified. The inertance card identifies only L/A. All earlier supply outcomes
remain historical rather than being promoted by numerical success here.

## Numerical evidence and retained failures

The [accepted study](../../../../successors/fluid-inertance-v1.0.2/results/study.json)
uses the scaled flow z=q/(q0 exp(-s)), s=-log(opening). Source holds are split
at their original boundaries. Complete closures are integrated to s=32 with
conditional rational remainder/root bounds; truncated horizons receive no
closure extrapolation. The largest omitted-flow bound is about 5.81e-28 kg.
This is a local model bound after the reported numerical cutoff state. It does
not enclose earlier integration error, source-function evaluation roundoff,
physical uncertainty or real closure timing. Finite cutoff samples and analytic
limits remain separate. No full continuous-compliance verdict is issued.

The [audit](../../../../successors/fluid-inertance-v1.0.2/results/independent.json)
reconstructs all 258 rows with the shared kernel, then separately integrates
dimensional flow and slosh with a 3/8-rule RK4 method. It compares 3,632
checkpoints through 101,696 field comparisons, checks 80 terminal pressure roots
and evaluates 2,624 algebraic/Decimal assertion groups. Shared reconstruction,
distinct computations and reused inputs are explicit; none is a physical sample
count or a formal global ODE proof.

The first versions remain immutable:

- [v1](../../../../successors/fluid-inertance-v1/README.md) retains four primary
  flow-refinement failures among 128 inertial calculations. All accounting checks
  passed. Its audit correctly refused numerical acceptance; a targeted reference
  diagnostic retains three coarse-reference refinement failures and agreement
  between its fine reference and all four stored fine primary outcomes.
- [v1.0.1](../../../../successors/fluid-inertance-v1.0.1/README.md) increases only
  primary/reference resolution but its launcher omitted the json import and
  stopped at the first progress message. It created no complete study.
- [v1.0.2](../../../../successors/fluid-inertance-v1.0.2/README.md) adds that import
  and tests successful and failed orchestration with authored in-memory fixtures.
  Production data are not mocked. The physical kernels and capture/audit bodies
  remain unchanged. Its complete study and audit pass with the same thresholds.

An earlier pre-freeze authored mesh refusal and an AST-recording error are also
retained. All these are exposed-case development/corrections, not independent
confirmation. There are 23 reused/new focused controls per Python 3.11/3.12
runtime. All four exact full-study/audit replays pass across those runtimes,
reproducing both accepted report hashes. Analysis readback passes in both;
FND readback also passes. The
[final verification](fluid-inertance-verification.json) records their disposition.

The current native main-v2 study also replays 1,296 scheduled runs and passes
17 unit tests, 207,360 balance checks, oscillator/convergence verification and
16 native FND envelopes. New [FND checks](fluid-inertance-fnd.json) cover five
envelopes and fifteen in-memory tamper rejections. Integrity is not physical truth.
Archived pilot/main-v1 extraction and current gitless source export/fresh
installation remain unexecuted because their source-copy operations are
storage-gated. Historical native and scientific failures remain unchanged.

The [analysis](fluid-inertance-analysis.json), [complete matrix](fluid-inertance-matrix.csv)
and [24 pressure-budget cards](fluid-inertance-pressure-budget-cards.csv) retain
the exact source identities and declared scopes. No controller is reoptimized,
no line is identified or physically operated, no publication/infrastructure
change occurs, and no recovered-laptop data is inspected or merged.
