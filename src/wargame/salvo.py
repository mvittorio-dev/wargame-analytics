"""Hughes (1995) salvo model for missile combat between naval forces.

ΔB = (β·A − b3·B) / b1     (Blue ships lost to Red's salvo)
ΔA = (α·B − a3·A) / a1     (Red ships lost to Blue's salvo)

α, β: offensive missiles fired per ship; a3, b3: missiles each ship can
defeat (interceptors/decoys); a1, b1: hits needed to put a ship out of action.
Negative values are clipped (defences absorb the salvo).
"""
import numpy as np


def salvo_exchange(A, B, alpha, beta, a1, b1, a3, b3, rounds=3):
    """Simultaneous salvo exchanges. A = Red ships, B = Blue ships. Returns list of (A, B)."""
    hist = [(float(A), float(B))]
    for _ in range(rounds):
        dB = max(beta * A - b3 * B, 0) / b1
        dA = max(alpha * B - a3 * A, 0) / a1
        A, B = max(A - dA, 0.0), max(B - dB, 0.0)
        hist.append((A, B))
        if A == 0 or B == 0:
            break
    return hist
