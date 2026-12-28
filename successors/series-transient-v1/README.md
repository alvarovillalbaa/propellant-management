# Two-section transient pressure echoes

Last updated: 2026-11-19

This successor asks whether a uniform line preserving both transit and flow
inertance preserves finite-horizon valve-pressure peaks. It reuses eight exposed
cards from the [series-resonance study](../series-resonance-v1/README.md), in
their source order and a separately authored reversal. Five prescribed closure
durations produce80 series cases and five uniform comparators. Reversal and
closure waveforms are new mathematical contrasts, not observed experiments.

The [protocol](protocol.json), [derivation](reference.md),
[source review](source-review.json), [source binding](source-binding.json) and
[freeze](freeze.json) precede the first complete transient matrix. The
[exact report](results/study.json), [separate event audit](results/audit.json)
and [findings](../../docs/results/2026/11-19/series-transient-findings.md) retain
every affine cell, impulse and one-sided extremum. No time grid is used to find
peaks. The audit shares the acoustic theory and parent cards; it is not an
independent physical validation or formal proof checker.

```sh
python3 -B -m unittest discover -s successors/series-transient-v1/tests/unit
python3 -B successors/series-transient-v1/study.py replay --freeze-sha256 HASH --study-sha256 HASH
python3 -B successors/series-transient-v1/audit.py replay --freeze-sha256 HASH --study-sha256 HASH --audit-sha256 HASH
```

Pressure and time are dimensionless. No material/fluid properties, absolute
surge, measured valve response, cavitation or native tank/consumer qualification
are inferred. The window ends four total transits after closure; it is not an
all-time peak guarantee. Earlier frozen code, sources, outcomes, truncations,
failed versions and the negative observer finding remain unchanged.
