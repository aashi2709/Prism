def calculate_effective_mastery(
    direct_mastery: float,
    prerequisite_masteries: list[float],
    discount: float = 0.5,
) -> float:
    """
    Calculate effective mastery using prerequisite mastery.

    Direct mastery remains unchanged.
    Prerequisites only discount the effective value.
    """

    if not prerequisite_masteries:
        return direct_mastery

    prerequisite_factor = sum(prerequisite_masteries) / len(
        prerequisite_masteries
    )

    effective_mastery = direct_mastery * (
        (1 - discount) + discount * prerequisite_factor
    )

    return max(0.0, min(1.0, effective_mastery))
