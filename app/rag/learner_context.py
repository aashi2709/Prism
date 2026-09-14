import uuid

from app.mastery.adaptive import get_effective_mastery


def get_learner_context(
    user_id: uuid.UUID,
    concept_id: str,
) -> dict:
    result = get_effective_mastery(
        user_id=user_id,
        concept_id=concept_id,
    )

    return {
        "concept_id": result["concept_id"],
        "direct_mastery": result["direct_mastery"],
        "effective_mastery": result["effective_mastery"],
        "prerequisites": result["prerequisites"],
        "prerequisite_masteries": result["prerequisite_masteries"],
    }
