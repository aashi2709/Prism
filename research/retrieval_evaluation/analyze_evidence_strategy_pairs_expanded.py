import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "research/retrieval_evaluation/results/evidence_strategies"
INPUT = RESULTS / "per_query_results.csv"
OUTPUT = RESULTS / "expanded_paired_analysis.md"

METRICS = [
    "precision_at_k",
    "recall_at_k",
    "ndcg_at_k",
    "direct_concept_coverage",
    "prerequisite_coverage",
    "concept_redundancy_at_k",
]

COMPARISONS = [
    ("C_combined", "A_direct_only"),
    ("C_combined", "E_adaptive"),
    ("E_adaptive", "D_balanced"),
    ("B_prerequisite_only", "A_direct_only"),
]

ITERATIONS = 10000
SEED = 42

with INPUT.open(newline="") as f:
    rows = list(csv.DictReader(f))

indexed = {
    (row["query_id"], row["strategy"]): row
    for row in rows
}

query_ids = sorted(
    {row["query_id"] for row in rows},
    key=int
)

strategies = sorted({row["strategy"] for row in rows})

expected = len(query_ids) * len(strategies)

if len(rows) != expected or len(indexed) != expected:
    raise ValueError(
        f"Data integrity error: expected {expected} unique observations, "
        f"found {len(rows)} rows and {len(indexed)} unique pairs."
    )

rng = random.Random(SEED)


def bootstrap_ci(values):
    n = len(values)
    samples = []

    for _ in range(ITERATIONS):
        sample = [rng.choice(values) for _ in range(n)]
        samples.append(sum(sample) / n)

    samples.sort()

    return (
        samples[int(0.025 * ITERATIONS)],
        samples[int(0.975 * ITERATIONS)],
    )


report = [
    "# Expanded Paired Evidence Strategy Analysis",
    "",
    f"- Queries: {len(query_ids)}",
    f"- Strategies: {len(strategies)}",
    f"- Observations: {len(rows)}",
    f"- Bootstrap iterations: {ITERATIONS}",
    f"- Random seed: {SEED}",
    "- Unit of analysis: paired query",
    "- Confidence intervals: 95% percentile bootstrap",
    "",
    "## Mean performance by strategy",
    "",
    "| Strategy | Precision@5 | Recall@5 | nDCG@5 | Direct coverage | Prerequisite coverage | Redundancy |",
    "|---|---:|---:|---:|---:|---:|---:|",
]

for strategy in strategies:
    means = {}

    for metric in METRICS:
        means[metric] = sum(
            float(indexed[(qid, strategy)][metric])
            for qid in query_ids
        ) / len(query_ids)

    report.append(
        f"| {strategy} "
        f"| {means['precision_at_k']:.5f} "
        f"| {means['recall_at_k']:.5f} "
        f"| {means['ndcg_at_k']:.5f} "
        f"| {means['direct_concept_coverage']:.5f} "
        f"| {means['prerequisite_coverage']:.5f} "
        f"| {means['concept_redundancy_at_k']:.5f} |"
    )

for first, second in COMPARISONS:
    report.extend([
        "",
        f"## {first} vs {second}",
        "",
        "Positive differences favour the first strategy.",
        "",
    ])

    for metric in METRICS:
        differences = [
            float(indexed[(qid, first)][metric])
            - float(indexed[(qid, second)][metric])
            for qid in query_ids
        ]

        wins = sum(value > 0 for value in differences)
        ties = sum(value == 0 for value in differences)
        losses = sum(value < 0 for value in differences)

        mean_difference = sum(differences) / len(differences)
        low, high = bootstrap_ci(differences)

        report.extend([
            f"### {metric}",
            f"- Mean paired difference: {mean_difference:.5f}",
            f"- Query wins / ties / losses: {wins} / {ties} / {losses}",
            f"- 95% bootstrap CI: [{low:.5f}, {high:.5f}]",
            "",
        ])

        print(
            f"{first} vs {second} | {metric}: "
            f"mean={mean_difference:.5f}, "
            f"wins/ties/losses={wins}/{ties}/{losses}, "
            f"CI=[{low:.5f}, {high:.5f}]"
        )

    report.append("")

OUTPUT.write_text("\n".join(report))

print(f"\nSaved expanded paired analysis: {OUTPUT}")
