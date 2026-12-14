# Retrieval notes (bge-small, 512-token chunks, top 5)

| # | Question | Paper that should answer it | In top 5? (rank) | Top-1 score | Verdict | Why / notes |
|---|---|---|---|---|---|---|
| 0 | How does PatchCore reduce the size of its memory bank? | Towards Total Recall | No | 0.763 | Fail | Natural wording vs paper wording ("coreset subsampling"). Derivative papers ranked first. |
| 0b | greedy coreset subsampling PatchCore | Towards Total Recall | Yes (1-4) | 0.834 | Good | Same question in the paper's own vocabulary works. |
| 1 | What problem does coreset subsampling solve in PatchCore? | Towards Total Recall | Yes (1-5) | 0.838 | Good | Best passage (c008, motivation) is only rank 5. Rank 2 is a results table chunk. |
| 2 | What is the MVTec AD dataset and what does it contain? | none (original MVTec AD paper is not in the corpus) | n/a | 0.813 | Corpus gap | Only the MVTec AD 2 paper is present. Rank 1 is an author-bio chunk (c028). |
| 2b | What is the MVTec AD 2 dataset and what does it contain? | MVTec AD 2 paper | Yes (1-5, all five) | 0.819 | Partial | Rank 1 is the author-bio chunk again. The abstract (c000) and the intro that says "we present MVTec AD 2" (c002) are at ranks 2 and 3. |
| 3 | How does MVTec AD 2 differ from the original MVTec AD? | MVTec AD 2 paper (c000, c002, c003) | Late (4, 5) | 0.759 | Fail | Ranks 1-3 from "Reproducing INP-Former" (repeats "AD2" and "original"). Rank 4 is the author-bio chunk. Answer exists in the AD 2 abstract and intro. |
| 4 | Which methods run on edge devices with limited memory? | Efficient VAD at the Edge; EdgeAI surface defect paper | Yes (1-5) | 0.747 | Partial | Right two papers fill all 5 slots with intro chunks. The list of methods appears only in a numbers table at rank 2. |
| 5 | How can anomalous samples be used to improve PatchCore? | AnomalousPatchCore | Yes (1, one chunk) | 0.838 | Partial | Ranks 2-5 are the original PatchCore paper. AnomalousPatchCore abstract and intro (c000, c001) missing. |
| 6 | What metrics are used to evaluate anomaly localization? | Benchmarking paper, MVTec AD 2, Total Recall | Papers yes, chunks no | 0.793 | Fail | Hits discuss localization, not metrics. Chunks naming AUROC / PRO not in top 5. Generic word "metrics". |
| 7 | What advantage does Mahalanobis distance have over Euclidean distance for anomaly scoring? | Mahalanobis PatchCore | Yes (1, 4) | 0.780 | Partial | Rank 1 is the abstract (good). Rank 2 is a reference list, rank 3 is Wasserstein. Method chunks on covariance missing. |
| 8 | How are synthetic defects generated for training? | Sequential PatchCore, Center-aware Residual Anomaly Synthesis, Photolithographic paper | Yes (1-5) | 0.791 | Good | Ranks 2 and 4 describe generation directly. Center-aware paper missing from top 5. |
| 9 | What does multi-class anomaly detection mean, and why is it harder? | Center-aware, Prior Normality Prompt Transformer, RoBiS | Yes (2, 3, 5) | 0.835 | Partial | RoBiS c003 explains one-class vs multi-class (rank 5). Rank 1 is a generic intro. "Prior Normality Prompt Transformer for Multi-class..." missing. |
| 10 | What is a good recipe for chocolate cake? (not in corpus) | none | n/a | 0.494 | Good | Top scores 0.49 to 0.42 vs 0.75 to 0.84 for real questions. Hits are number tables. |

## Tally (excluding the corpus-gap row and the pending row)
Good 4 (0b, 1, 8, 10), Partial 5 (4, 5, 7, 9), Fail 3 (0, 3, 6).

## Failure types seen
1. Vocabulary mismatch: natural wording misses the paper's own terms (0, 6).
2. Noise chunks: author bios (2, 3), reference lists (7), bare number tables (1, 4, 10).
3. Wrong-paper hits: a paper that discusses the topic heavily outranks the one that defines it (3, 5).
4. Crowding: one or two papers fill the top 5 (4, 5, 8, 9).
5. Generic words ("metrics", "multi-class") pull intros instead of the specific passage (6, 9).
6. Score is not a reliable relevance signal (6 failed at 0.793) but separates out-of-corpus questions (10: 0.49).
7. Corpus gap: the original MVTec AD paper is not in data/papers.

## Known generation failure
"Who invented the Transformer architecture?" with the gate off: the model answers
"Ref. [23] first proposed the Transformer", repeating a reference number instead of
"Not found". Mitigations: score gate (0.553 < 0.6), plus unanswerable cases in the eval set.