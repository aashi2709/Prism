LEARN_RATE = 0.2
SLIP = 0.1
GUESS = 0.2


def update_mastery(
    mastery: float,
    correct: bool,
    learn_rate: float = LEARN_RATE,
    slip: float = SLIP,
    guess: float = GUESS,
) -> float:

    if correct:
        p_correct = mastery * (1 - slip) + (1 - mastery) * guess

        if p_correct == 0:
            posterior = mastery
        else:
            posterior = (
                mastery * (1 - slip)
            ) / p_correct

        updated_mastery = posterior + (1 - posterior) * learn_rate

    else:
        p_incorrect = (
            mastery * slip
            + (1 - mastery) * (1 - guess)
        )

        if p_incorrect == 0:
            posterior = mastery
        else:
            posterior = (
                mastery * slip
            ) / p_incorrect

        updated_mastery = posterior

    return max(0.0, min(1.0, updated_mastery))