def language_level(effective_mastery: float) -> str:
    if effective_mastery < 0.4:
        return "foundational"

    if effective_mastery < 0.7:
        return "intermediate"

    return "advanced"


def coverage_level(effective_mastery: float) -> str:
    if effective_mastery < 0.4:
        return "high"

    if effective_mastery < 0.7:
        return "moderate"

    return "low"


def build_adaptation(
    effective_mastery: float,
    language_enabled: bool = True,
    coverage_enabled: bool = True,
) -> dict:
    adaptation = {
        "language_level": "standard",
        "coverage_level": "standard",
    }

    if language_enabled:
        adaptation["language_level"] = language_level(
            effective_mastery
        )

    if coverage_enabled:
        adaptation["coverage_level"] = coverage_level(
            effective_mastery
        )

    return adaptation
