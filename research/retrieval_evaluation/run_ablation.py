"""Controlled ablation of scoring formula and query-alignment filtering."""

import argparse
import copy
import csv
import json
import time
import uuid
from pathlib import Path

from app.rag.retriever import retrieve
from app.rag.learner_state_provider import get_learner_retrieval_state
from app.rag.learner_aware_reranker import rerank_candidates
from app.rag.learner_aware_reranker_v2 import (
    identify_query_relevant_concepts,
    rerank_candidates_v2,
    filter_query_aligned_candidates,
)
from app.rag.evidence_selector import select_diverse_candidates
from research.retrieval_evaluation.metrics import evaluate_ranking


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "curriculum"
OUTPUT = ROOT / "research" / "retrieval_evaluation" / "results" / "ablation_v1"


def load_json(path):
    return json.loads(path.read_text())


def concept_map_by_chunk(records):
    return {
        item["chunk_id"]: item.get("concept_ids", [])
        for item in records
    }


def relevant_chunks(chunks, query_record):
    return {
        item["chunk_id"]
        for item in chunks
        if item.get("subject") == query_record["subject"]
        and item.get("chapter") == query_record["chapter"]
        and item.get("section") == query_record["expected_section"]
    }


def prepare_relevant_concepts(chunks, relevant_ids, mapping):
    return {
        concept
        for chunk in chunks
        if chunk["chunk_id"] in relevant_ids
        for concept in mapping.get(chunk["chunk_id"], [])
    }


def select_with_v1(candidates, mastery, prerequisite, k):
    ranked = rerank_candidates(
        candidates=copy.deepcopy(candidates),
        learner_mastery=mastery,
        prerequisite_relevance=prerequisite,
        limit=len(candidates),
    )
    return select_diverse_candidates(ranked, limit=k)


def select_with_v2(
    candidates, mastery, prerequisite, concepts, k
):
    ranked = rerank_candidates_v2(
        candidates=copy.deepcopy(candidates),
        learner_mastery=mastery,
        prerequisite_relevance=prerequisite,
        query_relevant_concepts=concepts,
        limit=len(candidates),
    )

    # Adapt V2's score metadata for the shared evidence selector.
    for item in ranked:
        item["rerank"] = {
            "final_score": item["rerank_v2"]["final_score"]
        }

    return select_diverse_candidates(ranked, limit=k)


def select_dense_filtered(candidates, k):
    """Query-filtered dense baseline on the normalized V2 score scale."""
    ranked = rerank_candidates_v2(
        candidates=copy.deepcopy(candidates),
        learner_mastery={},
        prerequisite_relevance={},
        query_relevant_concepts=set(),
        limit=len(candidates),
    )

    # Empty learner-state inputs make this non-personalized:
    # final_score is semantic_score / 1.4 under the default V2 weights.
    for item in ranked:
        item["rerank"] = {
            "final_score": item["rerank_v2"]["final_score"]
        }

    return select_diverse_candidates(ranked, limit=k)


