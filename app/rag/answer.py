import uuid

from app.rag.generation_context import build_generation_context
from app.rag.generator import generate_answer


def answer_question(
    query: str,
    user_id: uuid.UUID,
    target_concept_id: str,
    limit: int = 5,
    language_enabled: bool = True,
    coverage_enabled: bool = True,
) -> dict:
    generation_context = build_generation_context(
        query=query,
        user_id=user_id,
        target_concept_id=target_concept_id,
        limit=limit,
        language_enabled=language_enabled,
        coverage_enabled=coverage_enabled,
    )

    answer = generate_answer(generation_context["prompt"])

    return {
        "query": query,
        "target_concept_id": target_concept_id,
        "answer": answer,
        "target_effective_mastery": generation_context[
            "target_effective_mastery"
        ],
        "adaptation": generation_context["adaptation"],
        "retrieved_chunks": generation_context["retrieved_chunks"],
    }


if __name__ == "__main__":
    user_id = uuid.UUID("891e0dee-536c-4732-b03e-fb75f36416fb")

    result = answer_question(
        query="How can a quadratic equation be solved by factorisation?",
        target_concept_id="MATH-C4-FACTORIZATION",
        user_id=user_id,
        limit=3,
    )

    print("\nTarget effective mastery:")
    print(result["target_effective_mastery"])

    print("\nAdaptation:")
    print(result["adaptation"])

    print("\nAnswer:")
    print(result["answer"])
