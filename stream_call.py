from google import genai
from cost import compute_cost

client = genai.Client()

stream = client.models.generate_content_stream(
    model="gemini-3.6-flash",
    contents="Explain what a token is in four sentences.",
)

last = None
for chunk in stream:
    print(chunk.text or "", end="", flush=True)
    last = chunk

print()
print(last.usage_metadata)

print(f"Cost: ${compute_cost('gemini-3.6-flash', last.usage_metadata):.6f}")