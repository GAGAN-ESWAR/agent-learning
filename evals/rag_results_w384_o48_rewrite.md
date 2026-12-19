# RAG retrieval results

Method: **w384_o48_rewrite**. Eval set: `rag_cases.jsonl`, 20 answerable questions. Top-5 retrieval. Avg retrieval latency: 72 ms.

## Chunk-level (true paper AND true page inside the chunk's page range)

| metric | value |
|---|---|
| hit@1 | 0.450 |
| hit@3 | 0.600 |
| hit@5 | 0.750 |
| mrr@5 | 0.549 |

## Paper-level (true paper anywhere in top-k)

| metric | value |
|---|---|
| hit@1 | 0.650 |
| hit@3 | 0.750 |
| hit@5 | 0.800 |
| mrr@5 | 0.702 |

## By question style (chunk-level)

| style | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| natural | 0.167 | 0.333 | 0.500 | 0.256 |
| paraphrase | 0.571 | 0.714 | 0.857 | 0.675 |

## Per-question ranks

| id | style | chunk rank | paper rank |
|---|---|---|---|
| 1 | paraphrase | 1 | 1 |
| 2 | paraphrase | 1 | 1 |
| 3 | natural | 5 | 2 |
| 4 | paraphrase | None | 5 |
| 5 | paraphrase | 2 | 1 |
| 6 | paraphrase | 5 | 1 |
| 7 | natural | None | None |
| 8 | paraphrase | 1 | 1 |
| 9 | natural | 3 | 3 |
| 10 | paraphrase | 4 | 1 |
| 11 | paraphrase | 1 | 1 |
| 12 | paraphrase | None | None |
| 13 | natural | None | None |
| 14 | paraphrase | 1 | 1 |
| 15 | paraphrase | 1 | 1 |
| 16 | paraphrase | 1 | 1 |
| 17 | natural | None | None |
| 18 | natural | 1 | 1 |
| 19 | paraphrase | 1 | 1 |
| 20 | paraphrase | 2 | 1 |
