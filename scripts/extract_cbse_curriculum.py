import json
from pathlib import Path

import pymupdf


SOURCE_DIR = Path("data/curriculum/cbse")
OUTPUT_DIR = Path("data/curriculum")


FILES = {
    "mathematics": SOURCE_DIR / "mathematics" / "cbse_class10_mathematics_2026_27.pdf",
    "science": SOURCE_DIR / "science" / "cbse_class10_science_2026_27.pdf",
}


def extract_pdf(pdf_path: Path) -> list[dict]:
    doc = pymupdf.open(pdf_path)

    pages = []

    for page_number, page in enumerate(doc, start=1):
        pages.append(
            {
                "page": page_number,
                "text": page.get_text(),
            }
        )

    doc.close()

    return pages


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for subject, pdf_path in FILES.items():
        print(f"Extracting {subject}: {pdf_path.name}")

        pages = extract_pdf(pdf_path)

        output = {
            "subject": subject,
            "class": 10,
            "academic_year": "2026-27",
            "source_file": pdf_path.name,
            "pages": pages,
        }

        output_path = OUTPUT_DIR / f"cbse_{subject}_2026_27_raw.json"

        with output_path.open("w", encoding="utf-8") as f:
            json.dump(
                output,
                f,
                ensure_ascii=False,
                indent=2,
            )

        print(f"pages extracted: {len(pages)}")
        print(f"saved to: {output_path}")
        print()


if __name__ == "__main__":
    main()
