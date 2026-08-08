import os
from dotenv import load_dotenv

load_dotenv()

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
SMALL_MODEL = os.getenv("SMALL_MODEL", "llama3.2")
LARGE_MODEL = os.getenv("LARGE_MODEL", "llama3.1:8b")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")

QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
COLLECTION = "documents"


REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")
CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
TOP_K = 4
# Simulated cost per 1000 tokens (USD), based on typical market rates
COST_PER_1K = {
    "llama3.2": 0.0002,      # small/cheap tier
    "llama3.1:8b": 0.0010,   # large/expensive tier
    "none": 0.0,             # cache hit - free
}
