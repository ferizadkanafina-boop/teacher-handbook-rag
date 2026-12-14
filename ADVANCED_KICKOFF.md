# Module 4: retrieval improvement — pre-measurement setup

## Need and hypothesis

Teachers ask short questions about one handbook topic. The original retriever
always sends four chunks to the LLM. This can mix unrelated school policies
into the context. Hypothesis: retrieve a wider shortlist, use a cross-encoder
to select the best source, and send that source's complete chunk set. This
should increase context precision while preserving correct-source coverage.

## Primary metric: source-labelled context precision

For each answerable query: number of returned chunks whose source ID is relevant,
divided by number of returned chunks. Empty retrieval scores zero. Average
over queries. This is a coarse source-level proxy, not a claim that every
sentence of a relevant source directly answers the question. Higher is better.

Relative improvement = 100 × (improved mean − baseline mean) / baseline mean.
The course's 30% threshold is assessed on this metric. No measurements are
entered into this kickoff document before running the experiment.

## Guardrail metric: correct-source coverage

Fraction of answerable queries with at least one chunk from the labelled
relevant source. This checks whether shorter context sacrifices retrieval
success. If it falls, explicitly report the regression; do not describe the
method as an unconditional improvement. Also report context length and latency
as tradeoffs, not extra target metrics selected after seeing results.

## Experimental controls

Use the unmodified original Store.search(question, 4) as baseline. Freeze
advanced_cases.json before measurements: 12 development and 24 evaluation
queries across all 12 source documents, with direct questions, paraphrases, and
detailed questions. Development data can diagnose problems; evaluation labels
must not enter the retrieval code. Current strategy has no fitted thresholds
and is specified before scoring. Keep corpus, embeddings, hardware, and prompts
constant. Record the baseline Git commit and corpus/test hashes.

Run three repeats per mode after model loading and warmup. Report the paired
query-level bootstrap interval for precision improvement and observed variation
between repeats. Bootstrap uncertainty is conditional on this small authored
test set, not a guarantee of deployment performance. Grouped source bootstrap
is included because several questions share a source document.

## Scope and known limitations

The benchmark is authored, English-only, small, and restricted to single-topic
answerable questions. One selected source can fail on multi-topic questions.
The reranker may prefer plausible but wrong text and increases CPU latency.
Full-source inclusion is feasible only because the handbook documents are short.
No claim about better final-answer accuracy is made without LLM evaluation.
Missing-answer questions remain subject to the generation prompt and are not
assigned artificial relevant sources in this benchmark.

## Planned iteration

Iteration 1: cross-encoder reranking of 12 candidates and complete selected-source
context. Compare with original top-four dense retrieval. Report every tested
strategy and any failure rather than selecting only favourable questions.

Reference: https://qdrant.tech/documentation/fastembed/fastembed-rerankers/
