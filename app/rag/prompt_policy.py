def build_generation_instructions(
    language_level: str,
    coverage_level: str,
) -> list[str]:
    instructions = []

    if language_level == "foundational":
        instructions.append(
            "Use simple language and explain unfamiliar terms."
        )
        instructions.append(
            "Explain the reasoning step by step."
        )

    elif language_level == "intermediate":
        instructions.append(
            "Use clear instructional language with moderate detail."
        )

    elif language_level == "advanced":
        instructions.append(
            "Use concise academic language and focus on deeper reasoning."
        )

    if coverage_level == "high":
        instructions.append(
            "Cover the concept thoroughly, including definitions, "
            "steps, reasoning, and relevant examples from the provided NCERT context."
        )

    elif coverage_level == "moderate":
        instructions.append(
            "Cover the main idea, key steps, and one relevant example."
        )

    elif coverage_level == "low":
        instructions.append(
            "Focus on the essential result and reasoning without unnecessary repetition."
        )

    return instructions


def build_prompt(
    query: str,
    context_chunks: list[dict],
    language_level: str,
    coverage_level: str,
) -> str:
    instructions = build_generation_instructions(
        language_level=language_level,
        coverage_level=coverage_level,
    )

    context = "\n\n".join(
        chunk["text"]
        for chunk in context_chunks
    )

    instruction_text = "\n".join(
        f"- {instruction}"
        for instruction in instructions
    )

    return f"""You are an NCERT-based Class 10 learning assistant.

Answer the student's question using only the provided NCERT context.

Student question:
{query}

Generation instructions:
{instruction_text}

NCERT context:
{context}
"""
