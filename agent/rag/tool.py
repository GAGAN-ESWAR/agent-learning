from agent.rag.search import search

MIN_SCORE = 0.6   # same provisional cutoff as answer.py
TOP_K = 5


def search_papers(query):
    hits = search(query, k=TOP_K)
    if not hits or hits[0]["score"] < MIN_SCORE:
        best = hits[0]["score"] if hits else 0.0
        return {"found": False, "message": f"No relevant passages found (best score {best:.2f})."}

    sources = []
    for h in hits:
        if h["page_start"] == h["page_end"]:
            pages = str(h["page_start"])
        else:
            pages = f"{h['page_start']}-{h['page_end']}"
        sources.append({
            "paper": h["paper"],
            "pages": pages,
            "score": h["score"],
            "text": h["text"],
        })
    return {"found": True, "sources": sources}