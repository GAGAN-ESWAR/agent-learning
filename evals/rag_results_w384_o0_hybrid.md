# RAG retrieval results

Method: **w384_o0_hybrid**. Eval set: `rag_cases.jsonl`, 20 answerable questions. Top-5 retrieval. Avg retrieval latency: 14 ms.

## Chunk-level (true paper AND true page inside the chunk's page range)

| metric | value |
|---|---|
| hit@1 | 0.400 |
| hit@3 | 0.600 |
| hit@5 | 0.650 |
| mrr@5 | 0.496 |

## Paper-level (true paper anywhere in top-k)

| metric | value |
|---|---|
| hit@1 | 0.600 |
| hit@3 | 0.750 |
| hit@5 | 0.800 |
| mrr@5 | 0.679 |

## By question style (chunk-level)

| style | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| natural | 0.000 | 0.167 | 0.333 | 0.097 |
| paraphrase | 0.571 | 0.786 | 0.786 | 0.667 |

## Per-question ranks

| id | style | chunk rank | paper rank |
|---|---|---|---|
| 1 | paraphrase | 2 | 2 |
| 2 | paraphrase | 1 | 1 |
| 3 | natural | None | 1 |
| 4 | paraphrase | 3 | 2 |
| 5 | paraphrase | 1 | 1 |
| 6 | paraphrase | 1 | 1 |
| 7 | natural | None | None |
| 8 | paraphrase | None | 1 |
| 9 | natural | None | None |
| 10 | paraphrase | 2 | 1 |
| 11 | paraphrase | None | 1 |
| 12 | paraphrase | None | None |
| 13 | natural | None | None |
| 14 | paraphrase | 1 | 1 |
| 15 | paraphrase | 1 | 1 |
| 16 | paraphrase | 1 | 1 |
| 17 | natural | 4 | 4 |
| 18 | natural | 3 | 3 |
| 19 | paraphrase | 1 | 1 |
| 20 | paraphrase | 1 | 1 |
