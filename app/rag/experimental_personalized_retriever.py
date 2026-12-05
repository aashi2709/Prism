"""
Experimental end-to-end learner-aware retrieval.

This module does not replace or modify the existing
personalized_retriever.py.
"""

import uuid
from typing import Any

from app.rag.retriever import retrieve
from app.rag.learner_state_provider import get_learner_retrieval_state
from app.rag.learner_aware_reranker import rerank_candidates
from app.rag.evidence_selector import select_diverse_candidates


def retrieve_experimentally_for_learner(
    query: str,
    user_id: uuid.UUID,
    limit: int = 5,
    candidate_limit: int | None = None,
    weights: dict[str, float] | None = None,
    relevance_weight: float = 0.75,
) -> list[dict[str, Any]]:
    """
    Retrieve, personalize, rerank and select evidence.

    Returns passages with transparent reranking and selection scores.
    """

    if limit < 1:
        raise ValueError("limit must be at least 1.")

    if candidate_limit is None:
        candidate_limit = max(20, limit * 4)

    if candidate_limit < limit:
        raise ValueError(
            "candidate_limit must be greater than or equal to limit."
        )

    candidates = retrieve(query, limit=candidate_limit)

    if not candidates:
        return []

    concept_ids = list(dict.fromkeys(
        concept_id
        for candidate in candidates
        for concept_id in candidate.get("concept_ids", [])
        if concept_id
    ))

    learner_state = get_learner_retrieval_state(
        user_id=user_id,
        concept_ids=concept_ids,
    )

    reranked = rerank_candidates(
        candidates=candidates,
        learner_mastery=learner_state["mastery"],
        prerequisite_relevance=learner_state["prerequisite_relevance"],
        limit=len(candidates),
        weights=weights,
    )

    selected = select_diverse_candidates(
        candidates=reranked,
        limit=limit,
        relevance_weight=relevance_weight,
    )

    return selected
