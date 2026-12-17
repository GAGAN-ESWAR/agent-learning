## History
- First run (before fixing answer pages for ids 11, 17, 7, 16): chunk hit@5 0.70, MRR@5 0.44.
- After fixing the answer pages (verified in the PDFs): chunk hit@5 0.80, MRR@5 0.50. This is the baseline.


## What to fix (ordered by effort vs. expected gain)

Baseline: chunk hit@5 0.80, hit@1 0.35, MRR@5 0.50 (n=20). Natural questions: hit@5 0.67, MRR 0.35.

| # | Problem seen | Evidence | Fix | Expected effect | Cost |
|---|---|---|---|---|---|
| 1 | Reference lists and number tables rank high | id 12: right paper's reference chunk (pp. 6-7) was #2 | Drop reference/number-heavy chunks at index time | Removes junk hits, frees slots for real text | Low. Re-index, no API |
| 2 | Right chunk found but ranked 4-5, not 1 | ids 4, 8, 10, 17 (ranks 5, 4, 5, 4). hit@1 is only 0.35 | Cross-encoder reranker over top 20, keep top 5 | Higher hit@1 and MRR | Medium. Local model, adds latency, no API |
| 3 | Question words not in the passage | ids 12, 16: the paper uses terms the question doesn't | Hybrid search: BM25 plus vector, merged by reciprocal rank fusion | Helps where rare words do overlap (12, 16) | Medium. No API |
| 4 | Wording differs from the paper's | ids 7, 13 ("running out of memory" vs "memory bottleneck"; "not labelled" vs "label ambiguity") | LLM query rewriting: expand the question into 2-3 variants and merge results | Helps natural questions | Medium. One extra model call per question, which matters on the free tier |
| 5 | Similar papers crowd the top 5 | id 7: other memory-bank papers outrank the right one | Cap hits per paper (e.g. max 2 in the top 5) | Small gain, may hurt other questions | Low, but test it |
| 6 | Unanswerable questions pass the score gate | ids 23 (0.65) and 24 (0.753) leak; 24 scores as high as real hits | Do not raise the threshold. Fix in the answer step: the model must quote the sentence that answers, else say "Not found" | Fewer made-up answers | Measure at agent level with these 4 questions |

## Rules for testing fixes
- Change one thing at a time. Re-run `python -m evals.run_rag_eval --save` and add a History line with the numbers.
- With 20 questions, one question is 5 points. Count a change as real only if it fixes at least 2 questions and breaks none.
- Check paraphrase and natural separately. A fix that helps one and hurts the other isn't a win.
- Don't keep tuning on the same 20 questions. Before the final choice, write ~10 new questions the fixes have never seen.


# RAG retrieval results

Eval set: `rag_cases.jsonl`, 20 answerable questions, 4 unanswerable. Top-5 retrieval, embeddings bge-small-en-v1.5.

Each question has one true source, so recall@k equals hit rate@k here.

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


## Hybrid search comparison (Dec 17)
Methods: vector (bge-small cosine), BM25 (rank_bm25), hybrid (RRF, k=60, pool 20 each). Same 20 questions.

| method | hit@1 | hit@3 | hit@5 | MRR@5 | natural hit@5 | paraphrase hit@5 |
|---|---|---|---|---|---|---|
| vector | 0.35 | 0.60 | 0.80 | 0.50 | 0.67 | 0.86 |
| bm25 | 0.30 | 0.60 | 0.65 | 0.44 | 0.17 | 0.86 |
| hybrid | 0.40 | 0.70 | 0.80 | 0.56 | 0.33 | 1.00 |

Hybrid wins vs vector: ids 2, 8, 10, 12, 14, 16, 17. Vector wins vs hybrid: 3, 9, 11, 18. All miss: 7, 13.
Takeaways: hybrid improves ranking (MRR +0.06, hit@3 +0.10) and fixes keyword-style misses (12, 16) but loses two
natural-wording hits (3, 9) because BM25 has no synonyms. Next: query rewriting for 7 and 13, and test a vector-weighted fusion on held-out questions.


