import json
import re
import shutil
import sys
import time
from pathlib import Path

import chromadb
from fastembed import TextEmbedding

ROOT = Path(__file__).parent.parent
PAGES_FILE = ROOT / "data" / "processed" / "pages.jsonl"
VARIANTS_DIR = ROOT / "data" / "variants"
MODEL_NAME = "BAAI/bge-small-en-v1.5"
BATCH = 128
MIN_TAIL = 60  # skip a final window shorter than this


def load_pages():
    pages = []
    with open(PAGES_FILE, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                pages.append(json.loads(line))
    return pages


def make_chunks(pages, size, overlap):
    # collect (word, page) pairs per paper, in file order
    papers = {}
    for p in pages:
        d = papers.setdefault(p["file"], {"paper": p["paper"], "words": []})
        for w in p["text"].split():
            d["words"].append((w, p["page"]))

    chunks = []
    step = size - overlap
    for file, d in papers.items():
        words = d["words"]
        stem = re.sub(r"[^A-Za-z0-9]+", "_", Path(file).stem)[:40]
        n = 0
        for start in range(0, len(words), step):
            window = words[start:start + size]
            if len(window) < MIN_TAIL and n > 0:
                break
            chunks.append({
                "chunk_id": f"{stem}_{n}",
                "paper": d["paper"],
                "file": file,
                "page_start": window[0][1],
                "page_end": window[-1][1],
                "text": " ".join(w for w, _ in window),
            })
            n += 1
            if start + size >= len(words):
                break
    return chunks


def main():
    size = int(sys.argv[1])
    overlap = int(sys.argv[2])
    name = f"w{size}_o{overlap}"
    out_dir = VARIANTS_DIR / name
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True)

    chunks = make_chunks(load_pages(), size, overlap)
    with open(out_dir / "chunks.jsonl", "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")

    avg_words = sum(len(c["text"].split()) for c in chunks) / len(chunks)
    avg_pages = sum(c["page_end"] - c["page_start"] + 1 for c in chunks) / len(chunks)
    print(f"{name}: {len(chunks)} chunks, avg {avg_words:.0f} words, avg {avg_pages:.2f} pages per chunk")

    model = TextEmbedding(MODEL_NAME)
    client = chromadb.PersistentClient(path=str(out_dir / "chroma"))
    col = client.get_or_create_collection("papers", metadata={"hnsw:space": "cosine"})

    t0 = time.time()
    for i in range(0, len(chunks), BATCH):
        batch = chunks[i:i + BATCH]
        vecs = [v.tolist() for v in model.embed([c["text"] for c in batch])]
        col.add(
            ids=[c["chunk_id"] for c in batch],
            embeddings=vecs,
            documents=[c["text"] for c in batch],
            metadatas=[{"paper": c["paper"], "page_start": c["page_start"],
                        "page_end": c["page_end"]} for c in batch],
        )
    print(f"embedded and stored in {time.time() - t0:.0f}s -> {out_dir}")


if __name__ == "__main__":
    main()