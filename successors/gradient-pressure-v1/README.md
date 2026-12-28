# Gradient-energy pressure bounds

Version `ae08/gradient-pressure/1.0.0`, an additive continuation of
[series-energy-v1](../series-energy-v1/README.md). The [protocol](protocol.json)
and [derivation](reference.md) distinguish finite ramps, instantaneous steps,
postclosure pressure bounds and exact peaks. Read the [deviation record](deviation.md).

The complete inherited cohort has 85 cases. Four postclosure fields per case
are read from the 85 parent payloads in place. No histories or source trees
are copied. Primary spatial gradients and a separate temporal-derivative audit
must agree. An exact lower bound, an all-time upper bound where available,
three authored normalized caps and all section-order/uniform comparisons remain.

Use external hashes from the [findings](../../docs/results/2026/11-20/gradient-pressure-findings.md)
and [owner receipt](../../docs/results/2026/11-20/gradient-pressure-verification.json)
to invoke `study.py replay` and `audit.py replay` with `--freeze-sha256`,
`--study-sha256` and, for the audit, `--audit-sha256`. Outputs are exclusive;
replay never replaces them. Python 3.11+ standard library, offline.

The model bounds do not identify physical pressure limits. Instantaneous steps
have no H1 upper certificate. Positive-energy exact peaks, pressure during
closure, dimensional surge, physical valve/fluid parameters and native
tank/consumer admission remain unresolved. Earlier outcomes stay immutable.
