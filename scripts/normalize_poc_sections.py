import json
import re
from pathlib import Path

INPUTS = {
    "mathematics": (
        Path("data/curriculum/mathematics_poc_sections.json"),
        Path("data/curriculum/mathematics_poc_sections_clean.json"),
    ),
    "science": (
        Path("data/curriculum/science_poc_sections.json"),
        Path("data/curriculum/science_poc_sections_clean.json"),
    ),
}


def normalize_text(text: str, section_number: str, title: str) -> str:
    lines = [line.strip() for line in text.splitlines() if line.strip()]

    if not lines:
        return ""

    heading = lines[0]

    # PDF extraction sometimes emits repeated fragments of the heading
    # as separate lines immediately after the real heading.
    #
    # Example:
    #   10.4 DISPERSION OF WHITE LIGHT BY A GLASS PRISM
    #   ASS PRISM
    #   ASS PRISM
    #   ASS PRISM
    #
    # We remove consecutive duplicate lines only in this position.
    i = 1

    while i + 1 < len(lines):
        current = lines[i]
        next_line = lines[i + 1]

        if current == next_line:
            i += 1
        else:
            break

    # If the first post-heading line is repeated, skip the whole run.
    if i > 1:
        lines = [heading] + lines[i + 1:]

    # Normalize whitespace while preserving the actual extracted content.
    return re.sub(r"\s+", " ", " ".join(lines)).strip()


def main():
    for subject, (input_path, output_path) in INPUTS.items():
        with input_path.open("r", encoding="utf-8") as f:
            data = json.load(f)

        for chapter in data:
            for section in chapter["sections"]:
                section["text"] = normalize_text(
                    text=section["text"],
                    section_number=section["section_number"],
                    title=section["title"],
                )

        with output_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"{subject}: saved to {output_path}")


if __name__ == "__main__":
    main()
