"""Counterfactual learner-profile evaluation for PRISM retrieval."""

import argparse
import copy
import csv
import json
from pathlib import Path

from app.rag.retriever import retrieve
from app.rag.learner_state_provider import build_prerequisite_relevance
from app.rag.learner_aware_reranker_v2 import (
    identify_query_relevant_concepts,
    filter_query_aligned_candidates,
    rerank_candidates_v2,
)
from app.rag.evidence_selector import select_diverse_candidates
from research.retrieval_evaluation.metrics import evaluate_ranking


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "curriculum"
OUTPUT = ROOT / "research" / "retrieval_evaluation" / "results" / "synthetic_profiles"

PROFILES = {
    "high_mastery": 0.90,
    "low_mastery": 0.15,
    "mixed_mastery": None,
    "unknown_mastery": None,
}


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


def relevant_concepts_for_chunks(chunks, relevant_ids, mapping):
    return {
        concept
        for chunk in chunks
        if chunk["chunk_id"] in relevant_ids
        for concept in mapping.get(chunk["chunk_id"], [])
    }


def make_profile(profile_name, query_concepts):
    """Create a deterministic synthetic mastery dictionary."""
    concepts = sorted(query_concepts)

    if profile_name == "high_mastery":
        return {concept: 0.90 for concept in concepts}

    if profile_name == "low_mastery":
        return {concept: 0.15 for concept in concepts}

    if profile_name == "mixed_mastery":
        return {
            concept: (0.15 if index % 2 == 0 else 0.90)
            for index, concept in enumerate(concepts)
        }

    if profile_name == "unknown_mastery":
        return {}

    raise ValueError(f"Unknown profile: {profile_name}")


def rank_candidates(candidates, mastery, prerequisite, query_concepts):
    ranked = rerank_candidates_v2(
        candidates=copy.deepcopy(candidates),
        learner_mastery=mastery,
        prerequisite_relevance=prerequisite,
        query_relevant_concepts=query_concepts,
        limit=len(candidates),
    )

    # The shared evidence selector expects rerank.final_score.
    for item in ranked:
        item["rerank"] = {
            "final_score": item["rerank_v2"]["final_score"]
        }

    return ranked


def mean_absolute_rank_shift(profile_ids, baseline_ids):
    baseline_rank = {
        chunk_id: index
        for index, chunk_id in enumerate(baseline_ids)
    }
    profile_rank = {
        chunk_id: index
        for index, chunk_id in enumerate(profile_ids)
    }

    common = set(baseline_rank) & set(profile_rank)
    if not common:
        return 0.0

    return sum(
        abs(baseline_rank[item] - profile_rank[item])
        for item in common
    ) / len(common)


def top_k_overlap(profile_ids, baseline_ids, k):
    first = set(profile_ids[:k])
    second = set(baseline_ids[:k])
    if not first and not second:
        return 1.0
    return len(first & second) / k


