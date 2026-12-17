# RAG retrieval results

Method: **w192_o48_hybrid**. Eval set: `rag_cases.jsonl`, 20 answerable questions. Top-5 retrieval. Avg retrieval latency: 21 ms.

## Chunk-level (true paper AND true page inside the chunk's page range)

| metric | value |
|---|---|
| hit@1 | 0.400 |
| hit@3 | 0.650 |
| hit@5 | 0.700 |
| mrr@5 | 0.527 |

## Paper-level (true paper anywhere in top-k)

| metric | value |
|---|---|
| hit@1 | 0.550 |
| hit@3 | 0.800 |
| hit@5 | 0.850 |
| mrr@5 | 0.677 |

## By question style (chunk-level)

| style | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| natural | 0.000 | 0.333 | 0.333 | 0.167 |
| paraphrase | 0.571 | 0.786 | 0.857 | 0.681 |

## Per-question ranks

| id | style | chunk rank | paper rank |
|---|---|---|---|
| 1 | paraphrase | 3 | 2 |
| 2 | paraphrase | 5 | 5 |
| 3 | natural | None | None |
| 4 | paraphrase | 2 | 2 |
| 5 | paraphrase | 2 | 1 |
| 6 | paraphrase | 1 | 1 |
| 7 | natural | None | 3 |
| 8 | paraphrase | None | 1 |
| 9 | natural | None | None |
| 10 | paraphrase | 1 | 1 |
| 11 | paraphrase | None | 1 |
| 12 | paraphrase | 1 | 1 |
| 13 | natural | None | None |
| 14 | paraphrase | 1 | 1 |
| 15 | paraphrase | 1 | 1 |
| 16 | paraphrase | 1 | 1 |
| 17 | natural | 2 | 2 |
| 18 | natural | 2 | 2 |
| 19 | paraphrase | 1 | 1 |
| 20 | paraphrase | 1 | 1 |
