import csv
import uuid
from pathlib import Path

from app.mastery.propagation import calculate_effective_mastery
from app.rag.adaptation import build_adaptation


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RESULTS_FILE = PROJECT_ROOT / "results/ablation_results.csv"


LEARNERS = {
    "low_prerequisite": {
        "direct_mastery": 0.6,
        "prerequisite_mastery": 0.0,
    },
    "medium_prerequisite": {
        "direct_mastery": 0.6,
        "prerequisite_mastery": 0.5,
    },
    "high_prerequisite": {
        "direct_mastery": 0.6,
        "prerequisite_mastery": 0.9,
    },
}


CONDITIONS = {
    "neither": (False, False),
    "language_only": (True, False),
    "coverage_only": (False, True),
    "both": (True, True),
}


def run_experiment():
    rows = []

    for learner, profile in LEARNERS.items():

        effective_mastery = calculate_effective_mastery(
            direct_mastery=profile["direct_mastery"],
            prerequisite_masteries=[
                profile["prerequisite_mastery"]
            ],
        )

        for condition, (
            language_enabled,
            coverage_enabled,
        ) in CONDITIONS.items():

            adaptation = build_adaptation(
                effective_mastery=effective_mastery,
                language_enabled=language_enabled,
                coverage_enabled=coverage_enabled,
            )

            rows.append(
                {
                    "experiment_id": str(uuid.uuid4()),
                    "learner": learner,
                    "direct_mastery": profile["direct_mastery"],
                    "prerequisite_mastery": profile[
                        "prerequisite_mastery"
                    ],
                    "effective_mastery": effective_mastery,
                    "condition": condition,
                    "language_level": adaptation[
                        "language_level"
                    ],
                    "coverage_level": adaptation[
                        "coverage_level"
                    ],
                }
            )

    with open(
        RESULTS_FILE,
        "w",
        newline="",
        encoding="utf-8",
    ) as f:

        writer = csv.DictWriter(
            f,
            fieldnames=rows[0].keys(),
        )

        writer.writeheader()
        writer.writerows(rows)

    print(f"Saved {len(rows)} experiment records.")
    print(f"Results: {RESULTS_FILE}")


if __name__ == "__main__":
    run_experiment()
