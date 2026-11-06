# One-spec selection and preflight

AE-08 selected from eng-research-specs-2026-10-28.zip. Local inventory on
2026-11-06 found separate repositories for the other nineteen proposed names,
and no propellant-management repository. Relevant dependencies: FND-01 source
revision 0060f9af3a4158136b546f2b8ca195c49182d498; AE-03 and AE-06 have local
integrated release receipts. Their mission histories are optional, not required
for the synthetic standalone baseline. No sibling worktree was changed.

Portfolio root is not Git. Created one small isolated repository for AE-08.
Storage Guard: 28.6 GiB free; 34.0 GiB required including reserve. No exception,
dependency installation, environment, large worktree, database or app build.
Reuse installed Python for bounded source/fixtures/results. GitHub CLI token is
invalid and shell DNS unavailable; use connected GitHub and browser capabilities
for authorized private publication. Neither condition authorizes bypassing gates.

Initial T2 unit run: 16 passed, 1 failed. The domain-failure fixture used constant
acceleration that stayed within the linear limit. Corrected the fixture to
resonant forcing; model limits were unchanged. This happened before either
study freeze or study outcomes. No protocol deviations or threshold tuning.

Pilot v1 subsequently failed its 2e-6 m numerical convergence gate. Archived
the exact frozen source in source_exports/pilot-v1-source.json.gz and the
failure receipt beside this file. Six pilot convergence sweeps selected four
dynamic and sixteen reference internal substeps before main was frozen or run.
Main retains the original tolerances; the original pilot remains a failed
screening result. Current replay_pilot.py uses the archived source, not v2 logic.
