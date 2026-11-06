"""Reproduce a standalone consumer example and thesis from frozen results."""

import argparse
from common import ROOT,read,write,check_freeze
from propellant_management import simulate


def deliver(check=False):
    check_freeze('main-v2')
    write('examples/transient.json',simulate(read('examples/case.json'),'reference','observer'),check)
    a=read('reports/main-v2/analysis.json');p=a['primary'];arms=a['arms'];m=a['model_effect']
    rows=['| Model/policy | Failed runs | Delivered fraction | False-ready rate | Indeterminate rate |',
          '|---|---:|---:|---:|---:|']
    for key,s in arms.items():rows.append(f'| {key} | {s["failed"]} | {s["delivered_fraction"]:.6f} | {s["false_ready_rate"]:.6f} | {s["indeterminate_rate"]:.6f} |')
    text=f'''# AE-08: liquid storage, feed and transient screening

Last updated: 2026-11-06

## Question and scope

Does a first-mode slosh model change modeled supply availability, and can a
bounded observer improve readiness classification over a fixed rule? This is
normal-gravity, small-motion, rectangular-tank water-proxy research. Every
property, damping, sensor and consumer choice is conditional. No physical data
were acquired. Cryogenic H2 is deferred and its hypothesis remains untested.

## Method and protocol lineage

Six pilot cases use a sine family and 0.5 m geometry. The original 0.1 s dynamic
integrator failed its preregistered 2e-6 m convergence budget. Its source, ledger,
analysis and failure are preserved and recomputed with replay_pilot.py. Pilot
screening selected four internal substeps for the dynamic arm and sixteen for
the numerical reference before main execution. The 0.1 s boundary sampling and
original tolerances were retained. Main source and inputs were frozen together.
The full-grid closure audit found twelve low-damping v1 cases exceeding the
2e-6 m numerical budget (maximum 2.55044e-6 m). V1 source, ledger, analysis,
thesis and failed audit remain preserved. Corrected v2 uses eight dynamic
substeps and the same sixteen-step reference; it reuses every v1 case and
scientific threshold. Full-grid convergence checks 8/16/32 against 64.
This is a numerical correction, not independent confirmation or policy tuning.

Main exhaustively screens 216 authored cases: three fills, three frequency
ratios, two sensor delays, two thermal boundaries, two joint fill/damping/bias
vertices and three held-out transient families at 0.6 m length. Families include
demand pause/resumption, a rapid demand change and biased/dropout sensing.
Startup is known zero slosh. Six matched arms give 1296 scheduled attempts.
Five additional deliberately invalid/stale probes are retained separately.
No providers, model calls or purchased spend occur. This grid supports
sensitivity findings, not population power, confidence or reliability claims.

Slosh formulation, causal observation timing, exact-meter assumptions, lumped
feed resistance and thermal energy boundary are in docs/references/method.md.
The reference refines the same equations and is not a physical or CFD oracle.
The plant changes only when the policy gate changes delivered flow; all other
initial and boundary histories are matched. Policy effects use the reference
plant; model effects use the always-open policy.

## Results

{chr(10).join(rows)}

Primary false-ready reduction (fixed minus observer) is
{p['false_ready_reduction']:.8f}; delivered-fraction change is
{p['delivered_fraction_change']:.8f}. The joint target requires at least 0.01
absolute false-ready reduction with no more than 0.02 lost delivered fraction.
**{p['conclusion']}.** The never-ready comparator explicitly retains its lost
delivery. Abstention does not count as a correct readiness decision.

Dynamic minus quasi-static minimum pressure-margin change has mean
{m['mean_minimum_margin_change_Pa']:.6f} Pa and deterministic range
{m['range_minimum_margin_change_Pa']}. This is a conditional model sensitivity,
not empirical proof of the slosh hypothesis. Full per-case differences, failure
counts, unmet mass, interruption duration and sensor abstentions are retained
in analysis.json and the complete compressed ledger.

The covariance and parameter vertices represent assumptions. Reported ranges
are not confidence intervals. Covariance coverage and operational robustness
are unverified. Damping cannot be identified separately from sensor filtering
with the available authored level-only evidence.

## Verification and reuse

The verification receipt independently recomputes mass and thermal energy
balances using Decimal over every executed interval. Closed-system fixtures
check conserved mass and heating energy; an exact damped oscillator checks
frequency/damping implementation. Representative cases from every held-out
family/fill/frequency/uncertainty combination compare 8/16/32 internal substeps against 64.
Time-boundary event sampling itself is not refined or validated by that check.
Invalid thermal, phase, acceleration and frame inputs return indeterminate
supply with reasons. Stale sensors cannot open a guarded policy gate.

FND-01 envelopes bind the source/input/protocol/environment and output hashes.
The standalone transient example includes estimated covariance, consumer
version, missing observations, validity intervals and constraint decisions.
Optional AE-03/AE-06/AE-05 consumers must check the applicability card rather
than infer cross-domain validity. No sibling import or live service is required.

## Limits and next evidence

The proxy excludes viscosity/property variation, pressure-regulator dynamics,
feed inertia, three-dimensional/nonlinear waves, gas ingestion, boiling,
cavitation, cryogenics, engine ignition and low gravity. Small-motion and
inventory-change guards restrict the exported model; they are not physical
operating limits. Input sampling can miss between-boundary events. Model
discrepancy and observer coverage are unknown.

A later physical program needs audited property sources, known sensor response,
independent synchronized motion/level/pressure/flow observations, separate
damping identification and a geometry/family-held-out benchmark. Hydrogen
would additionally need phase and heat-transfer evidence. This release supplies
no fabrication or operating procedure. User deferred human research review.
Fresh installation, hosted CI, hardware readiness and product qualification
remain unverified.
'''
    path=ROOT/'reports/thesis.md';data=text.encode()
    if check:
        if path.read_bytes()!=data:raise ValueError('thesis differs')
    else:path.write_bytes(data)
    print('consumer example and thesis reproduced')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();deliver(a.check)
