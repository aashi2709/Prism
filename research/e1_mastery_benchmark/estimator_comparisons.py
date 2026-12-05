"""Direct paired comparisons between graph-aware estimators."""

import csv
import itertools
import math
from collections import defaultdict
from pathlib import Path

from scipy.stats import t as student_t

RESULTS = Path(__file__).parent / "results" / "seed_results.csv"

ESTIMATORS = (
    "mean_discount",
    "minimum_discount",
    "strength_weighted_multihop",
    "noisy_and",
)

MECHANISMS = ("linear", "threshold", "noisy_and")

# Positive difference means the first estimator is better.
DIRECTIONS = {
    "rmse": -1,
    "auc": 1,
    "brier": -1,
}

with RESULTS.open(newline="") as f:
    rows = list(csv.DictReader(f))

data = defaultdict(dict)

for row in rows:
    key = (
        row["mechanism"],
        row["estimator"],
        int(row["seed"]),
    )
    data[key] = {
        metric: float(row[metric])
        for metric in DIRECTIONS
    }

comparisons = []

for mechanism in MECHANISMS:
    for first, second in itertools.combinations(ESTIMATORS, 2):
        for metric, direction in DIRECTIONS.items():
            differences = []

            for seed in range(42, 52):
                a = data[(mechanism, first, seed)][metric]
                b = data[(mechanism, second, seed)][metric]

                differences.append(direction * (a - b))

            n = len(differences)
            mean = sum(differences) / n
            variance = sum(
                (x - mean) ** 2 for x in differences
            ) / (n - 1)

            sd = math.sqrt(variance)
            se = sd / math.sqrt(n)
            t_stat = mean / se if se else float("inf")
            p_value = (
                2 * student_t.sf(abs(t_stat), df=n - 1)
                if math.isfinite(t_stat)
                else 0.0
            )

            comparisons.append({
                "mechanism": mechanism,
                "first_estimator": first,
                "second_estimator": second,
                "metric": metric,
                "mean_improvement_first": mean,
                "t_statistic": t_stat,
                "raw_p": p_value,
                "cohens_dz": mean / sd if sd else float("nan"),
                "seeds": n,
            })

# Holm-Bonferroni adjustment across all 54 tests.
ordered = sorted(
    range(len(comparisons)),
    key=lambda i: comparisons[i]["raw_p"],
)

adjusted = [0.0] * len(comparisons)
running_max = 0.0
m = len(comparisons)

for rank, index in enumerate(ordered):
    value = min(
        1.0,
        (m - rank) * comparisons[index]["raw_p"],
    )
    running_max = max(running_max, value)
    adjusted[index] = running_max

for index, row in enumerate(comparisons):
    row["holm_adjusted_p"] = adjusted[index]
    row["significant_005"] = adjusted[index] < 0.05

output = RESULTS.parent / "estimator_comparisons.csv"

with output.open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=comparisons[0].keys())
    writer.writeheader()
    writer.writerows(comparisons)

print("DIRECT ESTIMATOR COMPARISONS")
print("=" * 100)
print("Positive improvement means the first estimator performs better.")
print()

for mechanism in MECHANISMS:
    print(f"\n{mechanism.upper()}")
    print("-" * 100)

    subset = [
        row for row in comparisons
        if row["mechanism"] == mechanism
    ]

    for row in subset:
        print(
            f"{row['first_estimator']:<29} vs "
            f"{row['second_estimator']:<29} "
            f"{row['metric']:<7} "
            f"diff={row['mean_improvement_first']:+.6f} "
            f"Holm p={row['holm_adjusted_p']:.6g} "
            f"significant={row['significant_005']}"
        )

significant = sum(row["significant_005"] for row in comparisons)

print("\nSUMMARY")
print(f"Total comparisons: {m}")
print(f"Significant after Holm correction: {significant}/{m}")
print("Saved:", output)
