from agent.memory.redact import redact

TESTS = [
    "My Gemini key is AIzaSy" + "A" * 33 + " please remember it.",
    "my password is hunter2, thanks",
    "How do I set the API key environment variable?",
    "My card is 4111111111111111",
    "What is 15% of 2340?",
]
for t in TESTS:
    print(repr(t))
    print("  ->", repr(redact(t)))