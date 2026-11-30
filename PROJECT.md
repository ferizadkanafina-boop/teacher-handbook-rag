# Teacher Handbook Assistant: a local RAG prototype

## Main idea and intended users

A teacher asks a question about a small handbook and receives an answer based
on retrieved evidence, with document-ID citations. This is an educational
prototype using invented Riverside Demo School policies. It does not represent
IB policy or the user's real school.

## Concepts and design

RAG combines retrieval from an external corpus with LLM generation. The system
does not retrain or fine-tune an LLM. It first prepares searchable documents,
then embeds the user's question using the same local model as the corpus.
Qdrant returns the four nearest chunks by cosine similarity. The app supplies
the original question and retrieved text in one chat request. The prompt tells
the model to cite sources, avoid unsupported claims, and acknowledge missing
information. Retrieved passages remain visible beside the answer for review.

## Dataset and annotation

There are 12 Markdown source files with stable IDs in `data/manifest.json`.
Each record includes title, topic, filename, language, intended audience,
version, update date, provenance, and licence. The documents are AI-assisted
original fictional demonstration texts released under CC0-1.0. Their topics
include planning, formative assessment, inclusion, quiet-group discussion,
permitted AI use, privacy, safeguarding, Excel inventory, screenshots, offline
teaching, source evaluation, and a fictional project deadline.

The corpus contains no real student records or personal staff contact details.
Fictional policy facts are deliberately specific enough to test retrieval.
Documents are split into 120-word chunks with 25-word overlap. Files are short
and English-only; multilingual questions and large file collections have not
been evaluated. All data are local until retrieved excerpts and the question
are sent to the selected LLM API.

## Technical details

* Language: Python 3.11/3.12; browser UI: Streamlit on localhost.
* Embeddings client: FastEmbed with `BAAI/bge-small-en-v1.5`, ONNX on CPU.
* Vectors: 384-dimensional dense vectors; query instruction added for BGE.
* Database: Qdrant local mode with disk persistence and cosine vector search.
  Local mode runs inside the Python process; a separate Docker server is not
  necessary for this prototype.
* Ingestion: annotated files -> overlapping chunks -> model embeddings ->
  Qdrant PointStruct records including metadata and source text.
* LLM: configurable HTTPS chat-completions endpoint; DIAL `api-key` or Bearer
  authentication. A credential-free search mode is explicitly labelled and
  does not call an LLM.
* Generation: a context-only system message plus original question and
  JSON-delimited source excerpts; temperature 0.1, maximum 650 output tokens.
* Runtime: index and downloaded model are under `.runtime/`, excluded from Git.
* Optional local `.env` configuration is excluded from Git. UI keys are held
  in the local Streamlit session and are not written to source files.

## Functional requirements and implementation evidence

| Course step | Implemented artifact | What to show |
| --- | --- | --- |
| 1. Project description | This file | Idea, design, dataset, requirements, limitations |
| 2. Source data | `data/*.md`, `data/manifest.json` | Original annotated sources |
| 3. Local vector database | `rag.py: Store` | Index build and persistent `.runtime/qdrant/` |
| 4. Embeddings client | `rag.py: EmbeddingClient` | Model name, dimension, real model execution |
| 5. Ingestion | `Store.ingest`, `evaluate.py` | Stored chunk count and retrieval report |
| 6. LLM client | `LLMClient.complete` | Live connection test using authorised credentials |
| 7. UI | `app.py` | User question and returned answer |
| 8. Complete pipeline | `Store.search`, `build_messages`, `answer_question` | Retrieved source passages and cited answer |
| 9. Video | `DEMO_SCRIPT.md`, Video section below | Link to user's recorded demonstration |

## Validation and acceptance

Unit tests check chunk overlap, dataset annotations, real local database
persistence, index rebuilding, retrieval, context assembly, both supported HTTP
authentication formats, and credential-safe error handling. HTTP replies and
tiny vectors in unit tests are test doubles, clearly separated from production.

`python evaluate.py` uses the real local embedding model and reports the fraction
of ten authored questions for which the expected document is ranked first and
within the top four results. This is a small developer-authored diagnostic set,
not an independent benchmark or a measure of generated-answer accuracy.

Live LLM connection, citation correctness, and refusal on missing data must be
checked on the user's authorised deployment. Record actual outcomes in
`evidence/MANUAL_CHECKS.md`. Do not claim a live LLM test or video has been
completed until that has happened.

## Requirements, limitations, and risks

First launch requires internet for Python packages and the embedding model.
Answer generation needs an API key, a supported deployment, network access, and
provider quota; costs depend on that provider. The prototype is single-user and
has no authentication, multi-user isolation, or production service controls.
Only one process should open the database folder at a time. Rebuilding replaces
the local collection after generating vectors. Source edits require rebuilding.

Top-four retrieval can return irrelevant passages; similarity is not confidence.
There is no calibrated relevance cutoff or reranker. The LLM must decide whether
the supplied evidence answers the question and can still hallucinate or cite
incorrectly. The instruction hierarchy and source delimiting reduce accidental
instruction following but do not guarantee prompt-injection resistance.
Safeguarding and privacy content is fictional and must never replace actual
school procedures. Do not enter real student information.

## Video

**Pending user recording.** Replace this sentence with the public/shared video
URL after recording the running application. Use a 2–3 minute recording to fit
both video-duration instructions in the assignment. Check reviewer access.

## References

* Qdrant local mode and vector query API: https://github.com/qdrant/qdrant-client
* FastEmbed model and vector dimensions: https://qdrant.tech/documentation/embeddings/fastembed/
* FastEmbed inference: https://qdrant.tech/documentation/fastembed/fastembed-quickstart/
* DIAL API authentication: https://docs.dialx.ai/operating-dial/auth-and-access-control/api-keys
