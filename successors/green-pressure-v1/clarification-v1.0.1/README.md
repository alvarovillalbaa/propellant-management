# Clarified direction of interval inclusion

Last updated: 2026-11-20

This is a post-outcome documentation clarification of
[Green-pressure1.0.0](../README.md). The original frozen
[reference](../reference.md) says that the finer audit cover "contains each
primary global kernel interval". The direction is reversed in that sentence.
The correct statement is:

**The finer audit enclosure is contained in the primary enclosure. Both
enclose the same exact global Green diagonal supremum.**

The audited inequalities are primary_lower<=audit_lower<=audit_upper<=primary_upper.
The primary lower witness is checked separately against its exact point
evaluation. The written fundamental solutions,positive covers,source inputs,
candidate bounds,cap/order decisions and both executables already use this
correct direction. No scientific computation,report or threshold is changed.
This is not a new empirical confirmation or a replacement first outcome.

The [deviation](deviation.json) binds the unchanged original freeze,study and
audit. The [clarification freeze](freeze.json) binds these added documents.
Use the original [protocol](../protocol.json),[complete report](../results/study.json)
and [audit](../results/audit.json),with
[findings](../../../docs/results/2026/11-20/green-pressure-findings.md).
All physical,step,preclosure,continuous-k and native-admission limits remain.
