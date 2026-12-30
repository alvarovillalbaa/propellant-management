# Working in propellant-management

Last updated: 2026-11-06

Implement AE-08 only. Read README.md, docs/references/method.md and the frozen
protocol before changing calculations. Python 3.11+ standard library, offline.
No hardware, ignition procedures, cryogenic properties or operational authority.
Preserve protocols, freezes, ledgers and negative findings; corrections require
a new version. Numerical reference agreement is not physical validation.

Required checks: T2 unit fixtures, analytic oscillator benchmarks, independent
Decimal balances, timestep convergence, pilot/main replay, output validation,
FND-01 interchange/tamper checks, gitless network-denied export, diff --check.
Do not install environments or run large builds while Storage Guard fails.
Evidence belongs in docs/results/YYYY/MM-DD/. User authorized this one-spec
implementation, commits, private publication and integration without review.

Current study is main-v2. V1 is superseded because twelve low-damping cases
missed its numerical budget. Replay original sources with replay_pilot.py and
replay_main_v1.py; do not use current code to rewrite those original ledgers.
All 216 corrected cases must pass step convergence; tolerances remain unchanged.

For frozen commands, follow the [replay guide](docs/runbooks/frozen-replay.md).
Preserve the [source-layout-v2 freeze](successors/source-layout-v2/freeze.json) and prior evidence.
