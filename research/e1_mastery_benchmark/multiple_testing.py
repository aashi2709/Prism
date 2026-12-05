"""Exact paired seed-level tests with Holm-Bonferroni correction."""

import csv
import math
from collections import defaultdict
from pathlib import Path

from scipy.stats import t as student_t

RESULTS = Path(__file__).parent / "results" / "seed_results.csv"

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

directions = {
    "rmse": -1,
    "auc": 1,
    "brier": -1,
}

tests = []

for mechanism in mechanisms:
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

            n = len(differences)
            mean = sum(differences) / n
            variance = sum(
                (x - mean) ** 2 for x in differences
            ) / (n - 1)

            sd = math.sqrt(variance)
            se = sd / math.sqrt(n)
            t_stat = mean / se if se else float("inf")
            raw_p = (
                2 * student_t.sf(abs(t_stat), df=n - 1)
                if se else 0.0
            )

            tests.append({
                "mechanism": mechanism,
                "estimator": estimator,
                "metric": metric,
                "mean_improvement": mean,
                "t_statistic": t_stat,
                "raw_p": raw_p,
                "seeds": n,
            })

# Holm step-down adjustment across all 36 tests.
ordered = sorted(
    range(len(tests)),
    key=lambda i: tests[i]["raw_p"],
)

adjusted = [0.0] * len(tests)
running_max = 0.0
m = len(tests)

for rank, index in enumerate(ordered):
    candidate = min(
        1.0,
        (m - rank) * tests[index]["raw_p"],
    )
    running_max = max(running_max, candidate)
    adjusted[index] = running_max

for i, row in enumerate(tests):
    row["holm_adjusted_p"] = adjusted[i]
    row["significant_0_05"] = adjusted[i] < 0.05

output = RESULTS.parent / "multiple_testing_results.csv"

with output.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=tests[0].keys())
    writer.writeheader()
    writer.writerows(tests)

significant = sum(p < 0.05 for p in adjusted)

print("DIRECT SEED-LEVEL PAIRED TESTS")
print(f"Total comparisons: {m}")
print(f"Significant after Holm correction: {significant}/{m}")
print("\nSmallest adjusted p-values:")

for row in sorted(tests, key=lambda x: x["holm_adjusted_p"])[:10]:
    print(
        row["mechanism"],
        row["estimator"],
        row["metric"],
        f"adjusted p={row['holm_adjusted_p']:.8g}",
    )

print("\nSaved:", output)
