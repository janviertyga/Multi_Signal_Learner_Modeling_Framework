"""
Bayesian Knowledge Tracing (BKT) engine — the transparent, parameter-based
learner model described in Section 2.2.1 (theoretical review) and
implemented per Section 3.5.6 / 3.6.3 as "pyBKT ... implement[ing] the
transparent, parameter-based learner model underlying the system's
interpretability requirement ... deliberately in preference to opaque
deep-learning recommenders that would require post-hoc explanation
techniques."

This module is a small, dependency-free reference implementation of the
standard four-parameter BKT recursion so the prototype has zero external
model dependencies. Section 3.6.3 names ``pyBKT``/``py-irt`` as the
production choice for the deployed pilot; because both expose the same
parameters (p_init, p_transit, p_slip, p_guess), this engine can be
swapped for ``pyBKT`` without changing any downstream code — every caller
only depends on the ``BKTEngine`` interface below.

Every quantity here is directly inspectable (four probabilities per
skill), which is what lets the explanation generator (recommendations/
engine.py) state *why* a recommendation was made in plain language,
instead of approximating a black-box model after the fact.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class BKTParams:
    p_init: float = 0.30      # P(L0): prior probability the skill is already known
    p_transit: float = 0.20   # P(T): probability of learning the skill on one opportunity
    p_slip: float = 0.10      # P(S): probability of an incorrect response despite mastery
    p_guess: float = 0.20     # P(G): probability of a correct response despite non-mastery

    def validate(self):
        for name in ("p_init", "p_transit", "p_slip", "p_guess"):
            value = getattr(self, name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"BKT parameter {name}={value} must be in [0, 1]")


class BKTEngine:
    """
    Implements the standard two-step BKT update:

    1. Bayesian *evidence* step — revise the mastery estimate given the
       observed correctness of the current response.
    2. *Learning* step — apply the probability that the learner transitions
       from not-knowing to knowing the skill after this practice opportunity.
    """

    def __init__(self, params: BKTParams | None = None):
        self.params = params or BKTParams()
        self.params.validate()

    def prior(self) -> float:
        """Initial mastery estimate P(L0) for a skill with no prior observations."""
        return self.params.p_init

    def update(self, prior_mastery: float, correct: bool) -> float:
        """
        Given the mastery estimate *before* this observation and whether the
        response was correct, return the updated mastery estimate.
        """
        p = self.params
        prior_mastery = min(max(prior_mastery, 1e-6), 1 - 1e-6)

        if correct:
            numerator = prior_mastery * (1 - p.p_slip)
            denominator = numerator + (1 - prior_mastery) * p.p_guess
        else:
            numerator = prior_mastery * p.p_slip
            denominator = numerator + (1 - prior_mastery) * (1 - p.p_guess)

        posterior_given_evidence = numerator / denominator if denominator > 0 else prior_mastery
        posterior = posterior_given_evidence + (1 - posterior_given_evidence) * p.p_transit
        return min(max(posterior, 0.0), 1.0)

    def replay(self, responses: list[bool]) -> list[float]:
        """Replay a full response history and return the mastery trajectory (for tests/audits)."""
        mastery = self.prior()
        trajectory = []
        for correct in responses:
            mastery = self.update(mastery, correct)
            trajectory.append(mastery)
        return trajectory


def target_difficulty_band(mastery: float) -> int:
    """
    Translate a mastery probability into a target content difficulty (1-5),
    implementing the "pacing/ZPD estimator" (Section 3.5.6): content should
    sit just above the learner's current mastery — Vygotsky's Zone of
    Proximal Development (Section 2.2.3) — not at it and not far beyond it.
    """
    if mastery < 0.20:
        return 1
    if mastery < 0.40:
        return 2
    if mastery < 0.65:
        return 3
    if mastery < 0.85:
        return 4
    return 5
