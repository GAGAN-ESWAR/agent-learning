# Research Assistant Agent

An LLM agent built from scratch in Python (no agent framework). It answers
questions by deciding which tools to call, running them, and reading the
results until it can give a final answer. Goal: a research assistant for
papers, with citations, measured quality and cost.

## Status (v0)
- Tool loop written from scratch with a step limit and error handling
- Tools: weather, calculator, file reader (sandboxed to `data/`), GitHub repo info
- FastAPI endpoint: `POST /chat`
- Model registry (`models.yaml`) with prices and cheap/strong tiers
- Logging of every model call (tokens, cost, latency, success/error)
- Eval harness: 10 cases, baseline 10/10 passed, ~$0.003 per run

## Layout
```
agent/   loop, tools, cost, model registry
api/     FastAPI app
evals/   eval cases, runner, baseline
data/    files the agent may read (and papers for RAG)
```

## Run
Set your Gemini key (never commit it):
```
$env:GEMINI_API_KEY="your-key"
```
Then, from the project root:
```
python -m agent.loop              # quick test
uvicorn api.main:app --reload     # API server, docs at /docs
python -m evals.run_evals         # run the eval suite
```

## Design notes
- The model only requests tool calls; my code executes them.
- Tool errors are returned to the model as text so it can recover.
- File access is restricted to `data/`; path escapes like `../.env` are blocked.
- Thinking tokens are counted as output tokens in cost.

## Roadmap
RAG over papers with citations and retrieval evals, memory, cost/quality
router, MCP server, orchestration, reliability (retries, budgets, tracing),
deployed frontend.