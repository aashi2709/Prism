"""Paired seed-level comparisons against plain BKT."""

import csv
import math

from scipy.stats import t as student_t
from collections import defaultdict
from pathlib import Path

RESULTS = Path(__file__).parent / "results" / "seed_results.csv"

T_CRITICAL = student_t.ppf(0.975, df=9)

with RESULTS.open(newline="") as f:
    rows = list(csv.DictReader(f))

data = defaultdict(dict)

for row in rows:
    key = (row["mechanism"], row["estimator"], int(row["seed"]))
    data[key] = {
        metric: float(row[metric])
        for metric in ("rmse", "auc", "brier")
    }

mechanisms = ("linear", "threshold", "noisy_and")
estimators = (
    "mean_discount",
    "minimum_discount",
    "strength_weighted_multihop",
    "noisy_and",
)

# Positive differences always mean the candidate improved.
directions = {
    "rmse": -1,
    "auc": 1,
    "brier": -1,
}


def paired_statistics(differences):
    n = len(differences)
    mean = sum(differences) / n

    variance = sum(
        (x - mean) ** 2 for x in differences
    ) / (n - 1)

    sd = math.sqrt(variance)
    se = sd / math.sqrt(n)
    margin = T_CRITICAL * se

    dz = mean / sd if sd else float("nan")

    return mean, mean - margin, mean + margin, dz


output = []

for mechanism in mechanisms:
    print(f"\nGROUND TRUTH: {mechanism.upper()}")
    print("-" * 105)
    print(
        f"{'Estimator':<30} {'Metric':<8} "
        f"{'Improvement':>12} {'95% CI':>29} {'Cohen dz':>11}"
    )

    for estimator in estimators:
        for metric, direction in directions.items():
            differences = []

            for seed in range(42, 52):
                baseline = data[
                    (mechanism, "plain_bkt", seed)
                ][metric]

                candidate = data[
                    (mechanism, estimator, seed)
                ][metric]

                differences.append(
                    direction * (candidate - baseline)
                )

            mean, lower, upper, dz = paired_statistics(differences)

            print(
                f"{estimator:<30} {metric:<8} "
                f"{mean:>12.5f} "
                f"[{lower:>10.5f}, {upper:>10.5f}] "
                f"{dz:>11.3f}"
            )

            output.append({
                "mechanism": mechanism,
                "estimator": estimator,
                "metric": metric,
                "mean_improvement": mean,
                "ci95_lower": lower,
                "ci95_upper": upper,
                "cohens_dz": dz,
                "seeds": len(differences),
            })

output_path = RESULTS.parent / "paired_comparisons.csv"

with output_path.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=output[0].keys())
    writer.writeheader()
    writer.writerows(output)

print("\nPaired comparisons saved to:", output_path)
print("Positive improvement means better than plain BKT.")
print("A 95% CI entirely above zero supports an improvement.")
