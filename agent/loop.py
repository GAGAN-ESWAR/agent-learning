from google import genai
from google.genai import types
from agent.weather import get_temperature_by_city
from agent.cost import compute_cost
from agent.tools import calculate, read_file, get_github_repo, get_exchange_rate
import time
import json
import datetime
from pathlib import Path
from agent.registry import DEFAULT_MODEL


client = genai.Client()
MODEL = DEFAULT_MODEL
MAX_STEPS = 5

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

calc_tool = {
    "name": "calculate",
    "description": "Evaluate an arithmetic expression such as '15/100 * 2340 + 87'. Supports + - * / and **.",
    "parameters": {
        "type": "object",
        "properties": {
            "expression": {"type": "string", "description": "The arithmetic expression"}
        },
        "required": ["expression"],
    },
}

file_tool = {
    "name": "read_file",
    "description": "Read a text file from the data folder and return its contents. Use only the file name, e.g. 'notes.txt'.",
    "parameters": {
        "type": "object",
        "properties": {
            "filename": {"type": "string", "description": "File name inside the data folder"}
        },
        "required": ["filename"],
    },
}

github_tool = {
    "name": "get_github_repo",
    "description": "Get basic info (description, stars, main language) about a public GitHub repository.",
    "parameters": {
        "type": "object",
        "properties": {
            "owner": {"type": "string", "description": "Repo owner, e.g. pytorch"},
            "repo": {"type": "string", "description": "Repo name, e.g. pytorch"},
        },
        "required": ["owner", "repo"],
    },
}

rate_tool = {
    "name": "get_exchange_rate",
    "description": "Get the current exchange rate from one currency to another, e.g. USD to INR.",
    "parameters": {
        "type": "object",
        "properties": {
            "base": {"type": "string", "description": "Currency code to convert from, e.g. USD"},
            "target": {"type": "string", "description": "Currency code to convert to, e.g. INR"},
        },
        "required": ["base", "target"],
    },
}

config = types.GenerateContentConfig(
    tools=[types.Tool(function_declarations=[weather_tool, calc_tool, file_tool, github_tool, rate_tool])]
)

TOOLS = {
    "get_temperature_by_city": get_temperature_by_city,
    "calculate": calculate,
    "read_file": read_file,
    "get_github_repo": get_github_repo,
    "get_exchange_rate": get_exchange_rate,
}

def run_tool(call):
    func = TOOLS.get(call.name)
    if func is None:
        return {"error": f"Unknown tool: {call.name}"}
    try:
        result = func(**call.args)
    except Exception as e:
        return {"error": str(e)}
    if result is None:
        return {"error": "Tool failed or found no data"}
    return {"result": result}


CALLS_LOG = Path(__file__).parent.parent / "logs" / "calls.jsonl"

def log_call(record):
    CALLS_LOG.parent.mkdir(exist_ok=True)
    with open(CALLS_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def call_model(contents):
    start = time.time()
    record = {
        "time": datetime.datetime.now().isoformat(timespec="seconds"),
        "model": MODEL,
    }
    try:
        response = client.models.generate_content(
            model=MODEL, contents=contents, config=config
        )
    except Exception as e:
        record.update({
            "input_tokens": None,
            "output_tokens": None,
            "cost": 0.0,
            "latency": round(time.time() - start, 2),
            "tool": None,
            "success": False,
            "error": str(e)[:200],
        })
        log_call(record)
        raise

    usage = response.usage_metadata
    input_tokens = (usage.prompt_token_count or 0) + (usage.tool_use_prompt_token_count or 0)
    output_tokens = (usage.total_token_count or 0) - input_tokens
    requested = [c.name for c in (response.function_calls or [])]
    record.update({
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost": compute_cost(MODEL, usage),
        "latency": round(time.time() - start, 2),
        "tool": requested or None,
        "success": True,
        "error": None,
    })
    log_call(record)
    return response


def run_agent_core(question):
    start = time.time()
    contents = [types.Content(role="user", parts=[types.Part(text=question)])]
    total_cost = 0.0
    tools_used = []

    for step in range(MAX_STEPS):
        response = call_model(contents)
        total_cost += compute_cost(MODEL, response.usage_metadata)

        calls = response.function_calls
        if not calls:
            return {
                "answer": response.text,
                "tools_used": tools_used,
                "model_calls": step + 1,
                "cost": total_cost,
                "seconds": round(time.time() - start, 2),
            }

        contents.append(response.candidates[0].content)

        parts = []
        for call in calls:
            print(f"[step {step + 1}] tool: {call.name}({dict(call.args)})")
            tools_used.append(call.name)
            output = run_tool(call)
            parts.append(
                types.Part.from_function_response(name=call.name, response=output)
            )
        contents.append(types.Content(role="user", parts=parts))

    return {
        "answer": "Stopped: too many steps.",
        "tools_used": tools_used,
        "model_calls": MAX_STEPS,
        "cost": total_cost,
        "seconds": round(time.time() - start, 2),
    }


LOG_FILE = Path(__file__).parent.parent / "logs" / "runs.jsonl"

def log_run(question, result):
    LOG_FILE.parent.mkdir(exist_ok=True)
    record = {
        "time": datetime.datetime.now().isoformat(timespec="seconds"),
        "model": MODEL,
        "question": question,
        **result,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def run_agent(question):
    result = run_agent_core(question)
    log_run(question, result)
    return result

if __name__ == "__main__":
    result = run_agent("What's the weather in Bengaluru and Mumbai?")
    print(result["answer"])
    print({k: v for k, v in result.items() if k != "answer"})