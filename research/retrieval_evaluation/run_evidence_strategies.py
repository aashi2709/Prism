"""Controlled comparison of direct and prerequisite evidence selection."""

import copy
import csv
from collections import defaultdict
from pathlib import Path

from app.rag.retriever import retrieve
from app.knowledge_graph.service import get_prerequisites
from app.rag.learner_aware_reranker_v2 import (
    identify_query_relevant_concepts,
)
from app.rag.evidence_selector import select_diverse_candidates
from research.retrieval_evaluation.metrics import evaluate_ranking


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "curriculum"
OUTPUT = ROOT / "research" / "retrieval_evaluation" / "results" / "evidence_strategies"

K = 5
CANDIDATE_LIMIT = 20
SEMANTIC_FLOOR_RATIO = 0.94
RELEVANCE_WEIGHT = 0.75


def load_json(path):
    import json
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


def concepts_for_chunks(chunks, chunk_ids, mapping):
    return {
        concept
        for chunk in chunks
        if chunk["chunk_id"] in chunk_ids
        for concept in mapping.get(chunk["chunk_id"], [])
    }


def candidate_concepts(candidates):
    return {
        concept
        for item in candidates
        for concept in item.get("concept_ids", [])
        if concept
    }


def selected_concepts(results):
    return {
        concept
        for item in results
        for concept in item.get("concept_ids", [])
        if concept
    }


def coverage(results, target_concepts):
    if not target_concepts:
        return 0.0
    return len(selected_concepts(results) & target_concepts) / len(target_concepts)


def prepare_candidates(candidates):
    """Give every strategy the same unpersonalized relevance scores."""
    prepared = copy.deepcopy(candidates)
    for item in prepared:
        item["rerank"] = {
            "final_score": max(0.0, min(1.0, float(item["score"])))
        }
    return prepared


def diverse_select(candidates, limit):
    if limit <= 0 or not candidates:
        return []

    return select_diverse_candidates(
        prepare_candidates(candidates),
        limit=min(limit, len(candidates)),
        relevance_weight=RELEVANCE_WEIGHT,
    )


def balanced_select(direct_candidates, prerequisite_candidates,
                    combined_candidates):
    """Select up to 3 direct and 2 prerequisite passages, then fill vacancies."""
    direct_selected = diverse_select(direct_candidates, 3)
    prerequisite_selected = diverse_select(prerequisite_candidates, 2)

    selected = direct_selected + prerequisite_selected
    selected_ids = {
        item.get("chunk_id")
        for item in selected
    }

    remaining = [
        item for item in combined_candidates
        if item.get("chunk_id") not in selected_ids
    ]

    vacancies = K - len(selected)
    if vacancies > 0:
        selected.extend(diverse_select(remaining, vacancies))

    return selected[:K]



def adaptive_select(direct_candidates, prerequisite_candidates,
                    combined_candidates, direct_concepts,
                    prerequisite_concepts):
    """Prioritize direct concept coverage, then add novel prerequisites."""

    direct_ranked = diverse_select(direct_candidates, K)
    prerequisite_ranked = diverse_select(prerequisite_candidates, K)
    combined_ranked = diverse_select(combined_candidates, K)

    selected = []
    selected_ids = set()
    covered_direct = set()

    # Secure direct evidence before allocating space to prerequisites.
    for item in direct_ranked:
        if len(selected) >= 4:
            break

        chunk_id = item.get("chunk_id")
        if chunk_id in selected_ids:
            continue

        selected.append(item)
        selected_ids.add(chunk_id)
        covered_direct.update(
            set(item.get("concept_ids", [])) & direct_concepts
        )

        if covered_direct >= direct_concepts:
            break

    # Add prerequisite passages only when they add new graph-linked coverage.
    covered_prerequisites = set()
    for item in selected:
        covered_prerequisites.update(
            set(item.get("concept_ids", [])) & prerequisite_concepts
        )

    for item in prerequisite_ranked:
        if len(selected) >= K:
            break

        chunk_id = item.get("chunk_id")
        if chunk_id in selected_ids:
            continue

        item_prerequisites = (
            set(item.get("concept_ids", [])) & prerequisite_concepts
        )
        if not (item_prerequisites - covered_prerequisites):
            continue

        selected.append(item)
        selected_ids.add(chunk_id)
        covered_prerequisites.update(item_prerequisites)

    # Fill vacancies with the strongest unused combined evidence.
    for item in combined_ranked:
        if len(selected) >= K:
            break

        chunk_id = item.get("chunk_id")
        if chunk_id in selected_ids:
            continue

        selected.append(item)
        selected_ids.add(chunk_id)

    return selected[:K]


