import json
import re
from pathlib import Path

import chromadb
from fastembed import TextEmbedding
from fastembed.rerank.cross_encoder import TextCrossEncoder
from rank_bm25 import BM25Okapi

from agent.rag.index import MODEL_NAME, COLLECTION
from agent.rag.rewrite import get_rewrites

ROOT = Path(__file__).parent.parent.parent
VARIANTS_DIR = ROOT / "data" / "variants"
RRF_K = 60
RERANK_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"

_model = None
_reranker = None
_variants = {}


def _get_model():
    global _model
    if _model is None:
        _model = TextEmbedding(MODEL_NAME)
    return _model


def _get_reranker():
    global _reranker
    if _reranker is None:
        _reranker = TextCrossEncoder(RERANK_MODEL)
    return _reranker


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


class Variant:
    def __init__(self, name):
        folder = VARIANTS_DIR / name
        self.chunks = []
        with open(folder / "chunks.jsonl", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    self.chunks.append(json.loads(line))
        client = chromadb.PersistentClient(path=str(folder / "chroma"))
        self.collection = client.get_collection(COLLECTION)
        self.bm25 = BM25Okapi([tokenize(c["text"]) for c in self.chunks])

    def vector(self, query, k=5):
        vec = next(iter(_get_model().embed([query]))).tolist()
        res = self.collection.query(query_embeddings=[vec], n_results=k)
        hits = []
        for i in range(len(res["ids"][0])):
            meta = res["metadatas"][0][i]
            hits.append({
                "chunk_id": res["ids"][0][i],
                "paper": meta["paper"],
                "page_start": meta["page_start"],
                "page_end": meta["page_end"],
                "score": round(1 - res["distances"][0][i], 3),
                "text": res["documents"][0][i],
            })
        return hits

    def keyword(self, query, k=5):
        scores = self.bm25.get_scores(tokenize(query))
        order = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
        hits = []
        for i in order:
            c = self.chunks[i]
            hits.append({
                "chunk_id": c["chunk_id"],
                "paper": c["paper"],
                "page_start": c["page_start"],
                "page_end": c["page_end"],
                "score": float(scores[i]),
                "text": c["text"],
            })
        return hits

    def _fuse(self, lists, k):
        fused = {}
        for hits in lists:
            for rank, h in enumerate(hits, start=1):
                entry = fused.setdefault(h["chunk_id"], {"hit": h, "score": 0.0})
                entry["score"] += 1 / (RRF_K + rank)
        ranked = sorted(fused.values(), key=lambda x: x["score"], reverse=True)[:k]
        results = []
        for r in ranked:
            h = dict(r["hit"])
            h["score"] = r["score"]
            results.append(h)
        return results

    def hybrid(self, query, k=5, pool=20):
        return self._fuse([self.vector(query, k=pool), self.keyword(query, k=pool)], k)

    def rewrite_search(self, query, k=5, pool=20):
        # the original question plus its rewrites; each gets a vector list and a BM25 list
        lists = []
        for q in [query] + get_rewrites(query):
            lists.append(self.vector(q, k=pool))
            lists.append(self.keyword(q, k=pool))
        return self._fuse(lists, k)

    def rerank(self, query, k=5, pool=20):
        candidates = self.hybrid(query, k=pool, pool=pool)
        scores = list(_get_reranker().rerank(query, [c["text"] for c in candidates]))
        order = sorted(range(len(candidates)), key=lambda i: scores[i], reverse=True)[:k]
        results = []
        for i in order:
            h = dict(candidates[i])
            h["score"] = float(scores[i])
            results.append(h)
        return results


def get_methods(name):
    if name not in _variants:
        _variants[name] = Variant(name)
    v = _variants[name]
    return {"vector": v.vector, "bm25": v.keyword, "hybrid": v.hybrid,
            "rerank": v.rerank, "rewrite": v.rewrite_search}