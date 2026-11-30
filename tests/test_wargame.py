import numpy as np
import pandas as pd
from wargame import (lanchester, latin_hypercube, monte_carlo, salvo_exchange, sobol_indices,
                     square_law_survivors)


def test_square_law_matches_closed_form():
    w, surv = square_law_survivors(100, 150, 0.02, 0.01)
    det = lanchester(100, 150, 0.02, 0.01, breakpoint=0.0, t_max=500)
    # 0.02*100² = 200 < 0.01*150² = 225 → numbers beat a 2x quality edge; Red keeps sqrt(25/0.01) = 50
    assert w == "red" and abs(surv - 50) < 1e-9
    assert abs(det["R_end"] - surv) < 1.0 and det["B_end"] < 1.0


def test_linear_law_ratio():
    # linear law: b*B - r*R is invariant → equal effectiveness, larger side wins
    det = lanchester(100, 80, 0.001, 0.001, law="linear", breakpoint=0.0, t_max=5000)
    assert det["B_end"] > det["R_end"]


def test_monte_carlo_symmetric():
    _, s = monte_carlo(2000, B0=50, R0=50, pk_b=0.05, pk_r=0.05)
    lo, hi = s["ci95"]
    assert lo < 0.5 < hi + 0.03


def test_salvo_defence_absorbs():
    h = salvo_exchange(A=2, B=4, alpha=1, beta=2, a1=1, b1=1, a3=0, b3=1.5)
    assert h[1][1] == 4  # Blue defences (4*1.5=6) defeat all 4 incoming missiles


def test_lhs_is_stratified():
    d = latin_hypercube({"x": (0, 1), "y": (0, 10)}, 50)
    assert sorted(np.floor(d["x"] * 50).astype(int)) == list(range(50))


def test_sobol_ishigami():
    def ishigami(X):
        x1, x2, x3 = X["x1"], X["x2"], X["x3"]
        return (np.sin(x1) + 7 * np.sin(x2) ** 2 + 0.1 * x3 ** 4 * np.sin(x1)).to_numpy()
    b = {k: (-np.pi, np.pi) for k in ("x1", "x2", "x3")}
    S = sobol_indices(ishigami, b, n=100000, seed=1)
    assert abs(S.loc["x1", "S1"] - 0.314) < 0.05
    assert abs(S.loc["x2", "S1"] - 0.442) < 0.05
    assert S.loc["x3", "S1"] < 0.05 and abs(S.loc["x3", "ST"] - 0.244) < 0.05
