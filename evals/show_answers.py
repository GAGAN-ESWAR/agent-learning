import json
import sys
from pathlib import Path

EVALS = Path(__file__).parent
name = sys.argv[1]
ids = [int(a) for a in sys.argv[2:]]

truth = {}
with open(EVALS / "rag_cases.jsonl", encoding="utf-8") as f:
    for line in f:
        if line.strip():
            c = json.loads(line)
            truth[c["id"]] = c

with open(EVALS / f"answers_{name}.jsonl", encoding="utf-8") as f:
    for line in f:
        if not line.strip():
            continue
        r = json.loads(line)
        if r["id"] in ids:
            c = truth[r["id"]]
            print("=" * 70)
            print(f"id {r['id']}  correct={r['correct']}  answered={r['answered']}  cited_ok={r['cited_ok']}")
            print("Q:", r["question"])
            print("TRUE:", c.get("true_paper"), c.get("true_pages"))
            print("A:", r["answer"])