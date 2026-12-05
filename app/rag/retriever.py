from qdrant_client import QdrantClient
from sentence_transformers import SentenceTransformer

from app.core.config import settings


COLLECTION_NAME = "prism_ncert"
MODEL_NAME = "BAAI/bge-small-en-v1.5"


model = SentenceTransformer(MODEL_NAME)

client = QdrantClient(url=settings.qdrant_url)


def retrieve(query: str, limit: int = 5) -> list[dict]:
    query_embedding = model.encode(
        query,
        normalize_embeddings=True,
    )

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=query_embedding.tolist(),
        limit=limit,
    ).points

    return [
        {
            "score": result.score,
            **result.payload,
        }
        for result in results
    ]


if __name__ == "__main__":
    query = "How can a quadratic equation be solved by factorisation?"

    results = retrieve(query, limit=5)

    print(f"Query: {query}")
    print(f"\nRetrieved {len(results)} chunks:\n")

    for rank, result in enumerate(results, start=1):
        print("=" * 70)
        print(f"Rank: {rank}")
        print(f"Score: {result['score']:.4f}")
        print(f"Chunk: {result['chunk_id']}")
        print(f"Section: {result['section']}")
        print(f"Title: {result['section_title']}")
        print(f"Concepts: {result['concept_ids']}")
        print(f"Text: {result['text'][:300]}...")
