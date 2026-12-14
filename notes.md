# Notes: LLM API and tool use (Dec 8-9)

## 1. Basic ideas
- **LLM API**: send an HTTP request with a prompt, get text back. Same idea as the weather API, but the server is a language model.
- **API key**: a secret that identifies and bills my account.
  - Keep it in an environment variable (`GEMINI_API_KEY`), never in code or git.
  - `$env:...` lasts one terminal window only. `setx` is permanent, but I must restart VS Code after it.
- **Token**: a chunk of text, roughly 3/4 of a word. Billed separately for input and output.
- **Stateless API**: the model remembers nothing between calls. I resend the full history every time. That is why it "forgets".

## 2. Five steps of every LLM call
1. Key (environment variable)
2. Client: `client = genai.Client()`
3. Request: `client.models.generate_content(model=..., contents=..., config=...)`
4. Read the response: `response.text`
5. Check usage and errors (try/except, timeouts, retries)

Don't memorize syntax. Remember the shape, look up exact names.
Idea: wrap the call in my own function (`ask_llm(prompt, model)`) so provider-specific code lives in one place.

## 3. What each call returns
- `response.text`: the reply
- `response.usage_metadata`:
  - `prompt_token_count` = input
  - `candidates_token_count` = visible answer
  - `thoughts_token_count` = hidden reasoning
  - `total_token_count` = everything
- **Thinking tokens are billed as output.** In my runs, thinking was about 9-10x the visible answer (421 vs 48, 920 vs 92). Counting only the visible answer under-counts cost badly.

## 4. Cost formula
cost = (input_tokens x input_price + output_tokens x output_price) / 1,000,000

- Prices are USD per 1M tokens.
- output_tokens = total - input (this includes thinking, and works even if a field is `None`).
- Use `x or 0` because some usage fields come back as `None`.
- Prices change on set dates (some Flash prices were listed to double on 2027-01-01). Keep the date I copied them next to the table.
- Only trust prices I read from the official pricing page. `gemini-3.6-flash` price still needs checking on that page.
- Free tier content may be used to improve Google's products, so no private data on free tier.

## 5. Streaming
- `generate_content_stream(...)` returns chunks as they are generated.
- Total time is not shorter, but the first text appears sooner. Needed for the frontend.
- Loop over chunks, `print(chunk.text or "", end="", flush=True)`.
- Usage numbers are in the last chunk, so keep a reference to it.

## 6. Structured output (Pydantic)
- Problem: code needs fields, not a paragraph. Models sometimes return wrong fields, wrong types, or broken JSON.
- **Pydantic**: describe the shape as a class, and it checks data against it.
  ```python
  class PaperInfo(BaseModel):
      title: str
      year: int
      topics: list[str]
      difficulty: int = Field(ge=1, le=5)
  ```
- Ask Gemini for that shape: `response_mime_type="application/json"` + `response_schema=PaperInfo`.
- Check the reply: `PaperInfo.model_validate_json(response.text)`; catch `ValidationError`.
- Always validate even with a schema. The same pattern validates tool arguments later.

## 7. `types` module
`from google.genai import types` = the SDK's standard building blocks.

| Class | Meaning |
|---|---|
| `GenerateContentConfig` | extra request settings (tools, JSON mode) |
| `Tool` | package of tools the model may use |
| `Content` | one turn: a role ("user" or "model") plus parts |
| `Part` | one piece of a turn: text, function call, or function result |

Nesting: `Content` > `Part`. Dictionaries also work for the tool description; the SDK converts them.

## 8. Tool use: the core idea
**The model decides whether to call a function and with what inputs. My code actually runs it.**

- The model never runs code. It only writes a request.
- It sees only the tool's name, description and parameters (the "menu"), never my Python. A clear description matters.
- A reply is one of two things:

| Situation | `response.text` | `response.function_calls` |
|---|---|---|
| Model can answer directly (2+2) | the answer | None |
| Model needs a tool | None | the order(s) |

- Tests I ran:
  - "2+2" -> plain text, no tool call
  - weather in one city -> one call
  - weather in two cities -> two calls in one reply, so my code must handle a list of calls

## 9. One full cycle (tool_step2.py)
```
question + tool menu
  -> model replies with a function call (text = None)
  -> my code looks up the function by name and runs it
  -> I append (a) the model's call and (b) my result to the history
  -> call the model again with the full history
  -> model writes the final sentence
```

Key lines:
- `TOOLS = {"get_temperature_by_city": get_temperature_by_city}` maps a name (string) to the real function.
- `result = TOOLS[call.name](**call.args)` runs the function with the model's inputs.
- `contents.append(response.candidates[0].content)` adds the model's own call to history.
- `types.Part.from_function_response(name=call.name, response={"result": result})` sends the result back as a turn.

History after one cycle:
1. user: the question
2. model: asked for the function
3. user: the result (29.1)

My result: asked for Bengaluru, tool returned 29.1, final answer "The current temperature in Bengaluru is 29.1°C."

## 10. Limits of step 2 (fixed next by the loop)
- Handles only the first call (`function_calls[0]`), so it ignores Mumbai.
- Runs the model exactly twice. It cannot chain further tool requests.
- If the function fails and returns `None`, the model gets no useful error.

## 11. Where this goes
- The tool loop: `while` the model asks for functions, run all of them, append results, repeat until plain text.
- The router (Dec 19-20): cheap model for easy steps, strong model for hard ones, decided with measured cost and evals.
- `models.yaml` (Dec 12) will replace my `PRICES` dictionary.

## Commands to remember
```powershell
venv\Scripts\activate
$env:GEMINI_API_KEY="..."        # this window only
setx GEMINI_API_KEY "..."        # permanent, restart VS Code after
pip install google-genai
git add <file>
git commit -m "message"
```


my code will send question to model and it sends back text or function calls and then my program runs function clalls and sends back to model untill it sends back only text and then my program prints output.
Two tiny additions that make it complete:
Between rounds, your program also adds everything to the history (the model's request and your results), because the API remembers nothing.
The loop has a step limit (MAX_STEPS), so it stops even if the model never finishes.


An agent is a loop where a model chooses actions, my code executes them safely, and the results are fed back until the task is done.


question 1: fails with natural wording, succeeds with paper vocabulary.