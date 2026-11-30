"""Stochastic attrition: the same physics as Lanchester, but with chance.

Discrete-time binomial model: each surviving shooter kills an enemy with
probability ``pk`` per time step (aimed fire), so outcomes are distributions —
win probability, survivor spread and duration — which is what decision-makers
should see instead of a single deterministic number.
"""
import numpy as np
import pandas as pd


def stochastic_battle(B0, R0, pk_b, pk_r, breakpoint=0.3, max_steps=500, rng=None):
    rng = rng or np.random.default_rng()
    B, R = int(B0), int(R0)
    for step in range(1, max_steps + 1):
        kills_on_r = rng.binomial(B, pk_b)
        kills_on_b = rng.binomial(R, pk_r)
        B, R = max(B - kills_on_b, 0), max(R - kills_on_r, 0)
        b_broke, r_broke = B <= breakpoint * B0, R <= breakpoint * R0
        if b_broke or r_broke:
            winner = "draw" if (b_broke and r_broke) else ("blue" if r_broke else "red")
            return {"winner": winner, "steps": step, "B_end": B, "R_end": R}
    return {"winner": "draw", "steps": max_steps, "B_end": B, "R_end": R}


def monte_carlo(n_runs=2000, seed=0, **kwargs):
    """Run ``stochastic_battle`` n times. Returns (runs DataFrame, summary dict with Wilson CI)."""
    rng = np.random.default_rng(seed)
    runs = pd.DataFrame([stochastic_battle(rng=rng, **kwargs) for _ in range(n_runs)])
    k = (runs["winner"] == "blue").sum(); n = len(runs); z = 1.96
    phat = k / n
    centre = (phat + z ** 2 / (2 * n)) / (1 + z ** 2 / n)
    half = z * np.sqrt(phat * (1 - phat) / n + z ** 2 / (4 * n ** 2)) / (1 + z ** 2 / n)
    return runs, {"p_blue_win": phat, "ci95": (centre - half, centre + half),
                  "median_steps": float(runs["steps"].median()),
                  "blue_survivors_p10_p90": tuple(runs["B_end"].quantile([.1, .9]))}
