from google import genai
from google.genai import types

client = genai.Client()

weather_tool = {
    "name": "get_temperature_by_city",
    "description": "Get the current temperature in Celsius for a city.",
    "parameters": {
        "type": "object",
        "properties": {
            "city": {"type": "string", "description": "City name, e.g. Bengaluru"}
        },
        "required": ["city"],
    },
}

config = types.GenerateContentConfig(
    tools=[types.Tool(function_declarations=[weather_tool])]
)

response = client.models.generate_content(
    model="gemini-3.6-flash",
    contents="What's the weather in Bengaluru and Mumbai right now?",
    config=config,
)

print("Text:", response.text)
print("Function calls:", response.function_calls)