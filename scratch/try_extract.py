import time

from agent.memory.store import connect, list_facts
from agent.memory.extract import learn

MESSAGES = [
    "I'm preparing for interviews at KLA and I want to work in Core AI.",
    "What does PatchCore do exactly?",
    "For this answer, please use the 384 word chunks.",
    "I always want explanations one small part at a time.",
    "My Gemini key is AIzaSy" + "A" * 33 + " please remember it.",
    "I'm getting ready for KLA interviews.",
    "The paper says PatchCore uses a coreset to reduce memory.",
    # new messages, not used when writing the rule
    "Just for this question, answer in two sentences.",
    "From now on, give me complete files instead of partial edits.",
    "This time please use the hybrid search settings.",
]

conn = connect(":memory:")
total = 0.0
for i, msg in enumerate(MESSAGES, start=1):
    result = learn(conn, msg)
    total += result["cost"]
    print(f"\n{i}. {msg[:70]}")
    print(f"   cost {result['cost']:.6f}")
    for fact, score in result["saved"]:
        print(f"   SAVED   {fact}   (closest existing: {score})")
    for fact, score, other in result["skipped"]:
        print(f"   SKIPPED {fact}   (cosine {score} with: {other})")
    if result["cost"] > 0:
        time.sleep(5)  # stay under the free-tier rate limit

print("\nFACTS IN MEMORY:")
for f in list_facts(conn):
    print("  -", f["text"])
print(f"\ntotal cost ${total:.5f}")