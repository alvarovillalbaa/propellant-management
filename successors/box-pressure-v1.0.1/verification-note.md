# Canonical verification counts

Date: 2026-11-21. This post-run clarification corrects control-count prose in
the immutable reference.mdand deviation.md. Their phrase24original controls
was an authoring miscount. The actual captured unittest outputs establish
**23original controls and25accepted controls per runtime**,the latter adding
exactly two transport-contract regressions. No test was removed or skipped.

The canonical counts come from
[original development](../../docs/results/2026/11-21/box-pressure-development.json)
and [accepted development](../../docs/results/2026/11-21/box-pressure-v101-development.json).
Both existing Python3.11/3.12runs pass. Source files,freezes,numerical protocols,
matrix,upper bounds and decisions remain unchanged. This note supersedes only
the earlier prose number;the owner/portfolio receipts bind the actual counts.
