from google import genai

client = genai.Client()   # reads GEMINI_API_KEY itself

response = client.models.generate_content(
    model="gemini-3.6-flash",
    contents="Explain what a token is in two sentences.",
)

print(response.text)
print(response.usage_metadata)