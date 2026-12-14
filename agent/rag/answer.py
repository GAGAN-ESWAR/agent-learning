import sys

from google import genai
from google.genai import types

from agent.cost import compute_cost
from agent.rag.search import search
from agent.registry import DEFAULT_MODEL

client = genai.Client()
MIN_SCORE = 0.6   # provisional; tune with the retrieval evals
TOP_K = 5

SYSTEM = (
    "You answer questions about industrial anomaly detection papers. "
    "Use ONLY the numbered sources provided in the message. "
    "Rules: "
    "1) Every claim must be followed by a citation like [Paper title, p. 7]. "
    "2) Never use outside knowledge, even if you know the answer. "
    "3) Answer only if a source states the answer explicitly. A bare "
        "reference number such as [23] does not answer a question. If the "
        "sources do not state the answer, reply exactly: "
        "'Not found in the provided papers.' "
    "4) Keep the answer short and factual."
)


def format_sources(hits):
    blocks = []
    for i, h in enumerate(hits, start=1):
        if h["page_start"] == h["page_end"]:
            pages = str(h["page_start"])
        else:
            pages = f"{h['page_start']}-{h['page_end']}"
        blocks.append(f"[{i}] {h['paper']} (p. {pages})\n{h['text']}")
    return "\n\n".join(blocks)


def answer(question):
    hits = search(question, k=TOP_K)
    if not hits or hits[0]["score"] < MIN_SCORE:
        top = hits[0]["score"] if hits else 0.0
        return {
            "answer": "Not found in the provided papers.",
            "top_score": top,
            "sources": [],
            "cost": 0.0,
        }

    prompt = f"Sources:\n{format_sources(hits)}\n\nQuestion: {question}"
    response = client.models.generate_content(
        model=DEFAULT_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(system_instruction=SYSTEM),
    )
    return {
        "answer": response.text,
        "top_score": hits[0]["score"],
        "sources": [(h["paper"], h["page_start"], h["page_end"]) for h in hits],
        "cost": compute_cost(DEFAULT_MODEL, response.usage_metadata),
    }


if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or input("Question: ")
    result = answer(question)
    print(result["answer"])
    print(f"\n[top score {result['top_score']:.3f}, cost ${result['cost']:.6f}]")