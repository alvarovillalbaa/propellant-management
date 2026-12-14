# Consumer compliance v2

This exploratory successor fixes a verdict defect in AE-08 v0.1.1: full requested
mass delivery could be reported as feasible even when the water temperature
violated the declared consumer temperature range. A constraint or model-domain
exit at the final endpoint could also escape a subsequent start-of-step check.
The original solver, controller, frozen studies and negative observer results
remain the replay source for the old protocols.

Run from the repository root, using an existing Python 3.11+ interpreter:

```sh
python3 -B successors/consumer-compliance-v2/study.py --input examples/case.json --model reference --policy observer
PYTHONPATH=src:successors/consumer-compliance-v2 python3 -B -m unittest discover -s successors/consumer-compliance-v2/tests
python3 -B successors/consumer-compliance-v2/study.py --check
python3 -B successors/consumer-compliance-v2/verify_source_export.py --check
```

The callable API is `consumer_compliance.simulate(case, model="reference",
policy="always", substeps=None, uncertainty_scale=3.)`, with `src` and this
directory on `PYTHONPATH`. The CLI prints finite JSON and returns zero for any
successfully computed audit, including an infeasible or indeterminate verdict.
Malformed/unsupported inputs raise an error. Read the separate result fields:

- `legacy_simulation` is the exact unchanged v0.1.1 return, including its legacy
  `supply_status`, observer metadata and trajectory. It is retained for comparison.
- `delivered_mass_status` concerns requested mass delivery over the full scheduled
  history; a failed simulation remains indeterminate and retains unexecuted demand.
- `boundary_consumer_status` assesses every reported start and end against the
  actual case's consumer pressure, temperature and pickup-wetting constraints.
  The same shared time may appear twice under two different interval demands.
- The successor `supply_status` combines mass and those sampled constraints.
  Any failed/incomplete simulation or unsupported endpoint domain makes it
  indeterminate, even if other endpoints fail a constraint.
- `continuous_interval_readiness` and `operational_readiness` are always
  `not_established`; feasible means only the explicit sampled scope above.

The unchanged full-request check uses depth `d = m/(rho L W) + eta - z_pickup`,
pickup pressure `p_pickup = p_plenum + rho g d`, and margin
`p_pickup - p_consumer_min - R_feed * requested_flow**2`. The returned
`pressure_Pa_abs` is pickup pressure before the modeled feed loss, not delivered
consumer pressure. Wetting requires `d > 0`; the declared consumer temperature
range and a nonnegative margin must hold. These are the same equations documented
in the [frozen method](../../docs/references/method.md); no flow or thermal
equation is added or refitted. Domain checks additionally include the 2% frozen
frequency inventory limit and the small linear-slosh limit at both endpoints.

Only the pinned water-proxy property parameterization and level rectangular
geometry contract are supported. Units, frame, gravity, complete consumer bounds,
finite numbers and schedule are checked. Altering property values under the old
card identity or omitting required bounds is refused. Exact canonical case and
options hashes, actual import origins, pinned dependency hashes and the successor
implementation hash bind each result. A source change requires a new version.

All audited states are offline synthetic plant states. No information is added
to the controller, and no observer covariance, observation age or forward expiry
is upgraded into a physical or continuous readiness claim. Inter-sample pressure,
wetting, slosh and temperature extrema remain unresolved; smaller substeps alone
cannot certify the continuous interval. No fuel, cryogenic, two-phase, ignition,
hardware or operating applicability is established.

The [protocol](protocol.json) declares seven authored slots selected to expose
the defect and test comparator/domain behavior. They are exploratory, with no
new observations or independent holdout. The [first diagnostic](results/diagnostic.json)
is written exclusively after source freeze and is exactly replayed by `--check`.
`--freeze` and `--record` refuse existing files. The provisional seven-step
inventory fixture was corrected to six steps before first recording, because
the former correctly failed the legacy next-start check rather than exposing
the final-endpoint gap. The retained old pilot and main-v1 numerical failures
and main-v2 H1 result are not reissued as corrected hypotheses.

The [encoding diagnostic](results/legacy-encoding.json) separates a legacy gzip
replay boundary from scientific record equality. Run it with an existing
Python 3.12 using `check_legacy_encoding.py`: it recomputes the original pilot
and main-v2 records with the original frozen source, compares the exact decoded
JSON bytes, and reports the compressed-byte difference. Original compressed
replays use the recorded Python 3.14 behavior; no archive or compressor is
patched. This does not extend numerical agreement into physical validation.
