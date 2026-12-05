"""
Standard Bayesian Knowledge Tracing implementation.

This module is intentionally separate from bkt.py.
The original implementation remains the PRISM legacy baseline.
"""

LEARN_RATE = 0.2
SLIP = 0.1
GUESS = 0.2


def update_mastery(
    mastery: float,
    correct: bool,
    learn_rate: float = LEARN_RATE,
    slip: float = SLIP,
    guess: float = GUESS,
) -> float:
    """Update mastery using Bayesian observation and learning transition."""

    for name, value in (
        ("mastery", mastery),
        ("learn_rate", learn_rate),
        ("slip", slip),
        ("guess", guess),
    ):
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{name} must be between 0 and 1.")

    if correct:
        p_observation = (
            mastery * (1 - slip)
            + (1 - mastery) * guess
        )

        numerator = mastery * (1 - slip)

    else:
        p_observation = (
            mastery * slip
            + (1 - mastery) * (1 - guess)
        )

        numerator = mastery * slip

    if p_observation == 0:
        posterior = mastery
    else:
        posterior = numerator / p_observation

    # Standard BKT applies learning transition after either observation.
    updated_mastery = (
        posterior + (1 - posterior) * learn_rate
    )

    return max(0.0, min(1.0, updated_mastery))
