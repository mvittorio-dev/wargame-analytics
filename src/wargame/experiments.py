"""Design of experiments for campaign analysis."""
import numpy as np
import pandas as pd


def latin_hypercube(bounds: dict, n, seed=0):
    """Latin hypercube sample over {name: (low, high)} — efficient space-filling design."""
    rng = np.random.default_rng(seed)
    k = len(bounds)
    u = (rng.permuted(np.tile(np.arange(n), (k, 1)), axis=1).T + rng.random((n, k))) / n
    lo = np.array([b[0] for b in bounds.values()]); hi = np.array([b[1] for b in bounds.values()])
    return pd.DataFrame(lo + u * (hi - lo), columns=list(bounds))


def run_experiment(design: pd.DataFrame, simulator, n_reps=200, seed=0):
    """Evaluate ``simulator(**row, n_runs, seed) -> summary dict`` for each design point."""
    out = []
    for i, row in design.iterrows():
        s = simulator(n_runs=n_reps, seed=seed + i, **row.to_dict())
        out.append({**row.to_dict(), **s})
    return pd.DataFrame(out)
