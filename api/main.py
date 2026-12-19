from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from agent.loop import run_agent
from agent.memory.store import connect, get_session

app = FastAPI(title="Research Assistant Agent")


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    session_id: Optional[str] = Field(default=None, max_length=32)


class ChatResponse(BaseModel):
    answer: str
    session_id: str
    tools_used: list[str]
    model_calls: int
    cost: float
    memory_cost: float
    facts_used: list[str]
    seconds: float


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if req.session_id is not None:
        conn = connect()
        try:
            exists = get_session(conn, req.session_id) is not None
        finally:
            conn.close()
        if not exists:
            raise HTTPException(status_code=404, detail="Unknown session_id")

    try:
        result = run_agent(req.question, req.session_id, use_memory=True)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Model error: {str(e)[:200]}")
    result["answer"] = result["answer"] or ""
    return result