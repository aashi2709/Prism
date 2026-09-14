import uuid

from app.db.database import SessionLocal
from app.models.mastery import ConceptMastery
from app.mastery.bkt import update_mastery


def record_answer(
    user_id: uuid.UUID,
    concept_id: uuid.UUID,
    correct: bool,
) -> float:
    with SessionLocal() as session:
        mastery_record = (
            session.query(ConceptMastery)
            .filter(
                ConceptMastery.user_id == user_id,
                ConceptMastery.concept_id == concept_id,
            )
            .first()
        )

        if mastery_record is None:
            raise ValueError("Mastery record not found.")

        mastery_record.mastery = update_mastery(
            mastery=mastery_record.mastery,
            correct=correct,
        )

        session.commit()

        return mastery_record.mastery
