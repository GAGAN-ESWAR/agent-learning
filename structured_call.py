from google import genai
from google.genai import types
from pydantic import BaseModel, Field, ValidationError

class PaperInfo(BaseModel):
    title: str
    year: int
    topics: list[str]
    difficulty: int = Field(ge=1, le=5)   # must be 1 to 5

text = (
    "Attention Is All You Need was published in 2017 by Google researchers. "
    "It introduced the Transformer, now used in language models and vision."
)

client = genai.Client()

response = client.models.generate_content(
    model="gemini-3.6-flash",
    contents=f"Extract the paper info from this text:\n{text}",
    config=types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=PaperInfo,
    ),
)

print("Raw:", response.text)

try:
    info = PaperInfo.model_validate_json(response.text)
    print(info.title, info.year, info.topics, info.difficulty)
except ValidationError as e:
    print("Model returned bad data:", e)


try:
    PaperInfo.model_validate_json('{"title": "x", "year": "abc", "topics": [], "difficulty": 9}')
except ValidationError as e:
    print(e)