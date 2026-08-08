from prometheus_client import Counter, Histogram, Gauge

# Total queries, labeled by which tier handled them (small/large/cache)
QUERIES_TOTAL = Counter(
    "rag_queries_total", "Total queries processed", ["tier"]
)

# Cache hits and misses
CACHE_HITS = Counter("rag_cache_hits_total", "Total cache hits")
CACHE_MISSES = Counter("rag_cache_misses_total", "Total cache misses")

# Cost per request (USD) - histogram lets us see distribution and sum
REQUEST_COST = Histogram(
    "rag_request_cost_usd",
    "Simulated cost per request in USD",
    buckets=[0.0, 0.00005, 0.0001, 0.0005, 0.001, 0.005, 0.01],
)

# Groundedness score distribution (0.0 - 1.0)
GROUNDEDNESS = Histogram(
    "rag_groundedness_score",
    "Groundedness score of answers",
    buckets=[0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
)

# Request latency in seconds
REQUEST_LATENCY = Histogram(
    "rag_request_latency_seconds",
    "End-to-end request latency",
    buckets=[0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
)

# Last groundedness score (gauge - a single current value)
LAST_GROUNDEDNESS = Gauge(
    "rag_last_groundedness", "Most recent groundedness score"
)