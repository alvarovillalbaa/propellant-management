# Replay frozen studies

## Current checkout

From the repository root, use Python 3.11 or later with the standard library. The [v2 study](../../successors/source-layout-v2/README.md) checks the full published inventory. The stage command verifies it again while writing a new directory. No Git history, credentials or network access are needed for this step.

~~~sh
python3 -B successors/source-layout-v2/study.py replay
python3 -B successors/source-layout-v2/test_controls.py
work=$(mktemp -d)
python3 -B successors/source-layout-v2/study.py stage "$work/propellant-management" && cd "$work/propellant-management"
~~~

Use the [original commands](https://github.com/alvarovillalbaa/propellant-management/blob/446032739c9feb826a23fc246ce45f94cba4c80f/README.md) inside the export. Stop on any error. Keep outputs separate from archived results. A frozen command that reads Git history needs a separate clone at [the original revision](https://github.com/alvarovillalbaa/propellant-management/tree/446032739c9feb826a23fc246ce45f94cba4c80f) with tree `cb3cea84c31172760e97d94700d5e12d0df40b9e`. Supply any authorized sibling repositories or original owner records at their specified revisions. A public projection cannot replace an original.

For the AE-08 numerical replay, use Python 3.14 as recorded in the [original export receipt](../results/2026/11-06/source-export-v2.json). Python 3.12 failed the compressed pilot ledger comparison in the [replay check](../results/2026/12-30/source-layout-v2.md).

## Bound inputs

The [complete mapping](../../successors/source-layout-v2/bindings.json) also covers earlier publication moves and exact snapshots of edited files. Each row below opens the original and the corresponding input in this revision. Update the [live source register](../../SOURCES.md) separately.

| Published name | Current input |
| --- | --- |
| [docs/sources/00-portfolio-architecture.md](https://github.com/alvarovillalbaa/propellant-management/blob/446032739c9feb826a23fc246ce45f94cba4c80f/docs/sources/00-portfolio-architecture.md) | [docs/provenance/00-portfolio-architecture.md](../../docs/provenance/00-portfolio-architecture.md) |
| [docs/sources/01-research-method.md](https://github.com/alvarovillalbaa/propellant-management/blob/446032739c9feb826a23fc246ce45f94cba4c80f/docs/sources/01-research-method.md) | [docs/provenance/01-research-method.md](../../docs/provenance/01-research-method.md) |
| [docs/sources/02-interface-contracts.md](https://github.com/alvarovillalbaa/propellant-management/blob/446032739c9feb826a23fc246ce45f94cba4c80f/docs/sources/02-interface-contracts.md) | [docs/provenance/02-interface-contracts.md](../../docs/provenance/02-interface-contracts.md) |
| [docs/sources/03-execution-plan.md](https://github.com/alvarovillalbaa/propellant-management/blob/446032739c9feb826a23fc246ce45f94cba4c80f/docs/sources/03-execution-plan.md) | [docs/provenance/03-execution-plan.md](../../docs/provenance/03-execution-plan.md) |
| [docs/sources/04-decisions-and-assumptions.md](https://github.com/alvarovillalbaa/propellant-management/blob/446032739c9feb826a23fc246ce45f94cba4c80f/docs/sources/04-decisions-and-assumptions.md) | [docs/provenance/04-decisions-and-assumptions.md](../../docs/provenance/04-decisions-and-assumptions.md) |
| [docs/sources/AE-08-propellant-management.md](https://github.com/alvarovillalbaa/propellant-management/blob/446032739c9feb826a23fc246ce45f94cba4c80f/docs/sources/AE-08-propellant-management.md) | [docs/provenance/AE-08-propellant-management.md](../../docs/provenance/AE-08-propellant-management.md) |
| [docs/sources/source-register.json](https://github.com/alvarovillalbaa/propellant-management/blob/446032739c9feb826a23fc246ce45f94cba4c80f/docs/sources/source-register.json) | [docs/provenance/source-register.json](../../docs/provenance/source-register.json) |
