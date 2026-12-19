import sys

from agent.loop import run_agent
from agent.memory.store import connect, list_facts

session_id = sys.argv[1] if len(sys.argv) > 1 else None
print("Type a message. /facts lists stored facts, /quit exits.")

while True:
    q = input("\nyou> ").strip()
    if not q:
        continue
    if q == "/quit":
        break
    if q == "/facts":
        conn = connect()
        for f in list_facts(conn):
            print("  -", f["text"])
        conn.close()
        continue

    result = run_agent(q, session_id, use_memory=True)
    session_id = result["session_id"]
    print("\nassistant>", result["answer"])
    print(
        f"[session {session_id} | tools {result['tools_used']} | "
        f"facts used {result['facts_used']} | cost ${result['cost']:.5f}]"
    )