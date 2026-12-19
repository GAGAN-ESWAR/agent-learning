from agent.memory.store import (
    connect, new_session, add_message, get_messages, add_fact, list_facts,
)

conn = connect(":memory:")  # throwaway DB, nothing is written to disk

s = new_session(conn)
add_message(conn, s, "user", "What is PatchCore?")
add_message(conn, s, "assistant", "A memory-bank method for anomaly detection.")
add_message(conn, s, "user", "Who wrote it?")

print("all:", get_messages(conn, s))
print("last 2:", [m["content"] for m in get_messages(conn, s, last_n=2)])

print(add_fact(conn, "User is preparing for KLA interviews"))
print(add_fact(conn, "User is preparing for KLA interviews"))  # duplicate
print(add_fact(conn, "x'; DROP TABLE facts;--"))                # injection test
print(list_facts(conn))