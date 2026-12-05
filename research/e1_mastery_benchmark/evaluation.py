"""Evaluation metrics for the E1 mastery benchmark."""

import math

from .aggregators import AGGREGATORS
from .simulator import (
    MECHANISMS,
    effective_mastery,
    response_probability,
)


def rmse(actual, predicted):
    return math.sqrt(
        sum((a - p) ** 2 for a, p in zip(actual, predicted))
        / len(actual)
    )


def brier_score(labels, probabilities):
    return sum(
        (y - p) ** 2 for y, p in zip(labels, probabilities)
    ) / len(labels)


def roc_auc(labels, scores):
    positives = sum(labels)
    negatives = len(labels) - positives

    if positives == 0 or negatives == 0:
        return float("nan")

    ordered = sorted(enumerate(scores), key=lambda x: x[1])
    rank_sum = 0.0
    i = 0

    while i < len(ordered):
        j = i + 1
        while j < len(ordered) and ordered[j][1] == ordered[i][1]:
            j += 1

        average_rank = ((i + 1) + j) / 2

        for k in range(i, j):
            if labels[ordered[k][0]] == 1:
                rank_sum += average_rank

        i = j

    return (
        rank_sum - positives * (positives + 1) / 2
    ) / (positives * negatives)


def weak_prerequisite_accuracy(record, graph, estimator):
    scores = []

    for target in graph.concepts:
        edges = graph.prerequisites(target)
        if len(edges) < 2:
            continue

        true_base = effective_mastery(
            target, record.true_mastery, graph, record.mechanism
        )
        predicted_base = estimator(
            target, record.estimated_mastery, graph
        )

        true_impacts = {}
        predicted_impacts = {}

        for edge in edges:
            parent = edge.source

            changed_true = dict(record.true_mastery)
            changed_true[parent] = 1.0
            true_impacts[parent] = (
                effective_mastery(
                    target, changed_true, graph, record.mechanism
                ) - true_base
            )

            changed_predicted = dict(record.estimated_mastery)
            changed_predicted[parent] = 1.0
            predicted_impacts[parent] = (
                estimator(target, changed_predicted, graph)
                - predicted_base
            )

        true_best = max(true_impacts.values())
        predicted_best = max(predicted_impacts.values())

        true_winners = {
            p for p, v in true_impacts.items()
            if math.isclose(v, true_best, abs_tol=1e-12)
        }
        predicted_winners = {
            p for p, v in predicted_impacts.items()
            if math.isclose(v, predicted_best, abs_tol=1e-12)
        }

        scores.append(
            len(true_winners & predicted_winners)
            / (len(true_winners) * len(predicted_winners))
        )

    return sum(scores) / len(scores) if scores else float("nan")


def evaluate_records(records, graph):
    results = []

    for mechanism in MECHANISMS:
        subset = [r for r in records if r.mechanism == mechanism]

        for name, estimator in AGGREGATORS.items():
            actual = []
            predicted = []
            labels = []
            probabilities = []

            for record in subset:
                for concept_id in graph.concepts:
                    truth = record.true_effective_mastery[concept_id]
                    estimate = estimator(
                        concept_id, record.estimated_mastery, graph
                    )

                    actual.append(truth)
                    predicted.append(estimate)

                    label = record.heldout_correct[concept_id]
                    labels.append(label)
                    probabilities.append(response_probability(estimate))

            weak_scores = [
                weak_prerequisite_accuracy(r, graph, estimator)
                for r in subset
            ]
            weak_scores = [
                x for x in weak_scores if not math.isnan(x)
            ]

            results.append({
                "mechanism": mechanism,
                "estimator": name,
                "learners": len(subset),
                "rmse": rmse(actual, predicted),
                "auc": roc_auc(labels, probabilities),
                "brier": brier_score(labels, probabilities),
                "weak_top1": (
                    sum(weak_scores) / len(weak_scores)
                    if weak_scores else float("nan")
                ),
            })

    return results


def print_results(results):
    print(
        f"{'Mechanism':<12} {'Estimator':<29} "
        f"{'RMSE':>8} {'AUC':>8} {'Brier':>8} {'Weak Top1':>10}"
    )
    print("-" * 82)

    for r in results:
        print(
            f"{r['mechanism']:<12} {r['estimator']:<29} "
            f"{r['rmse']:>8.4f} {r['auc']:>8.4f} "
            f"{r['brier']:>8.4f} {r['weak_top1']:>10.4f}"
        )


if __name__ == "__main__":
    from .graph import load_graph
    from .simulator import simulate_seed

    graph = load_graph()
    records = simulate_seed(42, 20, graph)
    results = evaluate_records(records, graph)
    print_results(results)
    print("\nEvaluation smoke test passed.")
