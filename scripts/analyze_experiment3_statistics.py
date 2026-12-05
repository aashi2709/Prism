import csv
import random
from itertools import combinations
from pathlib import Path

from scipy.stats import wilcoxon

ROOT = Path(__file__).resolve().parents[1]

INPUT = ROOT / "results/experiment3_analysis/experiment3_unblinded_scores.csv"
OUTPUT = ROOT / "results/public"

CONDITIONS = [
    "generic_rag",
    "direct_mastery_rag",
    "prism_strong_prerequisites",
    "prism_weak_prerequisites",
]

METRICS = {
    "correctness": "mean_correctness",
    "groundedness": "mean_groundedness",
    "explanation_completeness": "mean_explanation_completeness",
    "prerequisite_coverage": "mean_prerequisite_coverage",
}

BOOTSTRAP_RESAMPLES = 10_000
RANDOM_SEED = 20261205


def read_scores():
    with INPUT.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    if len(rows) != 80:
        raise ValueError(f"Expected 80 records, found {len(rows)}.")

    data = {}

    for row in rows:
        question = row["question_id"]
        condition = row["condition"]

        if condition not in CONDITIONS:
            raise ValueError(f"Unexpected condition: {condition}")

        key = (question, condition)

        if key in data:
            raise ValueError(f"Duplicate question-condition pair: {key}")

        data[key] = row

    questions = sorted({question for question, _ in data})

    if len(questions) != 20:
        raise ValueError(f"Expected 20 questions, found {len(questions)}.")

    for question in questions:
        for condition in CONDITIONS:
            if (question, condition) not in data:
                raise ValueError(f"Missing pair: {question}, {condition}")

    return data, questions


def mean(values):
    return sum(values) / len(values)


def sample_sd(values):
    avg = mean(values)
    return (sum((x - avg) ** 2 for x in values) / (len(values) - 1)) ** 0.5


def percentile(sorted_values, p):
    position = (len(sorted_values) - 1) * p
    lower = int(position)
    upper = min(lower + 1, len(sorted_values) - 1)
    fraction = position - lower

    return (
        sorted_values[lower] * (1 - fraction)
        + sorted_values[upper] * fraction
    )


def bootstrap_ci(differences, rng):
    estimates = []

    for _ in range(BOOTSTRAP_RESAMPLES):
        sample = [
            rng.choice(differences)
            for _ in range(len(differences))
        ]
        estimates.append(mean(sample))

    estimates.sort()

    return (
        percentile(estimates, 0.025),
        percentile(estimates, 0.975),
    )


def holm_adjust(p_values):
    count = len(p_values)
    ordered = sorted(range(count), key=lambda i: p_values[i])
    adjusted = [0.0] * count
    running_max = 0.0

    for rank, index in enumerate(ordered):
        value = min(1.0, (count - rank) * p_values[index])
        running_max = max(running_max, value)
        adjusted[index] = running_max

    return adjusted


def write_csv(path, rows):
    if not rows:
        raise ValueError(f"No rows to write: {path}")

    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def main():
    data, questions = read_scores()
    OUTPUT.mkdir(parents=True, exist_ok=True)

    rng = random.Random(RANDOM_SEED)

    summary_rows = []

    for condition in CONDITIONS:
        row = {
            "condition": condition,
            "n_questions": len(questions),
        }

        for metric, column in METRICS.items():
            values = [
                float(data[(q, condition)][column])
                for q in questions
            ]
            row[f"mean_{metric}"] = round(mean(values), 4)
            row[f"sd_{metric}"] = round(sample_sd(values), 4)

        summary_rows.append(row)

    write_csv(OUTPUT / "experiment3_condition_summary.csv", summary_rows)

    comparisons = []

    for metric, column in METRICS.items():
        for condition_a, condition_b in combinations(CONDITIONS, 2):
            differences = [
                float(data[(q, condition_a)][column])
                - float(data[(q, condition_b)][column])
                for q in questions
            ]

            test = wilcoxon(
                differences,
                alternative="two-sided",
                zero_method="wilcox",
                method="auto",
            )

            ci_low, ci_high = bootstrap_ci(differences, rng)

            comparisons.append({
                "condition_a": condition_a,
                "condition_b": condition_b,
                "metric": metric,
                "n_paired_questions": len(differences),
                "mean_difference_a_minus_b": round(mean(differences), 4),
                "bootstrap_95_ci_low": round(ci_low, 4),
                "bootstrap_95_ci_high": round(ci_high, 4),
                "wilcoxon_statistic": round(float(test.statistic), 4),
                "p_value": float(test.pvalue),
            })

    adjusted = holm_adjust([row["p_value"] for row in comparisons])

    for row, adjusted_p in zip(comparisons, adjusted):
        row["holm_adjusted_p"] = round(adjusted_p, 8)
        row["significant_holm_0_05"] = adjusted_p < 0.05

    for row in comparisons:
        row["p_value"] = round(row["p_value"], 8)

    write_csv(
        OUTPUT / "experiment3_paired_comparisons.csv",
        comparisons,
    )

    methods = f"""# Experiment 3 statistical analysis

## Input and analysis unit

- Input: private `experiment3_unblinded_scores.csv`
- Records: {len(data)}
- Unique benchmark questions: {len(questions)}
- Conditions: {len(CONDITIONS)}
- Evaluators: Claude and ChatGPT
- Analysis unit: one question-condition pair
- Each question-condition score is the mean of the two evaluator scores.

## Comparisons

All six pairwise condition comparisons were performed for each of four
dimensions, giving 24 hypothesis tests:

- Correctness
- Groundedness
- Explanation completeness
- Prerequisite coverage

The paired difference is condition A minus condition B. Positive values
therefore favour condition A.

## Statistical procedures

- Two-sided Wilcoxon signed-rank test.
- Zero differences excluded using `zero_method="wilcox"`.
- SciPy `method="auto"` selects the test calculation method.
- Paired bootstrap confidence intervals for the mean difference.
- {BOOTSTRAP_RESAMPLES:,} resamples with replacement.
- Percentile 95% confidence intervals.
- Fixed Python random seed: {RANDOM_SEED}.
- Holm step-down correction across all 24 tests.
- Adjusted significance threshold: 0.05.

## Interpretation cautions

The benchmark contains only 20 questions. The two evaluators are AI
systems, not independent human subject-matter experts. The scores are
ordinal rubric ratings, and averaging evaluator scores is an analytical
choice. Statistical results should be interpreted as exploratory.

The experiment evaluates generated-answer characteristics. It does not
measure student learning gains, retention, or educational effectiveness.

The retrieval evidence was held constant across conditions for each
question. The experiment therefore evaluates differences in answer
generation under the tested learner-context conditions, not
prerequisite-aware document retrieval.

This analysis script and its outputs should be reviewed independently
before use in a research paper.
"""

    (OUTPUT / "STATISTICAL_METHODS.md").write_text(
        methods,
        encoding="utf-8",
    )

    print("ANALYSIS COMPLETE")
    print("Questions:", len(questions))
    print("Conditions:", len(CONDITIONS))
    print("Paired comparisons:", len(comparisons))
    print("Bootstrap resamples per comparison:", BOOTSTRAP_RESAMPLES)
    print("Significant after Holm correction:",
          sum(row["significant_holm_0_05"] for row in comparisons))
    print("Public aggregate outputs:", OUTPUT)


if __name__ == "__main__":
    main()
