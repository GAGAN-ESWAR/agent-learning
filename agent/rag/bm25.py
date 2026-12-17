import json
import re
import sys
from pathlib import Path

from rank_bm25 import BM25Okapi

CHUNKS_FILE = Path(__file__).parent.parent.parent / "data" / "processed" / "chunks.jsonl"

_chunks = None
_bm25 = None


def tokenize(text):
    # lowercase words and numbers only, so "Image-level," becomes "image", "level"
    return re.findall(r"[a-z0-9]+", text.lower())


def _load():
    global _chunks, _bm25
    if _bm25 is None:
        _chunks = []
        with open(CHUNKS_FILE, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    _chunks.append(json.loads(line))
        _bm25 = BM25Okapi([tokenize(c["text"]) for c in _chunks])


def search_bm25(query, k=5):
    _load()
    scores = _bm25.get_scores(tokenize(query))
    order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
    results = []
    for i in order:
        c = _chunks[i]
        results.append({
            "chunk_id": c["chunk_id"],
            "paper": c["paper"],
            "page_start": c["page_start"],
            "page_end": c["page_end"],
            "score": float(scores[i]),
            "text": c["text"],
        })
    return results


if __name__ == "__main__":
    q = " ".join(sys.argv[1:])
    for h in search_bm25(q):
        print(f"{h['score']:.2f}  {h['paper'][:50]}  pp.{h['page_start']}-{h['page_end']}")