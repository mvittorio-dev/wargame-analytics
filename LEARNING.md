# Learning with wargame-analytics

These are the questions and exercises I use when teaching with this repo, including in wargaming sessions. They are meant for students, but anyone interested in combat modelling, Monte Carlo methods or sensitivity analysis is welcome to use them. Each question points to the code where the idea lives. The answer sketches are short and deliberately incomplete: try first, then open them. If you find a better answer or a mistake, please open an issue or a pull request.

**Before you start:** `pip install -e ".[dev]"`, then run `python examples/demo.py`. All models here are textbook, unclassified and abstract. Every number is illustrative; none describes a real force or weapon.

**Levels:** ● foundations · ●● working with the code · ●●● open-ended

---

## 1. Lanchester models

### 1.1 ● Why does fighting strength scale with numbers squared under aimed fire?

*Look at:* `lanchester()` and `square_law_survivors()` in [`src/wargame/lanchester.py`](src/wargame/lanchester.py).

<details><summary>Answer sketch</summary>

- **The square law.** Under aimed fire each surviving shooter can target any enemy, so `dB/dt = −r·R` and `dR/dt = −b·B`.
- **The invariant.** Divide one equation by the other and integrate: `b·B² − r·R²` stays constant throughout the battle. The side with the larger `effectiveness × numbers²` wins.
  - Doubling quality (b) is worth the same as multiplying numbers by √2.
  - Concentration matters: fight the enemy in pieces, and you face R₁² + R₂² instead of (R₁ + R₂)².
- **The linear law.** Under area fire, losses depend on the density of targets (`dB/dt = −r·R·B`), so strength scales linearly and concentration gives no advantage.
- **The logarithmic law.** Losses depend only on one's own exposure (`dB/dt = −r·B`), as with attrition from the environment or operational losses.
- **What the models leave out.** Terrain, manoeuvre, morale, logistics, command, and the fact that real battles stop long before annihilation. That is why the code has a `breakpoint`.
</details>

### 1.2 ●● Check the invariant numerically

```python
from wargame.lanchester import lanchester, square_law_survivors
r = lanchester(100, 150, b=0.02, r=0.01, law="square", breakpoint=0.0, t_max=200)
inv = 0.02 * r["B"] ** 2 - 0.01 * r["R"] ** 2
print(inv.min(), inv.max(), r["winner"], square_law_survivors(100, 150, 0.02, 0.01))
```

The invariant stays at −25 for the whole battle, and Red wins with 50 units left. Now switch to `law="linear"` with the same inputs. Who wins, and why does the answer change?

<details><summary>Hint</summary>

Under the linear law the conserved quantity is `b·B − r·R`. Here that is 2 − 1.5 > 0, so Blue wins. With `breakpoint=0.0` the code reports a "draw": under this law the loser only approaches zero, so the zero breakpoint is never crossed. Use `breakpoint=0.3`, and Red breaks while Blue still has about 47 units.
</details>

---

## 2. Chance and Monte Carlo

### 2.1 ● Why show outcome distributions rather than one deterministic result?

*Look at:* `stochastic_battle()` and `monte_carlo()` in [`stochastic.py`](src/wargame/stochastic.py).

<details><summary>Answer sketch</summary>

- **Averages can mislead.** The deterministic model gives *one* outcome, roughly the average of what chance would produce, and the average can be very misleading when the forces are small or evenly matched.
- **What decision-makers need** is the *probability* of each outcome, the spread of losses and the duration: "Blue wins about one time in four, and when it loses it loses badly."
- **Wilson interval.** `monte_carlo()` reports the win probability with a Wilson 95% interval. It is better than the normal approximation when the probability is near 0 or 1, or the number of runs is small. More runs narrow the interval but do not make the *model* any more right.
- **Small forces are luckier.** With few units, chance matters more and the underdog wins more often than the square law suggests.
</details>

### 2.2 ●● Small forces, big variance

