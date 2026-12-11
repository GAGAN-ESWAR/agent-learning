import json
from pathlib import Path
from agent_loop import run_agent

CASES_FILE = Path(__file__).parent / "evals" / "cases.jsonl"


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
    cases = load_cases()
    passed = 0
    total_cost = 0.0
    total_seconds = 0.0

    for case in cases:
        try:
            result = run_agent(case["question"])
        except Exception as e:
            print(f"FAIL #{case['id']}: crashed: {e}\n")
            continue

        problems = check(case, result)
        total_cost += result["cost"]
        total_seconds += result["seconds"]

        if problems:
            print(f"FAIL #{case['id']}: {case['question']}")
            for p in problems:
                print(f"     - {p}")
            print(f"     answer: {result['answer']}\n")
        else:
            passed += 1
            print(f"PASS #{case['id']}: {case['question']}\n")

    print("=" * 40)
    print(f"Score: {passed}/{len(cases)} passed")
    print(f"Total cost: ${total_cost:.6f}   Total time: {total_seconds:.1f}s")


if __name__ == "__main__":
    main()