def write_csv(path, rows):
    if not rows:
        return
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--candidate-limit", type=int, default=20)
    parser.add_argument("--semantic-floor-ratio", type=float, default=0.94)
    args = parser.parse_args()

    if args.k < 1 or args.candidate_limit < args.k:
        parser.error("Require k >= 1 and candidate-limit >= k.")

    if not 0 < args.semantic_floor_ratio <= 1:
        parser.error("semantic-floor-ratio must be in (0, 1].")

    queries = load_json(DATA / "retrieval_eval.json")
    chunks = load_json(DATA / "ncert_poc_chunks.json")
    mappings = load_json(DATA / "ncert_poc_chunk_concept_map.json")
    mapping = concept_map_by_chunk(mappings)

    rows = []
    diagnostics = []

    print(f"Queries: {len(queries)}")
    print(f"Profiles: {', '.join(PROFILES)}")
    print(f"Candidate pool: {args.candidate_limit}")
    print(f"Evaluation cutoff: {args.k}")
    print(f"Semantic floor ratio: {args.semantic_floor_ratio}")
    print("Synthetic profiles only. No learner database records are read or changed.")
    print()

    for query_index, query_record in enumerate(queries, 1):
        query = query_record["query"]
        candidates = retrieve(query, limit=args.candidate_limit)

        # Attach canonical concept mappings if Qdrant did not return them.
        for candidate in candidates:
            if not candidate.get("concept_ids"):
                candidate["concept_ids"] = mapping.get(
                    candidate.get("chunk_id"), []
                )

        query_concepts = identify_query_relevant_concepts(
            candidates,
            semantic_floor_ratio=args.semantic_floor_ratio,
        )

        aligned = filter_query_aligned_candidates(candidates, query_concepts)

        if len(aligned) < args.k:
            raise RuntimeError(
                f"Query {query_index} has only {len(aligned)} aligned "
                f"candidates, fewer than k={args.k}."
            )

        all_candidate_concepts = sorted({
            concept
            for item in candidates
            for concept in item.get("concept_ids", [])
            if concept
        })

        relevant_ids = relevant_chunks(chunks, query_record)
        relevant_concepts = relevant_concepts_for_chunks(
            chunks, relevant_ids, mapping
        )

        query_results = {}

        for profile_name in PROFILES:
            mastery = make_profile(profile_name, query_concepts)

            prerequisite = build_prerequisite_relevance(
                all_candidate_concepts,
                mastery,
            )

            ranked = rank_candidates(
                aligned,
                mastery,
                prerequisite,
                query_concepts,
            )

            selected = select_diverse_candidates(
                ranked,
                limit=args.k,
            )

            ranked_ids = [
                item.get("chunk_id", "")
                for item in ranked
            ]
            selected_ids = [
                item.get("chunk_id", "")
                for item in selected
            ]

            metrics = evaluate_ranking(
                selected,
                relevant_ids,
                relevant_concepts,
                args.k,
            )

            query_results[profile_name] = {
                "ranked_ids": ranked_ids,
                "selected_ids": selected_ids,
                "metrics": metrics,
            }

            rows.append({
                "query_id": query_index,
                "query": query,
                "subject": query_record["subject"],
                "chapter": query_record["chapter"],
                "expected_section": query_record["expected_section"],
                "profile": profile_name,
                "query_relevant_concept_count": len(query_concepts),
                "aligned_candidate_count": len(aligned),
                "synthetic_mastery_concept_count": len(mastery),
                "returned_chunk_ids": "|".join(selected_ids),
                **{
                    key: round(value, 5)
                    for key, value in metrics.items()
                },
            })

        baseline = query_results["unknown_mastery"]
        baseline_ranked = baseline["ranked_ids"]
        baseline_selected = baseline["selected_ids"]

        for profile_name in PROFILES:
            result = query_results[profile_name]

            diagnostics.append({
                "query_id": query_index,
                "profile": profile_name,
                "mean_absolute_candidate_rank_shift": round(
                    mean_absolute_rank_shift(
                        result["ranked_ids"],
                        baseline_ranked,
                    ),
                    5,
                ),
                "selected_top_k_overlap_with_unknown": round(
                    top_k_overlap(
                        result["selected_ids"],
                        baseline_selected,
                        args.k,
                    ),
                    5,
                ),
                "candidate_order_changed": (
                    result["ranked_ids"] != baseline_ranked
                ),
                "selected_evidence_changed": (
                    result["selected_ids"] != baseline_selected
                ),
            })

        print(
            f"[{query_index}/{len(queries)}] {query[:70]} "
            f"| query concepts={len(query_concepts)} "
            f"| aligned candidates={len(aligned)}"
        )

    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT / "per_query_results.csv", rows)
    write_csv(OUTPUT / "profile_diagnostics.csv", diagnostics)

    metric_names = [
        "precision_at_k",
        "recall_at_k",
        "ndcg_at_k",
        "concept_coverage_at_k",
        "concept_redundancy_at_k",
    ]

    summary = []
    for profile_name in PROFILES:
        profile_rows = [
            row for row in rows
            if row["profile"] == profile_name
        ]

        item = {
            "profile": profile_name,
            "query_count": len(profile_rows),
        }

        for metric in metric_names:
            item[f"mean_{metric}"] = round(
                sum(row[metric] for row in profile_rows)
                / len(profile_rows),
                5,
            )

        summary.append(item)

    write_csv(OUTPUT / "summary_results.csv", summary)

    diagnostic_summary = []
    for profile_name in PROFILES:
        profile_rows = [
            row for row in diagnostics
            if row["profile"] == profile_name
        ]

        diagnostic_summary.append({
            "profile": profile_name,
            "mean_absolute_candidate_rank_shift": round(
                sum(
                    row["mean_absolute_candidate_rank_shift"]
                    for row in profile_rows
                ) / len(profile_rows),
                5,
            ),
            "mean_selected_top_k_overlap_with_unknown": round(
                sum(
                    row["selected_top_k_overlap_with_unknown"]
                    for row in profile_rows
                ) / len(profile_rows),
                5,
            ),
            "queries_with_candidate_order_change": sum(
                row["candidate_order_changed"]
                for row in profile_rows
            ),
            "queries_with_selected_evidence_change": sum(
                row["selected_evidence_changed"]
                for row in profile_rows
            ),
        })

    write_csv(
        OUTPUT / "diagnostic_summary.csv",
        diagnostic_summary,
    )

    report = [
        "# PRISM Synthetic Learner-Profile Evaluation",
        "",
        f"- Queries: {len(queries)}",
        f"- Corpus chunks: {len(chunks)}",
        f"- Candidate pool: {args.candidate_limit}",
        f"- Evaluation cutoff: {args.k}",
        f"- Semantic floor ratio: {args.semantic_floor_ratio}",
        "- Profiles: high (0.90), low (0.15), mixed (0.15/0.90), unknown",
        "- Query alignment: heuristic based on candidate semantic scores",
        "- Relevance labels: exact subject, chapter, and expected-section match",
        "- Evidence selector: shared across all profiles",
        "- Learner data: synthetic dictionaries only; no database writes",
        "",
        "## Retrieval quality",
        "",
        "| Profile | Precision | Recall | nDCG | Coverage | Redundancy |",
        "|---|---:|---:|---:|---:|---:|",
    ]

    for item in summary:
        report.append(
            f"| {item['profile']} "
            f"| {item['mean_precision_at_k']:.5f} "
            f"| {item['mean_recall_at_k']:.5f} "
            f"| {item['mean_ndcg_at_k']:.5f} "
            f"| {item['mean_concept_coverage_at_k']:.5f} "
            f"| {item['mean_concept_redundancy_at_k']:.5f} |"
        )

    report.extend([
        "",
        "## Change relative to unknown mastery",
        "",
        "| Profile | Mean rank shift | Top-k overlap | Queries with rank change | Queries with evidence change |",
        "|---|---:|---:|---:|---:|",
    ])

    for item in diagnostic_summary:
        report.append(
            f"| {item['profile']} "
            f"| {item['mean_absolute_candidate_rank_shift']:.5f} "
            f"| {item['mean_selected_top_k_overlap_with_unknown']:.5f} "
            f"| {item['queries_with_candidate_order_change']} "
            f"| {item['queries_with_selected_evidence_change']} |"
        )

    report.extend([
        "",
        "## Interpretation limits",
        "",
        "These are controlled counterfactual profiles, not observed learners.",
        "The profiles assign synthetic mastery only to query-aligned concepts.",
        "The unknown profile is the non-personalized reference under the same V2 score scale.",
        "Section-membership labels are weak relevance labels, not expert judgements.",
        "Query-aligned concepts are inferred heuristically, not supplied as ground truth.",
        "Results test whether retrieval responds to learner-state changes; they do not establish real-world learning gains or generalization.",
    ])

    (OUTPUT / "REPORT.md").write_text("\n".join(report) + "\n")

    print("\n===== PROFILE SUMMARY =====")
    for item in summary:
        print(item)

    print("\n===== CHANGE DIAGNOSTICS =====")
    for item in diagnostic_summary:
        print(item)

    print(f"\nSaved results to: {OUTPUT}")


if __name__ == "__main__":
    main()
