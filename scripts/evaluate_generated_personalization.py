from app.mastery.propagation import calculate_effective_mastery
from app.rag.adaptation import build_adaptation
from app.rag.prompt_policy import build_prompt
from app.rag.retriever import retrieve
from app.rag.generator import generate_answer


QUERY = "How can a quadratic equation be solved by factorisation?"


LEARNERS = {
    "low_prerequisite": {
        "direct_mastery": 0.6,
        "prerequisite_mastery": 0.0,
    },
    "high_prerequisite": {
        "direct_mastery": 0.6,
        "prerequisite_mastery": 0.9,
    },
}


if __name__ == "__main__":

    retrieved_chunks = retrieve(
        query=QUERY,
        limit=3,
    )

    for learner, profile in LEARNERS.items():

        effective_mastery = calculate_effective_mastery(
            direct_mastery=profile["direct_mastery"],
            prerequisite_masteries=[
                profile["prerequisite_mastery"]
            ],
        )

        adaptation = build_adaptation(
            effective_mastery=effective_mastery,
            language_enabled=True,
            coverage_enabled=True,
        )

        prompt = build_prompt(
            query=QUERY,
            context_chunks=retrieved_chunks,
            language_level=adaptation["language_level"],
            coverage_level=adaptation["coverage_level"],
        )

        answer = generate_answer(prompt)

        print("\n" + "=" * 70)
        print(learner)
        print("=" * 70)
        print(f"Effective mastery: {effective_mastery:.4f}")
        print(f"Adaptation: {adaptation}")

        print("\nANSWER:\n")
        print(answer)
