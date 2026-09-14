import json
import re
from pathlib import Path


SOURCE = Path("data/curriculum/science_raw.json")
OUTPUT = Path("data/curriculum/science_poc_sections.json")


TARGETS = {
    9: [
        "9.1",
        "9.2",
        "9.2.1",
        "9.2.2",
        "9.2.3",
        "9.2.4",
        "9.3",
        "9.3.1",
        "9.3.2",
        "9.3.3",
        "9.3.4",
        "9.3.5",
        "9.3.6",
        "9.3.7",
        "9.3.8",
    ],
    10: [
        "10.1",
        "10.1.1",
        "10.2",
        "10.3",
        "10.4",
        "10.5",
        "10.6",
        "10.6.1",
        "10.6.2",
    ],
}


def find_section(text: str, number: str):
    pattern = re.compile(
        rf"(?m)^\s*{re.escape(number)}\s+(.+?)\s*$"
    )

    matches = list(pattern.finditer(text))

    if not matches:
        return None

    # PDF extraction can repeat or truncate a heading.
    # Prefer the longest candidate, which usually corresponds
    # to the complete NCERT heading.
    match = max(matches, key=lambda m: len(m.group(1)))

    title = " ".join(match.group(1).split())

    return {
        "number": number,
        "start": match.start(),
        "title": title,
    }


def extract_sections(text: str, section_numbers: list[str]) -> list[dict]:
    matches = []

    for number in section_numbers:
        match = find_section(text, number)

        if match is not None:
            matches.append(match)

    matches.sort(key=lambda x: x["start"])

    sections = []

    for i, match in enumerate(matches):
        start = match["start"]

        if i + 1 < len(matches):
            end = matches[i + 1]["start"]
        else:
            end = len(text)

        sections.append(
            {
                "section_number": match["number"],
                "title": match["title"],
                "text": text[start:end].strip(),
            }
        )

    return sections


def main():
    with SOURCE.open("r", encoding="utf-8") as f:
        chapters = json.load(f)

    output = []

    for chapter in chapters:
        chapter_number = chapter["chapter"]

        if chapter_number not in TARGETS:
            continue

        sections = extract_sections(
            chapter["text"],
            TARGETS[chapter_number],
        )

        output.append(
            {
                "subject": "science",
                "chapter": chapter_number,
                "source_file": chapter["source_file"],
                "page_count": chapter["page_count"],
                "sections": sections,
            }
        )

    with OUTPUT.open("w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"Saved to: {OUTPUT}")

    for chapter in output:
        print(
            f"Chapter {chapter['chapter']}: "
            f"{len(chapter['sections'])} sections"
        )

        for section in chapter["sections"]:
            print(
                f"  {section['section_number']} "
                f"{section['title']}"
            )


if __name__ == "__main__":
    main()
