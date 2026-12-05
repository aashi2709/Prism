"""
Learner-state-aware passage reranking for PRISM.

This module is deliberately independent of the existing retrieval pipeline.
It reranks Qdrant candidates using:
1. Original semantic similarity
2. Known learner mastery gaps
3. Precomputed prerequisite relevance

Unknown mastery is never assumed to be zero.
"""

from typing import Any


DEFAULT_WEIGHTS = {
    "semantic": 0.60,
    "mastery_gap": 0.25,
    "prerequisite": 0.15,
}


def _cosine_to_unit_interval(score: float) -> float:
    """
    Preserve Qdrant cosine scores already in [0, 1].
    Convert scores from [-1, 1] only when they are negative.
    """
    score = float(score)

    if 0.0 <= score <= 1.0:
        return score

    return max(0.0, min(1.0, (score + 1.0) / 2.0))


def _get_payload(candidate: dict[str, Any]) -> dict[str, Any]:
    """Support both flattened candidates and Qdrant-style payloads."""
    payload = candidate.get("payload")
    return payload if isinstance(payload, dict) else candidate


def _get_concept_ids(candidate: dict[str, Any]) -> list[str]:
    payload = _get_payload(candidate)
    concept_ids = payload.get("concept_ids", [])

    if isinstance(concept_ids, str):
        concept_ids = [concept_ids]

    return list(dict.fromkeys(
        str(concept_id)
        for concept_id in concept_ids
        if concept_id
    ))


def _mastery_gap_score(
    concept_ids: list[str],
    learner_mastery: dict[str, float],
) -> tuple[float, int]:
    """
    Average the known mastery gaps across a passage's mapped concepts.

    Missing mastery records are excluded, not interpreted as zero.
    """
    gaps = []

    for concept_id in concept_ids:
        if concept_id not in learner_mastery:
            continue

        mastery = float(learner_mastery[concept_id])

        if not 0.0 <= mastery <= 1.0:
            raise ValueError(
                f"Mastery for {concept_id} must be between 0 and 1."
            )

        gaps.append(1.0 - mastery)

    if not gaps:
        return 0.0, 0

    return sum(gaps) / len(gaps), len(gaps)


def _prerequisite_score(
    concept_ids: list[str],
    prerequisite_relevance: dict[str, float],
) -> float:
    """Average precomputed prerequisite relevance across mapped concepts."""
    scores = []

    for concept_id in concept_ids:
        if concept_id not in prerequisite_relevance:
            continue

        score = float(prerequisite_relevance[concept_id])

        if not 0.0 <= score <= 1.0:
            raise ValueError(
                f"Prerequisite relevance for {concept_id} "
                "must be between 0 and 1."
            )

        scores.append(score)

    if not scores:
        return 0.0

    return sum(scores) / len(scores)


def rerank_candidates(
    candidates: list[dict[str, Any]],
    learner_mastery: dict[str, float],
    prerequisite_relevance: dict[str, float] | None = None,
    limit: int = 5,
    weights: dict[str, float] | None = None,
) -> list[dict[str, Any]]:
    """
    Rerank retrieved passages without modifying the original candidates.

    Expected candidate structure:
        {
            "id": "chunk-id",
            "score": 0.82,
            "payload": {
                "concept_ids": ["CONCEPT-A", "CONCEPT-B"],
                "text": "..."
            }
        }

    learner_mastery:
        {"CONCEPT-A": 0.35, "CONCEPT-B": 0.80}

    prerequisite_relevance:
        Precomputed concept-level values between 0 and 1.
        Higher values indicate greater prerequisite importance.

    Returns copied candidates with a "rerank" explanation field.
    """
    if limit < 1:
        raise ValueError("limit must be at least 1.")

    if prerequisite_relevance is None:
        prerequisite_relevance = {}

    active_weights = dict(DEFAULT_WEIGHTS)

    if weights is not None:
        unknown_keys = set(weights) - set(active_weights)
        if unknown_keys:
            raise ValueError(f"Unknown weight names: {unknown_keys}")

        active_weights.update(weights)

    if any(value < 0 for value in active_weights.values()):
        raise ValueError("Reranking weights cannot be negative.")

    if sum(active_weights.values()) <= 0:
        raise ValueError("At least one reranking weight must be positive.")

    reranked = []

    for original_index, candidate in enumerate(candidates):
        if "score" not in candidate:
            raise ValueError("Every candidate must contain a score.")

        similarity = _cosine_to_unit_interval(candidate["score"])
        concept_ids = _get_concept_ids(candidate)

        gap_score, known_mastery_count = _mastery_gap_score(
            concept_ids,
            learner_mastery,
        )

        prerequisite_score = _prerequisite_score(
            concept_ids,
            prerequisite_relevance,
        )

        final_score = (
            active_weights["semantic"] * similarity
            + active_weights["mastery_gap"] * gap_score
            + active_weights["prerequisite"] * prerequisite_score
        ) / sum(active_weights.values())

        result = dict(candidate)
        result["rerank"] = {
            "semantic_score": similarity,
            "mastery_gap_score": gap_score,
            "prerequisite_score": prerequisite_score,
            "known_mastery_concepts": known_mastery_count,
            "mapped_concepts": concept_ids,
            "final_score": final_score,
        }

        result["_original_index"] = original_index
        reranked.append(result)

    reranked.sort(
        key=lambda item: (
            -item["rerank"]["final_score"],
            -item["rerank"]["semantic_score"],
            str(item.get("id", item.get("chunk_id", ""))),
            item["_original_index"],
        )
    )

    selected = reranked[:limit]

    for candidate in selected:
        candidate.pop("_original_index", None)

    return selected