Run `monte_carlo(B0=n, R0=1.5*n, pk_b=0.02, pk_r=0.01, breakpoint=0.3)` for n = 10 and n = 100. With these settings Blue wins about 40% of the time at n = 10, and about 24% at n = 100. Explain why, and connect it to the role of chance in small-unit actions and in tabletop adjudication.

### 2.3 ●●● Adjudication in a game

In a tabletop wargame, players often resolve combat with dice. Design a dice table whose outcome distribution matches `stochastic_battle()` for one engagement size. Then discuss what the players learn from the dice that a deterministic table would hide.

---

## 3. The salvo model

### 3.1 ● What does the Hughes salvo model say about missile combat between ships, and why is it "unstable"?

*Look at:* `salvo_exchange()` in [`salvo.py`](src/wargame/salvo.py).

<details><summary>Answer sketch</summary>

- **The model.** Combat comes in discrete salvos. The ships each side loses = (enemy missiles fired − missiles it can defeat) / hits needed to put a ship out of action. Defensive capacity can absorb a salvo completely, which is why losses are clipped at zero.
- **Three levers:**
  - offence (missiles fired per ship);
  - defence (missiles each ship can defeat);
  - staying power (hits a ship can absorb).

  Firing first, scouting (getting effective fire off at all) and defence are all decisive.
- **Instability.** Small changes in numbers or defence can swing the outcome from "no losses" to "one side annihilated in a single exchange". Under a square-law view, an advantage builds gradually; with salvos, it can flip all at once.
- **Lesson for analysts:** run sensitivity analysis, because a single point estimate is especially misleading for this model.
</details>

### 3.2 ●● Find the tipping point

Fix `A=4, B=6, alpha=4, beta=4, a1=2, b1=2`. Vary Red's defence `a3` from 0 to 8 and Blue's defence `b3` from 0 to 8, and map who is out of action after one exchange. Where is the boundary, and how steep is it?

---

## 4. Experiments, surrogates and sensitivity

### 4.1 ● Why use a Latin hypercube, a surrogate model and Sobol indices?

*Look at:* [`experiments.py`](src/wargame/experiments.py) and [`sensitivity.py`](src/wargame/sensitivity.py).

<details><summary>Answer sketch</summary>

- **Latin hypercube.** It spreads a limited number of design points evenly across every input, much more efficiently than a full grid. Five inputs at 10 levels would need 100,000 runs as a grid, against a few hundred as a hypercube.
- **Surrogate (meta-model).** Fit a fast model, here gradient boosting, to the simulator's outputs. You can then evaluate millions of input combinations cheaply.
  - Always check the surrogate's cross-validated R², which `fit_surrogate` returns.
  - Never use it outside the range you sampled.
- **Sobol indices:**
  - *S1 (first-order)* is the share of output variance explained by one input alone.
  - *ST (total)* includes all its interactions with the other inputs.
  - A big gap between ST and S1 means the input matters mainly in combination with others.
  - Where ST is near zero, the input does not matter and need not be studied further.
  - In the demo, force sizes dominate and the breakpoint barely matters. That tells you where intelligence collection or investment pays off.
- **Questions to ask in a wargame:** "What would we need to believe for Blue to win?" Use the surrogate to find those regions of the input space, then ask whether they are plausible.
</details>

### 4.2 ●●● Interrogate the surrogate

1. Train the surrogate on 200 design points, then on 1,000.
2. Compare the Sobol indices. How stable are they?
3. Then deliberately evaluate the surrogate *outside* the sampled bounds, and show how confidently wrong it can be.

---

## 5. Going further

- ●●● Add **reinforcements** (`reinf_b`) arriving at a set time. When does waiting for reinforcements beat fighting now?
- ●●● Extend the salvo model with **scouting effectiveness** (the fraction of missiles aimed at real targets), as in Hughes' extended model.
- ●●● **Validity.** What evidence would you need before using any of these models to support a real decision? How would you explain their limits to a senior officer in two sentences?

## Further reading

The references in the [README](README.md#references): Lanchester (1916), Hughes (1995) on the salvo model, Washburn & Kress (2009) on combat modelling, Saltelli et al. (2010) on Sobol estimators, and Perla (1990) on the art of wargaming.
