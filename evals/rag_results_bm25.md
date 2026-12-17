# RAG retrieval results

Method: **bm25**. Eval set: `rag_cases.jsonl`, 20 answerable questions. Top-5 retrieval.

## Chunk-level (true paper AND true page inside the chunk's page range)

| metric | value |
|---|---|
| hit@1 | 0.300 |
| hit@3 | 0.600 |
| hit@5 | 0.650 |
| mrr@5 | 0.438 |

## Paper-level (true paper anywhere in top-k)

| metric | value |
|---|---|
| hit@1 | 0.500 |
| hit@3 | 0.750 |
| hit@5 | 0.850 |
| mrr@5 | 0.625 |

## By question style (chunk-level)

| style | hit@1 | hit@3 | hit@5 | mrr@5 |
|---|---|---|---|---|
| natural | 0.000 | 0.167 | 0.167 | 0.083 |
| paraphrase | 0.429 | 0.786 | 0.857 | 0.589 |

## Per-question ranks

| id | style | chunk rank | paper rank |
|---|---|---|---|
| 1 | paraphrase | 3 | 3 |
| 2 | paraphrase | 3 | 3 |
| 3 | natural | None | 1 |
| 4 | paraphrase | None | 3 |
| 5 | paraphrase | 1 | 1 |
| 6 | paraphrase | 1 | 1 |
| 7 | natural | None | 1 |
| 8 | paraphrase | 3 | 1 |
| 9 | natural | None | None |
| 10 | paraphrase | 2 | 1 |
| 11 | paraphrase | None | 4 |
| 12 | paraphrase | 4 | 4 |
| 13 | natural | None | None |
| 14 | paraphrase | 1 | 1 |
| 15 | paraphrase | 1 | 1 |
| 16 | paraphrase | 2 | 2 |
| 17 | natural | None | None |
| 18 | natural | 2 | 2 |
| 19 | paraphrase | 1 | 1 |
| 20 | paraphrase | 1 | 1 |
