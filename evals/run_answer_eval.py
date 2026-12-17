import json
import re
import sys
import time
from pathlib import Path

from google import genai
from google.genai import types

from agent.cost import compute_cost
from agent.rag.answer import SYSTEM, format_sources
from agent.rag.variant_search import get_methods
from agent.registry import DEFAULT_MODEL
from evals.run_rag_eval import load_cases, is_right_chunk

EVALS = Path(__file__).parent
DELAY = 5  # seconds between model calls (free tier allows about 15 per minute)
NOT_FOUND = "not found in the provided papers"

# name: (variant, retrieval method, number of chunks sent to the model)
CONFIGS = {
    "A": ("w384_o48", "hybrid", 5),
    "F5": ("w384_o48", "rerank", 5),
    "F3": ("w384_o48", "rerank", 3),
}

client = genai.Client()


def parse_pages(text):
    # "4", "4-5", "4, 6" -> {4}, {4, 5}, {4, 6}
    pages = set()
    for part in re.split(r"[,;]", text):
        m = re.match(r"\s*(\d+)(?:\s*[-\u2013]\s*(\d+))?", part)
        if m:
            a = int(m.group(1))
            b = int(m.group(2) or a)
            if b - a <= 3:  # ignore absurdly wide ranges
                pages.update(range(a, b + 1))
    return pages


def resolve_citations(text, hits):
    # each citation becomes {"paper": lowercase text, "pages": set or None, "hit": chunk or None, "style": ...}
    cites = []
    for inside in re.findall(r"\[([^\]]*)\]", text):
        m = re.match(r"^\s*(\d+)\s*,\s*pp?\.\s*(.*)$", inside)          # [3, p. 1]
        if m and 1 <= int(m.group(1)) <= len(hits):
            h = hits[int(m.group(1)) - 1]
            cites.append({"paper": h["paper"].lower(), "pages": parse_pages(m.group(2)),
                          "hit": h, "style": "number"})
            continue
        if re.fullmatch(r"[\d,\s]+", inside):                           # [2, 4]
            for n in re.findall(r"\d+", inside):
                if 1 <= int(n) <= len(hits):
                    h = hits[int(n) - 1]
                    cites.append({"paper": h["paper"].lower(), "pages": None,
                                  "hit": h, "style": "number"})
            continue
        m = re.search(r"\bpp?\.\s*(.*)", inside)                          # [Paper title, p. 7]
        if m:
            cites.append({"paper": inside.lower(), "pages": parse_pages(m.group(1)),
                          "hit": None, "style": "title"})
    return cites


def judge(case, text, hits):
    low = text.lower()
    said_not_found = NOT_FOUND in low
    if not case.get("answerable", True):
        # unanswerable: the right behaviour is to say "Not found"
        return {"answered": not said_not_found, "cited_ok": False,
                "correct": said_not_found, "style": "none"}

    true_paper = case["true_paper"].lower()
    # pages covered by chunks the model was shown that contain the true answer page
    good_pages = set()
    for h in hits:
        if is_right_chunk(h, case):
            good_pages.update(range(h["page_start"], h["page_end"] + 1))

    cited_ok = False
    styles = set()
    for c in resolve_citations(text, hits):
        styles.add(c["style"])
        if true_paper not in c["paper"]:
            continue
        if c["pages"] is None:
            if c["hit"] is not None and is_right_chunk(c["hit"], case):
                cited_ok = True
        elif c["pages"] & good_pages:
            cited_ok = True

    style = "title" if "title" in styles else ("number" if "number" in styles else "none")
    answered = not said_not_found
    return {"answered": answered, "cited_ok": cited_ok,
            "correct": answered and cited_ok, "style": style}


def load_records(name):
    path = EVALS / f"answers_{name}.jsonl"
    records = []
    if path.exists():
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    records.append(json.loads(line))
    return records


