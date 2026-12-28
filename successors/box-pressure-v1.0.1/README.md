# Continuous-box pressure after unchanged nominal closure

Last updated: 2026-11-21

AE-08 successor1.0.1covers every4250registered continuous transit/split/impedance
error box,at every position and all times after nominal command closure. Its
[findings](../../docs/results/2026/11-21/box-pressure-findings.md) retain17000cap
roles:2045certificates,11595registered-point refutations and3360unresolved.
Comparing derivative densities adds1519certificates over the coarser variation
bound. All old energy decisions and point-field outcomes remain unchanged.

Read the [accepted protocol](protocol.json),[unchanged BV theorem](../box-pressure-v1/reference.md),
[source review](../box-pressure-v1/source-review.md),[deviation](deviation.md),
[study](results/study.json) and [independent audit](results/audit.json). The
original [first attempt](../box-pressure-v1/README.md) and failed invocation
remain. Source comparison verifies that only the two-way-delay output scale
changes;study logic is byte-identical and mathematical bounds stay unchanged.
The [verification note](verification-note.md) supersedes an immutable prose
miscount:the actual captured control counts are23original and25accepted per runtime.

Replay from the repository root using an existing standard-library runtime:

```sh
python3 -B successors/box-pressure-v1.0.1/study.py replay --freeze-sha256 87626d5934ae176298ff2fb266dcfa74099e791fa501b8180918bf19e8eb25bf --study-sha256 dba9d0c52cfbe581c8b8d7ed78fe158dc936673611e790e7450eb8721040f770
python3 -B successors/box-pressure-v1.0.1/audit.py replay --freeze-sha256 87626d5934ae176298ff2fb266dcfa74099e791fa501b8180918bf19e8eb25bf --study-sha256 dba9d0c52cfbe581c8b8d7ed78fe158dc936673611e790e7450eb8721040f770 --audit-sha256 9c7e3912f59864bed13196da7e41c7c1d693aa605c6af214a89eb4265d4c6530
python3 -B tools/analyze_box_pressure.py --check
```

The [owner receipt](../../docs/results/2026/11-21/box-pressure-verification.json)
and [portfolio receipt](../../../docs/results/2026/11-21/box-pressure-verification.json)
bind source,failed/final freezes,mathematical records and preservation. These
are normalized ideal-line bounds for authored error sets. Dimensional pressure,
metrology,pressure during closure,sharp positive peaks,physical valve/material
qualification and native consumer admission remain open. No operating authority
or recovered-laptop merge is supplied.
