# wargame-analytics

A small, open sandbox for teaching and analysing wargames: Lanchester and stochastic attrition, the Hughes salvo model, Latin-hypercube experiments, ML surrogate models and Sobol sensitivity analysis.

![CI](https://github.com/mvittorio-dev/wargame-analytics/actions/workflows/ci.yml/badge.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)

![demo](docs/figures/wargame_analytics.png)

## Background

Professional wargaming (in NATO, national defence academies and think tanks) increasingly pairs human-in-the-loop games with quantitative excursions. These show which assumptions actually drive the outcome, how much chance matters, and where the game's adjudication rules are fragile. Most such tooling is closed. This repo is an open starting point for students, instructors and analysts. Every model is checked against closed-form results or known benchmarks in the tests.

## Contents

| Module | What it teaches |
|---|---|
| `lanchester` | Square, linear and logarithmic laws, with breakpoints and reinforcement schedules. Includes the N² rule closed form. |
| `stochastic` | Binomial attrition with Monte Carlo: win probability with Wilson confidence intervals and survivor distributions |
| `salvo` | Hughes (1995) salvo equations for missile combat, covering offensive power, defensive interception and staying power |
| `experiments` | Latin hypercube designs and batch experiment runner |
| `sensitivity` | Gradient-boosting surrogate model + Sobol first-order and total-effect indices (validated on the Ishigami function) |

## A classic lesson, reproduced

```
Square-law closed form: red wins with 50.0 units left (2x quality loses to 1.5x numbers: 200 < 225)
Stochastic (breakpoint 30%): P(Blue wins) = 0.238, 95% CI [0.223, 0.254]
Sobol indices (what drives P(Blue wins)?):
              S1     ST
B0         0.233  0.340
R0         0.368  0.441
pk_b       0.181  0.248
pk_r       0.085  0.118
breakpoint 0.002  0.007
```

Under aimed fire, fighting strength scales with numbers squared, so doubling quality does not offset 1.5x numbers. The sensitivity analysis then shows which uncertain factors matter most, which is where intelligence collection or investment should go.

## Quick start

```bash
pip install -e ".[dev]"
python examples/demo.py
```

## Classroom ideas

- Have student teams adjudicate a turn manually, then compare against the stochastic model's outcome distribution.
- Ask "what would we need to believe for Blue to win?" and answer it with the experiment + surrogate.
- Extend `salvo_exchange` with scouting effectiveness or leaker distributions (Hughes' extended model).

## Scope

This is an educational and analytical toolkit built on textbook, unclassified, abstract models. It contains no real order-of-battle data or weapons performance parameters, and all values in the examples are illustrative.

## Learning with this repo

If you are studying combat modelling or running wargames, this repo doubles as a course module: Lanchester laws from first principles, why chance matters, the salvo model's tipping points, and experiments with surrogates and Sobol sensitivity. The questions and exercises are in [LEARNING.md](LEARNING.md), with answer sketches you can open after trying them. Corrections and better answers are welcome.

## References

- Lanchester, F. W. (1916). *Aircraft in Warfare: The Dawn of the Fourth Arm*. Constable and Company.
  Origin of the square- and linear-law attrition equations in `lanchester.py`.
- Hughes, W. P. (1995). A salvo model of warships in missile combat used to evaluate their staying power. *Naval Research Logistics*, 42(2), 267–289. https://doi.org/10.1002/1520-6750(199503)42:2<267::AID-NAV3220420209>3.0.CO;2-Y
  The salvo model of missile combat implemented in `salvo.py`.
- Washburn, A., & Kress, M. (2009). *Combat Modeling*. Springer (International Series in Operations Research & Management Science, Vol. 134). https://doi.org/10.1007/978-1-4419-0790-5
  Standard text on deterministic and stochastic combat models, the basis of the Monte Carlo battles in `stochastic.py`.
- Saltelli, A., Annoni, P., Azzini, I., Campolongo, F., Ratto, M., & Tarantola, S. (2010). Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index. *Computer Physics Communications*, 181(2), 259–270. https://doi.org/10.1016/j.cpc.2009.09.018
  The Sobol total-effect estimator used in `sensitivity.py` to rank which inputs drive outcomes.
- Perla, P. P. (1990). *The Art of Wargaming: A Guide for Professionals and Hobbyists*. Naval Institute Press.
  Foundational text on designing and analysing wargames; frames how the simulation results should support, not replace, human play.

## Citation and license

See [`CITATION.cff`](CITATION.cff). MIT-licensed.

---
Maintained by Michele Vittorio.
