from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from agent_loop import run_agent

app = FastAPI(title="Research Assistant Agent")


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    answer: str
    tools_used: list[str]
    model_calls: int
    cost: float
    seconds: float


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        result = run_agent(req.question)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Model error: {str(e)[:200]}")
    result["answer"] = result["answer"] or ""
    return result