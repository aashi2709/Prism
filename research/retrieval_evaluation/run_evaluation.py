"""Run a reproducible V0/V1/V2 retrieval comparison.

Relevance labels are weak labels derived from exact expected-section
membership in data/curriculum/retrieval_eval_expanded_candidate.json.
"""

import argparse
import csv
import json
import statistics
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
OUTPUT = ROOT / "research" / "retrieval_evaluation" / "results"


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


def run_v1(candidates, user_id, limit):
    concept_ids = list(dict.fromkeys(
        concept
        for item in candidates
        for concept in item.get("concept_ids", [])
        if concept
    ))

    state = get_learner_retrieval_state(user_id, concept_ids)

    reranked = rerank_candidates(
        candidates=candidates,
        learner_mastery=state["mastery"],
        prerequisite_relevance=state["prerequisite_relevance"],
        limit=len(candidates),
    )

    return select_diverse_candidates(
        candidates=reranked,
        limit=limit,
    )



def run_v1_verified(candidates, user_id, limit):
    """V1 reranking using assessment-verified mastery only."""
    concept_ids = list(dict.fromkeys(
        concept
        for item in candidates
        for concept in item.get("concept_ids", [])
        if concept
    ))

    state = get_learner_retrieval_state(user_id, concept_ids)

    reranked = rerank_candidates(
        candidates=candidates,
        learner_mastery=state["verified_mastery"],
        prerequisite_relevance=state["verified_prerequisite_relevance"],
        limit=len(candidates),
    )

    return select_diverse_candidates(
        candidates=reranked,
        limit=limit,
    )


def run_v2(candidates, user_id, limit, semantic_floor_ratio):
    relevant_concepts = identify_query_relevant_concepts(
        candidates,
        semantic_floor_ratio=semantic_floor_ratio,
    )

    state = get_learner_retrieval_state(
        user_id,
        sorted(relevant_concepts),
    )

    reranked = rerank_candidates_v2(
        candidates=candidates,
        learner_mastery=state["verified_mastery"],
        prerequisite_relevance=state["verified_prerequisite_relevance"],
        query_relevant_concepts=relevant_concepts,
        limit=len(candidates),
    )

    aligned = filter_query_aligned_candidates(
        reranked,
        relevant_concepts,
    )

    for item in aligned:
        item["rerank"] = {
            "final_score": item["rerank_v2"]["final_score"]
        }

    return select_diverse_candidates(
        candidates=aligned,
        limit=limit,
    )


