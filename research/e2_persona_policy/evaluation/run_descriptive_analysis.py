#!/usr/bin/env python3
"""Summarize adjudicated E2 ratings without confirmatory tests or intervals."""

import argparse
import csv
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
E2 = ROOT / "research" / "e2_persona_policy"
CHECKLIST = E2 / "prism_e2_checklists_revised.csv"

CLUSTERS = {
    "distance_formula": {"Q02", "Q21", "Q22"},
    "section_formula": {"Q03", "Q23", "Q24"},
    "quadratic_equations": {"Q01", "Q15", "Q18"},
    "spherical_mirrors": {"Q27", "Q28"},
    "refraction_and_refractive_index": {"Q05", "Q31"},
    "lenses": {"Q06", "Q33", "Q34"},
    "human_eye": {"Q07", "Q35", "Q36", "Q37"},
    "prism_and_dispersion": {"Q38", "Q39"},
}


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows, fields):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def number(value, allowed, field, row_id):
    try:
        raw = Decimal(str(value).strip())
    except Exception:
        raise SystemExit(f"Missing/invalid {field} for {row_id}")
    if not raw.is_finite() or raw != raw.to_integral_value():
        raise SystemExit(f"Non-integer {field} for {row_id}: {value}")
    n = int(raw)
    if n not in allowed:
        raise SystemExit(f"Out-of-range {field} for {row_id}: {n}")
    return n


def rating_number(value, field, row_id):
    try:
        n = Decimal(str(value).strip())
    except Exception:
        raise SystemExit(f"Missing/invalid {field} for {row_id}")
    if n < 1 or n > 5 or n * 2 != (n * 2).to_integral_value():
        raise SystemExit(f"Out-of-range or non-half-point {field} for {row_id}: {value}")
    return float(n)


