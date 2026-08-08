import time
import ollama
from qdrant_client import QdrantClient
from app import config, router, cache, grounding, costs, metrics

client = QdrantClient(url=config.QDRANT_URL)


def embed(text: str):
    resp = ollama.embeddings(model=config.EMBED_MODEL, prompt=text)
    if isinstance(resp, dict):
        return resp["embedding"]
    return resp.embedding


def _retrieve(query_vec):
    result = client.query_points(
        collection_name=config.COLLECTION,
        query=query_vec,
        limit=config.TOP_K,
    )
    return [
        {"text": p.payload["text"], "source": p.payload["source"], "score": p.score}
        for p in result.points
    ]


def _generate(model, question, chunks):
    context = "\n\n".join(f"[{i+1}] {c['text']}" for i, c in enumerate(chunks))
    prompt = (
        "You are a helpful assistant. Answer the question using ONLY the context below. "
        "If the answer is not in the context, say you don't know. "
        "Cite the sources you used with their bracket numbers.\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {question}\n\nAnswer:"
    )
    resp = ollama.chat(model=model, messages=[{"role": "user", "content": prompt}])
    content = resp["message"]["content"] if isinstance(resp, dict) else resp.message.content
    return content, prompt


def answer(question: str, model: str = None):
    start = time.time()
    query_vec = embed(question)

    # 1. Semantic cache check
    cached = cache.lookup(query_vec)
    if cached:
        print("[cache] HIT")
        metrics.CACHE_HITS.inc()
        metrics.QUERIES_TOTAL.labels(tier="cache").inc()
        metrics.REQUEST_COST.observe(0.0)
        metrics.REQUEST_LATENCY.observe(time.time() - start)
        return {
            "answer": cached["answer"],
            "tier": "cache",
            "model": "none",
            "routing_reason": f"cache hit (similarity {cached['similarity']})",
            "groundedness": None,
            "cost_usd": 0.0,
            "sources": [],
            "cached": True,
        }
    print("[cache] MISS - answering fresh")
    metrics.CACHE_MISSES.inc()

    # 2. Route
    if model:
        decision = {"tier": "forced", "model": model, "reason": "explicitly requested"}
    else:
        decision = router.route(question)
    model = decision["model"]

    # 3. Retrieve + generate
    chunks = _retrieve(query_vec)
    content, prompt = _generate(model, question, chunks)

    # 4. Groundedness
    context = "\n\n".join(c["text"] for c in chunks)
    grounded = grounding.score_groundedness(content, context)
    print(f"[grounding] score = {grounded}")

    # 5. Cost
    cost = costs.compute_cost(model, prompt, content)

    # 6. Cache store
    cache.store(question, query_vec, content)

    # 7. Record metrics
    metrics.QUERIES_TOTAL.labels(tier=decision["tier"]).inc()
    metrics.REQUEST_COST.observe(cost)
    if grounded is not None:
        metrics.GROUNDEDNESS.observe(grounded)
        metrics.LAST_GROUNDEDNESS.set(grounded)
    metrics.REQUEST_LATENCY.observe(time.time() - start)

    return {
        "answer": content,
        "tier": decision["tier"],
        "model": model,
        "routing_reason": decision["reason"],
        "groundedness": grounded,
        "cost_usd": cost,
        "sources": [{"source": c["source"], "score": round(c["score"], 3)} for c in chunks],
        "cached": False,
    }


def answer_baseline(question: str):
    query_vec = embed(question)
    chunks = _retrieve(query_vec)
    content, prompt = _generate(config.LARGE_MODEL, question, chunks)
    cost = costs.compute_cost(config.LARGE_MODEL, prompt, content)
    return {
        "answer": content,
        "tier": "baseline",
        "model": config.LARGE_MODEL,
        "cost_usd": cost,
        "cached": False,
    }