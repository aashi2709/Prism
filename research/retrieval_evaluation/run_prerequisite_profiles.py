"""Evaluate prerequisite-aware retrieval under curriculum-wide synthetic profiles."""

import argparse
import copy
import csv
import json
from pathlib import Path

from app.rag.retriever import retrieve
from app.knowledge_graph.service import get_prerequisites
from app.rag.learner_state_provider import build_prerequisite_relevance
from app.rag.learner_aware_reranker_v2 import (
    identify_query_relevant_concepts,
    rerank_candidates_v2,
)
from app.rag.evidence_selector import select_diverse_candidates
from research.retrieval_evaluation.metrics import evaluate_ranking


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "curriculum"
OUTPUT = (
    ROOT / "research" / "retrieval_evaluation"
    / "results" / "prerequisite_profiles"
)

PROFILES = ("high_mastery", "low_mastery", "mixed_mastery", "unknown_mastery")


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


def make_profile(name, concept_universe):
    concepts = sorted(concept_universe)

    if name == "high_mastery":
        return {code: 0.90 for code in concepts}

    if name == "low_mastery":
        return {code: 0.15 for code in concepts}

    if name == "mixed_mastery":
        return {
            code: (0.15 if index % 2 == 0 else 0.90)
            for index, code in enumerate(concepts)
        }

    if name == "unknown_mastery":
        return {}

    raise ValueError(f"Unknown profile: {name}")


def rank_and_select(candidates, mastery, prerequisite, scope, k):
    ranked = rerank_candidates_v2(
        candidates=copy.deepcopy(candidates),
        learner_mastery=mastery,
        prerequisite_relevance=prerequisite,
        query_relevant_concepts=scope,
        limit=len(candidates),
    )

    for item in ranked:
        item["rerank"] = {
            "final_score": item["rerank_v2"]["final_score"]
        }

    return select_diverse_candidates(ranked, limit=k)


def select_dense(candidates, scope, k):
    """Non-personalized control using the same V2 score normalization."""
    return rank_and_select(
        candidates,
        mastery={},
        prerequisite={},
        scope=scope,
        k=k,
    )


