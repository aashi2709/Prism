"""Independent prerequisite-aware mastery aggregation methods."""

from __future__ import annotations

from collections.abc import Mapping

from .graph import PrerequisiteGraph


def _validate_mastery(value: float) -> float:
    value = float(value)
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"Mastery must be between 0 and 1: {value}")
    return value


def plain_bkt(
    concept_id: str,
    direct_mastery: Mapping[str, float],
    graph: PrerequisiteGraph,
) -> float:
    """No prerequisite adjustment."""
    if concept_id not in direct_mastery:
        raise KeyError(f"Missing direct mastery: {concept_id}")
    return _validate_mastery(direct_mastery[concept_id])


def mean_discount(
    concept_id: str,
    direct_mastery: Mapping[str, float],
    graph: PrerequisiteGraph,
    discount: float = 0.5,
) -> float:
    """PRISM's current single-hop arithmetic-mean discount."""
    if not 0.0 <= discount <= 1.0:
        raise ValueError("discount must be between 0 and 1")

    direct = plain_bkt(concept_id, direct_mastery, graph)
    edges = graph.prerequisites(concept_id)

    if not edges:
        return direct

    prerequisite_values = [
        _validate_mastery(direct_mastery[edge.source])
        for edge in edges
    ]
    mean_value = sum(prerequisite_values) / len(prerequisite_values)

    return direct * ((1.0 - discount) + discount * mean_value)


def minimum_discount(
    concept_id: str,
    direct_mastery: Mapping[str, float],
    graph: PrerequisiteGraph,
    discount: float = 0.5,
) -> float:
    """Discount using the weakest immediate prerequisite."""
    if not 0.0 <= discount <= 1.0:
        raise ValueError("discount must be between 0 and 1")

    direct = plain_bkt(concept_id, direct_mastery, graph)
    edges = graph.prerequisites(concept_id)

    if not edges:
        return direct

    weakest = min(
        _validate_mastery(direct_mastery[edge.source])
        for edge in edges
    )

    return direct * ((1.0 - discount) + discount * weakest)


def strength_weighted_multihop(
    concept_id: str,
    direct_mastery: Mapping[str, float],
    graph: PrerequisiteGraph,
    discount: float = 0.5,
    hop_decay: float = 0.8,
) -> float:
    """
    Use all ancestors, weighting each by its strongest path strength
    and a distance decay. This is a proposed research heuristic.
    """
    if not 0.0 <= discount <= 1.0:
        raise ValueError("discount must be between 0 and 1")
    if not 0.0 < hop_decay <= 1.0:
        raise ValueError("hop_decay must be in (0, 1]")

    direct = plain_bkt(concept_id, direct_mastery, graph)
    ancestors = graph.ancestors(concept_id)

    if not ancestors:
        return direct

    weighted_values = []
    total_weight = 0.0

    for ancestor_id, (distance, path_strength) in ancestors.items():
        mastery = _validate_mastery(direct_mastery[ancestor_id])
        weight = path_strength * (hop_decay ** (distance - 1))

        weighted_values.append((mastery, weight))
        total_weight += weight

    if total_weight == 0:
        return direct

    weighted_mean = sum(
        mastery * weight
        for mastery, weight in weighted_values
    ) / total_weight

    return direct * (
        (1.0 - discount) + discount * weighted_mean
    )


def noisy_and(
    concept_id: str,
    direct_mastery: Mapping[str, float],
    graph: PrerequisiteGraph,
) -> float:
    """
    Probabilistic noisy-AND heuristic.

    For each prerequisite p, its sufficiency term is:
        1 - strength_p * (1 - mastery_p)

    The target estimate is direct mastery multiplied by the
    product of all immediate prerequisite sufficiency terms.
    """
    direct = plain_bkt(concept_id, direct_mastery, graph)
    edges = graph.prerequisites(concept_id)

    if not edges:
        return direct

    prerequisite_probability = 1.0

    for edge in edges:
        mastery = _validate_mastery(direct_mastery[edge.source])
        sufficiency = 1.0 - edge.strength * (1.0 - mastery)
        prerequisite_probability *= sufficiency

    return direct * prerequisite_probability


AGGREGATORS = {
    "plain_bkt": plain_bkt,
    "mean_discount": mean_discount,
    "minimum_discount": minimum_discount,
    "strength_weighted_multihop": strength_weighted_multihop,
    "noisy_and": noisy_and,
}
