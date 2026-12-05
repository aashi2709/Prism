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


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
RESULTS_FILE = RESULTS_DIR / "experiment3_prerequisite_adaptation.csv"

GRAPH_FILES = [
    ROOT / "data/curriculum/math_prerequisites_poc.json",
    ROOT / "data/curriculum/science_prerequisites_poc.json",
]

DIRECT_MASTERY = 0.70
WEAK_PREREQUISITЕ_MASTERY = 0.00
STRONG_PREREQUISITE_MASTERY = 0.90
DISCOUNT = 0.50
RETRIEVAL_LIMIT = 5


# ============================================================
# FROZEN 20-QUESTION BENCHMARK
# ============================================================

QUESTIONS = [
    {
        "question_id": "M01",
        "concept": "MATH-C3-CONSISTENCY",
        "subject": "Mathematics",
        "question": "How can we determine whether a pair of linear equations has one solution, no solution, or infinitely many solutions?",
    },
    {
        "question_id": "M02",
        "concept": "MATH-C3-SITUATIONAL-PROBLEMS",
        "subject": "Mathematics",
        "question": "How do we convert a real-life word problem into a pair of linear equations?",
    },
    {
        "question_id": "M03",
        "concept": "MATH-C4-DISCRIMINANT",
        "subject": "Mathematics",
        "question": "How does the discriminant tell us whether a quadratic equation has real and distinct roots?",
    },
    {
        "question_id": "M04",
        "concept": "MATH-C4-FACTORIZATION",
        "subject": "Mathematics",
        "question": "How can we solve a quadratic equation by splitting the middle term and factorising?",
    },
    {
        "question_id": "M05",
        "concept": "MATH-C4-QUADRATIC-FORMULA",
        "subject": "Mathematics",
        "question": "What formula is used to find the roots of ax squared plus bx plus c equals zero?",
    },
    {
        "question_id": "M06",
        "concept": "MATH-C4-ROOTS",
        "subject": "Mathematics",
        "question": "What does it mean for a number to be a root of a quadratic equation?",
    },
    {
        "question_id": "M07",
        "concept": "MATH-C7-DISTANCE-FORMULA",
        "subject": "Mathematics",
        "question": "How do we calculate the distance between two points in a coordinate plane?",
    },
    {
        "question_id": "M08",
        "concept": "MATH-C7-SECTION-FORMULA",
        "subject": "Mathematics",
        "question": "How can we find the coordinates of a point that divides a line segment in a given ratio?",
    },
    {
        "question_id": "S01",
        "concept": "SCI-C10-ACCOMMODATION",
        "subject": "Science",
        "question": "How does the human eye adjust its focal length to see objects at different distances?",
    },
    {
        "question_id": "S02",
        "concept": "SCI-C10-DISPERSION",
        "subject": "Science",
        "question": "Why does white light split into different colours when it passes through a glass prism?",
    },
    {
        "question_id": "S03",
        "concept": "SCI-C10-HUMAN-EYE",
        "subject": "Science",
        "question": "What are the main parts of the human eye and how do they help us see?",
    },
    {
        "question_id": "S04",
        "concept": "SCI-C10-PRISM",
        "subject": "Science",
        "question": "What happens to a ray of light when it passes through a triangular glass prism?",
    },
    {
        "question_id": "S05",
        "concept": "SCI-C10-VISION-DEFECTS",
        "subject": "Science",
        "question": "How are myopia and hypermetropia corrected using lenses?",
    },
    {
        "question_id": "S06",
        "concept": "SCI-C9-GLASS-SLAB",
        "subject": "Science",
        "question": "Why does a light ray bend when it passes through a rectangular glass slab?",
    },
    {
        "question_id": "S07",
        "concept": "SCI-C9-LENS-FORMULA",
        "subject": "Science",
        "question": "How is the lens formula used to calculate image distance?",
    },
    {
        "question_id": "S08",
        "concept": "SCI-C9-LENS-IMAGE-FORMATION",
        "subject": "Science",
        "question": "How does the position of an object affect the image formed by a convex lens?",
    },
    {
        "question_id": "S09",
        "concept": "SCI-C9-LENS-POWER",
        "subject": "Science",
        "question": "What is the power of a lens, and how is it calculated from focal length?",
    },
    {
        "question_id": "S10",
        "concept": "SCI-C9-MIRROR-FORMULA",
        "subject": "Science",
        "question": "How can we use the mirror formula to calculate the position of an image?",
    },
    {
        "question_id": "S11",
        "concept": "SCI-C9-MIRROR-IMAGE-FORMATION",
        "subject": "Science",
        "question": "How does the image formed by a concave mirror change as the object moves?",
    },
    {
        "question_id": "S12",
        "concept": "SCI-C9-REFRACTIVE-INDEX",
        "subject": "Science",
        "question": "What does the refractive index of a medium tell us about the speed of light in it?",
    },
]


