import sys

import chromadb
from fastembed import TextEmbedding

from agent.rag.index import CHROMA_DIR, COLLECTION, MODEL_NAME

_model = None
_collection = None


def _load():
    global _model, _collection
    if _model is None:
        _model = TextEmbedding(MODEL_NAME)
        client = chromadb.PersistentClient(path=str(CHROMA_DIR))
        _collection = client.get_collection(COLLECTION)
    return _model, _collection


def search(query, k=5):
    model, collection = _load()
    vector = next(iter(model.embed([query]))).tolist()
    res = collection.query(query_embeddings=[vector], n_results=k)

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


def main():
    query = " ".join(sys.argv[1:]) or input("Question: ")
    for rank, h in enumerate(search(query), start=1):
        if h["page_start"] == h["page_end"]:
            pages = str(h["page_start"])
        else:
            pages = f"{h['page_start']}-{h['page_end']}"
        print(f"\n[{rank}] score {h['score']}  {h['paper']}  (p. {pages})  id={h['chunk_id']}")
        print("    " + h["text"][:300].replace("\n", " ") + "...")


if __name__ == "__main__":
    main()