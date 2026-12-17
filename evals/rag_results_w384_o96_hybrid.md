# RAG retrieval results

Method: **w384_o96_hybrid**. Eval set: `rag_cases.jsonl`, 20 answerable questions. Top-5 retrieval. Avg retrieval latency: 22 ms.

## Chunk-level (true paper AND true page inside the chunk's page range)

| metric | value |
|---|---|
| hit@1 | 0.450 |
| hit@3 | 0.600 |
| hit@5 | 0.700 |
| mrr@5 | 0.539 |

## Paper-level (true paper anywhere in top-k)

| metric | value |
|---|---|
| hit@1 | 0.600 |
| hit@3 | 0.850 |
| hit@5 | 0.900 |
| mrr@5 | 0.713 |

## By question style (chunk-level)

| style | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| natural | 0.000 | 0.167 | 0.333 | 0.125 |
| paraphrase | 0.643 | 0.786 | 0.857 | 0.717 |

## Per-question ranks

| id | style | chunk rank | paper rank |
|---|---|---|---|
| 1 | paraphrase | 1 | 1 |
| 2 | paraphrase | 3 | 3 |
| 3 | natural | None | 2 |
| 4 | paraphrase | 2 | 1 |
| 5 | paraphrase | 1 | 1 |
| 6 | paraphrase | 1 | 1 |
| 7 | natural | None | 3 |
| 8 | paraphrase | None | 1 |
| 9 | natural | None | None |
| 10 | paraphrase | 1 | 1 |
| 11 | paraphrase | 5 | 1 |
| 12 | paraphrase | 1 | 1 |
| 13 | natural | None | None |
| 14 | paraphrase | 1 | 1 |
| 15 | paraphrase | 1 | 1 |
| 16 | paraphrase | None | 3 |
| 17 | natural | 4 | 4 |
| 18 | natural | 2 | 2 |
| 19 | paraphrase | 1 | 1 |
| 20 | paraphrase | 1 | 1 |
