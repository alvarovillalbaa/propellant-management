# Energy-forced recurrent pressure after closure

Version `ae08/recurrent-pressure/1.0.0`, 2026-11-21.

The [protocol](protocol.json) and [derivation](reference.md) ask what pressure
must recur in future windows of the unchanged lossless line. All 850 accepted
fields, 425 smoothing pairs and 4,250 continuous error boxes remain. Old
pressure uppers and closure refutations are retained, including a possible
null incremental result from the new invariant lower.

The first complete study and separate audit pass. The new lower improves 192
closure-based point lowers and refutes 89 previously unresolved continuous-box
cap roles. All 2,045 old universal certificates and 11,595 closure refutations
remain; 3,271 roles remain unresolved. The 89 gains are BOX roles: five at
1/1000 and 84 at 1/100. TRIANGLE retains its old cap decisions.

For E=(1/2) integral(p^2/Z+ZQ^2), H=integral(1/Z), and
D=integral[(integral_0^x Z)/Z], every postclosure window of length N sqrt(D)
has squared pressure-magnitude supremum at least E/H*(1-1/N), N>=1.
This gives 1,534 strict point-cap recurrence certificates; 200 zero-state cap
roles remain identically zero and 1,666 are not decided by this lower.

See the [findings](../../docs/results/2026/11-21/recurrent-pressure-findings.md),
[complete study](results/study.json), [audit](results/audit.json) and
[canonical owner receipt](../../docs/results/2026/11-21/recurrent-pressure-verification.json).
Both Python 3.11/3.12 complete replays, 32 controls per runtime, 22 full-audit
corruption refusals, seven derived FND records and seven native checks pass.

These are reused source fields in an ideal lossless model. The normalized
pressure perturbation is not dimensional or thermodynamic absolute pressure;
the sufficient window is not a physical first-violation time. Future trajectories,
physical damping, dimensional surge and native admission remain unidentified.
Archived-source replay and fresh export/installation remain storage-gated.
The full portfolio goal remains active.
