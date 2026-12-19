import sys
import time

from agent.rag.rewrite import rewrite_record, load_cache, PROMPT_VERSION
from evals.run_rag_eval import load_cases

DELAY = 5  # seconds between API calls


def main():
    cache = load_cache()
    cases = load_cases()
    for case in cases:
        q = case["question"]
        was_cached = (q, PROMPT_VERSION) in cache
        try:
            r = rewrite_record(q)
        except Exception as e:
            print(f"\nStopped at id {case['id']}: {e}")
            print("Progress is saved. Run the same command again to resume.")
            sys.exit(1)
        print(f"{case['id']:>3} Q: {q}")
        for s in r["queries"]:
            print(f"      -> {s}")
        if not was_cached:
            time.sleep(DELAY)

    recs = [cache[(c["question"], PROMPT_VERSION)] for c in cases]
    n = len(recs)
    print(f"\n{n} rewrites. Avg {sum(r['seconds'] for r in recs) / n:.2f} s, "
          f"avg input {sum(r['input_tokens'] for r in recs) / n:.0f} tokens, "
          f"avg output {sum(r['output_tokens'] for r in recs) / n:.0f} tokens, "
          f"avg cost ${sum(r['cost'] for r in recs) / n:.5f}, "
          f"total ${sum(r['cost'] for r in recs):.4f}")


if __name__ == "__main__":
    main()