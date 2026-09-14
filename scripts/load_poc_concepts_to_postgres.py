import json
from pathlib import Path

from app.db.database import SessionLocal
from app.models.concept import Concept


PROJECT_ROOT = Path(__file__).resolve().parents[1]

CONCEPT_FILES = [
    PROJECT_ROOT / "data/curriculum/math_concepts_poc.json",
    PROJECT_ROOT / "data/curriculum/science_concepts_poc.json",
]


def main():
    inserted = 0

    with SessionLocal() as session:
        for path in CONCEPT_FILES:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)

            for item in data["concepts"]:
                existing = (
                    session.query(Concept)
                    .filter(Concept.code == item["concept_id"])
                    .first()
                )

                if existing:
                    continue

                concept = Concept(
                    code=item["concept_id"],
                    name=item["name"],
                    subject=data["subject"],
                    description=item["description"],
                )

                session.add(concept)
                inserted += 1

        session.commit()

    print(f"Inserted concepts: {inserted}")


if __name__ == "__main__":
    main()
