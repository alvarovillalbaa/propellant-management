# AE-08 — Vehicle-level liquid storage, feed, and transient management

**Proposed repository:** `propellant-management`  
**Status:** Proposed computational research, 2026-10-28; no hardware operating procedure or tested propellant system.  
**Intent source:** [eng-research, Aerospace table → Vehicle-level propellant management: feed, pressure, slosh, restart conditions](https://app.notion.com/p/402a1ee8bd068049accae3dcf68095ae). The row contains no vehicle, fluid, or operating-regime definition.

## 1. Resolve the source conflict explicitly

The page also says electric propulsion is common to aerospace projects. Battery-electric aircraft do not require a propellant-feed system, so this row cannot be integrated into that baseline without changing its meaning. Preserve it as a separate comparative branch for civilian aircraft liquid-fuel or hydrogen-storage studies, linked to AE-03. The first computational study uses a generic liquid system and normal-gravity aircraft maneuvers. Cryogenic hydrogen is a separately validated extension. A launch-vehicle or microgravity interpretation remains an open source decision and is outside this initial scope.

“Restart conditions” means the modeled availability of the storage/feed subsystem after a pause or transient: adequate declared flow, pressure, temperature, phase, and instrumentation state for a downstream consumer. It does not mean prescribing an engine ignition procedure. Explicitly define the consumer's boundary requirements before evaluating readiness.

The standalone product is a modular transient liquid-system simulator with uncertainty propagation and traceable readiness logic. It supports storage/feed trade studies independently of a complete aircraft model and can exchange tank/feed envelopes with other design tools. Potential commercial use is simulation and evidence reporting for qualified engineering teams; no operational reliability or customer demand is established.

## 2. Research questions and hypotheses

RQ1: when does a quasi-static tank/feed model misrepresent transient supply availability? RQ2: how do fill fraction, vehicle acceleration, thermal conditions, and sensor delay interact? RQ3: can an observer-based supervisory policy improve modeled continuity of supply over fixed logic without masking uncertainty?

H1: incorporating low-order slosh dynamics changes the predicted feed-margin distribution for selected maneuver classes. H2: thermal/phase effects become a dominant uncertainty for a cryogenic extension and cannot be represented as a constant liquid property. H3: a constrained state estimator improves readiness classification under bounded sensor noise but must abstain when state observability is insufficient. Null results or a finding that a simpler model is adequate within a narrow domain are valid thesis outcomes.

Research claims must remain specific to the selected geometry, fluid, acceleration regime, and model fidelity. A normal-gravity water surrogate can help examine geometry and numerical behavior, but it does not validate hydrogen thermodynamics or low-gravity acquisition behavior.

## 3. Model hierarchy and contracts

Build from zero-dimensional mass/energy balances to a lumped feed network, a reduced-order slosh model, and selected higher-fidelity reference cases. Add two-phase or cryogenic thermodynamics only after an audited property source and appropriate benchmark are selected. Freeze property-source versions and state their valid pressure/temperature ranges. Do not silently extrapolate properties or use a single density for incompatible phases.

[NASA SP-106](https://ntrs.nasa.gov/citations/19670006555) is a primary historical reference on liquid motion in containers [AER-S13]. Use selected analytic or experimental cases within their stated assumptions; its space-vehicle context does not automatically transfer to every civilian-aircraft system. [NASA's hydrogen-electric aircraft study](https://ntrs.nasa.gov/citations/20240008078) supplies integrated-system context [AER-S05], not validation data for a new tank model.

| Artifact | Required semantics |
|---|---|
| Storage configuration | Geometry reference, volume in m³, mass in kg, fill fraction, fluid/property source, wall/thermal assumptions, orientation |
| Boundary history | Time in s, acceleration in m/s² with frame, angular rate in rad/s, heat input in W, downstream demand in kg/s, ambient conditions |
| Network state | Absolute pressure in Pa, temperature in K, fluid mass in kg, phase/quality definition, flow in kg/s, uncertainty and sensor timestamps |
| Supply result | Demand met/unmet/indeterminate, minimum margin with units, durations, pressure/thermal excursions, numerical convergence flags |
| Readiness assessment | Consumer requirement version, estimated state and covariance, missing measurements, constraint decisions, valid time interval |

Use absolute versus gauge pressure explicitly. Tag acceleration frames and gravity conventions. Integrate mass flux with signs defined at each boundary. A negative modeled liquid inventory, invalid phase state, or unclosed balance causes a failed simulation status rather than a clipped “successful” result.

## 4. Baselines and experiment matrix

Compare a quasi-static no-slosh model, a reduced-order dynamic model, and a selected reference formulation or dataset. For supervisory logic, compare fixed threshold rules, a state-estimator-based deterministic policy, and only later a model-assisted high-level diagnostic policy. Deterministic limits and the simulator interface enforce admissible actions. A general language model cannot directly command physical feed hardware in this study.

Proposed generic experiment factors are 20%, 50%, and 80% fill fractions; three selected maneuver-frequency bands relative to the modeled first slosh mode; nominal and delayed sensing; and normal/perturbed thermal boundary conditions. These numbers describe a configurable simulation design, not real operating limits. Choose the actual acceleration amplitudes and fluid parameters only after selecting the benchmark and checking its applicability. Avoid publishing a grid detached from its physical validity domain.

Use a screening design before expensive high-fidelity cases. Select validation cases before model calibration. Include startup from a known state, demand interruption and resumption, a sensor bias, rapid demand change, and an out-of-domain thermal state. Keep demand traces and initial conditions identical between methods. Analyze slosh-model and supervisory-policy effects separately so a better controller is not credited for a more favorable plant model.

Metrics include mass-balance residual, integrated energy residual where modeled, dominant slosh frequency/damping error, supply interruption duration, unmet mass flow, minimum valid margin, and false-ready/false-not-ready classifications against a defined reference. Report indeterminate readiness separately. An overconservative policy may reduce false-ready events by never declaring readiness; plot that trade-off.

## 5. Evidence, calibration, and uncertainty

Digitized published curves require citation, coordinate extraction uncertainty, and a record of their original boundary conditions. Independent experiments or a validated higher-fidelity model may support specific comparisons, but cross-code agreement alone does not establish physical validation. Do not tune all damping, heat-transfer, and sensor parameters on the same traces later used to claim accuracy.

Split by complete transient family and geometry where feasible. Propagate uncertainty in damping, initial fill, sensor bias, thermal boundary conditions, and property correlations. Use joint parameter uncertainty where parameters were fitted together. Report confidence or credible intervals with the method identified; a deterministic parameter sweep produces a sensitivity range, not automatically a statistical confidence interval.

Numerical convergence, parameter identifiability, and physical validity are separate findings. If observations cannot distinguish damping from sensor filtering, the final report must identify that ambiguity and the additional measurement that would resolve it. For cryogenic extensions, the evidence plan must address the thermophysical and phase-change phenomena actually included; a liquid-only benchmark cannot support broad restart-readiness claims.

## 6. Acceptance gates

All numeric tolerances are proposed research assumptions to be justified at preregistration:

- **AE-08-R1:** Fluid, vehicle class, gravity/acceleration regime, and consumer requirements are explicitly selected. Unresolved cryogenic or launch-vehicle branches remain marked as deferred.
- **AE-08-R2:** Analytic closed-system fixtures conserve mass within 0.1%; energy fixtures, where energy is modeled, meet the same provisional arithmetic tolerance. Dynamic cases require a convergence study and a justified residual budget.
- **AE-08-R3:** Selected benchmark frequency and damping comparisons receive a preregistered tolerance; a provisional 5% frequency threshold is only an initial screening assumption, not universal physical accuracy.
- **AE-08-R4:** Every requested flow/readiness result is feasible, infeasible, or indeterminate with reasons. Invalid property states and stale observations cannot yield a successful readiness flag.
- **AE-08-R5:** At least one held-out transient family and one deliberate out-of-domain case are reported for each claimed model domain. Physical validation claims require independent observations.
- **AE-08-R6:** The report preserves uncertainty, failed runs, and negative hypotheses. A finding that the available model cannot support readiness decisions is an acceptable research result and restricts the exported artifact accordingly.

## 7. Reuse, repository structure, and delivery

Require FND-01 `research-contracts`. Consume optional mission and propulsion-demand artifacts from AE-03 `propulsion-architectures` and vehicle acceleration histories from AE-06 `coupled-flight-validation`. Publish storage/feed margins and applicability cards back as frozen artifacts. AE-05 `propulsion-durability` may consume supply-interruption stress histories only after checking its degradation model. EN-04 `thermal-efficiency` can exchange generic thermal submodels with separate application-domain validation.

AI-01 `evaluation-lab` can compare estimators, AI-02 `factuality-uncertainty` can audit readiness claims, and AI-03 `data-feedback` can curate benchmark observations. FND-02 `decision-runtime` is optional for a bounded diagnostic assistant, not a prerequisite for the physical model. These relationships create reuse without circular imports or required live services.

Proposed structure: `src/balances/`, `src/network/`, `src/slosh/`, `src/thermal/`, `src/observers/`, `fluid_cards/`, `geometry_cards/`, `benchmarks/`, `experiments/`, `validation/`, and `thesis/`.

1. **AE-08-T1:** Resolve fluid/platform interpretation and choose a documented benchmark domain.
2. **AE-08-T2:** Implement conserved balances, unit/frame checks, and quasi-static baselines.
3. **AE-08-T3:** Add reduced-order transients and uncertainty-aware state estimation.
4. **AE-08-T4:** Run matched held-out comparisons, readiness classification, and out-of-domain tests.
5. **AE-08-T5:** Publish model cards, reusable transient envelopes, thesis, and the specific evidence gaps required for a later extension.

Any future physical liquid or cryogenic campaign needs a separate facility-specific engineering program. This repository specification supplies computational questions and evidence requirements, not a fabrication or operating recipe.
