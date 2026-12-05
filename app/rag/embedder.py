import json
from pathlib import Path

from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct
from sentence_transformers import SentenceTransformer

from app.core.config import settings


PROJECT_ROOT = Path(__file__).resolve().parents[2]

CHUNK_FILE = PROJECT_ROOT / "data/curriculum/ncert_poc_chunks.json"
MAP_FILE = PROJECT_ROOT / "data/curriculum/ncert_poc_chunk_concept_map.json"

COLLECTION_NAME = "prism_ncert"

MODEL_NAME = "BAAI/bge-small-en-v1.5"


def load_json(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    chunks = load_json(CHUNK_FILE)
    mappings = load_json(MAP_FILE)

    mapping_by_id = {
        item["chunk_id"]: item["concept_ids"]
        for item in mappings
    }

    print(f"Loading embedding model: {MODEL_NAME}")
    model = SentenceTransformer(MODEL_NAME)

    texts = [chunk["text"] for chunk in chunks]

    print(f"Generating embeddings for {len(texts)} chunks...")
    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=True,
    )

    print(f"Embedding shape: {embeddings.shape}")

    client = QdrantClient(url=settings.qdrant_url)

    points = []

    for index, (chunk, embedding) in enumerate(
        zip(chunks, embeddings)
    ):
        points.append(
            PointStruct(
                id=index,
                vector=embedding.tolist(),
                payload={
                    "chunk_id": chunk["chunk_id"],
                    "subject": chunk["subject"],
                    "chapter": chunk["chapter"],
                    "source_file": chunk["source_file"],
                    "section": chunk["section"],
                    "section_title": chunk["section_title"],
                    "chunk_index": chunk["chunk_index"],
                    "concept_ids": mapping_by_id.get(
                        chunk["chunk_id"],
                        [],
                    ),
                    "text": chunk["text"],
                },
            )
        )

    print(f"Uploading {len(points)} points to Qdrant...")

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
    )

    collection = client.get_collection(COLLECTION_NAME)

    print("\nQdrant upload complete.")
    print(f"Collection: {COLLECTION_NAME}")
    print(f"Points stored: {collection.points_count}")


if __name__ == "__main__":
    main()
