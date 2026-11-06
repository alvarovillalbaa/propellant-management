"""Causal two-state observer and bounded readiness assessment."""

import math
from .slosh import G, advance


def supply(config, mass, temperature, eta, demand):
    """Full-request pressure margin and available flow at the pickup (SI units)."""
    f, g, c = config['fluid'], config['geometry'], config['consumer']
    h = mass / (f['density_kg_m3'] * g['length_m'] * g['width_m'])
    depth = h + eta - g['pickup_height_m']
    p = config['plenum_pressure_Pa_abs'] + f['density_kg_m3'] * G * depth
    margin = p - c['minimum_pressure_Pa_abs'] - config['resistance_Pa_s2_kg2'] * demand**2
    reasons = []
    if not f['temperature_range_K'][0] <= temperature <= f['temperature_range_K'][1]:
        reasons.append('property_temperature_out_of_domain')
    if not f['pressure_range_Pa_abs'][0] <= p <= f['pressure_range_Pa_abs'][1]:
        reasons.append('property_pressure_out_of_domain')
    if mass <= 0:
        reasons.append('nonpositive_inventory')
    if reasons:
        return {'status': 'indeterminate', 'reasons': reasons, 'flow_capacity_kg_s': 0.,
                'pressure_margin_Pa': margin, 'pressure_Pa_abs': p, 'wet_depth_m': depth}
    capacity = math.sqrt(max(0., p - c['minimum_pressure_Pa_abs']) / config['resistance_Pa_s2_kg2']) if depth > 0 else 0.
    ready = depth > 0 and margin >= 0 and c['temperature_range_K'][0] <= temperature <= c['temperature_range_K'][1]
    return {'status': 'feasible' if ready else 'infeasible',
            'reasons': [] if ready else ['consumer_pressure_temperature_or_wetting_constraint'],
            'flow_capacity_kg_s': capacity, 'pressure_margin_Pa': margin,
            'pressure_Pa_abs': p, 'wet_depth_m': depth}


class Observer:
    def __init__(self):
        self.state = (0., 0.)
        self.cov = (0.0001, 0., 0.01)  # eta variance, covariance, velocity variance
        self.last_timestamp = None

    def step(self, omega, damping, target, dt, measurement):
        self.state = advance(self.state, omega, damping, target, dt)
        # Linear transition obtained with the same stable integrator.
        zero = advance((0., 0.), omega, damping, 0., dt)
        col0 = advance((1., 0.), omega, damping, 0., dt)
        col1 = advance((0., 1.), omega, damping, 0., dt)
        a, b, c, d = col0[0]-zero[0], col1[0]-zero[0], col0[1]-zero[1], col1[1]-zero[1]
        p, r, q = self.cov
        p0 = a*a*p + 2*a*b*r + b*b*q + 2e-7*dt
        r0 = a*c*p + (a*d+b*c)*r + b*d*q
        q0 = c*c*p + 2*c*d*r + d*d*q + 2e-5*dt
        if measurement is not None:
            variance = 0.0005**2
            innovation = measurement['eta_m'] - self.state[0]
            k0, k1 = p0 / (p0+variance), r0 / (p0+variance)
            self.state = self.state[0]+k0*innovation, self.state[1]+k1*innovation
            self.cov = (p0*(1-k0), r0*(1-k0), q0-k1*r0)
            self.last_timestamp = measurement['timestamp_s']
        else:
            self.cov = p0, r0, q0

    def assess(self, config, mass, temperature, demand, now, missing, uncertainty_scale=3.):
        c = config['consumer']
        age = None if self.last_timestamp is None else now-self.last_timestamp
        radius = uncertainty_scale*math.sqrt(max(0., self.cov[0])) + config['sensor_bias_bound_m']
        metadata = {'consumer_version': c['version'], 'estimated_eta_m': self.state[0],
                    'estimated_velocity_m_s': self.state[1], 'covariance_mixed_SI': list(self.cov),
                    'eta_radius_m': radius, 'radius_kind': 'assumed covariance plus bounded bias; not calibrated coverage',
                    'measurement_age_s': age, 'missing_measurements': missing,
                    'valid_interval_s': [now, now if age is None else max(now, self.last_timestamp+c['max_observation_age_s'])]}
        if age is None or age > c['max_observation_age_s'] + 1e-9:
            return dict(metadata, status='indeterminate', reasons=['missing_or_stale_observation'])
        bounds = [supply(config, mass, temperature, self.state[0]+sign*radius, demand) for sign in (-1, 1)]
        if any(b['status'] == 'indeterminate' for b in bounds):
            return dict(metadata, status='indeterminate', reasons=['invalid_property_state'])
        if all(b['status'] == 'feasible' for b in bounds):
            return dict(metadata, status='feasible', reasons=[])
        if all(b['status'] == 'infeasible' for b in bounds):
            return dict(metadata, status='infeasible', reasons=['bounded_consumer_constraint'])
        return dict(metadata, status='indeterminate', reasons=['uncertainty_crosses_constraint'])
