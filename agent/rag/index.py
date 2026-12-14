import json
from pathlib import Path

import chromadb
from fastembed import TextEmbedding

ROOT = Path(__file__).parent.parent.parent
CHUNKS_FILE = ROOT / "data" / "processed" / "chunks.jsonl"
CHROMA_DIR = ROOT / "data" / "chroma"
MODEL_NAME = "BAAI/bge-small-en-v1.5"
COLLECTION = "papers"
BATCH = 128


def load_chunks():
    chunks = []
    with open(CHUNKS_FILE, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                chunks.append(json.loads(line))
    return chunks


def main():
    chunks = load_chunks()
    print(f"loading embedding model ({MODEL_NAME})...")
    model = TextEmbedding(MODEL_NAME)

    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    try:
        client.delete_collection(COLLECTION)
    except Exception:
        pass
    collection = client.create_collection(COLLECTION, metadata={"hnsw:space": "cosine"})

    for i in range(0, len(chunks), BATCH):
        batch = chunks[i:i + BATCH]
        vectors = [v.tolist() for v in model.embed([c["text"] for c in batch])]
        collection.add(
            ids=[c["chunk_id"] for c in batch],
            embeddings=vectors,
            documents=[c["text"] for c in batch],
            metadatas=[
                {
                    "paper": c["paper"],
                    "file": c["file"],
                    "page_start": c["page_start"],
                    "page_end": c["page_end"],
                }
                for c in batch
            ],
        )
        print(f"indexed {min(i + BATCH, len(chunks))}/{len(chunks)}")

    print(f"vector length: {len(vectors[0])}")
    print(f"chunks in store: {collection.count()}")


if __name__ == "__main__":
    main()