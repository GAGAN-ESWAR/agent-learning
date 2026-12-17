# RAG retrieval results

Method: **w768_o48_hybrid**. Eval set: `rag_cases.jsonl`, 20 answerable questions. Top-5 retrieval. Avg retrieval latency: 28 ms.

## Chunk-level (true paper AND true page inside the chunk's page range)

| metric | value |
|---|---|
| hit@1 | 0.400 |
| hit@3 | 0.650 |
| hit@5 | 0.700 |
| mrr@5 | 0.521 |

## Paper-level (true paper anywhere in top-k)

| metric | value |
|---|---|
| hit@1 | 0.550 |
| hit@3 | 0.800 |
| hit@5 | 0.850 |
| mrr@5 | 0.662 |

## By question style (chunk-level)

| style | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| natural | 0.000 | 0.167 | 0.167 | 0.083 |
| paraphrase | 0.571 | 0.857 | 0.929 | 0.708 |

## Per-question ranks

| id | style | chunk rank | paper rank |
|---|---|---|---|
| 1 | paraphrase | 1 | 1 |
| 2 | paraphrase | 3 | 3 |
| 3 | natural | None | 1 |
| 4 | paraphrase | 1 | 1 |
| 5 | paraphrase | 1 | 1 |
| 6 | paraphrase | 1 | 1 |
| 7 | natural | None | 4 |
| 8 | paraphrase | 2 | 1 |
| 9 | natural | None | None |
| 10 | paraphrase | None | 2 |
| 11 | paraphrase | 2 | 1 |
| 12 | paraphrase | 3 | 3 |
| 13 | natural | None | None |
| 14 | paraphrase | 1 | 1 |
| 15 | paraphrase | 1 | 1 |
| 16 | paraphrase | 4 | 3 |
| 17 | natural | None | None |
| 18 | natural | 2 | 2 |
| 19 | paraphrase | 1 | 1 |
| 20 | paraphrase | 1 | 1 |
