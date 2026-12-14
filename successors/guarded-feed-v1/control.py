"""Independent RK4 of the actually executed switched-flow tape, T2 only."""
import math

def replay(case, segments, subdivisions):
    c = case['config']; g = c['geometry']; fluid = c['fluid']; cp = fluid['heat_capacity_J_kgK']
    mass = g['length_m'] * g['width_m'] * g['height_m'] * c['fill_fraction'] * fluid['density_kg_m3']
    temperature = c['initial_temperature_K']; eta = velocity = 0.
    omega = math.sqrt(9.80665 * math.pi / g['length_m'] * math.tanh(math.pi * g['height_m'] * c['fill_fraction'] / g['length_m']))
    zeta = c['damping_ratio']; rows = []
    from fractions import Fraction
    for row in segments:
        boundary = case['boundary'][row['interval_index']]
        duration = float(Fraction(row['local_duration_exact'])); flow = float(Fraction(row['flow_kg_s_exact']))
        initial_mass = mass; step = duration / subdivisions; y = [temperature, eta, velocity, 0., 0.]
        target = -g['length_m'] * boundary['acceleration_x_m_s2'] / (2 * 9.80665)
        def rate(t, state):
            T, e, v, _, _ = state
            heat = boundary['heat_W'] - c['UA_W_K'] * (T - boundary['ambient_temperature_K'])
            return [heat / (cp * (initial_mass - flow * t)), v, omega * omega * (target - e) - 2 * zeta * omega * v, heat, flow * cp * T]
        for j in range(subdivisions):
            t = j * step; k1 = rate(t, y)
            k2 = rate(t + step / 2, [a + step * b / 2 for a, b in zip(y, k1)])
            k3 = rate(t + step / 2, [a + step * b / 2 for a, b in zip(y, k2)])
            k4 = rate(t + step, [a + step * b for a, b in zip(y, k3)])
            y = [math.fsum([a, step * (b + 2 * d + 2 * e + f) / 6]) for a, b, d, e, f in zip(y, k1, k2, k3, k4)]
        temperature, eta, velocity, heat, out = y; mass = initial_mass - flow * duration
        rows.append({'mass': format(mass, '.17g'), 'temperature': format(temperature, '.17g'), 'eta': format(eta, '.17g'), 'velocity': format(velocity, '.17g'), 'heat': format(heat, '.17g'), 'outflow': format(out, '.17g')})
    return rows