def prerequisite_coverage(selected, target_prerequisites):
    if not target_prerequisites:
        return 0.0

    selected_concepts = {
        concept
        for item in selected
        for concept in item.get("concept_ids", [])
    }

    return len(selected_concepts & target_prerequisites) / len(
        target_prerequisites
    )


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

    # Build a curriculum-wide concept universe, not a query-specific profile.
    curriculum_concepts = {
        concept
        for item in mappings
        for concept in item.get("concept_ids", [])
        if concept
    }

    print(f"Curriculum concepts: {len(curriculum_concepts)}")
    print("Loading prerequisite graph relationships...")

    # Cache graph lookups so the experiment uses a consistent graph snapshot.
    graph_prerequisites = {
        code: get_prerequisites(code)
        for code in sorted(curriculum_concepts)
    }

    prerequisite_concepts = {
        item.get("code")
        for relationships in graph_prerequisites.values()
        for item in relationships
        if item.get("code")
    }

    concept_universe = curriculum_concepts | prerequisite_concepts

    # Include prerequisite concepts in the lookup universe as well.
    for code in sorted(prerequisite_concepts - curriculum_concepts):
        graph_prerequisites[code] = get_prerequisites(code)

    def cached_prerequisite_lookup(code):
        return graph_prerequisites.get(code, [])

    print(f"Profile concept universe: {len(concept_universe)}")
    print(f"Queries: {len(queries)}")
    print(f"Profiles: {', '.join(PROFILES)}")
    print(f"Candidate pool: {args.candidate_limit}")
    print(f"Selection cutoff: {args.k}")
    print()

    rows = []

    for query_index, query_record in enumerate(queries, 1):
        query = query_record["query"]
        candidates = retrieve(query, limit=args.candidate_limit)

        for candidate in candidates:
            if not candidate.get("concept_ids"):
                candidate["concept_ids"] = mapping.get(
                    candidate.get("chunk_id"), []
                )

        # Direct query concepts are identified using the existing heuristic.
        direct_concepts = identify_query_relevant_concepts(
            candidates,
            semantic_floor_ratio=args.semantic_floor_ratio,
        )

        # Expand the scope with immediate prerequisites of direct concepts.
        target_prerequisites = {
            relationship.get("code")
            for concept in direct_concepts
            for relationship in cached_prerequisite_lookup(concept)
            if relationship.get("code")
        }

        expanded_scope = direct_concepts | target_prerequisites

        expanded_candidates = [
            item for item in candidates
            if set(item.get("concept_ids") or []) & expanded_scope
        ]

        direct_candidates = [
            item for item in candidates
            if set(item.get("concept_ids") or []) & direct_concepts
        ]

        if len(expanded_candidates) < args.k:
            raise RuntimeError(
                f"Query {query_index}: only {len(expanded_candidates)} "
                f"expanded candidates for k={args.k}."
            )

        relevant_ids = relevant_chunks(chunks, query_record)
        relevant_concepts = relevant_concepts_for_chunks(
            chunks, relevant_ids, mapping
        )

        # Query-only dense baseline: no prerequisite expansion or personalization.
        direct_baseline = select_dense(
            direct_candidates,
            direct_concepts,
            args.k,
        )

        direct_metrics = evaluate_ranking(
            direct_baseline,
            relevant_ids,
            relevant_concepts,
            args.k,
        )

        rows.append({
            "query_id": query_index,
            "query": query,
            "profile": "query_only_dense_baseline",
            "direct_concept_count": len(direct_concepts),
            "prerequisite_concept_count": len(target_prerequisites),
            "expanded_candidate_count": len(expanded_candidates),
            "synthetic_mastery_concept_count": 0,
            "prerequisite_coverage_at_k": round(
                prerequisite_coverage(direct_baseline, target_prerequisites), 5
            ),
            "selected_prerequisite_passage_count": sum(
                bool(
                    set(item.get("concept_ids") or [])
                    & target_prerequisites
                )
                for item in direct_baseline
            ),
            "returned_chunk_ids": "|".join(
                item.get("chunk_id", "") for item in direct_baseline
            ),
            **{
                key: round(value, 5)
                for key, value in direct_metrics.items()
            },
        })

        for profile_name in PROFILES:
            mastery = make_profile(profile_name, concept_universe)

            prerequisite_relevance = build_prerequisite_relevance(
                sorted(concept_universe),
                mastery,
                prerequisite_lookup=cached_prerequisite_lookup,
            )

            selected = rank_and_select(
                expanded_candidates,
                mastery,
                prerequisite_relevance,
                expanded_scope,
                args.k,
            )

            metrics = evaluate_ranking(
                selected,
                relevant_ids,
                relevant_concepts,
                args.k,
            )

            rows.append({
                "query_id": query_index,
                "query": query,
                "profile": profile_name,
                "direct_concept_count": len(direct_concepts),
                "prerequisite_concept_count": len(target_prerequisites),
                "expanded_candidate_count": len(expanded_candidates),
                "synthetic_mastery_concept_count": len(mastery),
                "prerequisite_coverage_at_k": round(
                    prerequisite_coverage(selected, target_prerequisites), 5
                ),
                "selected_prerequisite_passage_count": sum(
                    bool(
                        set(item.get("concept_ids") or [])
                        & target_prerequisites
                    )
                    for item in selected
                ),
                "returned_chunk_ids": "|".join(
                    item.get("chunk_id", "") for item in selected
                ),
                **{
                    key: round(value, 5)
                    for key, value in metrics.items()
                },
            })

        print(
            f"[{query_index}/{len(queries)}] {query[:65]} "
            f"| direct={len(direct_concepts)} "
            f"| prerequisites={len(target_prerequisites)} "
            f"| expanded candidates={len(expanded_candidates)}"
        )

    OUTPUT.mkdir(parents=True, exist_ok=True)
    write_csv(OUTPUT / "per_query_results.csv", rows)

    profiles = ("query_only_dense_baseline",) + PROFILES
    metrics_names = [
        "precision_at_k",
        "recall_at_k",
        "ndcg_at_k",
        "concept_coverage_at_k",
        "concept_redundancy_at_k",
        "prerequisite_coverage_at_k",
        "selected_prerequisite_passage_count",
    ]

    summary = []

    for profile in profiles:
        profile_rows = [row for row in rows if row["profile"] == profile]
        result = {
            "profile": profile,
            "query_count": len(profile_rows),
        }

        for metric in metrics_names:
            result[f"mean_{metric}"] = round(
                sum(row[metric] for row in profile_rows)
                / len(profile_rows),
                5,
            )

        summary.append(result)

    write_csv(OUTPUT / "summary_results.csv", summary)

    report = [
        "# PRISM Prerequisite-Aware Synthetic Profile Evaluation",
        "",
        f"- Queries: {len(queries)}",
        f"- Corpus chunks: {len(chunks)}",
        f"- Curriculum concept universe: {len(concept_universe)}",
        f"- Candidate pool: {args.candidate_limit}",
        f"- Selection cutoff: {args.k}",
        f"- Semantic floor ratio: {args.semantic_floor_ratio}",
        "- Synthetic profiles: high 0.90, low 0.15, mixed 0.15/0.90, unknown",
        "- Profiles are consistent across the curriculum, not query-specific",
        "- Retrieval scope includes direct concepts and their immediate prerequisites",
        "- Query-only dense baseline does not use prerequisite expansion",
        "- Relevance labels are exact subject, chapter, and expected-section matches",
        "- Prerequisite coverage measures selected evidence containing target prerequisites",
        "- No learner database records are read or modified",
        "",
        "## Aggregate results",
        "",
        "| Profile | Precision | Recall | nDCG | Prerequisite coverage | Prerequisite passages |",
        "|---|---:|---:|---:|---:|---:|",
    ]

    for item in summary:
        report.append(
            f"| {item['profile']} "
            f"| {item['mean_precision_at_k']:.5f} "
            f"| {item['mean_recall_at_k']:.5f} "
            f"| {item['mean_ndcg_at_k']:.5f} "
            f"| {item['mean_prerequisite_coverage_at_k']:.5f} "
            f"| {item['mean_selected_prerequisite_passage_count']:.5f} |"
        )

    report.extend([
        "",
        "## Interpretation limits",
        "",
        "The direct query concepts are identified by a semantic-score threshold heuristic.",
        "Prerequisite relationships are immediate graph edges, not transitive closure.",
        "Profiles are synthetic counterfactuals, not observed learners.",
        "The query-only baseline and expanded-scope profiles use different candidate scopes.",
        "Section labels are weak relevance labels, not expert judgements.",
        "Prerequisite coverage measures concept presence, not explanation quality.",
        "The experiment does not establish improved learning outcomes.",
    ])

    (OUTPUT / "REPORT.md").write_text("\n".join(report) + "\n")

    print("\n===== PREREQUISITE PROFILE SUMMARY =====")
    for item in summary:
        print(item)

    print(f"\nSaved results to: {OUTPUT}")


if __name__ == "__main__":
    main()
