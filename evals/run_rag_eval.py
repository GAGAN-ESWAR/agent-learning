import json
import sys
import time
from pathlib import Path

from agent.rag.search import search as vector_search
from agent.rag.bm25 import search_bm25
from agent.rag.hybrid import search_hybrid
from agent.rag.variant_search import get_methods

METHODS = {"vector": vector_search, "bm25": search_bm25, "hybrid": search_hybrid}

CASES_FILE = Path(__file__).parent / "rag_cases.jsonl"
RESULTS_FILE = Path(__file__).parent / "rag_results.md"
K = 5
MIN_SCORE = 0.6


def load_cases():
    cases = []
    with open(CASES_FILE, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                cases.append(json.loads(line))
    return cases


def is_right_paper(hit, case):
    return case["true_paper"].lower() in hit["paper"].lower()


def is_right_chunk(hit, case):
    # right paper AND the chunk's page range contains a true page
    if not is_right_paper(hit, case):
        return False
    for p in case["true_pages"]:
        if hit["page_start"] <= p <= hit["page_end"]:
            return True
    return False


def first_rank(hits, test):
    # rank starts at 1; None if no hit passes the test
    for i, hit in enumerate(hits, start=1):
        if test(hit):
            return i
    return None


def hit_rate(ranks, k):
    good = sum(1 for r in ranks if r is not None and r <= k)
    return good / len(ranks)


def mrr(ranks, k):
    total = 0.0
    for r in ranks:
        if r is not None and r <= k:
            total += 1 / r
    return total / len(ranks)


def summarize(ranks):
    return {
        "hit@1": hit_rate(ranks, 1),
        "hit@3": hit_rate(ranks, 3),
        "hit@5": hit_rate(ranks, 5),
        "mrr@5": mrr(ranks, 5),
    }


def main():
    method = "vector"
    if "--method" in sys.argv:
        method = sys.argv[sys.argv.index("--method") + 1]
    variant = None
    if "--variant" in sys.argv:
        variant = sys.argv[sys.argv.index("--variant") + 1]

    methods = get_methods(variant) if variant else METHODS
    search = methods[method]
    tag = f"{variant}_{method}" if variant else method
    if method == "vector" and not variant:
        out_file = RESULTS_FILE
    else:
        out_file = RESULTS_FILE.with_name(f"rag_results_{tag}.md")
    print(f"Method: {method}  Variant: {variant or 'default'}\n")

    cases = load_cases()
    answerable = [c for c in cases if c.get("answerable", True)]
    unanswerable = [c for c in cases if not c.get("answerable", True)]

    search("warm up", k=K)  # load models before timing
    chunk_ranks, paper_ranks, styles, times = [], [], [], []
    print(f"{'id':>3} {'style':<10} {'chunk rank':<11} {'paper rank':<11} question")
    for c in answerable:
        t0 = time.perf_counter()
        hits = search(c["question"], k=K)
        times.append((time.perf_counter() - t0) * 1000)
        cr = first_rank(hits, lambda h: is_right_chunk(h, c))
        pr = first_rank(hits, lambda h: is_right_paper(h, c))
        chunk_ranks.append(cr)
        paper_ranks.append(pr)
        styles.append(c["style"])
        print(f"{c['id']:>3} {c['style']:<10} {str(cr):<11} {str(pr):<11} {c['question'][:60]}")
    avg_ms = sum(times) / len(times)

    chunk = summarize(chunk_ranks)
    paper = summarize(paper_ranks)

    by_style = {}
    for s in sorted(set(styles)):
        r = [chunk_ranks[i] for i in range(len(styles)) if styles[i] == s]
        by_style[s] = summarize(r)

    top_scores = []
    if method == "vector":
        # the 0.6 gate only makes sense for cosine scores
        print("\n--- Unanswerable ---")
        for c in unanswerable:
            top = search(c["question"], k=1)[0]
            top_scores.append(top["score"])
            gate = "blocked" if top["score"] < MIN_SCORE else "LEAKS THROUGH"
            print(f"{c['id']:>3} top score {top['score']:.3f}  {gate}  {c['question'][:55]}")
    else:
        unanswerable = []

    print(f"\nChunk-level (true paper + true page), n={len(answerable)}")
    for name, v in chunk.items():
        print(f"  {name}: {v:.3f}")
    print("Paper-level (true paper only)")
    for name, v in paper.items():
        print(f"  {name}: {v:.3f}")
    for s, v in by_style.items():
        print(f"{s}: hit@5 {v['hit@5']:.3f}  mrr@5 {v['mrr@5']:.3f}")
    print(f"Avg retrieval latency: {avg_ms:.0f} ms")

    if "--save" in sys.argv:
        write_results(answerable, chunk, paper, by_style, unanswerable, top_scores,
                      chunk_ranks, paper_ranks, out_file, tag, avg_ms)
        print(f"\nSaved to {out_file}")


def write_results(answerable, chunk, paper, by_style, unanswerable, top_scores,
                  chunk_ranks, paper_ranks, out_file, method, avg_ms):
    lines = []
    lines.append("# RAG retrieval results\n")
    lines.append(f"Method: **{method}**. Eval set: `rag_cases.jsonl`, {len(answerable)} answerable questions. "
                 f"Top-{K} retrieval. Avg retrieval latency: {avg_ms:.0f} ms.\n")
    lines.append("## Chunk-level (true paper AND true page inside the chunk's page range)\n")
    lines.append("| metric | value |\n|---|---|")
    for name, v in chunk.items():
        lines.append(f"| {name} | {v:.3f} |")
    lines.append("\n## Paper-level (true paper anywhere in top-k)\n")
    lines.append("| metric | value |\n|---|---|")
    for name, v in paper.items():
        lines.append(f"| {name} | {v:.3f} |")
    lines.append("\n## By question style (chunk-level)\n")
    lines.append("| style | hit@1 | hit@3 | hit@5 | mrr@5 |\n|---|---|---|---|---|")
    for s, v in by_style.items():
        lines.append(f"| {s} | {v['hit@1']:.3f} | {v['hit@3']:.3f} | {v['hit@5']:.3f} | {v['mrr@5']:.3f} |")
    if unanswerable:
        lines.append("\n## Unanswerable questions (top score vs gate 0.6)\n")
        lines.append("| id | top score | result |\n|---|---|---|")
        for c, s in zip(unanswerable, top_scores):
            lines.append(f"| {c['id']} | {s:.3f} | {'blocked' if s < MIN_SCORE else 'leaks through'} |")
    lines.append("\n## Per-question ranks\n")
    lines.append("| id | style | chunk rank | paper rank |\n|---|---|---|---|")
    for c, cr, pr in zip(answerable, chunk_ranks, paper_ranks):
        lines.append(f"| {c['id']} | {c['style']} | {cr} | {pr} |")
    out_file.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()