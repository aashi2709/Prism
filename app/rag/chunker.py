import json
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

SOURCE_FILES = [
    PROJECT_ROOT / "data/curriculum/mathematics_poc_sections_clean.json",
    PROJECT_ROOT / "data/curriculum/science_poc_sections_clean.json",
]

OUTPUT_FILE = PROJECT_ROOT / "data/curriculum/ncert_poc_chunks.json"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 120


def normalize_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def split_text(text: str) -> list[str]:
    text = normalize_text(text)

    if len(text) <= CHUNK_SIZE:
        return [text]

    chunks = []
    start = 0

    while start < len(text):
        end = min(start + CHUNK_SIZE, len(text))
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - CHUNK_OVERLAP

    return chunks


def load_sections(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def build_chunks() -> list[dict]:
    chunks = []
    chunk_number = 0

    for source_path in SOURCE_FILES:
        chapters = load_sections(source_path)

        for chapter_data in chapters:
            subject = chapter_data["subject"]
            chapter = chapter_data["chapter"]
            source_file = chapter_data["source_file"]

            for section in chapter_data["sections"]:
                section_number = section["section_number"]
                section_title = section["title"]
                section_text = section["text"]
                # Keep worked examples and instructional content,
                # but exclude exercise questions from the instructional RAG corpus.
                exercise_match = re.search(r"\bEXERCISE\s+\d+\.\d+\b", section_text)

                if exercise_match:
                    section_text = section_text[:exercise_match.start()].strip()

                # Summaries are useful for reference but should not dominate
                # instructional retrieval.
                if section_title.strip().lower() == "summary":
                    continue

                for local_index, text_chunk in enumerate(
                    split_text(section_text)
                ):
                    chunk_number += 1

                    chunks.append(
                        {
                            "chunk_id": f"NCERT-CHUNK-{chunk_number:05d}",
                            "subject": subject,
                            "chapter": chapter,
                            "source_file": source_file,
                            "section": section_number,
                            "section_title": section_title,
                            "chunk_index": local_index,
                            "text": text_chunk,
                        }
                    )

    return chunks


if __name__ == "__main__":
    chunks = build_chunks()

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=2, ensure_ascii=False)

    print(f"Created {len(chunks)} NCERT chunks.")
    print(f"Saved to: {OUTPUT_FILE}")
