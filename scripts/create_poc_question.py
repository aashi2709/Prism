import uuid

from app.db.database import SessionLocal
from app.models.concept import Concept


QUESTION_ID = uuid.uuid4()

QUESTION = {
    "question": "Solve x² - 5x + 6 = 0 by factorisation.",
    "concept_code": "MATH-C4-FACTORIZATION",
    "correct_answer": "x = 2 or x = 3",
}


with SessionLocal() as session:
    concept = (
        session.query(Concept)
        .filter(Concept.code == QUESTION["concept_code"])
        .first()
    )

    if concept is None:
        raise ValueError("Concept not found.")

    print("Question ID:", QUESTION_ID)
    print("Question:", QUESTION["question"])
    print("Concept:", concept.code)
    print("Correct answer:", QUESTION["correct_answer"])
