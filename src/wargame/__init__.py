"""wargame — open analytics for educational wargaming and campaign analysis."""
from .lanchester import lanchester, square_law_survivors
from .stochastic import stochastic_battle, monte_carlo
from .salvo import salvo_exchange
from .experiments import latin_hypercube, run_experiment
from .sensitivity import fit_surrogate, sobol_indices

__all__ = ["lanchester", "square_law_survivors", "stochastic_battle", "monte_carlo",
           "salvo_exchange", "latin_hypercube", "run_experiment", "fit_surrogate", "sobol_indices"]
__version__ = "0.1.0"
