from app import config


def estimate_tokens(text: str) -> int:
    # Rough heuristic: ~4 characters per token
    return max(1, len(text) // 4)


def compute_cost(model: str, prompt_text: str, answer_text: str) -> float:
    rate = config.COST_PER_1K.get(model, 0.0)
    total_tokens = estimate_tokens(prompt_text) + estimate_tokens(answer_text)
    return round((total_tokens / 1000.0) * rate, 6)