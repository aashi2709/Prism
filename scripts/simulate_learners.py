from app.mastery.propagation import calculate_effective_mastery
from app.rag.adaptation import build_adaptation


LEARNERS = {
    "Learner_A": {
        "factorization": 0.6,
        "roots": 0.0,
    },
    "Learner_B": {
        "factorization": 0.6,
        "roots": 0.5,
    },
    "Learner_C": {
        "factorization": 0.6,
        "roots": 0.9,
    },
}


if __name__ == "__main__":

    for learner, profile in LEARNERS.items():

        effective = calculate_effective_mastery(
            direct_mastery=profile["factorization"],
            prerequisite_masteries=[profile["roots"]],
        )

        adaptation = build_adaptation(
            effective_mastery=effective,
            language_enabled=True,
            coverage_enabled=True,
        )

        print(
            f"{learner}: "
            f"direct={profile['factorization']:.2f}, "
            f"prerequisite={profile['roots']:.2f}, "
            f"effective={effective:.4f}, "
            f"language={adaptation['language_level']}, "
            f"coverage={adaptation['coverage_level']}"
        )