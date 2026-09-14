import uuid

from app.rag.personalized_context import build_personalized_context
from app.rag.prompt_policy import build_prompt


def build_generation_context(
    query: str,
    user_id: uuid.UUID,
    target_concept_id: str,
    limit: int = 5,
    language_enabled: bool = True,
    coverage_enabled: bool = True,
) -> dict:
    context = build_personalized_context(
        query=query,
        user_id=user_id,
        target_concept_id=target_concept_id,
        limit=limit,
        language_enabled=language_enabled,
        coverage_enabled=coverage_enabled,
    )

    adaptation = context["adaptation"]

    prompt = build_prompt(
        query=query,
        context_chunks=context["retrieved_chunks"],
        language_level=adaptation["language_level"],
        coverage_level=adaptation["coverage_level"],
    )

    return {
        **context,
        "prompt": prompt,
    }


if __name__ == "__main__":
    USER_ID = uuid.UUID(
        "891e0dee-536c-4732-b03e-fb75f36416fb"
    )

    query = (
        "How can a quadratic equation be solved by factorisation?"
    )

    result = build_generation_context(
        query=query,
        user_id=USER_ID,
        limit=3,
        language_enabled=True,
        coverage_enabled=True,
    )

    print("Target effective mastery:")
    print(result["target_effective_mastery"])

    print("\nAdaptation:")
    print(result["adaptation"])

    print("\nGenerated prompt:")
    print(result["prompt"])
