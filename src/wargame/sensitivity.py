"""ML surrogate (meta-model) and variance-based global sensitivity analysis.

Expensive simulations can't be run millions of times; a gradient-boosting
surrogate trained on a Latin-hypercube experiment can. Sobol indices on the
surrogate answer "which factors drive the outcome, alone and in interaction?"
(Saltelli et al., 2010 first-order estimator; Jansen total-effect estimator).
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import cross_val_score


def fit_surrogate(X: pd.DataFrame, y, random_state=0):
    model = HistGradientBoostingRegressor(max_iter=400, learning_rate=0.05, random_state=random_state)
    r2 = cross_val_score(model, X, y, cv=5, scoring="r2").mean()
    return model.fit(X, y), float(r2)


def sobol_indices(f, bounds: dict, n=20000, seed=0):
    """First-order (S1) and total (ST) Sobol indices of f over independent uniform inputs.
    ``f`` takes a DataFrame and returns an array. Cost: n·(k+2) evaluations."""
    rng = np.random.default_rng(seed)
    names = list(bounds); k = len(names)
    lo = np.array([bounds[c][0] for c in names]); hi = np.array([bounds[c][1] for c in names])
    A = lo + rng.random((n, k)) * (hi - lo)
    B = lo + rng.random((n, k)) * (hi - lo)
    fA = f(pd.DataFrame(A, columns=names)); fB = f(pd.DataFrame(B, columns=names))
    var = np.var(np.r_[fA, fB])
    S1, ST = [], []
    for i in range(k):
        ABi = A.copy(); ABi[:, i] = B[:, i]
        fABi = f(pd.DataFrame(ABi, columns=names))
        S1.append(np.mean(fB * (fABi - fA)) / var)
        ST.append(0.5 * np.mean((fA - fABi) ** 2) / var)
    return pd.DataFrame({"S1": S1, "ST": ST}, index=names).clip(lower=0)
