import json
from pathlib import Path

from app.db.database import SessionLocal
from app.models.concept import Concept
from app.models.mastery import ConceptMastery
from app.models.user import User


PROJECT_ROOT = Path(__file__).resolve().parents[1]

CONCEPT_FILES = [
    PROJECT_ROOT / "data/curriculum/math_concepts_poc.json",
    PROJECT_ROOT / "data/curriculum/science_concepts_poc.json",
]


def main():
    concept_codes = []

    for path in CONCEPT_FILES:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)

        concept_codes.extend(
            concept["concept_id"]
            for concept in data["concepts"]
        )

    with SessionLocal() as session:
        users = session.query(User).all()

        if not users:
            raise ValueError("No users found.")

        inserted = 0

        for user in users:
            for code in concept_codes:
                concept = (
                    session.query(Concept)
                    .filter(Concept.code == code)
                    .first()
                )

                if concept is None:
                    raise ValueError(
                        f"Concept not found: {code}"
                    )

                existing = (
                    session.query(ConceptMastery)
                    .filter(
                        ConceptMastery.user_id == user.id,
                        ConceptMastery.concept_id == concept.id,
                    )
                    .first()
                )

                if existing is not None:
                    continue

                session.add(
                    ConceptMastery(
                        user_id=user.id,
                        concept_id=concept.id,
                        mastery=0.0,
                        confidence=1.0,
                    )
                )

                inserted += 1

        session.commit()

    print(f"Inserted mastery records: {inserted}")


if __name__ == "__main__":
    main()
