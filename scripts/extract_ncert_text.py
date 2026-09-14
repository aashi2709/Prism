import json
from pathlib import Path

import pymupdf


SOURCE_DIRS = {
    "mathematics": Path("data/ncert/mathematics"),
    "science": Path("data/ncert/science"),
}

OUTPUT_DIR = Path("data/curriculum")


def extract_pdf_text(pdf_path: Path) -> str:
    doc = pymupdf.open(pdf_path)

    pages = []

    for page_number, page in enumerate(doc, start=1):
        text = page.get_text()

        if not text.strip():
            print(
                f"WARNING: page {page_number} of {pdf_path.name} "
                "returned no text."
            )

        pages.append(text)

    doc.close()

    return "\n".join(pages)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for subject, source_dir in SOURCE_DIRS.items():

        if subject == "mathematics":
            chapter_count = 14
            prefix = "jemh1"
        else:
            chapter_count = 13
            prefix = "jesc1"

        records = []

        for chapter_number in range(1, chapter_count + 1):
            pdf_path = source_dir / f"{prefix}{chapter_number:02d}.pdf"

            if not pdf_path.exists():
                print(f"WARNING: missing {pdf_path}")
                continue

            print(
                f"Extracting {subject} chapter "
                f"{chapter_number}: {pdf_path.name}"
            )

            doc = pymupdf.open(pdf_path)

            text = extract_pdf_text(pdf_path)

            records.append(
                {
                    "subject": subject,
                    "chapter": chapter_number,
                    "source_file": pdf_path.name,
                    "page_count": len(doc),
                    "text": text,
                }
            )

            doc.close()

        output_path = OUTPUT_DIR / f"{subject}_raw.json"

        with output_path.open("w", encoding="utf-8") as f:
            json.dump(
                records,
                f,
                ensure_ascii=False,
                indent=2,
            )

        print(
            f"{subject}: extracted "
            f"{len(records)} chapters"
        )
        print(f"saved to: {output_path}")
        print()


if __name__ == "__main__":
    main()