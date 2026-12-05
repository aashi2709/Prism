import csv
import random
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "research/retrieval_evaluation/results/ablation_v1"
INPUT = RESULTS / "per_query_results.csv"
OUTPUT = RESULTS / "paired_analysis.md"

METRICS = ["precision_at_k", "recall_at_k", "ndcg_at_k"]

COMPARISONS = [
    ("D_V2_query_conditioned_with_filter",
     "E_dense_query_filtered_no_personalization"),
    ("B_V1_verified_with_filter",
     "E_dense_query_filtered_no_personalization"),
    ("D_V2_query_conditioned_with_filter",
     "B_V1_verified_with_filter"),
    ("B_V1_verified_with_filter",
     "A_V1_verified_no_filter"),
    ("C_V2_all_concepts_no_filter",
     "A_V1_verified_no_filter"),
]

ITERATIONS = 10000
SEED = 42

with INPUT.open(newline="") as f:
    rows = list(csv.DictReader(f))

indexed = {
    (row["query_id"], row["method"]): row
    for row in rows
}

query_ids = sorted(
    {row["query_id"] for row in rows},
    key=int
)

methods = sorted({row["method"] for row in rows})

expected = len(query_ids) * len(methods)
if len(rows) != expected or len(indexed) != expected:
    raise ValueError("Missing or duplicate query-method observations")

rng = random.Random(SEED)


def bootstrap_ci(values):
    n = len(values)
    samples = []

    for _ in range(ITERATIONS):
        sample = [rng.choice(values) for _ in range(n)]
        samples.append(sum(sample) / n)

    samples.sort()

    low = samples[int(0.025 * ITERATIONS)]
    high = samples[int(0.975 * ITERATIONS)]

    return low, high


report = [
    "# Paired Ablation Statistical Analysis",
    "",
    f"- Queries: {len(query_ids)}",
    f"- Methods: {len(methods)}",
    f"- Observations: {len(rows)}",
    f"- Bootstrap iterations: {ITERATIONS}",
    f"- Random seed: {SEED}",
    "- Unit of analysis: paired query",
    "- Confidence intervals: 95% percentile bootstrap",
    "",
    "## Mean performance by method",
    "",
    "| Method | Precision@5 | Recall@5 | nDCG@5 |",
    "|---|---:|---:|---:|",
]

for method in methods:
    values = {}
    for metric in METRICS:
        values[metric] = sum(
            float(indexed[(qid, method)][metric])
            for qid in query_ids
        ) / len(query_ids)

    report.append(
        f"| {method} | {values['precision_at_k']:.5f} "
        f"| {values['recall_at_k']:.5f} "
        f"| {values['ndcg_at_k']:.5f} |"
    )

for first, second in COMPARISONS:
    report.extend([
        "",
        f"## {first} vs {second}",
        "",
        "Positive differences favour the first method.",
        "",
    ])

    for metric in METRICS:
        differences = [
            float(indexed[(qid, first)][metric])
            - float(indexed[(qid, second)][metric])
            for qid in query_ids
        ]

        wins = sum(x > 0 for x in differences)
        ties = sum(x == 0 for x in differences)
        losses = sum(x < 0 for x in differences)

        mean_diff = sum(differences) / len(differences)
        low, high = bootstrap_ci(differences)

        report.extend([
            f"### {metric}",
            f"- Mean paired difference: {mean_diff:.5f}",
            f"- Query wins / ties / losses: {wins} / {ties} / {losses}",
            f"- 95% bootstrap CI: [{low:.5f}, {high:.5f}]",
            "",
        ])

        print(
            f"{first} vs {second} | {metric}: "
            f"mean={mean_diff:.5f}, "
            f"wins/ties/losses={wins}/{ties}/{losses}, "
            f"CI=[{low:.5f}, {high:.5f}]"
        )

    report.append("")

OUTPUT.write_text("\n".join(report))
print(f"\nSaved paired analysis: {OUTPUT}")
