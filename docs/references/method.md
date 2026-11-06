# Model, interfaces and evidence boundary

Last updated: 2026-11-06

This AE-08 interpretation separates the liquid branch from battery-electric
aircraft. The platform is a hypothetical civilian aircraft liquid-system
computational surrogate. Fluid is an authored water-like proxy, not a fuel.
Cryogenic hydrogen, launch vehicles, microgravity, compressible/two-phase flow
and rotational maneuvers remain deferred. Consumer v1 requires 101200 Pa absolute,
290–300 K and the requested boundary flow. These are research assumptions.

The source [NASA SP-106](https://ntrs.nasa.gov/citations/19670006555), section 2.2,
supplies linear rectangular-container modal theory. With tank length L and
depth h, the selected first-mode angular frequency is
`omega² = g*pi/L*tanh(pi*h/L)`. This inviscid, small-motion eigenfrequency
does not determine viscous damping, pickup wetting or feed readiness.
The executable formulation adds assumed damping and forcing:
`eta'' + 2*zeta*omega*eta' + omega²*eta = omega²*(-L*ax/(2*g))`.
The static equilibrium gain represents wall tilt; one-mode forced wall motion
is an approximation. No curve was digitized or damping fitted.

Coordinates are tank x-forward, z-up, gravity `(0,0,-9.80665)` m/s².
Boundary acceleration excludes gravity. Pickup depth is
`mass/(rho*L*width) + eta - pickup_height`. The plenum is externally regulated
at the declared absolute pressure; pneumatic/compressor energy is outside the
boundary. At requested flow q, pressure is
`Pplenum + rho*g*pickup_depth - R*q²`. Available flow is limited by the
consumer pressure and pickup wetting. This lumped resistance has no fluid
inertia, cavitation or gas ingestion model. Negative margins are retained.

`m_next = m - q*dt`; `E = m*cp*T`.
`E_next = E + (heat - UA*(T-Tambient))*dt - q*cp*T*dt`.
Outflow is positive leaving the tank. Each thermal substep removes old-state
enthalpy and then applies net heat. This first-order thermal discretization is
checked separately for convergence. Slosh uses RK4, with eight internal substeps
in the corrected dynamic arm and sixteen in the reference. The full main-v2
grid checks 8/16/32 against 64 after twelve low-damping v1 cases failed the
original 2e-6 m budget. The coarse boundary inputs
are zero-order-held identically across all substeps and models. Flow capacity
and supervisory actions are sampled at each 0.1 s boundary and held for that
interval; between-boundary constraint events are unresolved. Fine-step
reference only refines internal slosh/thermal integration, not event sampling.

Frequency is frozen at initial fill. A run fails rather than clipping when
inventory changes by >2%, linear elevation exceeds 15% of minimum depth or
freeboard, properties leave their card, input frames/units are invalid, or a
numerical state is invalid. These are selected model-domain checks, not proven
physical operating limits. Constant properties apply only within 288–303 K and
90000–130000 Pa absolute. A liquid-only phase tag is required.

The fixed rule reads the latest arrived pickup-level measurement. The observer
propagates eta/velocity and a 2x2 covariance, then updates with a new, sufficiently
fresh level. Noise variance, process covariance and bias bound are declared
assumptions. Its radius is `scale*sqrt(P_eta_eta)+bias_bound`; feasible requires
both endpoint constraints to pass, infeasible both to fail, otherwise it abstains.
Mass and temperature are assumed metered exactly. Sensor bias/damping/fill are
varied jointly; this is sensitivity analysis, not calibrated inference.
All policies reject missing or >0.3 s old observations. The unconditional
always/never comparators are labeled as such. Only reference-plant policies
are compared for policy effects; quasi-static/dynamic/reference always-open
arms isolate model effects. Gates change actual outflow and subsequent mass.

The mathematical reference is an exact damped oscillator with known initial
state, plus a fine-step version of the same forced model. There is no independent
experimental or validated higher-fidelity plant. Damping identifiability and
physical readiness remain unproven. Resolving damping versus sensor-filter lag
requires independent synchronized motion/level observations and known sensor
dynamics, followed by a separate group-held-out physical benchmark.

`simulate(case, model, policy, substeps=None, uncertainty_scale=3)` accepts the
versioned case in [examples/case.json](../../examples/case.json); `validate_case`
checks units, frames, time ordering and domain. Model names are quasi-static,
dynamic and reference; policies are always, fixed, observer and never.
`validate_result` checks domain output semantics. The result contains all
intervals executed, start/end mass and thermal energy, signed heat/enthalpy,
flow, eta/velocity, absolute pressure and pressure margin, consumer decisions,
covariance, missing measurements and validity interval. Values are SI.

Every scheduled case/arm is retained, including deliberate domain failures.
Unexecuted requested mass is counted as unmet; supply is indeterminate on
failed simulation. Confusion uses the plant's full-request constraint at each
boundary, before the policy action. False-ready rate uses all scheduled
boundaries, with abstentions and false-not-ready reported separately. The
never-ready comparator exposes lost delivery. These are numerical labels.

Pilot uses sine transients at 0.5 m length. Main holds out three transient
families and 0.6 m geometry. Inputs are paired across models/policies; complete
factorial cases and their timestamps are not independent operational trials.
Report deterministic ranges, no population confidence intervals. H2 is untested.

FND-01 v0.1.0 [contracts](../../results/contracts-v2) bind exact raw payload hashes,
source revision, protocol and environment. Optional AE-03/AE-06/AE-05 consumers
must check applicability and units before importing; no sibling software is
required by the simulator. This release uses synthetic demand/acceleration
instead of importing a mismatched flight or propulsion domain.
