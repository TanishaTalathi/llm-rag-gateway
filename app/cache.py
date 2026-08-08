import json
import math
import redis
from app import config

r = redis.Redis.from_url(config.REDIS_URL, decode_responses=True)

CACHE_PREFIX = "qcache:"
SIMILARITY_THRESHOLD = 0.95


def _cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)


def lookup(query_vec):
    """Return a cached answer dict if a near-identical question exists, else None."""
    best = None
    best_sim = 0.0
    for key in r.scan_iter(match=CACHE_PREFIX + "*"):
        raw = r.get(key)
        if not raw:
            continue
        entry = json.loads(raw)
        sim = _cosine(query_vec, entry["vector"])
        if sim > best_sim:
            best_sim = sim
            best = entry
    if best and best_sim >= SIMILARITY_THRESHOLD:
        return {"answer": best["answer"], "similarity": round(best_sim, 3)}
    return None


def store(question, query_vec, answer):
    key = CACHE_PREFIX + str(abs(hash(question)))
    entry = {"question": question, "vector": query_vec, "answer": answer}
    r.set(key, json.dumps(entry))