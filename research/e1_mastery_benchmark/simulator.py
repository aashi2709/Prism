"""Synthetic learner simulator for the E1 mastery benchmark."""

from __future__ import annotations

import random
from dataclasses import dataclass

from .graph import PrerequisiteGraph


# Shared BKT parameters for data generation and inference.
L0 = 0.30
TRANSITION = 0.15
SLIP = 0.10
GUESS = 0.20
DIAGNOSTIC_ATTEMPTS = 8

MECHANISMS = ("linear", "threshold", "noisy_and")


@dataclass
class LearnerRecord:
    learner_id: str
    mechanism: str
    true_mastery: dict[str, float]
    estimated_mastery: dict[str, float]
    heldout_correct: dict[str, int]
    true_effective_mastery: dict[str, float]
    diagnostic_responses: dict[str, list[int]]


def bkt_update(
    mastery: float,
    correct: int,
    transition: float = TRANSITION,
    slip: float = SLIP,
    guess: float = GUESS,
) -> float:
    """Standard BKT Bayesian update followed by learning transition."""
    if correct not in (0, 1):
        raise ValueError("Response must be 0 or 1")

    if not 0.0 <= mastery <= 1.0:
        raise ValueError("Mastery must be between 0 and 1")

    if correct:
        p_correct = mastery * (1 - slip) + (1 - mastery) * guess
        posterior = mastery * (1 - slip) / p_correct
    else:
        p_incorrect = mastery * slip + (1 - mastery) * (1 - guess)
        posterior = mastery * slip / p_incorrect

    return posterior + (1 - posterior) * transition


def response_probability(
    mastery: float,
    slip: float = SLIP,
    guess: float = GUESS,
) -> float:
    """Probability of a correct response under BKT."""
    return mastery * (1 - slip) + (1 - mastery) * guess


def effective_mastery(
    concept_id: str,
    mastery: dict[str, float],
    graph: PrerequisiteGraph,
    mechanism: str,
    discount: float = 0.5,
    threshold: float = 0.5,
) -> float:
    """Calculate ground-truth effective mastery for one concept."""
    direct = mastery[concept_id]
    edges = graph.prerequisites(concept_id)

    if not edges:
        return direct

    if mechanism == "linear":
        # Match PRISM's existing unweighted arithmetic-mean formula.
        prerequisite_mean = sum(
            mastery[edge.source] for edge in edges
        ) / len(edges)

        return direct * (
            (1 - discount) + discount * prerequisite_mean
        )

    if mechanism == "threshold":
        weights = [edge.strength for edge in edges]
        values = [mastery[edge.source] for edge in edges]
        total_weight = sum(weights)

        if total_weight == 0:
            prerequisite_mean = sum(values) / len(values)
        else:
            prerequisite_mean = sum(
                value * weight
                for value, weight in zip(values, weights)
            ) / total_weight

        return direct if prerequisite_mean >= threshold else 0.0

    if mechanism == "noisy_and":
        result = direct

        for edge in edges:
            prerequisite = mastery[edge.source]
            sufficiency = (
                1 - edge.strength * (1 - prerequisite)
            )
            result *= sufficiency

        return result

    raise ValueError(f"Unknown mechanism: {mechanism}")


def simulate_learner(
    learner_id: str,
    mechanism: str,
    graph: PrerequisiteGraph,
    rng: random.Random,
    application_rng: random.Random | None = None,
) -> LearnerRecord:
    """Simulate one learner's diagnostic and held-out responses."""
    if mechanism not in MECHANISMS:
        raise ValueError(f"Unknown mechanism: {mechanism}")

    if application_rng is None:
        application_rng = rng

    true_mastery = {}
    estimated_mastery = {}
    diagnostic_responses = {}

    # Diagnostic phase: independently assess each concept.
    for concept_id in graph.topological_order:
        hidden_mastered = int(rng.random() < L0)
        estimated = L0
        responses = []

        for _ in range(DIAGNOSTIC_ATTEMPTS):
            probability = (
                1 - SLIP if hidden_mastered else GUESS
            )
            correct = int(rng.random() < probability)
            responses.append(correct)

            estimated = bkt_update(estimated, correct)

            # Hidden knowledge acquisition after the response.
            if not hidden_mastered and rng.random() < TRANSITION:
                hidden_mastered = 1

        true_mastery[concept_id] = float(hidden_mastered)
        estimated_mastery[concept_id] = estimated
        diagnostic_responses[concept_id] = responses

    # Application phase: held-out outcomes are generated from
    # the selected ground-truth prerequisite mechanism.
    true_effective = {}
    heldout_correct = {}

    for concept_id in graph.topological_order:
        effective = effective_mastery(
            concept_id,
            true_mastery,
            graph,
            mechanism,
        )
        true_effective[concept_id] = effective

        probability = response_probability(effective)
        heldout_correct[concept_id] = int(
            application_rng.random() < probability
        )

    return LearnerRecord(
        learner_id=learner_id,
        mechanism=mechanism,
        true_mastery=true_mastery,
        estimated_mastery=estimated_mastery,
        heldout_correct=heldout_correct,
        true_effective_mastery=true_effective,
        diagnostic_responses=diagnostic_responses,
    )


def simulate_seed(
    seed: int,
    learners_per_mechanism: int,
    graph: PrerequisiteGraph,
) -> list[LearnerRecord]:
    """Generate paired learners across all three mechanisms."""
    records = []

    for mechanism_index, mechanism in enumerate(MECHANISMS):
        for index in range(learners_per_mechanism):
            learner_id = f"seed{seed}_{mechanism}_{index:04d}"

            # Identical diagnostic histories for each learner index
            # across all three mechanisms.
            diagnostic_seed = seed * 1_000_003 + index
            diagnostic_rng = random.Random(diagnostic_seed)

            # Independent application randomness per mechanism.
            application_seed = (
                seed * 1_000_003
                + index
                + (mechanism_index + 1) * 10_000_019
            )
            application_rng = random.Random(application_seed)

            records.append(
                simulate_learner(
                    learner_id,
                    mechanism,
                    graph,
                    diagnostic_rng,
                    application_rng,
                )
            )

    return records


if __name__ == "__main__":
    from .graph import load_graph

    graph = load_graph()
    rng = random.Random(42)

    for mechanism in MECHANISMS:
        learner = simulate_learner(
            f"demo_{mechanism}",
            mechanism,
            graph,
            rng,
        )

        print(f"\nMechanism: {mechanism}")
        print("Concepts:", len(learner.true_mastery))
        print("Diagnostic responses per concept:",
              len(next(iter(learner.diagnostic_responses.values()))))
        print("Mean true mastery:",
              round(sum(learner.true_mastery.values()) /
                    len(learner.true_mastery), 4))
        print("Mean estimated mastery:",
              round(sum(learner.estimated_mastery.values()) /
                    len(learner.estimated_mastery), 4))
        print("Mean effective mastery:",
              round(sum(learner.true_effective_mastery.values()) /
                    len(learner.true_effective_mastery), 4))

    print("\nSimulator smoke test passed.")
