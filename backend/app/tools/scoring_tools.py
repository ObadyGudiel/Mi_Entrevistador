def calculate_answer_score(answer: str) -> int:
    # Regla inicial de ejemplo. Luego se puede reemplazar por LLM structured output.
    if len(answer.strip()) > 150:
        return 85
    return 60


def calculate_final_score(scores: list[int]) -> int:
    if not scores:
        return 0
    return round(sum(scores) / len(scores))
