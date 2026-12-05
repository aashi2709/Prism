"""
Redundancy-aware evidence selection for PRISM.

Uses greedy Maximal Marginal Relevance (MMR):
- Rewards high relevance scores.
- Penalizes lexical overlap with already selected passages.

Lexical Jaccard similarity is an initial redundancy proxy,
not a substitute for semantic similarity.
"""

import re
from typing import Any


STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for",
    "from", "in", "is", "it", "of", "on", "or", "that",
    "the", "their", "this", "to", "was", "were", "with",
}


def _tokens(text: str) -> set[str]:
    words = re.findall(r"\b[a-z0-9]+\b", (text or "").lower())
    return {word for word in words if word not in STOPWORDS}


def _jaccard_similarity(
    first: set[str],
    second: set[str],
) -> float:
    if not first or not second:
        return 0.0

    union = first | second
    return len(first & second) / len(union)



def _concept_similarity(
    first: set[str],
    second: set[str],
) -> float:
    """Jaccard similarity between passage concept mappings."""
    if not first or not second:
        return 0.0

    return len(first & second) / len(first | second)



def select_diverse_candidates(
    candidates: list[dict[str, Any]],
    limit: int = 5,
    relevance_weight: float = 0.75,
) -> list[dict[str, Any]]:
    """
    Select relevant, less-redundant passages using greedy MMR.

    Candidates should contain:
        - text
        - rerank.final_score (preferred), or score

    relevance_weight:
        1.0 = relevance only
        0.0 = diversity only
    """
    if limit < 1:
        raise ValueError("limit must be at least 1.")

    if not 0.0 <= relevance_weight <= 1.0:
        raise ValueError("relevance_weight must be between 0 and 1.")

    if not candidates:
        return []

    scored = []

    for index, candidate in enumerate(candidates):
        rerank_info = candidate.get("rerank", {})
        relevance = float(
            rerank_info.get("final_score", candidate.get("score", 0.0))
        )

        scored.append({
            "candidate": candidate,
            "index": index,
            "relevance": relevance,
            "tokens": _tokens(candidate.get("text", "")),
            "concepts": set(candidate.get("concept_ids") or []),
        })

    for item in scored:
        # Reranker scores are already bounded in [0, 1].
        # Preserve their absolute relevance instead of min-max
        # normalizing within the candidate pool.
        item["normalized_relevance"] = max(
            0.0,
            min(1.0, item["relevance"]),
        )

    selected = []
    remaining = scored.copy()

    while remaining and len(selected) < limit:
        best_item = None
        best_mmr = float("-inf")

        for item in remaining:
            redundancy = max(
                (
                    max(
                        _jaccard_similarity(
                            item["tokens"],
                            chosen["tokens"],
                        ),
                        _concept_similarity(
                            item["concepts"],
                            chosen["concepts"],
                        ),
                    )
                    for chosen in selected
                ),
                default=0.0,
            )

            mmr_score = (
                relevance_weight * item["normalized_relevance"]
                - (1.0 - relevance_weight) * redundancy
            )

            if mmr_score > best_mmr:
                best_mmr = mmr_score
                best_item = item

        best_item["candidate"]["selection"] = {
            "normalized_relevance": best_item["normalized_relevance"],
            "maximum_lexical_redundancy": max(
                (
                    max(
                        _jaccard_similarity(
                            best_item["tokens"],
                            chosen["tokens"],
                        ),
                        _concept_similarity(
                            best_item["concepts"],
                            chosen["concepts"],
                        ),
                    )
                    for chosen in selected
                ),
                default=0.0,
            ),
            "mmr_score": best_mmr,
        }

        selected.append(best_item)
        remaining.remove(best_item)

    return [item["candidate"] for item in selected]