def summarize(rows):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["strategy"]].append(row)

    summary = []
    for strategy, items in grouped.items():
        fields = [
            "precision_at_k",
            "recall_at_k",
            "ndcg_at_k",
            "direct_concept_coverage",
            "prerequisite_coverage",
            "direct_passage_count",
            "prerequisite_passage_count",
            "concept_redundancy_at_k",
            "returned_count",
        ]

        record = {
            "strategy": strategy,
            "query_count": len(items),
        }

        for field in fields:
            record[f"mean_{field}"] = round(
                sum(item[field] for item in items) / len(items), 5
            )

        summary.append(record)

    return summary


def write_csv(path, rows):
    if not rows:
        return
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)

    queries = load_json(DATA / "retrieval_eval_expanded_candidate.json")
    chunks = load_json(DATA / "ncert_poc_chunks.json")
    mappings = load_json(DATA / "ncert_poc_chunk_concept_map.json")
    mapping = concept_map_by_chunk(mappings)

    rows = []

    print(f"Queries: {len(queries)}")
    print(f"Candidate pool per query: {CANDIDATE_LIMIT}")
    print(f"Selection budget: {K}")
    print("Strategies: direct-only, prerequisite-only, combined, balanced, adaptive")
    print("No learner database records are read or changed.")
    print()

    for query_index, query_record in enumerate(queries, 1):
        query = query_record["query"]
        candidates = retrieve(query, limit=CANDIDATE_LIMIT)

        for candidate in candidates:
            if not candidate.get("concept_ids"):
                candidate["concept_ids"] = mapping.get(
                    candidate.get("chunk_id"), []
                )

        direct_concepts = identify_query_relevant_concepts(
            candidates,
            semantic_floor_ratio=SEMANTIC_FLOOR_RATIO,
        )

        prerequisite_concepts = set()
        for concept in direct_concepts:
            for prerequisite in get_prerequisites(concept):
                code = prerequisite.get("code") or prerequisite.get("id")
                if code and code not in direct_concepts:
                    prerequisite_concepts.add(code)

        direct_candidates = [
            item for item in candidates
            if set(item.get("concept_ids", [])) & direct_concepts
        ]

        prerequisite_candidates = [
            item for item in candidates
            if (
                set(item.get("concept_ids", [])) & prerequisite_concepts
                and not (set(item.get("concept_ids", [])) & direct_concepts)
            )
        ]

        combined_candidates = direct_candidates + [
            item for item in prerequisite_candidates
            if item.get("chunk_id") not in {
                candidate.get("chunk_id") for candidate in direct_candidates
            }
        ]

        direct_ids = relevant_chunks(chunks, query_record)
        direct_target_concepts = concepts_for_chunks(
            chunks, direct_ids, mapping
        )

        strategies = {
            "A_direct_only": diverse_select(direct_candidates, K),
            "B_prerequisite_only": diverse_select(prerequisite_candidates, K),
            "C_combined": diverse_select(combined_candidates, K),
            "D_balanced": balanced_select(
                direct_candidates,
                prerequisite_candidates,
                combined_candidates,
            ),
            "E_adaptive": adaptive_select(
                direct_candidates,
                prerequisite_candidates,
                combined_candidates,
                direct_concepts,
                prerequisite_concepts,
            ),
        }

        for strategy, selected in strategies.items():
            metrics = evaluate_ranking(
                selected,
                direct_ids,
                direct_target_concepts,
                K,
            )

            selected_concept_set = selected_concepts(selected)

            direct_count = sum(
                bool(set(item.get("concept_ids", [])) & direct_concepts)
                for item in selected
            )
            prerequisite_count = sum(
                bool(set(item.get("concept_ids", [])) & prerequisite_concepts)
                for item in selected
            )

            rows.append({
                "query_id": query_index,
                "query": query,
                "strategy": strategy,
                "candidate_pool_size": len(candidates),
                "direct_candidate_count": len(direct_candidates),
                "prerequisite_candidate_count": len(prerequisite_candidates),
                "combined_candidate_count": len(combined_candidates),
                "direct_concept_count": len(direct_concepts),
                "prerequisite_concept_count": len(prerequisite_concepts),
                "returned_count": len(selected),
                "direct_passage_count": direct_count,
                "prerequisite_passage_count": prerequisite_count,
                "direct_concept_coverage": round(
                    coverage(selected, direct_concepts), 5
                ),
                "prerequisite_coverage": round(
                    coverage(selected, prerequisite_concepts), 5
                ),
                "selected_chunk_ids": "|".join(
                    item.get("chunk_id", "") for item in selected
                ),
                **{
                    key: round(value, 5)
                    for key, value in metrics.items()
                },
            })

        print(
            f"[{query_index}/{len(queries)}] {query}\n"
            f"  direct concepts={len(direct_concepts)}, "
            f"prerequisites={len(prerequisite_concepts)}, "
            f"direct passages={len(direct_candidates)}, "
            f"prerequisite passages={len(prerequisite_candidates)}"
        )

    summary = summarize(rows)

    write_csv(OUTPUT / "per_query_results.csv", rows)
    write_csv(OUTPUT / "summary_results.csv", summary)

    report = [
        "# Direct vs Prerequisite Evidence Selection",
        "",
        f"- Queries: {len(queries)}",
        f"- Candidate pool: {CANDIDATE_LIMIT}",
        f"- Selection budget: {K}",
        f"- Semantic concept threshold: {SEMANTIC_FLOOR_RATIO}",
        "- Same dense candidate pool and selector across strategies.",
        "- Direct relevance uses exact expected-section labels.",
        "- Prerequisite coverage uses graph-linked prerequisite concepts.",
        "- Prerequisite coverage is not an expert judgement of usefulness.",
        "",
        "## Results",
        "",
        "| Strategy | Precision@5 | Recall@5 | nDCG@5 | Direct coverage | Prerequisite coverage |",
        "|---|---:|---:|---:|---:|---:|",
    ]

    for item in summary:
        report.append(
            f"| {item['strategy']} "
            f"| {item['mean_precision_at_k']:.3f} "
            f"| {item['mean_recall_at_k']:.3f} "
            f"| {item['mean_ndcg_at_k']:.3f} "
            f"| {item['mean_direct_concept_coverage']:.3f} "
            f"| {item['mean_prerequisite_coverage']:.3f} |"
        )

    report.extend([
        "",
        "## Interpretation limits",
        "",
        "The direct-only and prerequisite-only strategies may return fewer "
        "than five passages when their candidate subsets are small. "
        "Precision@5 retains a denominator of five, so short lists are "
        "penalized rather than silently treated as full lists.",
        "",
        "The balanced strategy uses a fixed target of up to three direct "
        "and two prerequisite passages, then fills vacancies from the "
        "remaining combined pool.",
        "",
        "Exact-section labels do not establish whether prerequisite "
        "passages are instructionally useful. Expert evaluation is still "
        "needed for that claim.",
    ])

    (OUTPUT / "REPORT.md").write_text("\n".join(report) + "\n")

    print("\n===== EVIDENCE STRATEGY SUMMARY =====")
    for item in summary:
        print(item)

    print(f"\nSaved results to: {OUTPUT}")


if __name__ == "__main__":
    main()
