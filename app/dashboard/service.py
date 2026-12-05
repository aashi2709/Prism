
import json
import uuid
from pathlib import Path

from app.db.database import SessionLocal
from app.models.concept import Concept
from app.models.mastery import ConceptMastery
from app.practice.question_bank import QUESTION_BANK


PROJECT_ROOT = Path(__file__).resolve().parents[2]

CURRICULUM_FILES = [
    PROJECT_ROOT / "data/curriculum/math_concepts_poc.json",
    PROJECT_ROOT / "data/curriculum/science_concepts_poc.json",
]

CHAPTER_NAMES = {
    "mathematics": {
        3: "Pair of Linear Equations in Two Variables",
        4: "Quadratic Equations",
        7: "Coordinate Geometry",
    },
    "science": {
        9: "Light: Reflection and Refraction",
        10: "The Human Eye and the Colourful World",
    },
}


def get_mastery_status(mastery: float | None) -> str:
    """Classify mastery consistently across dashboard and practice."""

    if mastery is None or mastery <= 0.0:
        return "not_started"
    if mastery >= 0.70:
        return "mastered"
    if mastery >= 0.40:
        return "learning"
    return "needs_review"


def get_dashboard_data(user_id: uuid.UUID) -> dict:
    """Return persisted learner progress grouped by subject."""

    with SessionLocal() as session:
        rows = (
            session.query(
                Concept.code,
                Concept.name,
                Concept.subject,
                ConceptMastery.mastery,
            )
            .join(
                ConceptMastery,
                Concept.id == ConceptMastery.concept_id,
            )
            .filter(ConceptMastery.user_id == user_id)
            .order_by(Concept.subject, Concept.name)
            .all()
        )

    concepts = []
    subjects = {}

    for code, name, subject, mastery in rows:
        value = float(mastery) if mastery is not None else 0.0
        status = get_mastery_status(value)

        concept = {
            "code": code,
            "name": name,
            "subject": subject,
            "mastery": value,
            "status": status,
        }

        concepts.append(concept)

        if subject not in subjects:
            subjects[subject] = {
                "name": subject,
                "total": 0,
                "mastered": 0,
                "learning": 0,
                "needs_review": 0,
                "not_started": 0,
                "average_mastery": 0.0,
            }

        subjects[subject]["total"] += 1
        subjects[subject][status] += 1

    for subject in subjects.values():
        subject_concepts = [
            concept["mastery"]
            for concept in concepts
            if concept["subject"] == subject["name"]
        ]

        subject["average_mastery"] = (
            sum(subject_concepts) / len(subject_concepts)
            if subject_concepts else 0.0
        )

    total = len(concepts)

    return {
        "total_concepts": total,
        "mastered": sum(
            concept["status"] == "mastered"
            for concept in concepts
        ),
        "learning": sum(
            concept["status"] == "learning"
            for concept in concepts
        ),
        "needs_review": sum(
            concept["status"] == "needs_review"
            for concept in concepts
        ),
        "not_started": sum(
            concept["status"] == "not_started"
            for concept in concepts
        ),
        "average_mastery": (
            sum(concept["mastery"] for concept in concepts) / total
            if total else 0.0
        ),
        "subjects": list(subjects.values()),
        "concepts": concepts,
    }


def get_practice_curriculum(user_id: uuid.UUID) -> dict:
    """
    Return the curriculum grouped by subject, chapter and concept,
    enriched with learner mastery and practice-question availability.
    """

    mastery_by_code = {}

    with SessionLocal() as session:
        rows = (
            session.query(
                Concept.code,
                ConceptMastery.mastery,
            )
            .join(
                ConceptMastery,
                Concept.id == ConceptMastery.concept_id,
            )
            .filter(ConceptMastery.user_id == user_id)
            .all()
        )

        for code, mastery in rows:
            mastery_by_code[code] = (
                float(mastery) if mastery is not None else None
            )

    subjects = []

    for curriculum_file in CURRICULUM_FILES:
        with open(curriculum_file, encoding="utf-8") as file:
            curriculum = json.load(file)

        subject_name = curriculum["subject"]
        chapters = {}

        for concept in curriculum["concepts"]:
            chapter_number = int(concept["ncert_chapter"])
            concept_code = concept["concept_id"]

            mastery = mastery_by_code.get(concept_code)
            status = get_mastery_status(mastery)

            questions = QUESTION_BANK.get(concept_code, [])

            topic = {
                "code": concept_code,
                "name": concept["name"],
                "cbse_topic": concept["cbse_topic"],
                "ncert_sections": concept["ncert_sections"],
                "mastery": mastery,
                "status": status,
                "practice_available": len(questions) > 0,
                "question_count": len(questions),
            }

            if chapter_number not in chapters:
                chapters[chapter_number] = {
                    "chapter_number": chapter_number,
                    "chapter_name": CHAPTER_NAMES.get(
                        subject_name, {}
                    ).get(
                        chapter_number,
                        f"Chapter {chapter_number}",
                    ),
                    "topics": [],
                }

            chapters[chapter_number]["topics"].append(topic)

        chapter_list = sorted(
            chapters.values(),
            key=lambda chapter: chapter["chapter_number"],
        )

        all_topics = [
            topic
            for chapter in chapter_list
            for topic in chapter["topics"]
        ]

        subjects.append({
            "name": subject_name,
            "total_topics": len(all_topics),
            "mastered": sum(
                topic["status"] == "mastered"
                for topic in all_topics
            ),
            "learning": sum(
                topic["status"] == "learning"
                for topic in all_topics
            ),
            "needs_review": sum(
                topic["status"] == "needs_review"
                for topic in all_topics
            ),
            "not_started": sum(
                topic["status"] == "not_started"
                for topic in all_topics
            ),
            "chapters": chapter_list,
        })

    return {"subjects": subjects}
