# AE-08 replay verification · 30 December 2026

The [v2 study](../../../../successors/source-layout-v2/README.md) recovered all 1,830 entries in [the published revision](https://github.com/alvarovillalbaa/propellant-management/tree/446032739c9feb826a23fc246ce45f94cba4c80f). An independent comparison checked the path set and every Git blob against the export. The [observations](../../../../successors/source-layout-v2/results/study.json) report zero mismatches. All five [negative controls](../../../../successors/source-layout-v2/test_controls.py) and 17 project unit tests passed.

The pilot ledger differed under Python 3.12. All nine network-denied source export commands passed with Python 3.14, the interpreter recorded in the publication. The original ledgers and tolerances were preserved.

Use the [replay guide](../../../runbooks/frozen-replay.md) to reproduce the export. These checks cover the published software and synthetic evidence. The [study limitations](../../../../GAPS.md) still apply.
