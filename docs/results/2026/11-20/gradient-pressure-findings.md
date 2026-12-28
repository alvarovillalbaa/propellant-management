# Postclosure pressure bounds from derivative energy

The same 85 exposed ideal acoustic cases now have complete postclosure pressure
certificates: 68 finite ramps receive an upper bound valid at every position
and every later time; 17 instantaneous steps retain only their lower evidence.
The [derivation](../../../../successors/gradient-pressure-v1/reference.md)
conserves derivative energy F after closure and combines
`|p|² <= 2JF` with `|p|⁴ <= 16 Zmax² E F`. Here J=1 and every quantity is
normalized. The smaller bound is used; no sharpness is assumed.

This advances the parent's energy-only result. Four complete spatial states
per case give 340 labelled views and 2,068 affine cells. All 85 compressed
parent bodies are reopened in place, including their complete six-view content;
no old histories or bodies are regenerated. Primary spatial gradients and
independent stored temporal derivatives agree on 272 finite-ramp states.
The all-time statement follows the homogeneous derivative-state energy identity,
including characteristic jumps; four-time parity is an implementation check.

For the three authored pressure caps the complete outcomes are:

| Outcome | Decisions |
| --- | ---: |
| All-time postclosure upper bound within the cap | 102 |
| Strict finite-snapshot violation, with an open-cell rational witness | 116 |
| Finite ramp, bounds inconclusive | 19 |
| Instantaneous step, no H1 upper bound and no retained violation | 18 |

These are 255 case/cap roles, not independent physical trials. At gamma=1 all
17 cases are bounded by cap2; at gamma=2 all17 are bounded by cap1; at gamma=4
all17 are bounded by cap1/2. Gamma1/4 leaves 18 cap decisions inconclusive.
Every instantaneous step remains outside the derivative-energy proof, even
if an individual field happens to look continuous. Using its ordinary cell
slopes would omit the distributional jump gradient and can falsely give F=0.

All 40 source/reversed comparisons remain. At gamma1 the source order has a
strictly greater all-time postclosure supremum in all eight pairs: its sampled
lower bound exceeds the reversed upper bound. The other 24 finite-ramp pairs
remain unresolved; eight step pairs have no upper certificate. All 80 series/
uniform comparisons also remain: 24 series cases are strictly above their
uniform reference, 16 strictly below, 24 unresolved and 16 unsupported steps.
The 16 below cases all have gamma2; all16gamma4 cases are above the uniform
zero state. At gamma1 eight are above and eight unresolved.

Example outward intervals for `run1:method1`, gamma1:

| Section order | Lower bound on supremum | Upper bound on supremum |
| --- | ---: | ---: |
| Source | 1.490036769 | 1.555591225 |
| Authored reversal | 1.117129793 | 1.250629045 |

Values are rounded outward to nine decimals. Exact powers and 64bit dyadic
root brackets are retained in the [case table](gradient-pressure-cases.csv).
Bounds concern the maximum after closure; they do not bound the earlier ramp.

Presentation review found an omission in the initial exact-peak flags: they
only recognized a zero bound. The [contact correction](../../../../successors/gradient-pressure-v1/contact-v1.0.1/README.md)
checks all85 cases without altering any first report, bound, cap or order.
It identifies two exact postclosure suprema: uniform gamma2 equals1 and uniform
gamma4 equals0. The other66 finite ramps have a gap between these bounds.
A gap does not establish nonidentifiability. The original blanket limitation
about positive-energy exact peaks is superseded by this explicit correction.
The [contact report](../../../../successors/gradient-pressure-v1/contact-v1.0.1/results/contact.json)
is canonical for exact-contact claims; the original CSV `exact_zero_peak`
column deliberately preserves the narrower first rule.

The [snapshot](gradient-pressure-snapshots.csv), [cap](gradient-pressure-caps.csv),
[comparison](gradient-pressure-comparisons.csv), [old-field catalogue](gradient-pressure-fields.csv)
and [cap-stratum](gradient-pressure-cap-strata.csv) tables retain the full matrix:
900 rows and7,895 cells. The independent reader reconstructs these views without
importing either scientific solver. It directly checks all116 strict interior
witnesses and4,136 local PDE equalities. Twenty analytic controls pass on both
Python3.11/3.12; the study and temporal audit each replay exactly on both runtimes.
Twelve distinct report/field corruptions and24 generic plus3 transitive-field
FND corruptions are refused. Eight derived FND artifacts include the correction.

Seven native commands preserve all1,296 main-v2 runs,207,360 independent Decimal
balance intervals,16 FND envelopes and the negative observer result. The initial
FND invocation found no `jsonschema` in Python3.11; the already installed3.12
runtime completed it without installation. The first negative-control receipt
is also retained: a versioned rebind records the final checker after its FND
contact role was added. Neither bookkeeping correction changes the scientific
first outcomes. The [owner receipt](gradient-pressure-verification.json) records
checks, preservation and the source/storage boundaries.

This uses the same eight source cards and lossless prescribed-flow model.
Method2 reuses period calibration; reversals and closure commands are authored.
No new source body, measurement, holdout, physical uncertainty distribution,
dimensional surge, measured valve law or native valve/tank/consumer admission
is supplied. Source authentication/transcription, matched geometry and dynamic
valve/pressure/flow metrology remain pending. Friction, wall/thermal/phase,
cavitation and reverse-flow qualification remain outside the result.

Storage Guard reported4.4GiB free against34GiB required. No environments, builds,
source-tree copies or dependencies were created; archived-source extraction,
gitless export and fresh-install proof remain pending. The small new records
are bounded separately. No commits, publication, hardware operation, recovered-
laptop merge or operating authority follows. The portfolio goal remains active.

External scientific identities:

- Original freeze: `458f7d0c680c4cc34cbd1c72b8b1694d2b5d505361dee05e1b93b41eee02a352`
- Original study: `474a62edcd57b9b89162837899bfd7e4e8dadb84a918c912c030a2d5260fa15b`
- Temporal audit: `f3b86aa1f41fe903b1b2a5f73a3b598c4c9b2ff483e61152d65c3c14555e0987`
- Contact freeze: `38bce72e9bdeca18aeb580cef5f710687a445c6f94699feeefdee3db38a674fc`
- Contact report: `1adb53430e9c1c10cf816155963f9780629dd858ab965d56ac27a706c7e53410`
