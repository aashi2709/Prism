import uuid

from app.db.database import SessionLocal
from app.models.assessment import AssessmentAttempt
from app.models.mastery import ConceptMastery
from app.mastery.service import record_answer


def submit_answer(
    user_id: uuid.UUID,
    concept_id: uuid.UUID,
    question: str,
    student_answer: str,
    correct: bool,
) -> dict:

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

        mastery_before = mastery_record.mastery

    mastery_after = record_answer(
        user_id=user_id,
        concept_id=concept_id,
        correct=correct,
    )

    with SessionLocal() as session:
        attempt = AssessmentAttempt(
            user_id=user_id,
            concept_id=concept_id,
            question=question,
            student_answer=student_answer,
            correct=correct,
            mastery_before=mastery_before,
            mastery_after=mastery_after,
        )

        session.add(attempt)
        session.commit()

        return {
            "attempt_id": str(attempt.id),
            "correct": correct,
            "mastery_before": mastery_before,
            "mastery_after": mastery_after,
        }