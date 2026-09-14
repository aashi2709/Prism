import uuid

from app.db.database import SessionLocal
from app.models.concept import Concept
from app.models.mastery import ConceptMastery
from app.knowledge_graph.service import get_prerequisites
from app.mastery.propagation import calculate_effective_mastery


def get_effective_mastery(
    user_id: uuid.UUID,
    concept_id: str,
) -> dict:
    with SessionLocal() as session:
        concept = (
            session.query(Concept)
            .filter(Concept.code == concept_id)
            .first()
        )

        if concept is None:
            raise ValueError(f"Concept not found: {concept_id}")

        direct_record = (
            session.query(ConceptMastery)
            .filter(
                ConceptMastery.user_id == user_id,
                ConceptMastery.concept_id == concept.id,
            )
            .first()
        )

        if direct_record is None:
            raise ValueError("Direct mastery record not found.")

        prerequisites = get_prerequisites(concept_id)

        prerequisite_masteries = []

        for prerequisite in prerequisites:
            prerequisite_concept = (
                session.query(Concept)
                .filter(
                    Concept.code == prerequisite["code"]
                )
                .first()
            )

            if prerequisite_concept is None:
                continue

            record = (
                session.query(ConceptMastery)
                .filter(
                    ConceptMastery.user_id == user_id,
                    ConceptMastery.concept_id == prerequisite_concept.id,
                )
                .first()
            )

            if record is not None:
                prerequisite_masteries.append(record.mastery)

        effective = calculate_effective_mastery(
            direct_mastery=direct_record.mastery,
            prerequisite_masteries=prerequisite_masteries,
        )

        return {
            "concept_id": concept_id,
            "direct_mastery": direct_record.mastery,
            "effective_mastery": effective,
            "prerequisites": prerequisites,
            "prerequisite_masteries": prerequisite_masteries,
        }
