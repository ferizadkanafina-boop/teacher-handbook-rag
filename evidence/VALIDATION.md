# Validation completed in the preparation environment

Date: 29 November 2026. Runtime: Python 3.12.14 on Linux; Windows launcher supplied but not run on Windows here.

- Automated unit and initial UI checks: 10 passed in 2.63 seconds.
- Real embedding model: BAAI/bge-small-en-v1.5, FastEmbed, 384 dimensions.
- Local database: Qdrant with on-disk persistence.
- Dataset: 12 source documents, 24 stored chunks.
- Real-model retrieval evaluation: expected source ranked first for 9/10 questions;
  present in top four retrieved chunks for 10/10 questions.
- Retrieval metrics are measured on ten developer-authored questions, not an
  independent benchmark or a measure of generated-answer quality.
- See retrieval_results.json and ui_retrieval_test.json for actual results.
- Live LLM generation: NOT tested; authorised user API endpoint/key required.
- User Windows setup, video recording, remote Git upload, and course submission:
  NOT completed in this preparation environment.

The HTTP client tests use simulated responses. They verify request structure,
not live provider compatibility. Never describe them as a live LLM test.
