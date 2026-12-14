# Measured retrieval comparison

Run UTC: 2026-12-14T13:58:22.844737+00:00

24 evaluation questions (two per source); 12 development questions; three repeats after warm-up. Labels fixed before measurement.

| Evaluation metric | Original top four | Rerank + source selection |
|---|---:|---:|
| precision | 0.4479 | 0.9583 |
| coverage | 0.9583 | 0.9583 |
| chunks | 4.0000 | 2.0000 |
| words | 351.4167 | 172.9583 |
| latency_ms | 19.9449 | 583.1511 |

**Relative context precision improvement: 113.95%.**
Paired question bootstrap 95% interval: [95.34883720930232, 142.10526315789477]%.
Bootstrap grouped by source (12 groups): [91.30434782608694, 152.63157894736844]%.
Coverage change: 0.00 percentage points.

Precision = relevant-source chunks / returned chunks (zero for no results). Relative improvement = (improved / baseline − 1) × 100.

## Conditions

| Condition | Baseline precision | Improved precision | Baseline coverage | Improved coverage |
|---|---:|---:|---:|---:|
| detailed | 0.458 | 1.000 | 0.917 | 1.000 |
| direct | 0.458 | 1.000 | 1.000 | 1.000 |
| paraphrase | 0.438 | 0.917 | 1.000 | 0.917 |

## Repeat stability

Precision per mode and repeat: {"1": {"baseline": 0.4479166666666667, "improved": 0.9583333333333334}, "2": {"baseline": 0.4479166666666667, "improved": 0.9583333333333334}, "3": {"baseline": 0.4479166666666667, "improved": 0.9583333333333334}}

Identical repeats indicate deterministic retrieval; they do not establish generalization.

## Interpretation and limits

The original Store.search remains unchanged. The combined enhancement retrieves 12 vector candidates, reranks query–passage pairs using a cross-encoder, chooses one source, and returns all its chunks.
The smaller context budget contributes directly to precision. This experiment does not isolate reranking from source selection.
Source-level relevance is a proxy: not every sentence of the correct document necessarily answers the question. Coverage is the fraction of queries with at least one relevant-source chunk.
The benchmark is small and AI-authored. Single-topic questions only: multi-topic questions may require several sources and this strategy can discard them.
Three repeats measure run stability, not three independent samples. Bootstrap uncertainty is conditional on these questions, not a guarantee for real users. Latency excludes download and warm-up.
No LLM answer accuracy, hallucination rate or live Gemini connection was measured.

## Reproduce

Run `python evaluate_advanced.py`. The separate evaluation database avoids locking the app database. Raw per-query results: `evidence/advanced_results.json`.
Baseline commit: `36191b0b8f2ca925c4fbef4c609910f1e15c6b4c`
Corpus hash: `b20e36ac831adbabd47142a6d83f77fa8f373d8f31b7460bd757df941c8e8401`
Cases SHA256: `28500d39f5abc1f6c3ebf9ecc5a3e61fec5451869b095b320f3100631b47003e`
