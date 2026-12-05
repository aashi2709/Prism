"""
Learner-state provider for PRISM's personalized retrieval.

Separates stored mastery from mastery supported by assessment history.
"""

import uuid
from collections.abc import Callable
from typing import Any

from sqlalchemy import func

from app.db.database import SessionLocal
from app.models.concept import Concept
from app.models.mastery import ConceptMastery
from app.models.assessment import AssessmentAttempt
from app.knowledge_graph.service import get_prerequisites


def filter_assessed_mastery(
    mastery: dict[str, float],
    attempt_counts: dict[str, int],
) -> dict[str, float]:
    """Return mastery only for concepts with assessment evidence."""
    return {
        code: value
        for code, value in mastery.items()
        if attempt_counts.get(code, 0) > 0
    }


def build_prerequisite_relevance(
    concept_ids: list[str],
    learner_mastery: dict[str, float],
    prerequisite_lookup: Callable[
        [str], list[dict[str, Any]]
    ] = get_prerequisites,
) -> dict[str, float]:

    candidate_set = set(concept_ids)
    relevance = {code: 0.0 for code in concept_ids}

    for dependent_code in concept_ids:
        if dependent_code not in learner_mastery:
            continue

        mastery = float(learner_mastery[dependent_code])

        if not 0.0 <= mastery <= 1.0:
            raise ValueError(
                f"Mastery for {dependent_code} must be between 0 and 1."
            )

        dependent_gap = 1.0 - mastery

        if dependent_gap <= 0:
            continue

        for prerequisite in prerequisite_lookup(dependent_code):
            prerequisite_code = prerequisite.get("code")

            if prerequisite_code not in candidate_set:
                continue

            strength = prerequisite.get("strength")
            strength = 0.5 if strength is None else float(strength)

            if not 0.0 <= strength <= 1.0:
                raise ValueError(
                    f"Prerequisite strength for {prerequisite_code} "
                    "must be between 0 and 1."
                )

            relevance[prerequisite_code] = max(
                relevance[prerequisite_code],
                dependent_gap * strength,
            )

    return relevance


def get_learner_retrieval_state(
    user_id: uuid.UUID,
    concept_ids: list[str],
) -> dict[str, dict]:

    concept_ids = list(dict.fromkeys(
        str(code) for code in concept_ids if code
    ))

    empty_state = {
        "mastery": {},
        "verified_mastery": {},
        "attempt_counts": {},
        "prerequisite_relevance": {},
        "verified_prerequisite_relevance": {},
    }

    if not concept_ids:
        return empty_state

    with SessionLocal() as session:
        mastery_rows = (
            session.query(
                Concept.code,
                ConceptMastery.mastery,
            )
            .join(
                ConceptMastery,
                Concept.id == ConceptMastery.concept_id,
            )
            .filter(
                ConceptMastery.user_id == user_id,
                Concept.code.in_(concept_ids),
            )
            .all()
        )

        attempt_rows = (
            session.query(
                Concept.code,
                func.count(AssessmentAttempt.id),
            )
            .join(
                Concept,
                AssessmentAttempt.concept_id == Concept.id,
            )
            .filter(
                AssessmentAttempt.user_id == user_id,
                Concept.code.in_(concept_ids),
            )
            .group_by(Concept.code)
            .all()
        )

    mastery = {
        code: float(value)
        for code, value in mastery_rows
    }

    for code, value in mastery.items():
        if not 0.0 <= value <= 1.0:
            raise ValueError(
                f"Stored mastery for {code} is outside [0, 1]."
            )

    attempt_counts = {code: 0 for code in concept_ids}
    attempt_counts.update({
        code: int(count)
        for code, count in attempt_rows
    })

    verified_mastery = filter_assessed_mastery(
        mastery,
        attempt_counts,
    )

    # Preserve the original V1 state for a fair comparison.
    prerequisite_relevance = build_prerequisite_relevance(
        concept_ids,
        mastery,
    )

    # V2 uses only assessment-supported mastery.
    verified_prerequisite_relevance = build_prerequisite_relevance(
        concept_ids,
        verified_mastery,
    )

    return {
        "mastery": mastery,
        "verified_mastery": verified_mastery,
        "attempt_counts": attempt_counts,
        "prerequisite_relevance": prerequisite_relevance,
        "verified_prerequisite_relevance": verified_prerequisite_relevance,
    }
