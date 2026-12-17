# RAG retrieval results

Method: **w384_o48_vector**. Eval set: `rag_cases.jsonl`, 20 answerable questions. Top-5 retrieval. Avg retrieval latency: 11 ms.

## Chunk-level (true paper AND true page inside the chunk's page range)

| metric | value |
|---|---|
| hit@1 | 0.350 |
| hit@3 | 0.600 |
| hit@5 | 0.800 |
| mrr@5 | 0.503 |

## Paper-level (true paper anywhere in top-k)

| metric | value |
|---|---|
| hit@1 | 0.550 |
| hit@3 | 0.750 |
| hit@5 | 0.850 |
| mrr@5 | 0.672 |

## By question style (chunk-level)

| style | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| natural | 0.167 | 0.500 | 0.667 | 0.347 |
| paraphrase | 0.429 | 0.643 | 0.857 | 0.570 |

## Unanswerable questions (top score vs gate 0.6)

| id | top score | result |
|---|---|---|
| 21 | 0.553 | blocked |
| 22 | 0.511 | blocked |
| 23 | 0.642 | leaks through |
| 24 | 0.753 | leaks through |

## Per-question ranks

| id | style | chunk rank | paper rank |
|---|---|---|---|
| 1 | paraphrase | 1 | 1 |
| 2 | paraphrase | 2 | 2 |
| 3 | natural | 3 | 1 |
| 4 | paraphrase | 5 | 5 |
| 5 | paraphrase | 1 | 1 |
| 6 | paraphrase | 1 | 1 |
| 7 | natural | None | None |
| 8 | paraphrase | 4 | 1 |
| 9 | natural | 2 | 2 |
| 10 | paraphrase | 5 | 2 |
| 11 | paraphrase | 1 | 1 |
| 12 | paraphrase | None | 2 |
| 13 | natural | None | None |
| 14 | paraphrase | 3 | 1 |
| 15 | paraphrase | 1 | 1 |
| 16 | paraphrase | None | None |
| 17 | natural | 4 | 4 |
| 18 | natural | 1 | 1 |
| 19 | paraphrase | 1 | 1 |
| 20 | paraphrase | 2 | 1 |
