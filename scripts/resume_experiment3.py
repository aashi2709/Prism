import csv
import json
import time
import uuid
from datetime import datetime, timezone

import requests

from scripts.run_experiment3 import (
    QUESTIONS,
    RESULTS_FILE,
    RESULTS_DIR,
    DIRECT_MASTERY,
    DISCOUNT,
    RETRIEVAL_LIMIT,
    WEAK_PREREQUISITЕ_MASTERY,
    STRONG_PREREQUISITE_MASTERY,
    load_prerequisites,
    build_condition_prompt,
)
from app.mastery.propagation import calculate_effective_mastery
from app.rag.generator import OLLAMA_URL, MODEL_NAME
from app.rag.retriever import retrieve


EXPECTED_CONDITIONS = [
    "generic_rag",
    "direct_mastery_rag",
    "prism_weak_prerequisites",
    "prism_strong_prerequisites",
]

FIELDNAMES = [
    "experiment_id",
    "timestamp",
    "question_id",
    "subject",
    "question",
    "target_concept",
    "condition",
    "direct_mastery",
    "prerequisite_concepts",
    "prerequisite_masteries",
    "prerequisite_edge_metadata",
    "effective_mastery",
    "discount",
    "adaptation_mastery",
    "language_level",
    "coverage_level",
    "retrieved_chunk_ids",
    "retrieved_chunk_scores",
    "retrieved_chunk_texts",
    "answer",
]


def generate_with_retry(prompt, question_id, condition):
    for attempt in range(1, 4):
        try:
            print(f"Ollama attempt {attempt}/3")

            response = requests.post(
                OLLAMA_URL,
                json={
                    "model": MODEL_NAME,
                    "prompt": prompt,
                    "stream": False,
                },
                timeout=900,
            )

            response.raise_for_status()
            answer = response.json()["response"]

            if not answer or not answer.strip():
                raise RuntimeError("Ollama returned an empty answer.")

            return answer

        except (requests.exceptions.Timeout,
                requests.exceptions.ConnectionError) as error:

            print(f"Generation timeout/connection error: {error}")

            if attempt == 3:
                raise

            print("Waiting 15 seconds before retry...")
            time.sleep(15)

    raise RuntimeError(f"Could not generate {question_id}/{condition}")