# ============================================================
# GRAPH LOADING AND VALIDATION
# ============================================================

def load_prerequisites():
    incoming = {}

    for graph_path in GRAPH_FILES:
        with graph_path.open(encoding="utf-8") as file:
            graph = json.load(file)

        for edge in graph["edges"]:
            if edge.get("relation") != "PREREQUISITE":
                continue

            incoming.setdefault(edge["target"], []).append(edge)

    return incoming


def validate_benchmark(incoming):
    if len(QUESTIONS) != 20:
        raise RuntimeError("Expected exactly 20 benchmark questions.")

    question_ids = [item["question_id"] for item in QUESTIONS]

    if len(question_ids) != len(set(question_ids)):
        raise RuntimeError("Duplicate question IDs found.")

    concepts = [item["concept"] for item in QUESTIONS]

    if len(concepts) != len(set(concepts)):
        raise RuntimeError("Duplicate target concepts found.")

    for item in QUESTIONS:
        concept = item["concept"]

        if not incoming.get(concept):
            raise RuntimeError(
                f"No incoming prerequisite edges for {concept}"
            )

    print("Benchmark validation: PASS")
    print(f"Questions: {len(QUESTIONS)}")
    print(f"Unique target concepts: {len(concepts)}")
    print("All 20 targets have incoming prerequisite edges.")


# ============================================================
# PROMPT CONSTRUCTION
# ============================================================

def build_condition_prompt(
    question,
    chunks,
    condition,
    effective_mastery=None,
):
    if condition == "generic_rag":
        language_level = "standard"
        coverage_level = "standard"
        adaptation_mastery = None

    elif condition == "direct_mastery_rag":
        adaptation_mastery = DIRECT_MASTERY

        adaptation = build_adaptation(
            effective_mastery=adaptation_mastery
        )

        language_level = adaptation["language_level"]
        coverage_level = adaptation["coverage_level"]

    elif condition in (
        "prism_weak_prerequisites",
        "prism_strong_prerequisites",
    ):
        adaptation_mastery = effective_mastery

        adaptation = build_adaptation(
            effective_mastery=adaptation_mastery
        )

        language_level = adaptation["language_level"]
        coverage_level = adaptation["coverage_level"]

    else:
        raise ValueError(f"Unknown condition: {condition}")

    prompt = build_prompt(
        query=question,
        context_chunks=chunks,
        language_level=language_level,
        coverage_level=coverage_level,
    )

    return prompt, language_level, coverage_level, adaptation_mastery


# ============================================================
# CSV OUTPUT
# ============================================================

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


def save_row(writer, file, row):
    writer.writerow(row)
    file.flush()


# ============================================================
# EXPERIMENT
# ============================================================

