from agent.rag.search import search as vector_search
from agent.rag.bm25 import search_bm25

RRF_K = 60


def search_hybrid(query, k=5, pool=20):
    # take a deeper list from each method, then fuse by rank
    lists = [vector_search(query, k=pool), search_bm25(query, k=pool)]

    fused = {}
    for hits in lists:
        for rank, h in enumerate(hits, start=1):
            cid = h["chunk_id"]
            if cid not in fused:
                fused[cid] = {"hit": h, "score": 0.0}
            fused[cid]["score"] += 1 / (RRF_K + rank)

    ranked = sorted(fused.values(), key=lambda x: x["score"], reverse=True)[:k]
    results = []
    for r in ranked:
        h = dict(r["hit"])
        h["score"] = r["score"]
        results.append(h)
    return results