from app import config

# Signals that a question needs real reasoning -> send to the expensive model.
COMPLEX_SIGNALS = [
    "why", "how does", "explain", "compare", "difference", "differences",
    "pros and cons", "trade-off", "tradeoff", "summarize", "summarise",
    "what if", "should i", "recommend", "analyze", "analyse", "evaluate",
    "implications", "reason", "versus", " vs ",
]


def route(question: str):
    q = question.lower().strip()
    word_count = len(q.split())

    complex_hit = next((s for s in COMPLEX_SIGNALS if s in q), None)

    if complex_hit:
        return {
            "tier": "large",
            "model": config.LARGE_MODEL,
            "reason": f"matched complex signal '{complex_hit.strip()}'",
        }
    if word_count > 25:
        return {
            "tier": "large",
            "model": config.LARGE_MODEL,
            "reason": f"long query ({word_count} words)",
        }
    return {
        "tier": "small",
        "model": config.SMALL_MODEL,
        "reason": "simple factual lookup",
    }