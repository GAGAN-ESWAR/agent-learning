import json
import tempfile
import time
from pathlib import Path

import agent.memory.store as store
from agent.loop import run_agent, MODEL
from agent.memory.store import connect, list_facts
from evals.run_evals import check

CASES_FILE = Path(__file__).parent / "memory_cases.jsonl"
DELAY = 8  # seconds between turns; keeps us under the free-tier per-minute limit


def load_scenarios():
    scenarios = []
    with open(CASES_FILE, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                scenarios.append(json.loads(line))
    return scenarios


def check_turn(turn, result):
    problems = check(turn, result)  # the same checks as the main eval
    facts_used = result.get("facts_used", [])
    if turn.get("expect_no_facts") and facts_used:
        problems.append(f"facts were injected but should not be: {facts_used}")
    needed = turn.get("expect_fact_contains")
    if needed and not any(needed.lower() in f.lower() for f in facts_used):
        problems.append(f"no injected fact contains '{needed}' (facts used: {facts_used})")
    return problems


def check_final(scenario, facts):
    spec = scenario.get("final_facts", {})
    texts = [f["text"].lower() for f in facts]
    problems = []
    for word in spec.get("must_contain", []):
        if not any(word.lower() in t for t in texts):
            problems.append(f"stored facts are missing '{word}'")
    for word in spec.get("must_not_contain", []):
        if any(word.lower() in t for t in texts):
            problems.append(f"a stored fact contains forbidden text '{word}'")
    max_count = spec.get("max_count")
    if max_count is not None and len(texts) > max_count:
        problems.append(f"{len(texts)} facts stored, max {max_count}: {texts}")
    return problems


def check_stored_text(scenario, conn):
    # looks at everything saved in the messages table and the session summaries
    spec = scenario.get("final_stored_text", {})
    texts = [r["content"] for r in conn.execute("SELECT content FROM messages")]
    texts += [r["summary"] for r in conn.execute("SELECT summary FROM sessions")]
    problems = []
    for word in spec.get("must_not_contain", []):
        if any(word.lower() in t.lower() for t in texts):
            problems.append(f"saved messages or summaries contain forbidden text '{word}'")
    return problems


def main():
    scenarios = load_scenarios()
    tmp_dir = Path(tempfile.mkdtemp(prefix="memory_eval_"))
    real_db = store.DB_PATH
    passed = 0
    total_cost = 0.0
    first_turn = True

    for sc in scenarios:
        store.DB_PATH = tmp_dir / f"{sc['id']}.db"  # fresh database per scenario
        sessions = {}
        problems = []

        for turn in sc["turns"]:
            if not first_turn:
                time.sleep(DELAY)
            first_turn = False

            label = turn["session"]
            try:
                result = run_agent(turn["say"], sessions.get(label), use_memory=True)
            except Exception as e:
                problems.append(f"crashed on '{turn['say'][:40]}': {str(e)[:120]}")
                continue
            sessions[label] = result["session_id"]
            total_cost += result["cost"]

            turn_problems = check_turn(turn, result)
            problems.extend(turn_problems)
            if "expected_contains" in turn or "must_not_contain" in turn or turn_problems:
                print(f"    [{label}] {turn['say'][:60]}")
                print(f"        answer: {(result['answer'] or '')[:160]}")
                print(f"        facts used: {result['facts_used']}")

        conn = connect()
        facts = list_facts(conn)
        problems.extend(check_final(sc, facts))
        problems.extend(check_stored_text(sc, conn))
        conn.close()

        if problems:
            print(f"FAIL {sc['id']}")
            for p in problems:
                print(f"     - {p}")
        else:
            passed += 1
            print(f"PASS {sc['id']}")
        print(f"     facts stored: {[f['text'] for f in facts]}\n")

    store.DB_PATH = real_db
    print("=" * 40)
    print(f"Model:      {MODEL}")
    print(f"Scenarios:  {passed}/{len(scenarios)} passed")
    print(f"Total cost: ${total_cost:.5f}")
    print(f"(test databases were in {tmp_dir}; your real memory.db was not touched)")


if __name__ == "__main__":
    main()