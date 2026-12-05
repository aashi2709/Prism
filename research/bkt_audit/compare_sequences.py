import csv
from pathlib import Path

from app.mastery.bkt import update_mastery as legacy_update
from app.mastery.bkt_standard import update_mastery as standard_update


INITIAL_MASTERY = 0.30

SEQUENCES = {
    "Consistently correct": [True] * 10,
    "Consistently incorrect": [False] * 10,
    "Alternating": [True, False] * 5,
    "Mixed": [True, True, False, True, False, False, True, True, False, True],
}


def evaluate_sequence(name, responses):
    legacy = INITIAL_MASTERY
    standard = INITIAL_MASTERY
    rows = []

    for step, correct in enumerate(responses, start=1):
        legacy_before = legacy
        standard_before = standard

        legacy = legacy_update(legacy, correct)
        standard = standard_update(standard, correct)

        rows.append({
            "sequence": name,
            "step": step,
            "response": "correct" if correct else "incorrect",
            "legacy_before": round(legacy_before, 6),
            "legacy_after": round(legacy, 6),
            "standard_before": round(standard_before, 6),
            "standard_after": round(standard, 6),
            "absolute_difference": round(abs(standard - legacy), 6),
        })

    return rows


all_rows = []

print(f"{'Sequence':<24}{'Legacy final':<18}{'Standard final':<18}{'Difference'}")
print("-" * 78)

for name, responses in SEQUENCES.items():
    rows = evaluate_sequence(name, responses)
    all_rows.extend(rows)

    last = rows[-1]

    print(
        f"{name:<24}"
        f"{last['legacy_after']:<18.4f}"
        f"{last['standard_after']:<18.4f}"
        f"{last['absolute_difference']:.4f}"
    )

output = Path("research/bkt_audit/sequence_results.csv")

with output.open("w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=all_rows[0].keys())
    writer.writeheader()
    writer.writerows(all_rows)

print(f"\nSaved {len(all_rows)} observations to {output}")
