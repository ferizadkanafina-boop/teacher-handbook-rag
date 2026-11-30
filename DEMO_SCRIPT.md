# A 2–3 minute demonstration to record in your own voice

Prepare first: build the index, configure the real LLM, test the connection,
then collapse the sidebar so no key or private endpoint is visible. Open
PROJECT.md and data/manifest.json in advance. Stop notifications. Do not record
until real answer generation works. Approximate target duration: 2 minutes 30 seconds.

**0:00–0:20 — Project and dataset**

Show PROJECT.md and then data/manifest.json.
Say: "My project is a teacher handbook assistant. It uses twelve original,
fictional school guidance documents. Each source has an ID, title, topic,
version, and provenance. No real student data is included."

**0:20–0:45 — Database and embeddings**

Show the Dataset & pipeline tab and the model/index information. You can show
the index success message, without exposing the LLM settings.
Say: "The ingestion script splits the documents into overlapping chunks. A
local FastEmbed model creates 384-dimensional dense vectors. Qdrant stores
the vectors, source passages, and metadata locally. This uses vector search,
not keyword matching."

**0:45–1:15 — Retrieval**

Ask: "How do I calculate current stock from opening stock and transactions?"
Click Search documents and show EXCEL-08.
Say: "The same model embeds my question. Qdrant compares that vector with
the stored document vectors and returns the four most similar chunks. Here
the relevant source contains the stock calculation and a worked example."

**1:15–1:55 — Real LLM answer**

Click Search and generate answer. Show the cited answer and its source passage.
Say: "The application sends my original question and the retrieved passages
to an authorised LLM endpoint. The model is instructed to answer from this
context and cite document IDs. I can compare its answer with the visible
evidence. The API connection was configured privately before recording."

**1:55–2:15 — Missing information**

Ask: "What is the school tuition fee?" Generate the answer and show its actual
response. If the answer invents a fee, fix the issue and repeat the check before
recording; do not narrate a refusal if the system did not refuse.
Say if supported by the actual output: "The handbook does not include tuition
fees, so the assistant reports that the information is missing."

**2:15–2:40 — Evidence and limits**

Show the retrieval report and manual checks you actually completed.
Say: "I tested database persistence, retrieval, and request formatting. The
retrieval report evaluates ten example questions. This is a small prototype:
retrieval and generation can still be wrong, and the fictional guidance is
not suitable for real school decisions. The code, dataset, and setup guide
are in my repository."

After recording: upload the video, check access, put its URL in PROJECT.md and
the submission text file, and commit the documentation update.
