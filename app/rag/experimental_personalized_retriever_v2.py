"""
Experimental PRISM V2 retrieval pipeline.

The original V1 pipeline remains untouched.
"""

from typing import Any
import uuid

from app.rag.retriever import retrieve
from app.rag.learner_state_provider import get_learner_retrieval_state
from app.rag.learner_aware_reranker_v2 import (
    identify_query_relevant_concepts,
    rerank_candidates_v2,
    filter_query_aligned_candidates,
)
from app.rag.evidence_selector import select_diverse_candidates


def retrieve_experimentally_for_learner_v2(
    query: str,
    user_id: uuid.UUID,
    limit: int = 5,
    candidate_limit: int = 20,
    semantic_floor_ratio: float = 0.94,
    weights: dict[str, float] | None = None,
    relevance_weight: float = 0.75,
) -> list[dict[str, Any]]:

    if limit < 1:
        raise ValueError("limit must be at least 1.")

    if candidate_limit < limit:
        raise ValueError(
            "candidate_limit must be >= limit."
        )

    candidates = retrieve(query, limit=candidate_limit)

    if not candidates:
        return []

    relevant_concepts = identify_query_relevant_concepts(
        candidates,
        semantic_floor_ratio=semantic_floor_ratio,
    )

    # Only query-relevant concepts enter the learner-state calculation.
    state = get_learner_retrieval_state(
        user_id=user_id,
        concept_ids=sorted(relevant_concepts),
    )

    reranked = rerank_candidates_v2(
        candidates=candidates,
        learner_mastery=state["verified_mastery"],
        prerequisite_relevance=state["verified_prerequisite_relevance"],
        query_relevant_concepts=relevant_concepts,
        limit=len(candidates),
        weights=weights,
    )

    # Remove passages that have no query-relevant concept overlap.
    aligned = filter_query_aligned_candidates(
        candidates=reranked,
        query_relevant_concepts=relevant_concepts,
    )

    for item in aligned:
        item["rerank"] = {
            "final_score": item["rerank_v2"]["final_score"]
        }

    return select_diverse_candidates(
        candidates=aligned,
        limit=limit,
        relevance_weight=relevance_weight,
    )
