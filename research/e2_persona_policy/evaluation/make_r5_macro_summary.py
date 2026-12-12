#!/usr/bin/env python3
"""Regenerate r5_macro_summary.csv from query_summary.csv (checklist rule R5).

Macro = unweighted mean over queries with at least one applicable fact in the
category (empty queries excluded, no imputation). Pooled = sums over facts.
Descriptive only; no inferential statistics.

Usage:
  python3 make_r5_macro_summary.py RESULTS_DIR --out PATH/r5_macro_summary.csv
Refuses to overwrite an existing --out file unless --force is given.
"""
import argparse, csv, sys
from pathlib import Path

ORDER = [("direct_core", "A"), ("direct_core", "C"), ("AS", "A"), ("AS", "C"),
         ("direct_optional", "A"), ("direct_optional", "C"), ("RS", "A"), ("RS", "C")]
FIELDS = ["condition", "category", "applicable_queries", "macro_graded_mean_pct",
          "macro_full_credit_pct", "pooled_graded_mean_pct", "pooled_full_credit_pct"]


def build(results_dir):
    with open(Path(results_dir) / "query_summary.csv", newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    out = []
    for category, condition in ORDER:
        used = []
        for r in rows:
            if r["condition"] == condition and r["category"] == category and int(r["eligible_facts"]) > 0:
                n, full = int(r["eligible_facts"]), int(r["correctly_explained"])
                score_sum = round(float(r["graded_mean_pct"]) * 2 * n / 100)  # integer by construction
                used.append((n, full, score_sum))
        if not used:
            raise ValueError(f"No applicable queries for {condition}/{category}")
        n_all, full_all, sum_all = (sum(u[i] for u in used) for i in range(3))
        out.append({
            "condition": condition, "category": category, "applicable_queries": len(used),
            "macro_graded_mean_pct": round(sum(s * 100 / (2 * n) for n, _, s in used) / len(used), 4),
            "macro_full_credit_pct": round(sum(f * 100 / n for n, f, _ in used) / len(used), 4),
            "pooled_graded_mean_pct": round(sum_all * 100 / (2 * n_all), 4),
            "pooled_full_credit_pct": round(full_all * 100 / n_all, 4),
        })
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("results_dir", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if args.out.exists() and not args.force:
        sys.exit(f"Refusing to overwrite {args.out} (use --force)")
    with open(args.out, "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)  # default CRLF, as in the published file
        writer.writeheader()
        writer.writerows(build(args.results_dir))
    print(f"wrote {args.out}")
