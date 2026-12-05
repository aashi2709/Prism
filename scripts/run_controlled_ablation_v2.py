
import csv
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from app.mastery.propagation import calculate_effective_mastery
from app.rag.adaptation import build_adaptation
from app.rag.generator import generate_answer
from app.rag.prompt_policy import build_prompt
from app.rag.retriever import retrieve


PROJECT_ROOT = Path(__file__).resolve().parents[1]

RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(exist_ok=True)

RESULTS_FILE = RESULTS_DIR / "controlled_ablation_v2.csv"

QUESTIONS = [
    {
        "question_id": "Q1",
        "concept": "MATH-C4-FACTORIZATION",
        "question": "How can a quadratic equation be solved by factorisation?",
    },
    {
        "question_id": "Q2",
        "concept": "MATH-C4-FACTORIZATION",
        "question": "Why do we equate each factor to zero when solving a quadratic equation?",
    },
    {
        "question_id": "Q3",
        "concept": "MATH-C4-FACTORIZATION",
        "question": "Solve x^2 - 5x + 6 = 0 using factorisation.",
    },
]

LEARNERS = {
    "weak_prerequisites": {
        "direct_mastery": 0.60,
        "prerequisite_masteries": [0.00],
    },
    "medium_prerequisites": {
        "direct_mastery": 0.60,
        "prerequisite_masteries": [0.50],
    },
    "strong_prerequisites": {
        "direct_mastery": 0.60,
        "prerequisite_masteries": [0.90],
    },
}

CONDITIONS = {
    "neither": (False, False),
    "language_only": (True, False),
    "coverage_only": (False, True),
    "both": (True, True),
}

DISCOUNT = 0.50
RETRIEVAL_LIMIT = 3


def run_experiment():
    rows = []

    print("=" * 80)
    print("PRISM CONTROLLED FOUR-CONDITION GENERATION EXPERIMENT")
    print("=" * 80)

    for question_data in QUESTIONS:
        question_id = question_data["question_id"]
        question = question_data["question"]

        print(f"\nQUESTION: {question_id}")
        print(question)

        # Retrieve exactly once for this question.
        retrieved_chunks = retrieve(
            query=question,
            limit=RETRIEVAL_LIMIT,
        )

        if not retrieved_chunks:
            raise RuntimeError(
                f"No chunks retrieved for {question_id}"
            )

        chunk_ids = [
            chunk["chunk_id"] for chunk in retrieved_chunks
        ]

        print("\nFrozen retrieved chunks:")
        print(chunk_ids)

        for learner_name, profile in LEARNERS.items():

            direct_mastery = profile["direct_mastery"]
            prerequisite_masteries = profile[
                "prerequisite_masteries"
            ]

            effective_mastery = calculate_effective_mastery(
                direct_mastery=direct_mastery,
                prerequisite_masteries=prerequisite_masteries,
                discount=DISCOUNT,
            )

            print("\n" + "-" * 80)
            print(f"LEARNER: {learner_name}")
            print(f"Direct mastery: {direct_mastery:.2f}")
            print(f"Effective mastery: {effective_mastery:.2f}")

            for condition, (
                language_enabled,
                coverage_enabled,
            ) in CONDITIONS.items():

                adaptation = build_adaptation(
                    effective_mastery=effective_mastery,
                    language_enabled=language_enabled,
                    coverage_enabled=coverage_enabled,
                )

                prompt = build_prompt(
                    query=question,
                    context_chunks=retrieved_chunks,
                    language_level=adaptation["language_level"],
                    coverage_level=adaptation["coverage_level"],
                )

                print(f"\nGenerating: {condition}")
                answer = generate_answer(prompt)

                rows.append({
                    "experiment_id": str(uuid.uuid4()),
                    "timestamp": datetime.now(
                        timezone.utc
                    ).isoformat(),
                    "question_id": question_id,
                    "question": question,
                    "target_concept": question_data["concept"],
                    "learner_profile": learner_name,
                    "direct_mastery": direct_mastery,
                    "prerequisite_masteries": json.dumps(
                        prerequisite_masteries
                    ),
                    "effective_mastery": effective_mastery,
                    "discount": DISCOUNT,
                    "condition": condition,
                    "language_level": adaptation["language_level"],
                    "coverage_level": adaptation["coverage_level"],
                    "retrieved_chunk_ids": json.dumps(chunk_ids),
                    "retrieved_chunk_texts": json.dumps(
                        [chunk["text"] for chunk in retrieved_chunks]
                    ),
                    "answer": answer,
                })

                print(f"Saved answer for {condition}")

    fieldnames = list(rows[0].keys())

    with open(
        RESULTS_FILE,
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()
        writer.writerows(rows)

    print("\n" + "=" * 80)
    print("EXPERIMENT COMPLETED")
    print(f"Total generated answers: {len(rows)}")
    print(f"Expected answers: {len(QUESTIONS) * len(LEARNERS) * len(CONDITIONS)}")
    print(f"Results saved to: {RESULTS_FILE}")
    print("=" * 80)


if __name__ == "__main__":
    run_experiment()
