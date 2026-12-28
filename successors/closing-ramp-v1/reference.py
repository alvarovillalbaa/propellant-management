"""Exact reciprocal-mass series and separately written floating ODE controls."""
from fractions import Fraction as F
from math import comb
import math


def integral(mass, flow, rate, time, terms=32):
    """Rational geometric-series enclosure, independent of atan/sqrt code."""
    mass, flow, rate, time = map(F, (mass, flow, rate, time))
    if mass <= 0 or flow < 0 or rate < 0 or time < 0 or rate * time > flow:
        raise ValueError('invalid decreasing-flow segment')
    loss = flow * time - rate * time * time / 2
    x = loss / mass
    if not 0 <= x <= F(1, 20):
        raise ValueError('short ramp required for fixed geometric certificate')
    A, B = flow * time / mass, -rate * time * time / (2 * mass)
    partial = sum((sum((F(comb(n, k)) * A ** (n-k) * B ** k / (n+k+1) for k in range(n+1)), F(0)) for n in range(terms+1)), F(0)) * time / mass
    tail = time / mass * x ** (terms+1) / (1-x)
    return partial, partial + tail


def replay(case, seed, rows, subdivisions):
    c = case['config']; g = c['geometry']; cp = c['fluid']['heat_capacity_J_kgK']
    def mid(box):
        return float((F(box[0]) + F(box[1])) / 2)
    mass = float(F(seed['mass_after_kg_exact'])); temperature = mid(seed['temperature_after_K'])
    eta, velocity = [mid(v) for v in seed['state_after']]
    omega = math.sqrt(9.80665 * math.pi / g['length_m'] * math.tanh(math.pi * g['height_m'] * c['fill_fraction'] / g['length_m']))
    results = []
    for row in rows:
        boundary = case['boundary'][row['interval_index']]
        duration = float(F(row['duration_exact'])); flow = float(F(row['flow_start_kg_s_exact'])); slope = float(F(row['closing_rate_kg_s2_exact']))
        step = duration / subdivisions; y = [mass, temperature, eta, velocity, 0., 0.]
        target = -g['length_m'] * boundary['acceleration_x_m_s2'] / (2 * 9.80665)
        def rate(t, state):
            m, T, e, v, _, _ = state; q = flow - slope * t
            heat = boundary['heat_W'] - c['UA_W_K'] * (T - boundary['ambient_temperature_K'])
            return [-q, heat / (cp*m), v, omega*omega*(target-e)-2*c['damping_ratio']*omega*v, heat, q*cp*T]
        for j in range(subdivisions):
            t = j * step; a = rate(t, y)
            b = rate(t+step/2, [v+step*k/2 for v,k in zip(y,a)])
            d = rate(t+step/2, [v+step*k/2 for v,k in zip(y,b)])
            e = rate(t+step, [v+step*k for v,k in zip(y,d)])
            y = [math.fsum([v, step*(k+2*l+2*n+p)/6]) for v,k,l,n,p in zip(y,a,b,d,e)]
        mass, temperature, eta, velocity, heat, outflow = y
        results.append(dict(zip(['mass','temperature','eta','velocity','heat','outflow'], (format(v,'.17g') for v in y))))
    return results