def write_csv(path, rows):
    if not rows:
        return
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--user-id", required=True)
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--candidate-limit", type=int, default=20)
    parser.add_argument("--semantic-floor-ratio", type=float, default=0.94)
    args = parser.parse_args()

    if args.k < 1 or args.candidate_limit < args.k:
        parser.error("Require k >= 1 and candidate-limit >= k.")

    if not 0 < args.semantic_floor_ratio <= 1:
        parser.error("semantic-floor-ratio must be in (0, 1].")

    user_id = uuid.UUID(args.user_id)

    queries = load_json(DATA / "retrieval_eval_expanded_candidate.json")
    chunks = load_json(DATA / "ncert_poc_chunks.json")
    mappings = load_json(DATA / "ncert_poc_chunk_concept_map.json")
    mapping = concept_map_by_chunk(mappings)

    methods = [
        "A_V1_verified_no_filter",
        "B_V1_verified_with_filter",
        "C_V2_all_concepts_no_filter",
        "D_V2_query_conditioned_with_filter",
        "E_dense_query_filtered_no_personalization",
    ]

    rows = []

    print(f"Queries: {len(queries)}")
    print(f"Corpus chunks: {len(chunks)}")
    print(f"Candidate pool: {args.candidate_limit}")
    print(f"Evaluation cutoff: {args.k}")
    print(f"Semantic floor ratio: {args.semantic_floor_ratio}")
    print("All personalized variants use one shared verified learner state per query.")
    print()

    for query_index, query_record in enumerate(queries, 1):
        query = query_record["query"]

        candidates = retrieve(query, limit=args.candidate_limit)

        # Attach canonical concept mappings if absent from Qdrant.
        for candidate in candidates:
            if not candidate.get("concept_ids"):
                candidate["concept_ids"] = mapping.get(
                    candidate.get("chunk_id"), []
                )

        all_concepts = set(
            concept
            for candidate in candidates
            for concept in candidate.get("concept_ids", [])
            if concept
        )

        # One identical learner-state snapshot for all four variants.
        state = get_learner_retrieval_state(
            user_id, sorted(all_concepts)
        )
        mastery = state["verified_mastery"]
        prerequisite = state["verified_prerequisite_relevance"]

        query_concepts = identify_query_relevant_concepts(
            candidates,
            semantic_floor_ratio=args.semantic_floor_ratio,
        )

        aligned_candidates = filter_query_aligned_candidates(
            candidates, query_concepts
        )

        outputs = {}

        # A: additive V1, without query filtering.
        outputs[methods[0]] = select_with_v1(
            candidates, mastery, prerequisite, args.k
        )

        # B: additive V1, with query filtering.
        outputs[methods[1]] = select_with_v1(
            aligned_candidates, mastery, prerequisite, args.k
        )

        # C: multiplicative V2, all candidate concepts, no filtering.
        outputs[methods[2]] = select_with_v2(
            candidates, mastery, prerequisite, all_concepts, args.k
        )

        # D: full query-conditioned V2.
        outputs[methods[3]] = select_with_v2(
            aligned_candidates, mastery, prerequisite, query_concepts, args.k
        )

        # E: query-aligned dense retrieval, without learner personalization.
        outputs[methods[4]] = select_dense_filtered(
            aligned_candidates, args.k
        )

        relevant_ids = relevant_chunks(chunks, query_record)
        relevant_concepts = prepare_relevant_concepts(
            chunks, relevant_ids, mapping
        )

        for method in methods:
            metrics = evaluate_ranking(
                outputs[method],
                relevant_ids,
                relevant_concepts,
                args.k,
            )

            rows.append({
                "query_id": query_index,
                "query": query,
                "subject": query_record["subject"],
                "chapter": query_record["chapter"],
                "expected_section": query_record["expected_section"],
                "method": method,
                "relevant_chunk_count": len(relevant_ids),
                "returned_chunk_ids": "|".join(
                    item.get("chunk_id", "") for item in outputs[method]
                ),
                "query_relevant_concept_count": len(query_concepts),
                "aligned_candidate_count": len(aligned_candidates),
                **{
                    key: round(value, 5)
                    for key, value in metrics.items()
                },
            })

        print(
            f"[{query_index}/{len(queries)}] {query[:75]} "
            f"| query concepts={len(query_concepts)} "
            f"| aligned candidates={len(aligned_candidates)}"
        )

    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT / "per_query_results.csv", rows)

    summary = []
    metric_names = [
        "precision_at_k",
        "recall_at_k",
        "ndcg_at_k",
        "concept_coverage_at_k",
        "concept_redundancy_at_k",
    ]

    for method in methods:
        method_rows = [row for row in rows if row["method"] == method]
        result = {
            "method": method,
            "query_count": len(method_rows),
        }
        for metric in metric_names:
            result[f"mean_{metric}"] = round(
                sum(row[metric] for row in method_rows) / len(method_rows),
                5,
            )
        summary.append(result)

    write_csv(OUTPUT / "summary_results.csv", summary)

    report = [
        "# PRISM Retrieval Ablation",
        "",
        f"- Queries: {len(queries)}",
        f"- Corpus chunks: {len(chunks)}",
        f"- Candidate pool: {args.candidate_limit}",
        f"- Evaluation cutoff: {args.k}",
        f"- Semantic floor ratio: {args.semantic_floor_ratio}",
        "- Learner state: assessment-verified mastery",
        "- Relevance labels: exact subject, chapter, and expected-section match",
        "- Evidence selector: shared across all five variants",
        "",
        "## Aggregate results",
        "",
        "| Method | Precision | Recall | nDCG | Concept coverage | Concept redundancy |",
        "|---|---:|---:|---:|---:|---:|",
    ]

    for item in summary:
        report.append(
            f"| {item['method']} "
            f"| {item['mean_precision_at_k']:.5f} "
            f"| {item['mean_recall_at_k']:.5f} "
            f"| {item['mean_ndcg_at_k']:.5f} "
            f"| {item['mean_concept_coverage_at_k']:.5f} "
            f"| {item['mean_concept_redundancy_at_k']:.5f} |"
        )

    report.extend([
        "",
        "## Experimental interpretation",
        "",
        "A versus B isolates query-alignment filtering under additive V1 scoring.",
        "C versus D isolates query-alignment filtering under multiplicative V2 scoring.",
        "A versus C compares scoring formulas without query filtering.",
        "B versus D compares scoring formulas with query filtering.",
        "E is the non-personalized baseline: query filtering followed by dense-score ranking and the shared evidence selector.",
        "B versus E and D versus E estimate the additional contribution of learner-state scoring under the same query filter.",
        "",
        "These are preliminary results on a small benchmark with section-membership weak labels.",
        "They do not establish expert-judged relevance or generalization.",
    ])

    (OUTPUT / "REPORT.md").write_text("\n".join(report) + "\n")

    print("\n===== ABLATION SUMMARY =====")
    for item in summary:
        print(item)

    print(f"\nSaved results to: {OUTPUT}")


if __name__ == "__main__":
    main()
