"""Run the full E1 mastery benchmark."""

import csv
import math
from collections import defaultdict
from pathlib import Path

from .evaluation import evaluate_records
from .graph import load_graph
from .simulator import simulate_seed


N_LEARNERS = 1000
SEEDS = list(range(42, 52))

# Two-sided 95% t critical value for 9 degrees of freedom.
T_CRITICAL_95_DF9 = 2.262

RESULTS_DIR = Path(__file__).parent / "results"


def confidence_interval(values):
    values = [v for v in values if math.isfinite(v)]

    if not values:
        return float("nan"), float("nan"), float("nan")

    mean = sum(values) / len(values)

    if len(values) < 2:
        return mean, float("nan"), float("nan")

    variance = sum((v - mean) ** 2 for v in values) / (
        len(values) - 1
    )
    standard_error = math.sqrt(variance / len(values))
    margin = T_CRITICAL_95_DF9 * standard_error

    return mean, mean - margin, mean + margin


def write_csv(path, rows, fieldnames):
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    graph = load_graph()
    print("E1 Mastery Benchmark")
    print("====================")
    print(f"Concepts: {len(graph.concepts)}")
    print(f"Edges: {len(graph.edges)}")
    print(f"Learners per mechanism per seed: {N_LEARNERS}")
    print(f"Seeds: {SEEDS}")
    print(f"Total learners: {N_LEARNERS * len(SEEDS) * 3:,}")
    print()

    seed_rows = []

    for seed in SEEDS:
        print(f"Running seed {seed}...")

        records = simulate_seed(
            seed=seed,
            learners_per_mechanism=N_LEARNERS,
            graph=graph,
        )

        results = evaluate_records(records, graph)

        for result in results:
            seed_rows.append({
                "seed": seed,
                **result,
            })

        print(f"  Completed {len(records):,} learners.")

        del records

    seed_fields = [
        "seed",
        "mechanism",
        "estimator",
        "learners",
        "rmse",
        "auc",
        "brier",
        "weak_top1",
    ]

    seed_path = RESULTS_DIR / "seed_results.csv"
    write_csv(seed_path, seed_rows, seed_fields)

    grouped = defaultdict(list)

    metrics = ("rmse", "auc", "brier", "weak_top1")

    for row in seed_rows:
        key = (row["mechanism"], row["estimator"])

        for metric in metrics:
            grouped[(*key, metric)].append(row[metric])

    summary_rows = []

    for mechanism in ("linear", "threshold", "noisy_and"):
        for estimator in (
            "plain_bkt",
            "mean_discount",
            "minimum_discount",
            "strength_weighted_multihop",
            "noisy_and",
        ):
            row = {
                "mechanism": mechanism,
                "estimator": estimator,
            }

            for metric in metrics:
                mean, lower, upper = confidence_interval(
                    grouped[(mechanism, estimator, metric)]
                )

                row[f"{metric}_mean"] = mean
                row[f"{metric}_ci95_lower"] = lower
                row[f"{metric}_ci95_upper"] = upper

            summary_rows.append(row)

    summary_fields = [
        "mechanism",
        "estimator",
    ]

    for metric in metrics:
        summary_fields.extend([
            f"{metric}_mean",
            f"{metric}_ci95_lower",
            f"{metric}_ci95_upper",
        ])

    summary_path = RESULTS_DIR / "summary_results.csv"
    write_csv(summary_path, summary_rows, summary_fields)

    print("\nFINAL SUMMARY")
    print("=" * 105)
    print(
        f"{'Mechanism':<12} {'Estimator':<29} "
        f"{'RMSE (95% CI)':<23} {'AUC (95% CI)':<23} "
        f"{'Brier':<10}"
    )
    print("-" * 105)

    for row in summary_rows:
        rmse_text = (
            f"{row['rmse_mean']:.4f} "
            f"[{row['rmse_ci95_lower']:.4f}, "
            f"{row['rmse_ci95_upper']:.4f}]"
        )
        auc_text = (
            f"{row['auc_mean']:.4f} "
            f"[{row['auc_ci95_lower']:.4f}, "
            f"{row['auc_ci95_upper']:.4f}]"
        )

        print(
            f"{row['mechanism']:<12} "
            f"{row['estimator']:<29} "
            f"{rmse_text:<23} "
            f"{auc_text:<23} "
            f"{row['brier_mean']:.4f}"
        )

    print("\nExperiment completed.")
    print(f"Seed-level results: {seed_path}")
    print(f"Summary results: {summary_path}")


if __name__ == "__main__":
    main()
