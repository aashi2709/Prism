
import uuid

from app.db.database import SessionLocal
from app.models.concept import Concept
from app.models.mastery import ConceptMastery
from app.models.assessment import AssessmentAttempt
from app.knowledge_graph.service import get_prerequisites


FOUNDATION_THRESHOLD = 0.40
MASTERY_THRESHOLD = 0.70

# Interpretable recommendation scoring weights.
URGENCY_WEIGHT = 0.35
GRAPH_WEIGHT = 0.25
PATH_WEIGHT = 0.25
STATE_WEIGHT = 0.15


def clamp(value, minimum=0.0, maximum=1.0):
    return max(minimum, min(float(value), maximum))


def get_recommendations(
    user_id: uuid.UUID,
    limit: int = 5,
) -> list[dict]:
    """
    Generate personalized, prerequisite-aware recommendations.

    Priority combines:
    - Learning urgency
    - Knowledge graph importance
    - Prerequisite path strength
    - Learner's current learning state
    """

    if limit < 1:
        return []

    with SessionLocal() as session:
        rows = (
            session.query(
                Concept.id,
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
            .all()
        )

        attempt_rows = (
            session.query(
                AssessmentAttempt.concept_id,
                AssessmentAttempt.id,
            )
            .filter(AssessmentAttempt.user_id == user_id)
            .all()
        )

    if not rows:
        return []

    attempt_counts = {}

    for concept_id, _ in attempt_rows:
        key = str(concept_id)
        attempt_counts[key] = attempt_counts.get(key, 0) + 1

    concepts = {
        code: {
            "id": str(concept_id),
            "code": code,
            "name": name,
            "subject": subject,
            "mastery": clamp(mastery),
            "attempts": attempt_counts.get(str(concept_id), 0),
        }
        for concept_id, code, name, subject, mastery in rows
    }

    prerequisite_cache = {}
    recommendations = {}

    def prerequisites_for(code):
        if code not in prerequisite_cache:
            prerequisite_cache[code] = get_prerequisites(code)

        return prerequisite_cache[code]

    # Count how many tracked concepts directly depend on each concept.
    dependent_counts = {
        code: 0 for code in concepts
    }

    for dependent in concepts.values():
        for prerequisite in prerequisites_for(dependent["code"]):
            prerequisite_code = prerequisite["code"]

            if prerequisite_code in dependent_counts:
                dependent_counts[prerequisite_code] += 1

    max_dependents = max(dependent_counts.values(), default=0)

    def graph_importance(code):
        if max_dependents == 0:
            return 0.0

        return (
            dependent_counts.get(code, 0) / max_dependents
        )

    def add_recommendation(recommendation):
        code = recommendation["concept_code"]
        existing = recommendations.get(code)

        if existing is None:
            recommendations[code] = recommendation
            return

        new_related = recommendation["related_concept"]
        old_related = existing["related_concept"]

        if new_related and not old_related:
            recommendation["priority_score"] = max(
                recommendation["priority_score"],
                existing["priority_score"],
            )
            recommendations[code] = recommendation
            return

        if (
            new_related
            and old_related
            and recommendation["priority_score"]
            > existing["priority_score"]
        ):
            recommendations[code] = recommendation
            return

        if (
            not new_related
            and not old_related
            and recommendation["priority_score"]
            > existing["priority_score"]
        ):
            recommendations[code] = recommendation

    def build_recommendation(
        concept,
        related_concept=None,
        path_strength=1.0,
        is_prerequisite=False,
    ):
        mastery = concept["mastery"]
        attempts = concept["attempts"]

        if attempts == 0:
            recommendation_type = "start_learning"
            reason = "You have not attempted this concept yet."
            action = (
                "Start with the concept explanation and complete "
                "the introductory practice questions."
            )
            state_priority = 0.80

        elif mastery < FOUNDATION_THRESHOLD:
            recommendation_type = "foundational_revision"
            reason = (
                "Your assessment history indicates that "
                "the fundamentals need strengthening."
            )
            action = (
                "Revisit the explanation and complete "
                "foundational practice questions."
            )
            state_priority = 1.00

        else:
            recommendation_type = "practice"
            reason = (
                "Your understanding is developing, but "
                "additional practice is needed to reach mastery."
            )
            action = (
                "Attempt additional questions to strengthen "
                "your understanding."
            )
            state_priority = 0.60

        if is_prerequisite:
            reason += (
                f" This concept is a prerequisite for "
                f"{related_concept}."
            )

            action += (
                f" Strengthen it before progressing to "
                f"{related_concept}."
            )

            if attempts > 0:
                recommendation_type = "prerequisite_revision"
            else:
                recommendation_type = "start_learning"

        urgency = clamp(1.0 - mastery)
        importance = graph_importance(concept["code"])
        dependency_strength = clamp(path_strength)

        priority = (
            URGENCY_WEIGHT * urgency
            + GRAPH_WEIGHT * importance
            + PATH_WEIGHT * dependency_strength
            + STATE_WEIGHT * state_priority
        )

        return {
            "concept_code": concept["code"],
            "concept_name": concept["name"],
            "subject": concept["subject"],
            "mastery": mastery,
            "priority_score": round(clamp(priority), 4),
            "recommendation_type": recommendation_type,
            "reason": reason,
            "suggested_action": action,
            "related_concept": related_concept,
        }

    def find_frontier(
        target,
        related_name,
        visited,
        path_strength=1.0,
    ):
        code = target["code"]

        if code in visited:
            return

        next_visited = visited | {code}
        prerequisites = prerequisites_for(code)
        unmet = []

        for prerequisite in prerequisites:
            prerequisite_concept = concepts.get(
                prerequisite["code"]
            )

            if prerequisite_concept is None:
                continue

            if prerequisite_concept["mastery"] >= MASTERY_THRESHOLD:
                continue

            strength = clamp(
                prerequisite.get("strength") or 0.5
            )

            unmet.append((prerequisite_concept, strength))

        if not unmet:
            return

        for prerequisite_concept, strength in unmet:
            combined_strength = path_strength * strength

            deeper_prerequisites = prerequisites_for(
                prerequisite_concept["code"]
            )

            has_unmet_deeper = any(
                concepts.get(item["code"]) is not None
                and concepts[item["code"]]["mastery"]
                < MASTERY_THRESHOLD
                for item in deeper_prerequisites
            )

            if has_unmet_deeper:
                find_frontier(
                    target=prerequisite_concept,
                    related_name=related_name,
                    visited=next_visited,
                    path_strength=combined_strength,
                )
            else:
                recommendation = build_recommendation(
                    concept=prerequisite_concept,
                    related_concept=related_name,
                    path_strength=combined_strength,
                    is_prerequisite=True,
                )

                add_recommendation(recommendation)

    # Generate recommendations from the learner's current mastery state.
    for concept in concepts.values():
        if concept["mastery"] >= MASTERY_THRESHOLD:
            continue

        prerequisites = prerequisites_for(concept["code"])

        unmet_prerequisites = [
            item
            for item in prerequisites
            if (
                item["code"] in concepts
                and concepts[item["code"]]["mastery"]
                < MASTERY_THRESHOLD
            )
        ]

        if unmet_prerequisites:
            find_frontier(
                target=concept,
                related_name=concept["name"],
                visited=set(),
            )
        else:
            recommendation = build_recommendation(concept)
            add_recommendation(recommendation)

    # Highest priority first; use mastery and concept code
    # as deterministic tie-breakers.
    ranked = sorted(
        recommendations.values(),
        key=lambda item: (
            -item["priority_score"],
            item["mastery"],
            item["concept_code"],
        ),
    )

    return ranked[:limit]
