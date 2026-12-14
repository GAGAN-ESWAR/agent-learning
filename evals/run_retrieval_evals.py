import datetime
import json
import sys
from pathlib import Path

from agent.rag.search import search

CASES_FILE = Path(__file__).parent / "retrieval_cases.jsonl"
BASELINE_FILE = Path(__file__).parent / "retrieval_baseline.json"
K = 5


def load_cases():
    cases = []
    with open(CASES_FILE, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                cases.append(json.loads(line))
    return cases


def paper_matches(hit, expected_papers):
    title = hit["paper"].lower()
    return any(p.lower() in title for p in expected_papers)


def answer_matches(hit, terms):
    if not terms:
        return True
    text = hit["text"].lower()
    return any(t.lower() in text for t in terms)


def first_rank(hits, case, require_terms):
    for rank, h in enumerate(hits, start=1):
        if not paper_matches(h, case["expected_papers"]):
            continue
        if require_terms and not answer_matches(h, case.get("must_contain_any", [])):
            continue
        return rank
    return None


def show(rank):
    return str(rank) if rank else "-"


def main():
    save_baseline = "--baseline" in sys.argv
    cases = load_cases()
    results = []

    for case in cases:
        hits = search(case["question"], k=K)
        top_score = hits[0]["score"] if hits else 0.0

        if case.get("out_of_corpus"):
            print(f"#{case['id']:<3} OUT-OF-CORPUS  top score {top_score:.3f}  {case['question'][:60]}")
            results.append({"id": case["id"], "out_of_corpus": True, "top_score": top_score})
            continue

        paper_rank = first_rank(hits, case, require_terms=False)
        answer_rank = first_rank(hits, case, require_terms=True)
        print(
            f"#{case['id']:<3} paper@{show(paper_rank):<2} answer@{show(answer_rank):<2} "
            f"top {top_score:.3f}  {case['question'][:60]}"
        )
        results.append({
            "id": case["id"],
            "paper_rank": paper_rank,
            "answer_rank": answer_rank,
            "top_score": top_score,
        })

    scored = [r for r in results if not r.get("out_of_corpus")]
    n = len(scored)

    def rate(key, k):
        return sum(1 for r in scored if r[key] is not None and r[key] <= k) / n

    summary = {
        "paper_recall@5": round(rate("paper_rank", 5), 3),
        "answer_recall@1": round(rate("answer_rank", 1), 3),
        "answer_recall@3": round(rate("answer_rank", 3), 3),
        "answer_recall@5": round(rate("answer_rank", 5), 3),
    }
    off = [r["top_score"] for r in results if r.get("out_of_corpus")]
    in_scores = [r["top_score"] for r in scored]

    print("=" * 50)
    print(f"Questions scored: {n}")
    for k, v in summary.items():
        print(f"{k:<18} {v:.0%}")
    if off:
        print(f"Out-of-corpus top score: {max(off):.3f}   (weakest in-corpus top score: {min(in_scores):.3f})")

    if save_baseline:
        BASELINE_FILE.write_text(json.dumps({
            "date": datetime.datetime.now().isoformat(timespec="seconds"),
            "setup": "bge-small-en-v1.5, 384-word chunks, 48 overlap, top 5",
            "summary": summary,
            "cases": results,
        }, indent=2), encoding="utf-8")
        print(f"\nBaseline saved to {BASELINE_FILE}")


if __name__ == "__main__":
    main()