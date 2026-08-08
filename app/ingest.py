import ollama
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from pathlib import Path
from app import config

client = QdrantClient(url=config.QDRANT_URL)


def chunk_text(text: str, size: int, overlap: int):
    chunks = []
    start = 0
    while start < len(text):
        end = start + size
        chunks.append(text[start:end])
        start += size - overlap
    return [c.strip() for c in chunks if c.strip()]


def embed(text: str):
    resp = ollama.embeddings(model=config.EMBED_MODEL, prompt=text)
    return resp["embedding"]


def main():
    data_dir = Path("data")
    files = list(data_dir.glob("*.md")) + list(data_dir.glob("*.txt"))
    if not files:
        print("No .md or .txt files found in data/. Add a document and rerun.")
        return

    all_chunks = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        chunks = chunk_text(text, config.CHUNK_SIZE, config.CHUNK_OVERLAP)
        for c in chunks:
            all_chunks.append({"text": c, "source": f.name})
    print(f"Loaded {len(files)} file(s), produced {len(all_chunks)} chunks.")

    dim = len(embed("dimension probe"))
    client.recreate_collection(
        collection_name=config.COLLECTION,
        vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
    )

    points = []
    for i, ch in enumerate(all_chunks):
        vec = embed(ch["text"])
        points.append(PointStruct(id=i, vector=vec, payload=ch))
        print(f"  embedded chunk {i + 1}/{len(all_chunks)}")

    client.upsert(collection_name=config.COLLECTION, points=points)
    count = client.count(collection_name=config.COLLECTION).count
    print(f"Done. Qdrant collection '{config.COLLECTION}' now holds {count} vectors.")


if __name__ == "__main__":
    main()