def write_csv(path, rows):
    if not rows:
        return

    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=list(rows[0].keys()),
        )
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--user-id",
        required=True,
        help="UUID of the fixed learner profile used for V1 and V2.",
    )
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--candidate-limit", type=int, default=20)
    parser.add_argument("--semantic-floor-ratio", type=float, default=0.94)
    args = parser.parse_args()

    if args.k < 1 or args.candidate_limit < args.k:
        parser.error("Require k >= 1 and candidate-limit >= k.")

    user_id = uuid.UUID(args.user_id)

    queries = load_json(DATA / "retrieval_eval_expanded_candidate.json")
    chunks = load_json(DATA / "ncert_poc_chunks.json")
    mappings = load_json(DATA / "ncert_poc_chunk_concept_map.json")
    mapping = concept_map_by_chunk(mappings)

    methods = ["V0_dense", "V1_learner_aware", "V1_verified", "V2_query_conditioned"]
    rows = []
    retrieval_latencies = []

    print(f"Queries: {len(queries)}")
    print(f"Corpus chunks: {len(chunks)}")
    print(f"Candidate pool: {args.candidate_limit}")
    print(f"Evaluation cutoff: {args.k}")
    print("Relevance: exact subject + chapter + expected-section match")
    print()

    for query_index, query_record in enumerate(queries, 1):
        query = query_record["query"]

        retrieval_start = time.perf_counter()
        candidates = retrieve(query, limit=args.candidate_limit)
        retrieval_ms = (time.perf_counter() - retrieval_start) * 1000
        retrieval_latencies.append(retrieval_ms)

        relevant_ids = relevant_chunks(chunks, query_record)
        relevant_concepts = prepare_relevant_concepts(
            chunks, relevant_ids, mapping
        )

        # Attach canonical mappings when Qdrant payloads omit them.
        for candidate in candidates:
            if not candidate.get("concept_ids"):
                candidate["concept_ids"] = mapping.get(
                    candidate.get("chunk_id"), []
                )

        # V0 uses the same dense candidate pool, without personalization.
        v0 = candidates[:args.k]

        method_outputs = {
            "V0_dense": (v0, 0.0),
        }

        for method, runner in [
            ("V1_learner_aware", lambda: run_v1(
                candidates, user_id, args.k
            )),
            ("V1_verified", lambda: run_v1_verified(
                candidates, user_id, args.k
            )),
            ("V2_query_conditioned", lambda: run_v2(
                candidates,
                user_id,
                args.k,
                args.semantic_floor_ratio,
            )),
        ]:
            start = time.perf_counter()
            output = runner()
            elapsed_ms = (time.perf_counter() - start) * 1000
            method_outputs[method] = (output, elapsed_ms)

        print(
            f"[{query_index}/{len(queries)}] "
            f"{query[:75]} | relevant chunks={len(relevant_ids)}"
        )

        for method in methods:
            output, processing_ms = method_outputs[method]

            metrics = evaluate_ranking(
                output,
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
                    item.get("chunk_id", "") for item in output
                ),
                "dense_retrieval_latency_ms": round(retrieval_ms, 3),
                "processing_latency_ms": round(processing_ms, 3),
                **{
                    key: round(value, 5)
                    for key, value in metrics.items()
                },
            })

    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT / "per_query_results.csv", rows)

    summary = []

    for method in methods:
        method_rows = [row for row in rows if row["method"] == method]
        metric_names = [
            "precision_at_k",
            "recall_at_k",
            "ndcg_at_k",
            "concept_coverage_at_k",
            "concept_redundancy_at_k",
            "processing_latency_ms",
        ]

        summary_row = {
            "method": method,
            "query_count": len(method_rows),
        }

        for metric in metric_names:
            summary_row[f"mean_{metric}"] = round(
                statistics.mean(row[metric] for row in method_rows),
                5,
            )

        summary.append(summary_row)

    write_csv(OUTPUT / "summary_results.csv", summary)

    report = [
        "# PRISM Retrieval Evaluation",
        "",
        "## Experimental setup",
        "",
        f"- Queries: {len(queries)}",
        f"- Corpus chunks: {len(chunks)}",
        f"- Candidate pool per query: {args.candidate_limit}",
        f"- Evaluation cutoff: {args.k}",
        f"- Fixed learner UUID: `{user_id}`",
        f"- V2 semantic floor ratio: {args.semantic_floor_ratio}",
        "- Relevance labels: exact subject, chapter and expected-section match.",
        "- Labels are weak section-based proxies, not expert judgments.",
        "- V1 uses all stored mastery; V1_verified and V2 use assessment-verified mastery.",
        "- V1 and V2 share the current concept-aware evidence selector.",
        "- Dense retrieval is performed once per query and shared by all methods.",
        "- Processing latency excludes the shared dense retrieval call.",
        "",
        "## Mean results",
        "",
        "| Method | Precision@K | Recall@K | nDCG@K | Concept coverage | Concept redundancy | Processing ms |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]

    for item in summary:
        report.append(
            f"| {item['method']} "
            f"| {item['mean_precision_at_k']:.4f} "
            f"| {item['mean_recall_at_k']:.4f} "
            f"| {item['mean_ndcg_at_k']:.4f} "
            f"| {item['mean_concept_coverage_at_k']:.4f} "
            f"| {item['mean_concept_redundancy_at_k']:.4f} "
            f"| {item['mean_processing_latency_ms']:.2f} |"
        )

    report.extend([
        "",
        "## Limitations",
        "",
        "- Only eight queries are included in this initial benchmark.",
        "- Expected-section labels may not capture all relevant passages.",
        "- Results use one learner profile and are not population-level evidence.",
        "- Section membership is not a substitute for human relevance judgments.",
        "- Concept mappings and the semantic threshold may affect the results.",
        "- Aggregate metrics should be interpreted descriptively.",
        "",
        "## Files",
        "",
        "- `per_query_results.csv`: individual query and method results.",
        "- `summary_results.csv`: mean metrics by method.",
    ])

    (OUTPUT / "REPORT.md").write_text("\n".join(report) + "\n")

    print("\n===== SUMMARY =====")
    for item in summary:
        print(item)

    print("\nSaved:")
    print(OUTPUT / "per_query_results.csv")
    print(OUTPUT / "summary_results.csv")
    print(OUTPUT / "REPORT.md")
    print(
        "\nMean shared dense retrieval latency:",
        round(statistics.mean(retrieval_latencies), 3),
        "ms",
    )


if __name__ == "__main__":
    main()
