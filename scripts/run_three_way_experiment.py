
import csv
import json
import uuid
from pathlib import Path
from datetime import datetime, timezone

from app.rag.retriever import retrieve
from app.rag.adaptation import build_adaptation
from app.rag.prompt_policy import build_prompt
from app.rag.generator import generate_answer
from app.mastery.propagation import calculate_effective_mastery


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

RESULTS_FILE = RESULTS_DIR / "controlled_three_way_experiment.csv"

TARGET_CONCEPT = "MATH-C4-FACTORIZATION"

QUESTIONS = [
    "How can a quadratic equation be solved by factorisation?"
]

LEARNERS = {
    "weak_prerequisites": {"direct_mastery": 0.60, "prerequisite_masteries": [0.00]},
}


CONDITIONS = [
    "generic_rag",
    "direct_mastery_rag",
    "prism",
]


def build_condition_prompt(
    question,
    retrieved_chunks,
    condition,
    direct_mastery,
    effective_mastery,
):
    if condition == "generic_rag":
        language_level = "standard"
        coverage_level = "standard"

    elif condition == "direct_mastery_rag":
        adaptation = build_adaptation(
            effective_mastery=direct_mastery,
        )
        language_level = adaptation["language_level"]
        coverage_level = adaptation["coverage_level"]

    else:
        adaptation = build_adaptation(
            effective_mastery=effective_mastery,
        )
        language_level = adaptation["language_level"]
        coverage_level = adaptation["coverage_level"]

    prompt = build_prompt(
        query=question,
        context_chunks=retrieved_chunks,
        language_level=language_level,
        coverage_level=coverage_level,
    )

    return prompt, language_level, coverage_level


def run_experiment():
    rows = []

    for learner_name, profile in LEARNERS.items():

        direct_mastery = profile["direct_mastery"]
        prerequisite_masteries = profile["prerequisite_masteries"]

        effective_mastery = calculate_effective_mastery(
            direct_mastery=direct_mastery,
            prerequisite_masteries=prerequisite_masteries,
        )

        print("\n" + "=" * 80)
        print(f"LEARNER: {learner_name}")
        print(f"Direct mastery: {direct_mastery:.2f}")
        print(f"Effective mastery: {effective_mastery:.2f}")
        print("=" * 80)

        for question_index, question in enumerate(QUESTIONS, start=1):

            print(f"\nQUESTION {question_index}: {question}")

            # Retrieve once and reuse identical chunks
            # across all three experimental conditions.
            retrieved_chunks = retrieve(
                query=question,
                limit=3,
            )

            retrieved_chunk_ids = [
                chunk["chunk_id"] for chunk in retrieved_chunks
            ]

            for condition in CONDITIONS:

                print(f"\nRunning condition: {condition}")

                prompt, language_level, coverage_level = (
                    build_condition_prompt(
                        question=question,
                        retrieved_chunks=retrieved_chunks,
                        condition=condition,
                        direct_mastery=direct_mastery,
                        effective_mastery=effective_mastery,
                    )
                )

                answer = generate_answer(prompt)

                rows.append({
                    "experiment_id": str(uuid.uuid4()),
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "learner_profile": learner_name,
                    "question_id": question_index,
                    "question": question,
                    "condition": condition,
                    "target_concept": TARGET_CONCEPT,
                    "direct_mastery": direct_mastery,
                    "prerequisite_masteries": json.dumps(
                        prerequisite_masteries
                    ),
                    "effective_mastery": effective_mastery,
                    "language_level": language_level,
                    "coverage_level": coverage_level,
                    "retrieved_chunk_ids": json.dumps(
                        retrieved_chunk_ids
                    ),
                    "answer": answer,
                })

                print("\nANSWER:\n")
                print(answer)

    with open(
        RESULTS_FILE,
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=rows[0].keys(),
        )

        writer.writeheader()
        writer.writerows(rows)

    print("\n" + "=" * 80)
    print(f"Experiment completed: {len(rows)} answers generated.")
    print(f"Results saved to: {RESULTS_FILE}")
    print("=" * 80)


if __name__ == "__main__":
    run_experiment()
