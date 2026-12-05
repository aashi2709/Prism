"""
PRISM Learner-Aware Reranker V2.

Personalization is conditioned on a semantically relevant
concept set. Unrelated concepts cannot influence mastery
or prerequisite scores.
"""

from typing import Any

from app.rag.learner_aware_reranker import (
    _cosine_to_unit_interval,
    _get_concept_ids,
    _mastery_gap_score,
    _prerequisite_score,
)

DEFAULT_V2_WEIGHTS = {
    "mastery_gap": 0.25,
    "prerequisite": 0.15,
}


def identify_query_relevant_concepts(
    candidates: list[dict[str, Any]],
    semantic_floor_ratio: float = 0.94,
) -> set[str]:
    """
    Identify concepts appearing in candidates whose semantic
    score is at least semantic_floor_ratio * best semantic score.

    This is a tunable heuristic, not a ground-truth relevance label.
    """
    if not 0.0 < semantic_floor_ratio <= 1.0:
        raise ValueError(
            "semantic_floor_ratio must be in (0, 1]."
        )

    if not candidates:
        return set()

    scores = [
        _cosine_to_unit_interval(item["score"])
        for item in candidates
    ]

    best_score = max(scores)
    threshold = best_score * semantic_floor_ratio

    relevant = set()

    for candidate, score in zip(candidates, scores):
        if score >= threshold:
            relevant.update(_get_concept_ids(candidate))

    return relevant



def filter_query_aligned_candidates(
    candidates: list[dict[str, Any]],
    query_relevant_concepts: set[str],
) -> list[dict[str, Any]]:
    """
    Keep passages that contain at least one query-relevant concept.

    If no relevant concepts could be identified, preserve the original
    candidates as a safe fallback.
    """
    if not query_relevant_concepts:
        return list(candidates)

    return [
        candidate
        for candidate in candidates
        if set(_get_concept_ids(candidate)) & query_relevant_concepts
    ]


def rerank_candidates_v2(
    candidates: list[dict[str, Any]],
    learner_mastery: dict[str, float],
    prerequisite_relevance: dict[str, float] | None = None,
    query_relevant_concepts: set[str] | None = None,
    limit: int = 5,
    weights: dict[str, float] | None = None,
) -> list[dict[str, Any]]:

    if limit < 1:
        raise ValueError("limit must be at least 1.")

    if prerequisite_relevance is None:
        prerequisite_relevance = {}

    if query_relevant_concepts is None:
        query_relevant_concepts = set()

    active = dict(DEFAULT_V2_WEIGHTS)

    if weights is not None:
        unknown = set(weights) - set(active)
        if unknown:
            raise ValueError(f"Unknown weight names: {unknown}")
        active.update(weights)

    if any(value < 0 for value in active.values()):
        raise ValueError("Weights cannot be negative.")

    if sum(active.values()) > 1:
        raise ValueError(
            "The sum of personalization weights cannot exceed 1."
        )

    semantic_weight = 1.0 - sum(active.values())
    denominator = 1.0 + sum(active.values())

    results = []

    for index, candidate in enumerate(candidates):
        if "score" not in candidate:
            raise ValueError("Every candidate must contain a score.")

        semantic = _cosine_to_unit_interval(candidate["score"])
        all_concepts = _get_concept_ids(candidate)

        relevant_concepts = [
            code for code in all_concepts
            if code in query_relevant_concepts
        ]

        gap, known_count = _mastery_gap_score(
            relevant_concepts,
            learner_mastery,
        )

        prerequisite = _prerequisite_score(
            relevant_concepts,
            prerequisite_relevance,
        )

        # Semantic relevance remains the foundation.
        # Personalization only adjusts relevant passages.
        final_score = (
            semantic
            * (
                1.0
                + active["mastery_gap"] * gap
                + active["prerequisite"] * prerequisite
            )
            / denominator
        )

        result = dict(candidate)
        result["rerank_v2"] = {
            "semantic_score": semantic,
            "mastery_gap_score": gap,
            "prerequisite_score": prerequisite,
            "known_mastery_concepts": known_count,
            "query_relevant_concepts": relevant_concepts,
            "final_score": final_score,
        }

        results.append((result, index))

    results.sort(
        key=lambda pair: (
            -pair[0]["rerank_v2"]["final_score"],
            -pair[0]["rerank_v2"]["semantic_score"],
            str(pair[0].get("chunk_id", pair[0].get("id", ""))),
            pair[1],
        )
    )

    return [item for item, _ in results[:limit]]
