import sys

from agent.rag.search import search
from evals.run_rag_eval import load_cases, first_rank, is_right_chunk, is_right_paper

K = 5


def main():
    ids = [int(a) for a in sys.argv[1:]]
    cases = [c for c in load_cases() if c.get("answerable", True)]

    for c in cases:
        hits = search(c["question"], k=K)
        rank = first_rank(hits, lambda h: is_right_chunk(h, c))

        # with no ids given, show only the questions with no right chunk in the top 5
        if ids:
            if c["id"] not in ids:
                continue
        elif rank is not None:
            continue

        print("=" * 78)
        print(f"id {c['id']} ({c['style']})  chunk rank: {rank}")
        print(f"Q: {c['question']}")
        print(f"TRUE: {c['true_paper']}  pages {c['true_pages']}\n")

        for i, h in enumerate(hits[:3], start=1):
            paper_ok = "PAPER OK" if is_right_paper(h, c) else "wrong paper"
            chunk_ok = "CHUNK OK" if is_right_chunk(h, c) else ""
            print(f"  #{i} score {h['score']:.3f}  {paper_ok} {chunk_ok}")
            print(f"     {h['paper'][:60]}  pages {h['page_start']}-{h['page_end']}")
            print(f"     {h['text'][:200].replace(chr(10), ' ')}...\n")


if __name__ == "__main__":
    main()