def run_resume():
    if not RESULTS_FILE.exists():
        raise FileNotFoundError(RESULTS_FILE)

    RESULTS_DIR.mkdir(exist_ok=True)

    with RESULTS_FILE.open(
        newline="",
        encoding="utf-8",
    ) as file:
        existing_rows = list(csv.DictReader(file))

    completed = {
        (row["question_id"], row["condition"])
        for row in existing_rows
    }

    print("Existing saved answers:", len(existing_rows))
    print("Existing unique pairs:", len(completed))

    incoming = load_prerequisites()

    missing = [
        (question["question_id"], condition)
        for question in QUESTIONS
        for condition in EXPECTED_CONDITIONS
        if (question["question_id"], condition) not in completed
    ]

    print("Remaining answers:", len(missing))

    if not missing:
        print("All 80 answers already exist. Nothing to resume.")
        return

    existing_by_question = {}

    for row in existing_rows:
        existing_by_question.setdefault(
            row["question_id"], []
        ).append(row)

    with RESULTS_FILE.open(
        "a",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=FIELDNAMES,
        )

        for item in QUESTIONS:
            question_id = item["question_id"]
            question = item["question"]
            concept = item["concept"]

            pending_conditions = [
                condition
                for condition in EXPECTED_CONDITIONS
                if (question_id, condition) not in completed
            ]

            if not pending_conditions:
                print(f"\nSkipping {question_id}: already complete.")
                continue

            print("\n" + "=" * 75)
            print(f"RESUMING {question_id}: {concept}")
            print("Pending:", pending_conditions)

            prerequisites = incoming.get(concept, [])

            if not prerequisites:
                raise RuntimeError(
                    f"No prerequisites found for {concept}"
                )

            previous_rows = existing_by_question.get(
                question_id, []
            )

            # Reuse the original retrieval whenever this question
            # already has saved answers.
            if previous_rows:
                original = previous_rows[0]

                chunk_ids = json.loads(
                    original["retrieved_chunk_ids"]
                )
                chunk_scores = json.loads(
                    original["retrieved_chunk_scores"]
                )
                chunk_texts = json.loads(
                    original["retrieved_chunk_texts"]
                )

                chunks = [
                    {
                        "chunk_id": chunk_ids[index],
                        "score": chunk_scores[index],
                        "text": chunk_texts[index],
                    }
                    for index in range(len(chunk_ids))
                ]

                for row in previous_rows:
                    if (
                        row["retrieved_chunk_ids"]
                        != original["retrieved_chunk_ids"]
                    ):
                        raise RuntimeError(
                            f"Retrieval mismatch in saved rows for "
                            f"{question_id}"
                        )

                print("Reusing previously frozen retrieval.")

            else:
                chunks = retrieve(
                    query=question,
                    limit=RETRIEVAL_LIMIT,
                )

                if not chunks:
                    raise RuntimeError(
                        f"No chunks retrieved for {question_id}"
                    )

                chunk_ids = [
                    chunk["chunk_id"] for chunk in chunks
                ]
                chunk_scores = [
                    chunk.get("score") for chunk in chunks
                ]
                chunk_texts = [
                    chunk["text"] for chunk in chunks
                ]

                print("Retrieved and froze evidence for this question.")

            prerequisite_concepts = [
                edge["source"] for edge in prerequisites
            ]

            edge_metadata = [
                {
                    "source": edge["source"],
                    "target": edge["target"],
                    "strength": edge.get("strength"),
                    "evidence_type": edge.get("evidence_type"),
                    "evidence": edge.get("evidence"),
                }
                for edge in prerequisites
            ]

            for condition in pending_conditions:

                if condition == "generic_rag":
                    effective_mastery = None
                    prerequisite_level = None

                elif condition == "direct_mastery_rag":
                    effective_mastery = None
                    prerequisite_level = None

                elif condition == "prism_weak_prerequisites":
                    prerequisite_level = WEAK_PREREQUISITЕ_MASTERY
                    effective_mastery = calculate_effective_mastery(
                        DIRECT_MASTERY,
                        [prerequisite_level] * len(prerequisites),
                        DISCOUNT,
                    )

                else:
                    prerequisite_level = STRONG_PREREQUISITE_MASTERY
                    effective_mastery = calculate_effective_mastery(
                        DIRECT_MASTERY,
                        [prerequisite_level] * len(prerequisites),
                        DISCOUNT,
                    )

                prompt_mastery = (
                    DIRECT_MASTERY
                    if condition == "direct_mastery_rag"
                    else effective_mastery
                )

                prompt, language, coverage, adaptation_mastery = (
                    build_condition_prompt(
                        question=question,
                        chunks=chunks,
                        condition=condition,
                        effective_mastery=prompt_mastery,
                    )
                )

                prerequisite_masteries = (
                    []
                    if prerequisite_level is None
                    else [prerequisite_level] * len(prerequisites)
                )

                print(f"\nGenerating {question_id}: {condition}")
                print(
                    f"Language: {language} | Coverage: {coverage}"
                )

                answer = generate_with_retry(
                    prompt,
                    question_id,
                    condition,
                )

                if condition == "generic_rag":
                    row_effective_mastery = None
                elif condition == "direct_mastery_rag":
                    row_effective_mastery = DIRECT_MASTERY
                else:
                    row_effective_mastery = effective_mastery

                row = {
                    "experiment_id": str(uuid.uuid4()),
                    "timestamp": datetime.now(
                        timezone.utc
                    ).isoformat(),
                    "question_id": question_id,
                    "subject": item["subject"],
                    "question": question,
                    "target_concept": concept,
                    "condition": condition,
                    "direct_mastery": DIRECT_MASTERY,
                    "prerequisite_concepts": json.dumps(
                        prerequisite_concepts
                    ),
                    "prerequisite_masteries": json.dumps(
                        prerequisite_masteries
                    ),
                    "prerequisite_edge_metadata": json.dumps(
                        edge_metadata
                    ),
                    "effective_mastery": row_effective_mastery,
                    "discount": DISCOUNT,
                    "adaptation_mastery": adaptation_mastery,
                    "language_level": language,
                    "coverage_level": coverage,
                    "retrieved_chunk_ids": json.dumps(chunk_ids),
                    "retrieved_chunk_scores": json.dumps(chunk_scores),
                    "retrieved_chunk_texts": json.dumps(chunk_texts),
                    "answer": answer,
                }

                writer.writerow(row)
                file.flush()

                completed.add((question_id, condition))

                print(
                    f"Saved. Total: {len(completed)}/80"
                )

    print("\n" + "=" * 75)
    print("RESUME FINISHED")
    print("=" * 75)
    print("Total saved question-condition pairs:", len(completed))
    print("Expected total: 80")

    if len(completed) == 80:
        print("PASS: All 80 answers are present.")
    else:
        print("Some answers remain. The script can be run again safely.")


if __name__ == "__main__":
    run_resume()
