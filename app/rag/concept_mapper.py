import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

CHUNK_FILE = PROJECT_ROOT / "data/curriculum/ncert_poc_chunks.json"

CONCEPT_FILES = [
    PROJECT_ROOT / "data/curriculum/math_concepts_poc.json",
    PROJECT_ROOT / "data/curriculum/science_concepts_poc.json",
]

OUTPUT_FILE = PROJECT_ROOT / "data/curriculum/ncert_poc_chunk_concept_map.json"


def load_json(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def build_concept_index():
    index = {}

    for path in CONCEPT_FILES:
        data = load_json(path)

        for concept in data["concepts"]:
            key = (
                data["subject"],
                concept["ncert_chapter"],
            )

            for section in concept["ncert_sections"]:
                index.setdefault(key, {}).setdefault(section, []).append(
                    concept["concept_id"]
                )

    return index


def build_mapping():
    chunks = load_json(CHUNK_FILE)
    concept_index = build_concept_index()

    mappings = []

    for chunk in chunks:
        key = (
            chunk["subject"],
            chunk["chapter"],
        )

        concept_ids = concept_index.get(key, {}).get(
            chunk["section"],
            [],
        )

        mappings.append(
            {
                "chunk_id": chunk["chunk_id"],
                "concept_ids": sorted(set(concept_ids)),
            }
        )

    return mappings


if __name__ == "__main__":
    mappings = build_mapping()

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(mappings, f, indent=2, ensure_ascii=False)

    mapped = sum(1 for item in mappings if item["concept_ids"])
    unmapped = len(mappings) - mapped

    print(f"Total chunks: {len(mappings)}")
    print(f"Mapped chunks: {mapped}")
    print(f"Unmapped chunks: {unmapped}")
    print(f"Saved to: {OUTPUT_FILE}")
