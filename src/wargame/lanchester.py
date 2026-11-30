"""Deterministic Lanchester attrition models (Lanchester, 1916).

dB/dt = -r * R^p * B^q + reinf_b(t),  dR/dt = -b * B^p * R^q + reinf_r(t)

* square law (aimed fire):    p=1, q=0
* linear law (area fire):     p=1, q=1
* logarithmic law:            p=0, q=1
Combat stops at a breakpoint (fraction of initial strength) or time limit.
"""
import numpy as np
from scipy.integrate import solve_ivp


def lanchester(B0, R0, b, r, law="square", t_max=100.0, breakpoint=0.3, reinf_b=None, reinf_r=None,
               n_points=400):
    """Return dict(t, B, R, winner, t_end). ``b``: Blue's per-unit effectiveness against Red."""
    p, q = {"square": (1, 0), "linear": (1, 1), "log": (0, 1)}[law]
    fb = reinf_b or (lambda t: 0.0); fr = reinf_r or (lambda t: 0.0)

    def rhs(t, y):
        Bv, Rv = np.maximum(y, 0)
        return [-r * Rv ** p * Bv ** q + fb(t), -b * Bv ** p * Rv ** q + fr(t)]

    def broke_b(t, y): return y[0] - breakpoint * B0
    def broke_r(t, y): return y[1] - breakpoint * R0
    broke_b.terminal = broke_r.terminal = True
    sol = solve_ivp(rhs, (0, t_max), [B0, R0], events=[broke_b, broke_r], dense_output=True,
                    max_step=t_max / n_points)
    Bf, Rf = sol.y[:, -1]
    if sol.t_events[0].size:
        winner = "red"
    elif sol.t_events[1].size:
        winner = "blue"
    else:
        winner = "draw"
    return {"t": sol.t, "B": sol.y[0], "R": sol.y[1], "winner": winner, "t_end": sol.t[-1],
            "B_end": Bf, "R_end": Rf}


def square_law_survivors(B0, R0, b, r):
    """Closed-form square-law result to annihilation: survivors of the stronger side.
    Blue wins iff b*B0² > r*R0² (fighting strength = effectiveness × numbers²)."""
    s = b * B0 ** 2 - r * R0 ** 2
    return ("blue", np.sqrt(s / b)) if s > 0 else ("red", np.sqrt(-s / r)) if s < 0 else ("draw", 0.0)
