from agent.memory.store import connect, new_session, add_message
from agent.memory.buffer import maybe_summarize, build_context

TURNS = [
    ("user", "I want to compare chunk sizes for my RAG project."),
    ("assistant", "Sure. Which sizes do you want to try?"),
    ("user", "192, 384 and 768 words, with 48 overlap."),
    ("assistant", "Understood. I will compare those three with hybrid search."),
    ("user", "The 384 size got hit@5 of 0.85."),
    ("assistant", "That is the best of the three, so 384 stays the default."),
    ("user", "Now I want to try a reranker."),
    ("assistant", "A cross-encoder reranker reorders the top 20 candidates."),
    ("user", "It improved hit@1 but not hit@5."),
    ("assistant", "Then it helps ordering, not coverage."),
    ("user", "What should I do next?"),
    ("assistant", "Try query rewriting, and keep the original question in the mix."),
    ("user", "Rewriting lost two questions."),
    ("assistant", "Then we keep hybrid as the default."),
    ("user", "Let's move on to memory."),
    ("assistant", "First we need a SQLite store for sessions and facts."),
    ("user", "And facts get embeddings?"),
    ("assistant", "Yes, so relevant facts can be found by similarity."),
    ("user", "What about long chats?"),
    ("assistant", "Older turns get summarized and the recent ones stay verbatim."),
]


def show(title, conn, s):
    ctx = build_context(conn, s)
    print(f"\n=== {title} ===")
    print("SUMMARY:", ctx["summary"] or "(empty)")
    print("VERBATIM:", [m["id"] for m in ctx["messages"]], "->", len(ctx["messages"]), "messages")


conn = connect(":memory:")
s = new_session(conn)

for role, text in TURNS[:12]:
    add_message(conn, s, role, text)
print("round 1 cost:", maybe_summarize(conn, s))
show("after 12 messages", conn, s)

for role, text in TURNS[12:]:
    add_message(conn, s, role, text)
print("\nround 2 cost:", maybe_summarize(conn, s))
show("after 20 messages", conn, s)

print("\nnothing new to fold, cost:", maybe_summarize(conn, s))