## Ablation: chunking (hybrid retrieval, 20 questions, Dec 17)
| row | chunks | avg pages | hit@1 | hit@3 | hit@5 | MRR@5 | natural h@5 | paraphrase h@5 | ms |
|---|---|---|---|---|---|---|---|---|---|
| A baseline 384w / ov48 | 788 | 1.78 | 0.40 | 0.70 | 0.80 | 0.564 | 0.33 | 1.00 | 28 |
| B chunk 192w | 1810 | 1.39 | 0.40 | 0.65 | 0.70 | 0.527 | 0.33 | 0.86 | 35 |
| C chunk 768w | 375 | 2.53 | 0.40 | 0.65 | 0.70 | 0.521 | 0.17 | 0.93 | 28 |
| D overlap 0 | 690 | 1.77 | 0.40 | 0.60 | 0.65 | 0.496 | 0.33 | 0.79 | 24 |
| E overlap 96 | 908 | 1.79 | 0.45 | 0.60 | 0.70 | 0.539 | 0.33 | 0.86 | 22 |

Takeaways: nothing beat the baseline. Zero overlap was worst (answers cut at chunk boundaries). 768-word chunks lost even with a wider page range (and exceed the 512-token embedder limit). Natural-question hit rate did not respond to chunking, so that is a retrieval-wording problem.


| F + reranker (on A) | 788 | 1.78 | 0.50 | 0.80 | 0.80 | 0.633 | 0.33 | 1.00 | 1982 |

Row F (Xenova/ms-marco-MiniLM-L-6-v2 over hybrid top-20): better on ids 4, 10, 11, 12, 17, 18, 20; worse on 1, 2, 16; still missing 3, 7, 9, 13.
Raises hit@1 and MRR but not hit@5, costs ~2 s/question on CPU, and hurt paper-level recall slightly (id 3).
Key point: with the reranker hit@3 = hit@5 = 0.80, so sending 3 chunks instead of 5 to the model could cut input tokens ~40% at no loss on this eval.


## Ablation summary (Dec 17, final): retrieval + answer step
Corrected ground truth for ids 7, 11, 16, 17 (verified in PDFs). Same eval file for every row.
| row | change | hit@1 | hit@3 | hit@5 | MRR@5 | answers correct | avg input tokens | cost/question | retrieval ms (eval run) |
|---|---|---|---|---|---|---|---|---|---|
| A | baseline hybrid, 384w/ov48, top 5 | 0.40 | 0.70 | 0.85 | 0.574 | 17/20 | 3020 | $0.00088 | 13 |
| B | chunk 192w | 0.40 | 0.65 | 0.70 | 0.527 | not run | - | - | 21 |
| C | chunk 768w | 0.40 | 0.65 | 0.70 | 0.521 | not run | - | - | 12 |
| D | overlap 0 | 0.40 | 0.60 | 0.65 | 0.496 | not run | - | - | 14 |
| E | overlap 96 | 0.45 | 0.60 | 0.70 | 0.539 | not run | - | - | 15 |
| F5 | + reranker (ms-marco MiniLM-L6), top 5 | 0.50 | 0.80 | 0.80 | 0.633 | 16/20 | 3150 | $0.00090 | 2144 |
| F3 | + reranker, top 3 | 0.50 | 0.80 | 0.80 | 0.633 | 16/20 | 1906 | $0.00057 | 2144 |

Decision: keep A. No chunking variant beat it; the reranker raises hit@1/MRR but loses one hit@5 question (id 7) and adds ~1.5-2 s.
Answer accuracy tracks hit@5 (retrieval is the ceiling). Remaining misses (3, 9, 13) are natural-wording questions; two led to confident wrong-source answers.
Unanswerable: 3/4 abstained in every config; the Transformer question leaks (reference-number attribution).
Next: query rewriting for natural questions; keep a vector-score gate under hybrid; prompt fix so citations use titles, not source numbers.
Timing note: latency varies by run (hybrid 13-28 ms, reranker 1.5-2.1 s), so only the order of magnitude matters.


## Before / after (corrected eval, 384w/ov48)
| | hit@1 | hit@3 | hit@5 | MRR@5 | natural hit@5 |
|---|---|---|---|---|---|
| vector only | 0.35 | 0.60 | 0.80 | 0.503 | 0.67 |
| hybrid (BM25 + vector, RRF) | 0.40 | 0.70 | 0.85 | 0.574 | 0.50 |
Resume line: hit@3 60% -> 70%, MRR 0.50 -> 0.57 (n=20). Caveat: hybrid hurts natural-wording questions; answer accuracy measured for hybrid only (17/20).