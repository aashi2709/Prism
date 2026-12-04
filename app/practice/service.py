
import re
import uuid

from app.db.database import SessionLocal
from app.models.assessment import AssessmentAttempt
from app.models.concept import Concept
from app.models.mastery import ConceptMastery
from app.mastery.bkt import update_mastery
from app.practice.question_bank import get_questions, get_question


def normalize_answer(answer: str) -> str:
    """Normalize formatting while preserving mathematical meaning."""
    value = answer.lower().strip()

    replacements = {
        "−": "-",
        "–": "-",
        "²": "^2",
        "√": "sqrt",
        "×": "*",
        "÷": "/",
        "±": "+/-",
    }

    for old, new in replacements.items():
        value = value.replace(old, new)

    value = re.sub(r"\s+", "", value)
    return value


def evaluate_answer(student_answer: str, question: dict) -> bool:
    """Compare the response against the question's accepted answers."""
    submitted = normalize_answer(student_answer)

    accepted = question.get("accepted_answers", [])

    return any(
        submitted == normalize_answer(expected)
        for expected in accepted
    )


def get_practice_questions(concept_code: str) -> list[dict]:
    """Return questions without exposing their answer keys."""
    with SessionLocal() as session:
        concept = (
            session.query(Concept)
            .filter(Concept.code == concept_code)
            .first()
        )

        if concept is None:
            raise ValueError("Concept not found.")

    questions = get_questions(concept_code)

    if not questions:
        raise ValueError("No practice questions available for this concept.")

    return [
        {
            "id": question["id"],
            "concept_code": concept_code,
            "question": question["question"],
            "difficulty": question["difficulty"],
        }
        for question in questions
    ]


def get_practice_question(concept_code: str, question_id: str) -> dict:
    """Return one question without exposing its answer key."""
    questions = get_practice_questions(concept_code)

    for question in questions:
        if question["id"] == question_id:
            return question

    raise ValueError("Question not found.")


def submit_practice_answer(
    user_id: uuid.UUID,
    concept_code: str,
    question_id: str,
    student_answer: str,
) -> dict:
    """Evaluate an answer and atomically record the attempt and BKT update."""

    question = get_question(concept_code, question_id)

    if question is None:
        raise ValueError("Question not found.")

    if not student_answer.strip():
        raise ValueError("Student answer cannot be empty.")

    correct = evaluate_answer(student_answer, question)

    with SessionLocal() as session:
        concept = (
            session.query(Concept)
            .filter(Concept.code == concept_code)
            .first()
        )

        if concept is None:
            raise ValueError("Concept not found.")

        mastery_record = (
            session.query(ConceptMastery)
            .filter(
                ConceptMastery.user_id == user_id,
                ConceptMastery.concept_id == concept.id,
            )
            .with_for_update()
            .first()
        )

        if mastery_record is None:
            raise ValueError("Mastery record not found for this concept.")

        mastery_before = mastery_record.mastery
        mastery_after = update_mastery(
            mastery=mastery_before,
            correct=correct,
        )

        mastery_record.mastery = mastery_after

        attempt = AssessmentAttempt(
            user_id=user_id,
            concept_id=concept.id,
            question=question["question"],
            student_answer=student_answer,
            correct=correct,
            mastery_before=mastery_before,
            mastery_after=mastery_after,
        )

        session.add(attempt)
        session.commit()
        session.refresh(attempt)

        return {
            "attempt_id": str(attempt.id),
            "correct": correct,
            "expected_answer": question["answer"],
            "explanation": question["explanation"],
            "mastery_before": mastery_before,
            "mastery_after": mastery_after,
            "difficulty": question["difficulty"],
        }

def get_concept_mastery(user_id: uuid.UUID, concept_code: str) -> dict:
    """Retrieve the learner's persisted mastery for a concept."""

    with SessionLocal() as session:
        concept = (
            session.query(Concept)
            .filter(Concept.code == concept_code)
            .first()
        )

        if concept is None:
            raise ValueError("Concept not found.")

        mastery_record = (
            session.query(ConceptMastery)
            .filter(
                ConceptMastery.user_id == user_id,
                ConceptMastery.concept_id == concept.id,
            )
            .first()
        )

        if mastery_record is None:
            raise ValueError("Mastery record not found for this concept.")

        return {
            "concept_code": concept_code,
            "mastery": mastery_record.mastery,
        }
