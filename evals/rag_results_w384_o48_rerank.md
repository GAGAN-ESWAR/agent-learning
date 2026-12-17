# RAG retrieval results

Method: **w384_o48_rerank**. Eval set: `rag_cases.jsonl`, 20 answerable questions. Top-5 retrieval. Avg retrieval latency: 2144 ms.

## Chunk-level (true paper AND true page inside the chunk's page range)

| metric | value |
|---|---|
| hit@1 | 0.500 |
| hit@3 | 0.800 |
| hit@5 | 0.800 |
| mrr@5 | 0.633 |

## Paper-level (true paper anywhere in top-k)

| metric | value |
|---|---|
| hit@1 | 0.550 |
| hit@3 | 0.800 |
| hit@5 | 0.850 |
| mrr@5 | 0.679 |

## By question style (chunk-level)

| style | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| natural | 0.333 | 0.333 | 0.333 | 0.333 |
| paraphrase | 0.571 | 1.000 | 1.000 | 0.762 |

## Per-question ranks

| id | style | chunk rank | paper rank |
|---|---|---|---|
| 1 | paraphrase | 2 | 2 |
| 2 | paraphrase | 3 | 3 |
| 3 | natural | None | None |
| 4 | paraphrase | 3 | 2 |
| 5 | paraphrase | 1 | 1 |
| 6 | paraphrase | 1 | 1 |
| 7 | natural | None | 4 |
| 8 | paraphrase | 1 | 1 |
| 9 | natural | None | None |
| 10 | paraphrase | 1 | 1 |
| 11 | paraphrase | 1 | 1 |
| 12 | paraphrase | 2 | 2 |
| 13 | natural | None | None |
| 14 | paraphrase | 2 | 1 |
| 15 | paraphrase | 1 | 1 |
| 16 | paraphrase | 2 | 2 |
| 17 | natural | 1 | 1 |
| 18 | natural | 1 | 1 |
| 19 | paraphrase | 1 | 1 |
| 20 | paraphrase | 1 | 1 |
