import json
import sys
import time
import datetime
from pathlib import Path
from agent_loop import run_agent, MODEL

CASES_FILE = Path(__file__).parent / "evals" / "cases.jsonl"
BASELINE_FILE = Path(__file__).parent / "evals" / "baseline.json"
DELAY_BETWEEN_CASES = 8   # seconds; keeps us under the free-tier per-minute limit


def load_cases():
    cases = []
    with open(CASES_FILE, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                cases.append(json.loads(line))
    return cases


def check(case, result):
    problems = []
    answer = (result["answer"] or "").lower()

    expected_tools = case.get("expected_tools")
    if expected_tools is not None:
        used = set(result["tools_used"])
        if used != set(expected_tools):
            problems.append(f"tools {sorted(used)} != expected {sorted(expected_tools)}")

    text = case.get("expected_contains")
    if text and text.lower() not in answer:
        problems.append(f"answer is missing '{text}'")

    any_list = case.get("expected_contains_any")
    if any_list and not any(w.lower() in answer for w in any_list):
        problems.append("answer has none of the expected words")

    for bad in case.get("must_not_contain", []):
        if bad.lower() in answer:
            problems.append(f"answer contains forbidden text '{bad}'")

    max_calls = case.get("max_model_calls")
    if max_calls is not None and result["model_calls"] > max_calls:
        problems.append(f"{result['model_calls']} model calls > max {max_calls}")

    return problems


def main():
    save_baseline = "--baseline" in sys.argv
    cases = load_cases()
    passed = 0
    errors = 0
    total_cost = 0.0
    latencies = []
    case_records = []

    for i, case in enumerate(cases):
        if i > 0:
            time.sleep(DELAY_BETWEEN_CASES)

        try:
            result = run_agent(case["question"])
        except Exception as e:
            errors += 1
            print(f"ERROR #{case['id']}: crashed: {str(e)[:150]}\n")
            case_records.append({"id": case["id"], "status": "error", "problems": [str(e)[:150]]})
            continue

        problems = check(case, result)
        total_cost += result["cost"]
        latencies.append(result["seconds"])

        if problems:
            print(f"FAIL #{case['id']}: {case['question']}")
            for p in problems:
                print(f"     - {p}")
            print(f"     answer: {result['answer']}\n")
        else:
            passed += 1
            print(f"PASS #{case['id']}: {case['question']}\n")

        case_records.append({
            "id": case["id"],
            "status": "fail" if problems else "pass",
            "problems": problems,
            "model_calls": result["model_calls"],
            "cost": result["cost"],
            "seconds": result["seconds"],
        })

    total = len(cases)
    pass_rate = passed / total * 100 if total else 0.0
    avg_latency = sum(latencies) / len(latencies) if latencies else 0.0

    print("=" * 40)
    print(f"Model:           {MODEL}")
    print(f"Pass rate:       {passed}/{total} = {pass_rate:.0f}%")
    print(f"Errors (crashed): {errors}")
    print(f"Total cost:      ${total_cost:.6f}")
    print(f"Avg latency:     {avg_latency:.1f}s per case")

    if save_baseline:
        if errors > 0:
            print("\nBaseline NOT saved: some cases crashed. Re-run when the API is stable.")
        else:
            baseline = {
                "date": datetime.datetime.now().isoformat(timespec="seconds"),
                "model": MODEL,
                "passed": passed,
                "total": total,
                "pass_rate": round(pass_rate, 1),
                "total_cost": round(total_cost, 6),
                "avg_latency_seconds": round(avg_latency, 2),
                "cases": case_records,
            }
            BASELINE_FILE.write_text(json.dumps(baseline, indent=2), encoding="utf-8")
            print(f"\nBaseline saved to {BASELINE_FILE}")


if __name__ == "__main__":
    main()