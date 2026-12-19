import json
import re

from google import genai
from google.genai import types

from agent.cost import compute_cost
from agent.registry import DEFAULT_MODEL
from agent.memory.facts import remember, recall

MIN_WORDS = 4     # shorter messages are not worth a model call
MAX_FACTS = 3     # per message
MAX_LEN = 200     # characters per fact
NEAR_DUP = 0.9    # cosine similarity above which a new fact counts as already known

SENSITIVE = re.compile(
    r"password|passwd|api[ _-]?key|secret|bearer|access token|auth token"
    r"|AIza[0-9A-Za-z_-]{20,}|sk-[0-9A-Za-z]{20,}|\b\d{12,19}\b",
    re.IGNORECASE,
)

SYSTEM = (
    "You extract long-term facts about the user from ONE message the user wrote. "
    "Keep only facts the user stated about themselves: goals, background, tools "
    "they use, and standing preferences. "
    "A preference is standing only if the user marks it as lasting, with words "
    "like always, never, from now on, in future, by default or in general. "
    "An instruction about the current answer or task (for example 'for this "
    "answer', 'this time', 'just for this question', 'use X here') is NOT a "
    "fact: return an empty list for it. "
    "Do not extract: questions, anything about papers or the world, guesses "
    "about the user, or sensitive data such as passwords, keys, health, money, "
    "ID numbers, politics or religion. "
    "Write each fact as one short sentence starting with 'User', in the user's "
    "own words and meaning; do not reinterpret technical terms. "
    "If there is nothing durable, return an empty list. "
    'Return only JSON like {"facts": ["..."]}.'
)

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


def extract_facts(user_message):
    # returns (list of clean fact strings, cost of the call)
    if len(user_message.split()) < MIN_WORDS:
        return [], 0.0
    if SENSITIVE.search(user_message):
        return [], 0.0  # never send likely secrets to the model

    response = _get_client().models.generate_content(
        model=DEFAULT_MODEL,
        contents=user_message,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM,
            response_mime_type="application/json",
        ),
    )
    cost = compute_cost(DEFAULT_MODEL, response.usage_metadata)

    try:
        raw = json.loads(response.text)["facts"]
    except (ValueError, KeyError, TypeError):
        return [], cost

    clean = []
    for f in raw:
        if not isinstance(f, str):
            continue
        f = f.strip()
        if not f or len(f) > MAX_LEN or SENSITIVE.search(f):
            continue
        clean.append(f)
    return clean[:MAX_FACTS], cost


def learn(conn, user_message, session_id=None):
    # extracts facts from one user message and saves the new ones
    facts, cost = extract_facts(user_message)
    saved, skipped = [], []
    for fact in facts:
        near = recall(conn, fact, k=1, min_score=0.0)
        closest = near[0] if near else None
        if closest and closest["score"] >= NEAR_DUP:
            skipped.append((fact, closest["score"], closest["text"]))
        else:
            remember(conn, fact, session_id)
            saved.append((fact, closest["score"] if closest else None))
    return {"saved": saved, "skipped": skipped, "cost": cost}