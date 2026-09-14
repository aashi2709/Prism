import uuid

from app.rag.adaptation import build_adaptation
from app.rag.personalized_retriever import retrieve_for_learner


def build_personalized_context(
    query: str,
    user_id: uuid.UUID,
    target_concept_id: str,
    limit: int = 5,
    language_enabled: bool = True,
    coverage_enabled: bool = True,
) -> dict:
    results = retrieve_for_learner(
        query=query,
        user_id=user_id,
        limit=limit,
    )

    target_mastery = None

    for result in results:
        for concept in result["learner_concepts"]:
            if concept["concept_id"] == target_concept_id:
                target_mastery = concept["effective_mastery"]
                break

        if target_mastery is not None:
            break

    if target_mastery is None:
        raise ValueError(
            f"Target concept {target_concept_id} was not found in retrieved context."
        )

    

    adaptation = build_adaptation(
        effective_mastery=target_mastery,
        language_enabled=language_enabled,
        coverage_enabled=coverage_enabled,
    )

    return {
        "query": query,
        "target_concept_id": target_concept_id,
        "target_effective_mastery": target_mastery,
        "adaptation": adaptation,
        "retrieved_chunks": results,
    }


if __name__ == "__main__":
    USER_ID = uuid.UUID(
        "891e0dee-536c-4732-b03e-fb75f36416fb"
    )

    query = "How can a quadratic equation be solved by factorisation?"

    result = build_personalized_context(
        query=query,
        user_id=USER_ID,
        target_concept_id="MATH-C4-FACTORIZATION",
        limit=3,
        language_enabled=True,
        coverage_enabled=True,
    )

    print("Personalized context:")
    print(f"Query: {result['query']}")
    print(
        f"Target effective mastery: "
        f"{result['target_effective_mastery']:.2f}"
    )
    print(f"Adaptation: {result['adaptation']}")

    print("\nRetrieved chunks:")

    for rank, chunk in enumerate(
        result["retrieved_chunks"],
        start=1,
    ):
        print(
            f"{rank}. "
            f"{chunk['chunk_id']} | "
            f"score={chunk['score']:.4f}"
        )
