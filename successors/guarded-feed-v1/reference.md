# Constructive delivery under the inherited water-proxy equations

The frozen [parent derivation](../interval-compliance-v1/reference.md) owns the
analytic damped slosh and variable-mass thermal solutions. Its directed Decimal
kernel, source physics and short-phase assumptions are reused without changes.
For each constant-flow interval, mass is exactly `m(t)=m0-q*t` and
`T'=[H-UA*(T-Ta)]/(cp*m)`. Outflow enthalpy is `q*cp*T`, so
`E1-E0=Qnet-Hout`, with `E=m*cp*T`. Rotation, phase change, compressible feed,
fluid inertia, pickup gas ingestion and plenum work remain outside the model.

## Authorize a prefix, then latch

A candidate segment uses the same interval-start state and constant proposed
flow throughout its local time coordinate. Its analytic whole-cell slosh
enclosure, affine mass and monotone temperature hull bound every time in the
closed segment. Consumer bounds are full-demand pressure after `R*q^2`, strict
pickup wetting, and temperature. Domain bounds are the inherited property,
inventory and small-slosh limits. Consumer bounds are required only while
positive flow is proposed; all domain bounds are always required. A zero-demand
or never-comparator segment does not constitute successful consumer service.

The recursive cover visits left children before right children. A complete
passing box authorizes that entire segment. A box that cannot pass is bisected
until the registered maximum depth. At the first unproved leaf `[a,b]`, only
the already proved union `[0,a]` executes. Thus no positive flow is assigned to
the rejected leaf. The final admitted state at `a` is enclosed from the original
interval-start state, not by integrating a hypothetical infeasible suffix.
The outlet latches shut at `a`; the remaining interval is recomputed with
`q=0`, beginning from that admitted state. Later scheduled intervals remain
closed. An unproved zero-flow domain leaf ends the modeled trajectory at its
left endpoint and leaves all later demand unmet. Initial domain violation or
uncertainty admits no trajectory and no outflow.

Every accepted segment includes both endpoints. The union therefore proves
constraints throughout the actually executed prefix. It does not prove that a
rejected leaf contains the first crossing: interval dependency and finite
resolution can cause an early stop. We retain the rejected whole-cell bounds
and its midpoint/end point margins. A strictly signed violating point is a
counterfactual witness under the proposed held flow; it is not an executed
state or a physical event. The rule uses only current interval inputs and its
known model, without future measurements. Perfect knowledge, advance computation,
instantaneous closing and no restart make it an ideal predictive comparator.

## Mass, service and numerical evidence

Delivered mass is the exact sum of `q*(b-a)` over executed segments. Scheduled
mass uses every original demand interval, including unexecuted suffixes.
`unmet=scheduled-delivered`; no infeasible counterfactual outflow enters either
ledger. End mass equals initial mass minus delivered mass exactly. Supply is
PASS only when the complete domain trajectory is proved and unmet mass is at
most the predeclared accounting tolerance. A proved complete trajectory with
unmet demand is FAIL. Missing domain continuation is INDETERMINATE even if a
service shortfall is known; the service and domain labels remain separate.

Depth 8 and depth 12 select different conservative policies. Their delivery
changes measure guard resolution, not physical convergence, prevalence or an
optimality gap. The first unproved leaf width is bounded by `dt/2^depth`;
neither that width nor its location bounds a real event time. No claim of
maximum feasible delivery or universal impossibility follows from latching.

An independent floating RK4 implementation advances the executed segments at
64 and 128 substeps, including the same flow switches. It checks mass,
temperature, displacement, velocity and separately integrated heat/enthalpy.
These are equation controls of this model, not an interval or physical proof.
The main audit independently rebuilds rational mass/time/service ledgers and
checks directed energy residuals. Its cover reconstruction shares the interval
kernel and policy implementation; it is not an independent formal checker.
