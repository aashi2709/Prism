#!/usr/bin/env python3
"""Report raw agreement and quadratic weighted Cohen's kappa for E2 ratings."""

import argparse
import csv
from collections import Counter
from pathlib import Path


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def weighted_kappa(left, right, categories):
    n = len(left)
    if not n:
        return ""
    observed = Counter(zip(left, right))
    left_counts, right_counts = Counter(left), Counter(right)
    denom = max(1, len(categories) - 1)

    def weight(a, b):
        return 1 - ((a - b) / denom) ** 2

    observed_agreement = sum(count * weight(a, b) for (a, b), count in observed.items()) / n
    expected_agreement = 0.0
    for a in categories:
        for b in categories:
            expected_agreement += (left_counts[a] / n) * (right_counts[b] / n) * weight(a, b)
    if expected_agreement == 1:
        return ""
    return round((observed_agreement - expected_agreement) / (1 - expected_agreement), 6)


def agreement_row(name, pairs, categories):
    left = [a for a, _ in pairs]
    right = [b for _, b in pairs]
    n = len(pairs)
    return {
        "rating": name,
        "n": n,
        "exact_agreement_count": sum(a == b for a, b in pairs),
        "exact_agreement_pct": round(100 * sum(a == b for a, b in pairs) / n, 4) if n else "",
        "quadratic_weighted_cohens_kappa": weighted_kappa(left, right, categories),
    }


def parsed(row, field, allowed, label):
    try:
        value = int(row[field])
    except (KeyError, ValueError, TypeError):
        raise SystemExit(f"Missing/invalid {field} in {label}")
    if value not in allowed:
        raise SystemExit(f"Out-of-range {field} in {label}: {value}")
    return value


def paired_rows(path_a, path_b, key_fields, measures, categories, group_field=None):
    left_rows, right_rows = read_csv(path_a), read_csv(path_b)
    left, right = {}, {}
    for rows, target, path in [(left_rows, left, path_a), (right_rows, right, path_b)]:
        for row in rows:
            key = tuple(row[field] for field in key_fields)
            if key in target:
                raise SystemExit(f"Duplicate rating key {key} in {path}")
            target[key] = row
    if set(left) != set(right):
        raise SystemExit(f"The two raters have different item sets for {key_fields}")
    output = []
    groups = {"all": list(left)}
    if group_field:
        groups = {}
        for key, row in left.items():
            groups.setdefault(row[group_field], []).append(key)
    for group, keys in groups.items():
        for measure, field, allowed in measures:
            pairs = [(parsed(left[k], field, allowed, f"{path_a}:{k}"),
                      parsed(right[k], field, allowed, f"{path_b}:{k}")) for k in sorted(keys)]
            label = f"{group}_{measure}" if group_field else measure
            output.append(agreement_row(label, pairs, categories))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fact-ratings-r1", required=True, type=Path)
    parser.add_argument("--fact-ratings-r2", required=True, type=Path)
    parser.add_argument("--correctness-ratings-r1", required=True, type=Path)
    parser.add_argument("--correctness-ratings-r2", required=True, type=Path)
    parser.add_argument("--groundedness-ratings-r1", required=True, type=Path)
    parser.add_argument("--groundedness-ratings-r2", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()

    rows = paired_rows(
        args.fact_ratings_r1, args.fact_ratings_r2, ["answer_id", "fact_id"],
        [("score_0_to_2", "score_0_to_2", {0, 1, 2})],
        [0, 1, 2],
        group_field="category",
    )
    rows += paired_rows(
        args.correctness_ratings_r1, args.correctness_ratings_r2, ["answer_id"],
        [("correctness_1_to_5", "correctness_1_to_5", {1, 2, 3, 4, 5})],
        [1, 2, 3, 4, 5],
    )
    rows += paired_rows(
        args.groundedness_ratings_r1, args.groundedness_ratings_r2, ["answer_id"],
        [("groundedness_1_to_5", "groundedness_1_to_5", {1, 2, 3, 4, 5})],
        [1, 2, 3, 4, 5],
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        fields = ["rating", "n", "exact_agreement_count", "exact_agreement_pct", "quadratic_weighted_cohens_kappa"]
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote raw agreement summaries for {len(rows)} rating dimensions to {args.output}")


if __name__ == "__main__":
    main()