def summarize(name):
    recs = load_records(name)
    if not recs:
        return None
    ans = [r for r in recs if r["answerable"]]
    unans = [r for r in recs if not r["answerable"]]
    n = len(recs)
    return {
        "n": n,
        "correct": f"{sum(r['correct'] for r in ans)}/{len(ans)}",
        "title_cites": f"{sum(r.get('style') == 'title' for r in ans)}/{len(ans)}",
        "abstained": f"{sum(r['correct'] for r in unans)}/{len(unans)}",
        "input_tokens": sum(r["input_tokens"] for r in recs) / n,
        "cost_per_q": sum(r["cost"] for r in recs) / n,
        "total_cost": sum(r["cost"] for r in recs),
        "retrieval_ms": sum(r["retrieval_ms"] for r in recs) / n,
        "model_s": sorted(r["model_s"] for r in recs)[n // 2],  # median, so one slow call doesn't distort it
    }


def print_summary():
    print("| config | retrieval | chunks | answers correct | cites by title | abstained (unanswerable) | avg input tokens | cost/question | total cost | retrieval ms | model s (median) | n |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for name, (variant, method, k) in CONFIGS.items():
        s = summarize(name)
        if s is None:
            continue
        print(f"| {name} | {method} | {k} | {s['correct']} | {s['title_cites']} | {s['abstained']} | "
              f"{s['input_tokens']:.0f} | ${s['cost_per_q']:.5f} | ${s['total_cost']:.4f} | "
              f"{s['retrieval_ms']:.0f} | {s['model_s']:.1f} | {s['n']} |")


def run(name):
    variant, method, k = CONFIGS[name]
    search = get_methods(variant)[method]
    search("warm up", k=k)  # load models before timing

    out_file = EVALS / f"answers_{name}.jsonl"
    done = {r["id"] for r in load_records(name)}
    print(f"Config {name}: variant {variant}, {method}, top {k}. Already done: {len(done)}")

    for case in load_cases():
        if case["id"] in done:
            continue

        t0 = time.perf_counter()
        hits = search(case["question"], k=k)
        retrieval_ms = (time.perf_counter() - t0) * 1000

        prompt = f"Sources:\n{format_sources(hits)}\n\nQuestion: {case['question']}"
        t1 = time.perf_counter()
        try:
            response = client.models.generate_content(
                model=DEFAULT_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(system_instruction=SYSTEM),
            )
        except Exception as e:
            print(f"\nStopped at id {case['id']}: {e}")
            print("Progress is saved. Run the same command again to resume.")
            sys.exit(1)
        model_s = time.perf_counter() - t1

        text = response.text or ""
        usage = response.usage_metadata
        input_tokens = (usage.prompt_token_count or 0) + (usage.tool_use_prompt_token_count or 0)
        output_tokens = (usage.total_token_count or 0) - input_tokens
        verdict = judge(case, text, hits)

        record = {
            "id": case["id"],
            "answerable": case.get("answerable", True),
            "question": case["question"],
            "answer": text,
            "answered": verdict["answered"],
            "cited_ok": verdict["cited_ok"],
            "correct": verdict["correct"],
            "style": verdict["style"],
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost": compute_cost(DEFAULT_MODEL, usage),
            "retrieval_ms": retrieval_ms,
            "model_s": model_s,
        }
        with open(out_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

        mark = "OK " if verdict["correct"] else "BAD"
        print(f"{case['id']:>3} {mark} in={input_tokens:<5} ${record['cost']:.5f} {model_s:.1f}s  {case['question'][:55]}")
        time.sleep(DELAY)

    print()
    print_summary()


def rejudge(name):
    # re-score saved answers with the current judge. Re-runs retrieval locally, no API calls.
    variant, method, k = CONFIGS[name]
    search = get_methods(variant)[method]
    cases = {c["id"]: c for c in load_cases()}
    records = load_records(name)
    changed = 0
    for r in records:
        case = cases[r["id"]]
        hits = search(case["question"], k=k)
        v = judge(case, r["answer"], hits)
        if v["correct"] != r["correct"]:
            changed += 1
            print(f"  {name} id {r['id']}: correct {r['correct']} -> {v['correct']}")
        r.update(v)
    with open(EVALS / f"answers_{name}.jsonl", "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"{name}: re-scored {len(records)} answers, {changed} changed")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "summary":
        print_summary()
    elif cmd == "rejudge":
        for n in (sys.argv[2:] or list(CONFIGS)):
            rejudge(n)
        print()
        print_summary()
    else:
        run(cmd)