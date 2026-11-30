"""Demo: deterministic vs stochastic attrition, a Latin-hypercube campaign experiment,
an ML surrogate and Sobol sensitivity analysis, plus a naval salvo exchange.

    python examples/demo.py [--quick]
"""
import argparse
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from wargame import (fit_surrogate, lanchester, latin_hypercube, monte_carlo, run_experiment,
                     salvo_exchange, sobol_indices, square_law_survivors)

ap = argparse.ArgumentParser(); ap.add_argument("--quick", action="store_true")
args = ap.parse_args()
out = pathlib.Path("outputs"); out.mkdir(exist_ok=True)

# 1. Quality vs quantity: Blue 100 units, Red 150 units, Blue 2x more effective per unit
det = lanchester(100, 150, b=0.02, r=0.01, law="square", breakpoint=0.0, t_max=200)
w, left = square_law_survivors(100, 150, 0.02, 0.01)
print(f"Square-law closed form: {w} wins with {left:.1f} units left (2x quality loses to 1.5x numbers: 200 < 225)")
print(f"Square-law ODE: winner={det['winner']}, Blue left {det['B_end']:.1f}, Red left {det['R_end']:.1f}")
runs, s = monte_carlo(n_runs=500 if args.quick else 3000, B0=100, R0=150, pk_b=0.02, pk_r=0.01, breakpoint=0.3)
print(f"Stochastic (breakpoint 30%): P(Blue wins) = {s['p_blue_win']:.3f}, 95% CI [{s['ci95'][0]:.3f}, {s['ci95'][1]:.3f}]")

# 2. Campaign experiment over uncertain factors
bounds = {"B0": (60, 140), "R0": (80, 180), "pk_b": (0.01, 0.04), "pk_r": (0.01, 0.03), "breakpoint": (0.2, 0.6)}
design = latin_hypercube(bounds, 60 if args.quick else 250, seed=1)
sim = lambda n_runs, seed, **kw: {"p_blue": monte_carlo(n_runs, seed, B0=int(kw["B0"]), R0=int(kw["R0"]),
                                                          pk_b=kw["pk_b"], pk_r=kw["pk_r"],
                                                          breakpoint=kw["breakpoint"])[1]["p_blue_win"]}
res = run_experiment(design, sim, n_reps=60 if args.quick else 200)
surrogate, r2 = fit_surrogate(res[list(bounds)], res["p_blue"])
print(f"Surrogate cross-validated R² = {r2:.3f}")
S = sobol_indices(lambda X: surrogate.predict(X), bounds, n=4000 if args.quick else 20000)
print("Sobol indices (what drives P(Blue wins)?):\n", S.round(3).to_string())

# 3. Salvo model: 4 Blue escorts with strong air defence vs 6 Red missile boats
hist = salvo_exchange(A=6, B=4, alpha=4, beta=2, a1=1, b1=2, a3=0.5, b3=2.5, rounds=3)
print("Salvo exchange (Red, Blue) by round:", [(round(a, 2), round(b, 2)) for a, b in hist])

fig, ax = plt.subplots(1, 3, figsize=(16, 4.5))
ax[0].plot(det["t"], det["B"], label="Blue (100, 2x effective)"); ax[0].plot(det["t"], det["R"], label="Red (150)")
ax[0].set_title("Lanchester square law"); ax[0].set_xlabel("time"); ax[0].legend()
ax[1].hist(runs.loc[runs.winner == "blue", "B_end"], bins=30, alpha=.7, label="Blue survivors | Blue wins")
ax[1].hist(runs.loc[runs.winner == "red", "B_end"], bins=30, alpha=.7, label="Blue survivors | Red wins")
ax[1].set_title(f"Stochastic outcomes: P(Blue)={s['p_blue_win']:.2f}"); ax[1].legend(fontsize=8)
S[["S1", "ST"]].plot.barh(ax=ax[2]); ax[2].set_title("Sobol sensitivity of P(Blue wins)")
fig.tight_layout(); fig.savefig(out / "wargame_analytics.png", dpi=120)
print("saved", out / "wargame_analytics.png")