def round_half_up(value):
    return int(Decimal(str(value)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def cluster_for(qid):
    matches = [name for name, ids in CLUSTERS.items() if qid in ids]
    if len(matches) != 1:
        raise SystemExit(f"Query has no unique preregistered cluster: {qid}")
    return matches[0]


def metrics(rows):
    n = len(rows)
    if not n:
        return {"eligible_facts": 0, "correctly_explained": 0,
                "coverage_pct": "", "graded_mean_pct": ""}
    correct = sum(r["score"] == 2 for r in rows)
    score_sum = sum(r["score"] for r in rows)
    return {
        "eligible_facts": n,
        "correctly_explained": correct,
        "coverage_pct": round(correct * 100 / n, 4),
        "graded_mean_pct": round(score_sum * 100 / (2 * n), 4),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--condition-key", required=True, type=Path,
                        help="Private answer_id/query_id/condition mapping")
    parser.add_argument("--fact-scores", required=True, type=Path,
                        help="Final adjudicated fact CSV: answer_id,fact_id,final_score,q05_d1_strict_score")
    parser.add_argument("--answer-scores", required=True, type=Path,
                        help="Final answer CSV: answer_id,final_correctness,final_groundedness")
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--checklist", type=Path, default=CHECKLIST,
                        help="Checklist CSV (defaults to the frozen E2 checklist)")
    parser.add_argument("--expected-answers", type=int, default=44,
                        help="Expected answer count (default: 44)")
    args = parser.parse_args()

    key_rows = read_csv(args.condition_key)
    pairs = [(r["query_id"], r["condition"]) for r in key_rows]
    if len(set(pairs)) != len(pairs):
        raise SystemExit("Duplicate (query_id, condition) rows in condition key")
    facts = [r for r in read_csv(args.checklist) if (
        (r["checklist_type"] == "direct" and r["tier"] in {"core", "optional"}
         and r["scoring_status"] in {"active", "active_override"})
        or (r["checklist_type"] == "prerequisite" and r["prereq_class"] in {"AS", "RS"}
            and r["scoring_status"] in {"active", "active_override", "active_exploratory"})
    )]
    fact_by_key = {(r["query_id"], r["fact_id"]): r for r in facts}
    id_key = {r["answer_id"]: (r["query_id"], r["condition"]) for r in key_rows}
    if len(id_key) != len(key_rows):
        raise SystemExit("Duplicate answer IDs in condition key")
    if any(condition not in {"A", "C"} for _, condition in id_key.values()):
        raise SystemExit("Condition key contains an invalid condition")
    q_conditions = defaultdict(set)
    for qid, condition in id_key.values():
        q_conditions[qid].add(condition)
    if any(conditions != {"A", "C"} for conditions in q_conditions.values()):
        raise SystemExit("Condition key must contain complete A/C query pairs only")

    scores = {}
    for row in read_csv(args.fact_scores):
        answer_id, fact_id = row["answer_id"], row["fact_id"]
        if answer_id not in id_key:
            raise SystemExit(f"Unknown answer_id in fact scores: {answer_id}")
        qid, condition = id_key[answer_id]
        fact = fact_by_key.get((qid, fact_id))
        if fact is None:
            raise SystemExit(f"Ineligible/unknown checklist fact: {qid} {fact_id}")
        key = (answer_id, fact_id)
        if key in scores:
            raise SystemExit(f"Duplicate adjudicated score: {key}")
        score = number(row.get("final_score"), {0, 1, 2}, "final_score", key)
        strict = row.get("q05_d1_strict_score", "").strip()
        strict_score = None
        if qid == "Q05" and fact_id == "D1":
            strict_score = number(strict, {0, 1, 2}, "q05_d1_strict_score", key)
        elif strict:
            raise SystemExit(f"Strict Q05 score only applies to Q05 D1: {key}")
        category = (
            "direct_core" if fact["checklist_type"] == "direct" and fact["tier"] == "core"
            else "direct_optional" if fact["checklist_type"] == "direct"
            else fact["prereq_class"]
        )
        scores[key] = {
            "answer_id": answer_id, "query_id": qid, "condition": condition,
            "fact_id": fact_id, "category": category, "score": score,
            "strict_score": strict_score,
        }

    expected = {(answer_id, fact["fact_id"]) for answer_id, (qid, _) in id_key.items()
                for fact in facts if fact["query_id"] == qid}
    if set(scores) != expected:
        missing = sorted(expected - set(scores))[:12]
        extra = sorted(set(scores) - expected)[:12]
        raise SystemExit(f"Adjudicated fact set incomplete/mismatched; missing={missing}; extra={extra}")

    if len(id_key) != args.expected_answers:
        raise SystemExit(
            f"Expected {args.expected_answers} answers, found {len(id_key)}"
        )

    answer_scores = {}
    for row in read_csv(args.answer_scores):
        answer_id = row["answer_id"]
        if answer_id not in id_key or answer_id in answer_scores:
            raise SystemExit(f"Unknown or duplicate answer_id in answer scores: {answer_id}")
        answer_scores[answer_id] = {
            "correctness": rating_number(row.get("final_correctness"), "final_correctness", answer_id),
            "groundedness": rating_number(row.get("final_groundedness"), "final_groundedness", answer_id),
            "correctness_r1": number(row.get("rater_1_correctness"), {1, 2, 3, 4, 5}, "rater_1_correctness", answer_id),
            "correctness_r2": number(row.get("rater_2_correctness"), {1, 2, 3, 4, 5}, "rater_2_correctness", answer_id),
            "groundedness_r1": number(row.get("rater_1_groundedness"), {1, 2, 3, 4, 5}, "rater_1_groundedness", answer_id),
            "groundedness_r2": number(row.get("rater_2_groundedness"), {1, 2, 3, 4, 5}, "rater_2_groundedness", answer_id),
            "correctness_derivation": row.get("correctness_derivation", "").strip(),
            "groundedness_derivation": row.get("groundedness_derivation", "").strip(),
        }

        for dim in ("correctness", "groundedness"):
            score = answer_scores[answer_id]
            r1 = Decimal(str(score[f"{dim}_r1"]))
            r2 = Decimal(str(score[f"{dim}_r2"]))
            final = Decimal(str(score[dim]))
            flag = score[f"{dim}_derivation"]

            if flag == "agreed" and not (r1 == r2 == final):
                raise SystemExit(
                    f"{dim} flag 'agreed' inconsistent for {answer_id}"
                )
            if flag == "one_point_mean" and not (
                abs(r1 - r2) == 1 and final == (r1 + r2) / 2
            ):
                raise SystemExit(
                    f"{dim} flag 'one_point_mean' inconsistent for {answer_id}"
                )
            if flag == "adjudicated" and abs(r1 - r2) < 2:
                raise SystemExit(
                    f"{dim} flag 'adjudicated' but R1/R2 differ by less than 2 "
                    f"for {answer_id}"
                )
        allowed_derivations = {"agreed", "one_point_mean", "adjudicated"}
        for dimension in ("correctness", "groundedness"):
            flag = answer_scores[answer_id][f"{dimension}_derivation"]
            if flag not in allowed_derivations:
                raise SystemExit(
                    f"Invalid or missing {dimension}_derivation for {answer_id}: {flag}"
                )
    if set(answer_scores) != set(id_key):
        raise SystemExit("Answer-level adjudication must contain exactly one row per answer in the key")

    fact_list = list(scores.values())
    categories = ["direct_core", "AS", "direct_optional", "RS"]
    summary_rows, query_rows, cluster_rows, pair_rows, loo_rows, sensitivity_rows = [], [], [], [], [], []
    for condition in ["A", "C"]:
        for cat in categories:
            subset = [r for r in fact_list if r["condition"] == condition and r["category"] == cat]
            m = metrics(subset)
            m.update(condition=condition, category=cat,
                     applicable_queries=len({r["query_id"] for r in subset}))
            summary_rows.append(m)
            for qid in sorted(q_conditions):
                qsubset = [r for r in subset if r["query_id"] == qid]
                qm = metrics(qsubset)
                qm.update(condition=condition, query_id=qid, cluster=cluster_for(qid), category=cat)
                query_rows.append(qm)
            for cluster, qids in CLUSTERS.items():
                csubset = [r for r in subset if r["query_id"] in qids]
                cm = metrics(csubset)
                cm.update(condition=condition, cluster=cluster, category=cat,
                           applicable_queries=len({r["query_id"] for r in csubset}))
                cluster_rows.append(cm)
            for cluster in CLUSTERS:
                kept = [r for r in subset if cluster_for(r["query_id"]) != cluster]
                lm = metrics(kept)
                lm.update(condition=condition, omitted_cluster=cluster, category=cat)
                loo_rows.append(lm)

    for qid in sorted(q_conditions):
        for cat in categories:
            row = {"query_id": qid, "category": cat}
            pair_metrics = {}
            for condition in ["A", "C"]:
                subset = [r for r in fact_list if r["query_id"] == qid and r["condition"] == condition and r["category"] == cat]
                pair_metrics[condition] = metrics(subset)
                row[f"{condition}_n"] = pair_metrics[condition]["eligible_facts"]
                row[f"{condition}_coverage_pct"] = pair_metrics[condition]["coverage_pct"]
                row[f"{condition}_graded_mean_pct"] = pair_metrics[condition]["graded_mean_pct"]
            for metric in ["coverage_pct", "graded_mean_pct"]:
                a, c = pair_metrics["A"][metric], pair_metrics["C"][metric]
                row[f"C_minus_A_{metric}"] = round(c-a, 4) if a != "" and c != "" else ""
            pair_rows.append(row)

    scopes = {
        "direct_core": {"direct_core"},
        "direct_all_active": {"direct_core", "direct_optional"},
        "AS": {"AS"},
        "AS_plus_RS_exploratory": {"AS", "RS"},
    }
    for condition in ["A", "C"]:
        for scope, cats in scopes.items():
            for q18_mode in ["included", "omitted"]:
                rows = [r.copy() for r in fact_list if r["condition"] == condition and r["category"] in cats
                        and (q18_mode == "included" or r["query_id"] != "Q18")]
                sm = metrics(rows)
                sm.update(condition=condition, scope=scope, sensitivity="Q18_" + q18_mode)
                sensitivity_rows.append(sm)
            for q39_mode in ["included", "omitted"]:
                rows = [r.copy() for r in fact_list if r["condition"] == condition and r["category"] in cats
                        and (q39_mode == "included" or r["query_id"] != "Q39")]
                sm = metrics(rows)
                sm.update(condition=condition, scope=scope, sensitivity="Q39_" + q39_mode)
                sensitivity_rows.append(sm)
        for strict in [False, True]:
            rows = [r.copy() for r in fact_list if r["condition"] == condition and r["category"] == "direct_core"]
            if strict:
                for row in rows:
                    if row["query_id"] == "Q05" and row["fact_id"] == "D1":
                        row["score"] = row["strict_score"]
            sm = metrics(rows)
            sm.update(condition=condition, scope="direct_core", sensitivity="Q05_D1_" + ("strict_speed_only" if strict else "R8_equivalence"))
            sensitivity_rows.append(sm)
        q27_p3 = fact_by_key.get(("Q27", "P3"))
        if q27_p3 is not None:
            q27_category = "AS" if q27_p3["prereq_class"] == "AS" else "RS"
            all_q27_rows = [r.copy() for r in fact_list if r["condition"] == condition and r["category"] == q27_category]
            without_q27_p3 = [r for r in all_q27_rows if not (r["query_id"] == "Q27" and r["fact_id"] == "P3")]
            for label, rows in [("Q27_P3_included", all_q27_rows), ("Q27_P3_excluded", without_q27_p3)]:
                sm = metrics(rows)
                sm.update(condition=condition, scope=q27_category, sensitivity=label)
                sensitivity_rows.append(sm)

    rating_rows = []
    for condition in ["A", "C"]:
        ids = [aid for aid, (_, cond) in id_key.items() if cond == condition]
        for label, field in [("correctness", "correctness"), ("groundedness", "groundedness")]:
            vals = [answer_scores[aid][field] for aid in ids]
            rating_rows.append({"condition": condition, "query_id": "", "cluster": "",
                                "rating": label, "answers": len(vals),
                                "mean_1_to_5": round(sum(vals)/len(vals), 4) if vals else ""})
        for qid in sorted(q_conditions):
            aid = next(aid for aid, pair in id_key.items() if pair == (qid, condition))
            for label, field in [("correctness", "correctness"), ("groundedness", "groundedness")]:
                rating_rows.append({"condition": condition, "query_id": qid,
                                    "cluster": cluster_for(qid), "rating": label,
                                    "answers": 1, "mean_1_to_5": answer_scores[aid][field]})

    # Answer-rating sensitivity analyses. These are descriptive alternatives
    # to the primary mean-based scores; no inferential tests are performed.
    rating_sensitivity_rows = []
    for label, primary_field, r1_field, r2_field, derivation_field in [
        ("correctness", "correctness", "correctness_r1", "correctness_r2", "correctness_derivation"),
        ("groundedness", "groundedness", "groundedness_r1", "groundedness_r2", "groundedness_derivation"),
    ]:
        methods = [
            ("primary_mean", primary_field, False),
            ("R1_only", r1_field, False),
            ("R2_only", r2_field, False),
            ("integer_rounded_mean_round_half_up", primary_field, True),
        ]
        for method, field, round_scores in methods:
            means = {}
            counts = {}
            for condition in ["A", "C"]:
                ids = [aid for aid, (_, cond) in id_key.items() if cond == condition]
                values = []
                for aid in ids:
                    score = answer_scores[aid][field]
                    if round_scores and answer_scores[aid][derivation_field] == "one_point_mean":
                        score = round_half_up(score)
                    values.append(score)
                means[condition] = round(sum(values) / len(values), 4) if values else ""
                counts[condition] = len(values)
            rating_sensitivity_rows.append({
                "rating": label,
                "sensitivity": method,
                "A_answers": counts["A"],
                "A_mean_1_to_5": means["A"],
                "C_answers": counts["C"],
                "C_mean_1_to_5": means["C"],
                "C_minus_A": round(means["C"] - means["A"], 4)
                    if means["A"] != "" and means["C"] != "" else "",
            })

    args.output_dir.mkdir(parents=True, exist_ok=True)
    fields = ["condition", "category", "eligible_facts", "correctly_explained", "coverage_pct", "graded_mean_pct", "applicable_queries"]
    write_csv(args.output_dir / "condition_summary.csv", summary_rows, fields)
    write_csv(args.output_dir / "query_summary.csv", query_rows,
              ["condition", "query_id", "cluster", "category", "eligible_facts", "correctly_explained", "coverage_pct", "graded_mean_pct"])
    write_csv(args.output_dir / "cluster_summary.csv", cluster_rows,
              ["condition", "cluster", "category", "eligible_facts", "correctly_explained", "coverage_pct", "graded_mean_pct", "applicable_queries"])
    write_csv(args.output_dir / "paired_query_differences.csv", pair_rows,
              ["query_id", "category", "A_n", "A_coverage_pct", "A_graded_mean_pct", "C_n", "C_coverage_pct", "C_graded_mean_pct", "C_minus_A_coverage_pct", "C_minus_A_graded_mean_pct"])
    write_csv(args.output_dir / "leave_one_cluster_out.csv", loo_rows,
              ["condition", "omitted_cluster", "category", "eligible_facts", "correctly_explained", "coverage_pct", "graded_mean_pct"])
    write_csv(args.output_dir / "sensitivity_summary.csv", sensitivity_rows,
              ["condition", "scope", "sensitivity", "eligible_facts", "correctly_explained", "coverage_pct", "graded_mean_pct"])
    write_csv(args.output_dir / "answer_level_summary.csv", rating_rows,
              ["condition", "query_id", "cluster", "rating", "answers", "mean_1_to_5"])
    write_csv(args.output_dir / "answer_rating_sensitivity.csv", rating_sensitivity_rows,
              ["rating", "sensitivity", "A_answers", "A_mean_1_to_5",
               "C_answers", "C_mean_1_to_5", "C_minus_A"])
    print(f"Wrote descriptive summaries for {len(q_conditions)} complete query pairs. No significance tests or confidence intervals were computed.")


if __name__ == "__main__":
    main()
