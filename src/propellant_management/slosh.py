"""First rectangular-tank mode; assumed forcing gain and damping, not a CFD model."""

import math

G = 9.80665


def frequency(length, depth):
    k = math.pi / length
    return math.sqrt(G * k * math.tanh(k * depth))


def advance(state, omega, damping, target, dt):
    """RK4 for eta'' + 2*zeta*omega*eta' + omega²*eta = omega²*target."""
    def rhs(y):
        return (y[1], omega**2 * (target - y[0]) - 2 * damping * omega * y[1])
    def add(y, k, scale):
        return tuple(a + scale * b for a, b in zip(y, k))
    k1 = rhs(state)
    k2 = rhs(add(state, k1, dt / 2))
    k3 = rhs(add(state, k2, dt / 2))
    k4 = rhs(add(state, k3, dt))
    return tuple(y + dt * (a + 2*b + 2*c + d) / 6
                 for y, a, b, c, d in zip(state, k1, k2, k3, k4))


def exact_free(t, eta0, velocity0, omega, damping):
    wd = omega * math.sqrt(1 - damping**2)
    a = eta0
    b = (velocity0 + damping * omega * eta0) / wd
    return math.exp(-damping * omega * t) * (a * math.cos(wd*t) + b * math.sin(wd*t))
