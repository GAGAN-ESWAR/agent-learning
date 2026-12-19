import json
import time
from pathlib import Path

from google import genai
from google.genai import types

from agent.cost import compute_cost
from agent.registry import DEFAULT_MODEL

CACHE_FILE = Path(__file__).parent.parent.parent / "evals" / "rewrites_cache.jsonl"
PROMPT_VERSION = "v1"  # change this when you edit SYSTEM, so old cache entries are not reused

SYSTEM = (
    "You help search a collection of research papers about industrial defect "
    "detection and visual anomaly detection. Rewrite the user's question into "
    "3 different search queries, phrased the way a research paper would phrase "
    "the answer. Use technical terms and synonyms the papers might use. "
    "Each query must be under 15 words. "
    'Return only JSON like {"queries": ["...", "...", "..."]}.'
)

_client = None
_cache = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


def load_cache():
    global _cache
    if _cache is None:
        _cache = {}
        if CACHE_FILE.exists():
            with open(CACHE_FILE, encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        r = json.loads(line)
                        _cache[(r["question"], r["version"])] = r
    return _cache


def rewrite_record(question):
    cache = load_cache()
    key = (question, PROMPT_VERSION)
    if key in cache:
        return cache[key]

    t0 = time.perf_counter()
    response = _get_client().models.generate_content(
        model=DEFAULT_MODEL,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM,
            response_mime_type="application/json",
        ),
    )
    seconds = time.perf_counter() - t0

    data = json.loads(response.text)
    queries = [q for q in data["queries"] if isinstance(q, str) and q.strip()][:3]
    usage = response.usage_metadata
    input_tokens = (usage.prompt_token_count or 0) + (usage.tool_use_prompt_token_count or 0)
    record = {
        "question": question,
        "version": PROMPT_VERSION,
        "queries": queries,
        "input_tokens": input_tokens,
        "output_tokens": (usage.total_token_count or 0) - input_tokens,
        "cost": compute_cost(DEFAULT_MODEL, usage),
        "seconds": seconds,
    }
    with open(CACHE_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    cache[key] = record
    return record


def get_rewrites(question):
    return rewrite_record(question)["queries"]