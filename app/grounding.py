import ollama
from app import config


def score_groundedness(answer: str, context: str):
    """Ask the small model to judge if the answer is supported by the context.
    Returns a float 0.0-1.0."""
    prompt = (
        "You are a strict evaluator. Given CONTEXT and an ANSWER, rate how well the "
        "answer is supported by the context on a scale from 0 to 100, where 100 means "
        "fully supported and 0 means not supported at all. "
        "Reply with ONLY a number, nothing else.\n\n"
        f"CONTEXT:\n{context}\n\n"
        f"ANSWER:\n{answer}\n\n"
        "Score (0-100):"
    )
    try:
        resp = ollama.chat(
            model=config.SMALL_MODEL,
            messages=[{"role": "user", "content": prompt}],
        )
        content = resp["message"]["content"] if isinstance(resp, dict) else resp.message.content
        digits = "".join(ch for ch in content if ch.isdigit())
        if not digits:
            return None
        val = int(digits[:3])
        val = max(0, min(100, val))
        return round(val / 100.0, 3)
    except Exception as e:
        print(f"[grounding] error: {e}")
        return None