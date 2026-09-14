import uuid

from app.rag.generation_context import build_generation_context
from app.rag.generator import generate_answer


USER_ID = uuid.UUID(
    "891e0dee-536c-4732-b03e-fb75f36416fb"
)

QUERY = "How can a quadratic equation be solved by factorisation?"

TARGET_CONCEPT = "MATH-C4-FACTORIZATION"


CONDITIONS = {
    "neither": (False, False),
    "language_only": (True, False),
    "coverage_only": (False, True),
    "both": (True, True),
}


for condition, (language_enabled, coverage_enabled) in CONDITIONS.items():

    print("\n" + "=" * 70)
    print(f"CONDITION: {condition}")
    print("=" * 70)

    context = build_generation_context(
        query=QUERY,
        user_id=USER_ID,
        target_concept_id=TARGET_CONCEPT,
        limit=3,
        language_enabled=language_enabled,
        coverage_enabled=coverage_enabled,
    )

    print("Adaptation:", context["adaptation"])

    answer = generate_answer(context["prompt"])

    print("\nANSWER:\n")
    print(answer)
