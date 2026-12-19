import numpy as np
from fastembed import TextEmbedding

from agent.memory.store import add_fact
from agent.rag.index import MODEL_NAME

_model = None


def _get_model():
    global _model
    if _model is None:
        _model = TextEmbedding(MODEL_NAME)
    return _model


def embed(text):
    vec = next(iter(_get_model().embed([text])))
    return np.asarray(vec, dtype=np.float32)


def remember(conn, text, session_id=None):
    # saves the fact and its embedding; returns False if we already had it
    text = text.strip()
    is_new = add_fact(conn, text, session_id)
    if is_new:
        row = conn.execute("SELECT id FROM facts WHERE text = ?", (text,)).fetchone()
        conn.execute(
            "UPDATE facts SET embedding = ? WHERE id = ?",
            (embed(text).tobytes(), row["id"]),
        )
        conn.commit()
    return is_new


def recall(conn, query, k=2, min_score=0.55):
    # returns the k facts most similar to the query, best first
    rows = conn.execute(
        "SELECT id, text, embedding FROM facts WHERE embedding IS NOT NULL"
    ).fetchall()
    if not rows:
        return []
    matrix = np.stack([np.frombuffer(r["embedding"], dtype=np.float32) for r in rows])
    q = embed(query)
    # cosine similarity = dot product divided by the two lengths
    scores = matrix @ q / (np.linalg.norm(matrix, axis=1) * np.linalg.norm(q))
    order = np.argsort(-scores)[:k]
    return [
        {"id": rows[i]["id"], "text": rows[i]["text"], "score": round(float(scores[i]), 3)}
        for i in order
        if scores[i] >= min_score
    ]