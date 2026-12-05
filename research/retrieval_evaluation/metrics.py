"""Metrics for PRISM's section-labelled retrieval benchmark."""

from itertools import combinations
from math import log2


def precision_at_k(results, relevant_ids, k=5):
    selected = results[:k]
    if k < 1:
        raise ValueError("k must be at least 1.")
    return sum(
        item.get("chunk_id") in relevant_ids for item in selected
    ) / k


def recall_at_k(results, relevant_ids, k=5):
    if not relevant_ids:
        return 0.0

    selected_ids = {
        item.get("chunk_id") for item in results[:k]
    }
    return len(selected_ids & relevant_ids) / len(relevant_ids)


def ndcg_at_k(results, relevant_ids, k=5):
    if k < 1:
        raise ValueError("k must be at least 1.")

    dcg = sum(
        1.0 / log2(rank + 1)
        for rank, item in enumerate(results[:k], 1)
        if item.get("chunk_id") in relevant_ids
    )

    ideal_hits = min(k, len(relevant_ids))
    ideal_dcg = sum(
        1.0 / log2(rank + 1)
        for rank in range(1, ideal_hits + 1)
    )

    return dcg / ideal_dcg if ideal_dcg else 0.0


def concept_coverage_at_k(results, relevant_concepts, k=5):
    if not relevant_concepts:
        return 0.0

    retrieved_concepts = {
        concept
        for item in results[:k]
        for concept in item.get("concept_ids", [])
    }

    return len(retrieved_concepts & relevant_concepts) / len(
        relevant_concepts
    )


def mean_pairwise_concept_redundancy(results, k=5):
    selected = results[:k]

    if len(selected) < 2:
        return 0.0

    concept_sets = [
        set(item.get("concept_ids") or [])
        for item in selected
    ]

    similarities = []

    for first, second in combinations(concept_sets, 2):
        union = first | second
        similarity = len(first & second) / len(union) if union else 0.0
        similarities.append(similarity)

    return sum(similarities) / len(similarities)


def evaluate_ranking(results, relevant_ids, relevant_concepts, k=5):
    return {
        "precision_at_k": precision_at_k(results, relevant_ids, k),
        "recall_at_k": recall_at_k(results, relevant_ids, k),
        "ndcg_at_k": ndcg_at_k(results, relevant_ids, k),
        "concept_coverage_at_k": concept_coverage_at_k(
            results, relevant_concepts, k
        ),
        "concept_redundancy_at_k": mean_pairwise_concept_redundancy(
            results, k
        ),
    }
