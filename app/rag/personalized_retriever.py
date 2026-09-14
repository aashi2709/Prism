import uuid

from app.rag.retriever import retrieve
from app.rag.learner_context import get_learner_context


def retrieve_for_learner(
    query: str,
    user_id: uuid.UUID,
    limit: int = 5,
) -> list[dict]:
    results = retrieve(query, limit=limit)

    enriched_results = []

    for result in results:
        concepts = []

        for concept_id in result["concept_ids"]:
            context = get_learner_context(
                user_id=user_id,
                concept_id=concept_id,
            )

            concepts.append(context)

        enriched_results.append(
            {
                **result,
                "learner_concepts": concepts,
            }
        )

    return enriched_results


if __name__ == "__main__":
    USER_ID = uuid.UUID(
        "891e0dee-536c-4732-b03e-fb75f36416fb"
    )

    query = "How can a quadratic equation be solved by factorisation?"

    results = retrieve_for_learner(
        query=query,
        user_id=USER_ID,
        limit=3,
    )

    print(f"Query: {query}")
    print(f"Retrieved: {len(results)} chunks\n")

    for rank, result in enumerate(results, start=1):
        print("=" * 70)
        print(f"Rank: {rank}")
        print(f"Score: {result['score']:.4f}")
        print(f"Chunk: {result['chunk_id']}")
        print(f"Section: {result['section']}")
        print(f"Concepts: {result['concept_ids']}")

        print("\nLearner concept state:")

        for concept in result["learner_concepts"]:
            print(
                f"  {concept['concept_id']}: "
                f"direct={concept['direct_mastery']:.2f}, "
                f"effective={concept['effective_mastery']:.2f}"
            )
