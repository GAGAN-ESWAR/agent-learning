from google import genai
from google.genai import types
from weather import get_temperature_by_city

client = genai.Client()
MODEL = "gemini-3.6-flash"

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

# name -> real function
TOOLS = {"get_temperature_by_city": get_temperature_by_city}

# the conversation so far, as a list
contents = [
    types.Content(role="user", parts=[types.Part(text="What's the weather in Bengaluru right now?")])
]

# TRIP 1: the model places its order
response = client.models.generate_content(model=MODEL, contents=contents, config=config)
call = response.function_calls[0]
print("Model asked for:", call.name, dict(call.args))

# YOUR CODE runs the real function
result = TOOLS[call.name](**call.args)
print("Tool result:", result)

# TRIP 2: send the order and the result back
contents.append(response.candidates[0].content)
contents.append(
    types.Content(
        role="user",
        parts=[types.Part.from_function_response(name=call.name, response={"result": result})],
    )
)
final = client.models.generate_content(model=MODEL, contents=contents, config=config)
print("Final answer:", final.text)