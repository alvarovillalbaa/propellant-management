# Matched-state pressure settling under linear friction

Last updated: 2026-11-22

Version `ae08/damped-tail/1.0.0`. The [protocol](protocol.json) retains all
850 accepted closure fields, four friction-rate cards and four pressure caps.
The [derivation](reference.md) supplies uniform energy/graph decay and a
whole-space, all-future pressure envelope. The
[findings](../../docs/results/2026/11-22/damped-tail-findings.md) retain 3,400
state/rate roles and 13,600 caps. All 7,200 positive-friction/nonzero-state/
positive-cap roles have sufficient settling horizons, including 2,202
comparisons with positive-cap recurrence in the old lossless model. Source
states are reused, not independent observations.

The frictional dynamics begin at the old lossless closure states by assumption.
No damped closure process or physical wall shear is identified. Positive-cap
horizons are conservative sufficient bounds in normalized time, not minimum
physical settling times. Old lossless fields, boxes, outcomes and failures remain.

Both complete Python 3.11/3.12 study/audit replays, 32 controls per runtime,
29 whole-record refusals against a reused complete secondary reconstruction,
eight derived FND artifacts and seven native checks pass. The independent
audit directly integrates 4,250 generator energies across 90,930 field/rate
cells, without a future time-grid approximation.
