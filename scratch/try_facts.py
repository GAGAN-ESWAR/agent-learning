from agent.memory.store import connect
from agent.memory.facts import remember, recall

conn = connect(":memory:")

for fact in [
    "User is preparing for interviews at KLA",
    "User studies M.Tech AI at IISc",
    "User uses the Gemini API on the free tier",
    "User prefers step-by-step explanations, one part at a time",
    "User is building a research assistant agent that answers questions about defect detection papers",
    "User wants to work in Core AI",
]:
    remember(conn, fact)

queries = [
    "Which company should I prepare for?",
    "Which LLM API am I using?",
    "How should things be explained?",
    "Where am I studying?",
    "What is the weather in Paris?",
    "What is the capital of France?",
    "How do I bake a chocolate cake?",
]
for q in queries:
    print("\nQ:", q)
    for r in recall(conn, q, k=3):
        print(f"   {r['score']:.3f}  {r['text']}")