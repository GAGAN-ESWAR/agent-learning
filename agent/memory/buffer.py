from google import genai
from google.genai import types

from agent.cost import compute_cost
from agent.registry import DEFAULT_MODEL
from agent.memory.store import get_session, get_messages, set_summary

MAX_UNSUMMARIZED = 10  # fold when more than this many messages are waiting
KEEP_LAST = 4          # these stay word for word

SYSTEM = (
    "You maintain a running summary of a conversation between a user and a "
    "research assistant. You get the previous summary (it may be empty) and new "
    "messages. Write the updated summary in under 120 words. Keep what the user "
    "is working on, decisions made, specific names and numbers, and unanswered "
    "questions. Do not add anything that is not in the text. "
    "Plain text only, no preamble."
)

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = genai.Client()
    return _client


def summarize(old_summary, messages):
    lines = "\n".join(f"{m['role']}: {m['content']}" for m in messages)
    contents = f"Previous summary:\n{old_summary or '(none)'}\n\nNew messages:\n{lines}"
    response = _get_client().models.generate_content(
        model=DEFAULT_MODEL,
        contents=contents,
        config=types.GenerateContentConfig(system_instruction=SYSTEM),
    )
    return response.text.strip(), compute_cost(DEFAULT_MODEL, response.usage_metadata)


def build_context(conn, session_id):
    # what goes into the prompt for this session: the summary plus the unsummarized messages
    session = get_session(conn, session_id)
    recent = get_messages(conn, session_id, after_id=session["summarized_upto"])
    return {"summary": session["summary"], "messages": recent}


def maybe_summarize(conn, session_id):
    # returns the cost of the summary call, or 0.0 if nothing was folded
    session = get_session(conn, session_id)
    waiting = get_messages(conn, session_id, after_id=session["summarized_upto"])
    if len(waiting) <= MAX_UNSUMMARIZED:
        return 0.0
    to_fold = waiting[:-KEEP_LAST]
    new_summary, cost = summarize(session["summary"], to_fold)
    set_summary(conn, session_id, new_summary, to_fold[-1]["id"])
    return cost