def run_experiment():
    RESULTS_DIR.mkdir(exist_ok=True)

    if RESULTS_FILE.exists():
        raise FileExistsError(
            f"\nResults file already exists:\n{RESULTS_FILE}\n"
            "Rename or move it before starting a new run. "
            "The script will not overwrite existing results."
        )

    incoming = load_prerequisites()
    validate_benchmark(incoming)

    weak_conditions = (
        "prism_weak_prerequisites",
    )

    strong_conditions = (
        "prism_strong_prerequisites",
    )

    expected_answers = len(QUESTIONS) * 4
    generated = 0

    print("\n" + "=" * 75)
    print("PRISM EXPERIMENT 3")
    print("Prerequisite-aware adaptation comparison")
    print("=" * 75)

    print(f"Direct mastery: {DIRECT_MASTERY:.2f}")
    print(f"Weak prerequisite mastery: {WEAK_PREREQUISITЕ_MASTERY:.2f}")
    print(f"Strong prerequisite mastery: {STRONG_PREREQUISITE_MASTERY:.2f}")
    print(f"Discount: {DISCOUNT:.2f}")
    print(f"Retrieval limit: {RETRIEVAL_LIMIT}")
    print(f"Expected answers: {expected_answers}")
    print(f"Output: {RESULTS_FILE}")

    with RESULTS_FILE.open(
        "x",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=FIELDNAMES,
        )

        writer.writeheader()
        file.flush()

        for item in QUESTIONS:
            question_id = item["question_id"]
            question = item["question"]
            concept = item["concept"]

            print("\n" + "=" * 75)
            print(f"{question_id}: {concept}")
            print(question)

            prerequisites = incoming[concept]

            prerequisite_concepts = [
                edge["source"] for edge in prerequisites
            ]

            # Retrieve exactly once for each question.
            chunks = retrieve(
                query=question,
                limit=RETRIEVAL_LIMIT,
            )

            if not chunks:
                raise RuntimeError(
                    f"No retrieval results for {question_id}"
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

            print("\nFrozen retrieval:")
            for chunk_id in chunk_ids:
                print(f"  {chunk_id}")

            print(
                f"Incoming prerequisite edges: {len(prerequisites)}"
            )

            prerequisite_edge_metadata = [
                {
                    "source": edge["source"],
                    "target": edge["target"],
                    "strength": edge.get("strength"),
                    "evidence_type": edge.get("evidence_type"),
                    "evidence": edge.get("evidence"),
                }
                for edge in prerequisites
            ]

            # One generic and one direct-mastery answer per question.
            common_conditions = [
                ("generic_rag", None),
                ("direct_mastery_rag", None),
            ]

            # Two PRISM prerequisite profiles.
            prism_profiles = [
                (
                    weak_conditions[0],
                    WEAK_PREREQUISITЕ_MASTERY,
                ),
                (
                    strong_conditions[0],
                    STRONG_PREREQUISITE_MASTERY,
                ),
            ]

            conditions_to_run = []

            for condition, _ in common_conditions:
                conditions_to_run.append((condition, None))

            for condition, prerequisite_level in prism_profiles:
                effective_mastery = calculate_effective_mastery(
                    direct_mastery=DIRECT_MASTERY,
                    prerequisite_masteries=[
                        prerequisite_level
                    ] * len(prerequisites),
                    discount=DISCOUNT,
                )

                conditions_to_run.append(
                    (condition, effective_mastery)
                )

            for condition, effective_mastery in conditions_to_run:
                prompt, language, coverage, adaptation_mastery = (
                    build_condition_prompt(
                        question=question,
                        chunks=chunks,
                        condition=condition,
                        effective_mastery=effective_mastery,
                    )
                )

                if condition == "prism_weak_prerequisites":
                    prerequisite_level = WEAK_PREREQUISITЕ_MASTERY
                elif condition == "prism_strong_prerequisites":
                    prerequisite_level = STRONG_PREREQUISITE_MASTERY
                else:
                    prerequisite_level = None

                if prerequisite_level is None:
                    prerequisite_masteries = []
                else:
                    prerequisite_masteries = [
                        prerequisite_level
                    ] * len(prerequisites)

                print(f"\nGenerating: {condition}")
                print(
                    f"Language: {language} | Coverage: {coverage}"
                )

                answer = generate_answer(prompt)

                if not answer or not answer.strip():
                    raise RuntimeError(
                        f"Empty answer generated for "
                        f"{question_id}, {condition}"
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
                        prerequisite_edge_metadata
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

                save_row(writer, file, row)
                generated += 1

                print(f"Saved answer {generated}/{expected_answers}")

    if generated != expected_answers:
        raise RuntimeError(
            f"Expected {expected_answers} answers, got {generated}"
        )

    print("\n" + "=" * 75)
    print("EXPERIMENT 3 COMPLETED")
    print("=" * 75)
    print(f"Total generated answers: {generated}")
    print("Generic RAG: 20")
    print("Direct mastery: 20")
    print("PRISM weak prerequisites: 20")
    print("PRISM strong prerequisites: 20")
    print(f"Results saved to: {RESULTS_FILE}")


if __name__ == "__main__":
    run_experiment()
