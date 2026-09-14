import uuid

from app.db.database import SessionLocal
from app.models.assessment import AssessmentAttempt
from app.models.concept import Concept
from app.models.mastery import ConceptMastery
from app.mastery.bkt import update_mastery


def record_assessment(
    user_id: uuid.UUID,
    concept_code: str,
    question: str,
    student_answer: str,
    correct: bool,
) -> dict:

    with SessionLocal() as session:

        concept = (
            session.query(Concept)
            .filter(Concept.code == concept_code)
            .first()
        )

        if concept is None:
            raise ValueError(f"Concept not found: {concept_code}")

        mastery_record = (
            session.query(ConceptMastery)
            .filter(
                ConceptMastery.user_id == user_id,
                ConceptMastery.concept_id == concept.id,
            )
            .first()
        )

        if mastery_record is None:
            raise ValueError("Mastery record not found.")

        mastery_before = mastery_record.mastery

        mastery_after = update_mastery(
            mastery=mastery_before,
            correct=correct,
        )

        mastery_record.mastery = mastery_after

        attempt = AssessmentAttempt(
            user_id=user_id,
            concept_id=concept.id,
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
            "concept": concept.code,
            "correct": correct,
            "mastery_before": mastery_before,
            "mastery_after": mastery_after,
        }
