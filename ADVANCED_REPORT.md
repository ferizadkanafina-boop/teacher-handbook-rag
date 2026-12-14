# Module 4 — Teacher Handbook RAG improvement

## Problem and value

The original app always supplies four vector matches to the LLM for a short, single-topic handbook question. Unrelated policy excerpts increase distraction and prompt size. The goal is more relevant context while retaining the correct source. Existing Hit@1 was already high, so an additional 30% increase in that bounded metric would be impossible. We selected context precision for its relationship to this concrete problem before measuring the new benchmark.

## Setup and implementation

See `ADVANCED_KICKOFF.md` for the prospective setup and `advanced_cases.json` for the frozen annotated benchmark. It contains 12 development questions and 24 evaluation questions across 12 fictional handbook sources. Two evaluation conditions are paraphrases and detailed questions. Labels were authored before scoring; no labels or reference questions are read by production retrieval.

Baseline: the original, unchanged `Store.search(question, 4)` from the commit recorded in `baseline_commit.txt`. Data, 120-word chunking with 25-word overlap, BGE-small 384-dimensional embeddings, Qdrant cosine search, and the LLM prompt remain unchanged.

Enhancement: retrieve 12 vector candidates; score each question–passage pair with the local `Xenova/ms-marco-MiniLM-L-6-v2` cross-encoder; choose the highest-ranked source and include its complete chunk set (two chunks in this dataset). This is implemented in `advanced_retrieval.py` and used by the app's Improved mode. Baseline mode remains available for comparison.

This is a combined reranking and context-selection enhancement. Selecting fewer sources directly improves the precision metric when the source selection is correct. The experiment cannot attribute all improvement to the cross-encoder alone. Full-source inclusion prevents truncating the selected policy's final paragraph.

Technical reference: https://qdrant.tech/documentation/fastembed/fastembed-rerankers/

## Metrics and measured iteration

Primary: mean source-labelled context precision. A chunk is relevant if its document ID matches the reference source. Empty results count as zero. This is source-level relevance, not sentence-level answer completeness.

Guardrail: correct-source coverage, the proportion of queries returning at least one relevant-source chunk. Report latency and context size as tradeoffs.

One planned implementation iteration was evaluated. All 36 queries were run in both modes three times after warm-up; the two-mode order alternated. The main outcome uses the 24 evaluation questions, never the development questions. Repeats produced identical retrieval outcomes. Paired question bootstrap and source-grouped bootstrap intervals account for benchmark sampling uncertainty; they do not turn repeated queries into independent samples.

| Evaluation measure | Baseline | Improved |
|---|---:|---:|
| Context precision | 44.79% | 95.83% |
| Correct-source coverage | 95.83% (23/24) | 95.83% (23/24) |
| Mean returned chunks | 4 | 2 |
| Mean context words, overlap included | 351.42 | 172.96 |
| Mean retrieval latency, prepared environment | 7.69 ms | 146.12 ms |

Relative precision gain = (0.958333 / 0.447917 − 1) × 100 = **113.95%**. This is +51.04 percentage points, not a 113.95-point increase. The grouped-by-source bootstrap 95% interval is approximately **91.30% to 152.63%** relative gain. Within this benchmark, the increase clears the course's 30% threshold, including the interval's lower bound. This does not guarantee a particular course grade.

Exact values, conditions, hashes, baseline commit and raw per-query identities are in `ADVANCED_RESULTS.md` and `evidence/advanced_results.json`. Packaged results were run during project preparation using real downloaded embedding/reranking models and local Qdrant. They were not measured on the student's laptop. Re-run `evaluate_windows.bat` for laptop-specific results, especially latency, and update this narrative if the retrieval scores differ.

## Failure analysis and limits

The improved method fails on `QUIET-04-Q2`, "How do I encourage pupils who do not volunteer to speak?", selecting ASSESS-02 rather than reference QUIET-04. The baseline includes the correct source for this question. This is a real regression even though aggregate coverage is unchanged. Conversely, the improved method recovers `PLAN-01-Q3`, the planning-fields question for which baseline returns OFFLINE-10, QUIET-04 and SAFE-07. Equal coverage does not mean equal per-question performance; raw results retain both cases.

The authored labels assume a single best source; feedback guidance can overlap with participation guidance. Independent human relevance annotation would strengthen the evaluation. The small English benchmark and short fictional documents limit generalization. The improved method is deliberately scoped to single-topic questions and can omit needed sources for multi-topic questions.

The extra reranking CPU cost is approximately 138 ms per query in the prepared environment; model downloads and first-use loading are excluded. Context word count falls about 51%; actual token usage and API cost were not measured. There is no claim of improved final-answer accuracy or reduced hallucinations: no Gemini answers were evaluated automatically and no private API key was available here.

A next iteration could label a separate multi-topic set and test multiple-source selection. It should be measured on new held-out questions rather than rewriting these labels to remove the observed failure.

## Reproduce and demonstrate

1. Run `start_windows.bat` and build the index. Compare Baseline and Improved in the app.
2. Run `evaluate_windows.bat` (no LLM key needed). It uses its own local database, preserving the app database.
3. Review the generated report and raw JSON. `python -m pytest -q` checks code paths with explicitly marked test doubles; these tests are separate from the real-model experiment.
4. Record a new 2–3 minute video showing code/pipeline, both retrieval modes, the automatic evaluation, results and limitations. Follow `DEMO_MODULE4.md`.

Video: PENDING_NEW_MODULE_4_VIDEO_URL

Repository: https://github.com/ferizadkanafina-boop/teacher-handbook-rag

Author: Ferizad Kanafina — ferizad_kanafina@epam.com
