import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "research/retrieval_evaluation/results/evidence_strategies"
INPUT = RESULTS / "per_query_results.csv"
OUTPUT = RESULTS / "paired_analysis.md"

with INPUT.open(newline="") as f:
    rows = list(csv.DictReader(f))

metrics = ["precision_at_k", "ndcg_at_k"]

indexed = {
    (row["query_id"], row["strategy"]): row
    for row in rows
}

comparisons = [
    ("C_combined", "A_direct_only"),
    ("C_combined", "E_adaptive"),
    ("E_adaptive", "D_balanced"),
]

rng = random.Random(42)
iterations = 10000


def bootstrap_ci(values):
    samples = []
    n = len(values)

    for _ in range(iterations):
        sample = [rng.choice(values) for _ in range(n)]
        samples.append(sum(sample) / n)

    samples.sort()
    return samples[int(0.025 * iterations)], samples[int(0.975 * iterations)]


report = [
    "# Paired Evidence Strategy Analysis",
    "",
    f"- Queries: {len({row['query_id'] for row in rows})}",
    "- Bootstrap iterations: 10,000",
    "- Random seed: 42",
    "- Unit of analysis: paired query",
    "",
]

for first, second in comparisons:
    report.extend([
        f"## {first} vs {second}",
        "",
    ])

    for metric in metrics:
        differences = [
            float(indexed[(qid, first)][metric])
            - float(indexed[(qid, second)][metric])
            for qid in sorted(
                {row["query_id"] for row in rows}, key=int
            )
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
            f"- 95% percentile bootstrap CI: [{low:.5f}, {high:.5f}]",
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
print(f"\nSaved paired analysis: {OUTPUT}")
