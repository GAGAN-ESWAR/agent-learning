import json
import re
from pathlib import Path

EVALS = Path(__file__).parent
ROOT = EVALS.parent
ROWS = [
    ("A baseline 384w / ov48", "w384_o48"),
    ("B chunk 192w", "w192_o48"),
    ("C chunk 768w", "w768_o48"),
    ("D overlap 0", "w384_o0"),
    ("E overlap 96", "w384_o96"),
]


def chunk_stats(variant):
    n, pages = 0, 0
    with open(ROOT / "data" / "variants" / variant / "chunks.jsonl", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                c = json.loads(line)
                n += 1
                pages += c["page_end"] - c["page_start"] + 1
    return n, pages / n


def read_results(variant):
    text = (EVALS / f"rag_results_{variant}_hybrid.md").read_text(encoding="utf-8")
    vals = {}
    for name in ["hit@1", "hit@3", "hit@5", "mrr@5"]:
        # the first match in the file is the chunk-level table
        vals[name] = float(re.search(rf"\| {re.escape(name)} \| ([0-9.]+) \|", text).group(1))
    for style in ["natural", "paraphrase"]:
        m = re.search(rf"\| {style} \| [0-9.]+ \| [0-9.]+ \| ([0-9.]+) \|", text)
        vals[style] = float(m.group(1))
    vals["ms"] = int(re.search(r"Avg retrieval latency: (\d+) ms", text).group(1))
    return vals


def main():
    print("| row | chunks | avg pages | hit@1 | hit@3 | hit@5 | MRR@5 | natural h@5 | paraphrase h@5 | ms |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for label, variant in ROWS:
        n, pages = chunk_stats(variant)
        v = read_results(variant)
        print(f"| {label} | {n} | {pages:.2f} | {v['hit@1']:.2f} | {v['hit@3']:.2f} | {v['hit@5']:.2f} | "
              f"{v['mrr@5']:.3f} | {v['natural']:.2f} | {v['paraphrase']:.2f} | {v['ms']} |")


if __name__ == "__main__":
    main()