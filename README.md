# Teacher Handbook RAG — fastest setup

This project answers questions from a small, fictional school handbook. It uses
**real local dense embeddings, a persistent Qdrant vector database, and a live
LLM API**. Docker, WSL, a GPU, and a paid embedding API are unnecessary.

The app is ready for you to configure and run. A live LLM answer cannot be
verified without your own authorised API access. Search-only mode is useful
for setup, but it is **not the completed RAG assignment**.

## 1. Extract the project

Download Teacher_Handbook_RAG.zip. Right-click → Extract All. Open the extracted
folder containing `app.py`, `rag.py`, and `start_windows.bat`. Keep all files
together. Do not run from inside the zip viewer.

## 2. Check Python

Open Command Prompt and type `py --version`. Use Python **3.11 or 3.12** for this
project. If Python is missing, get the Windows installer from
https://www.python.org/downloads/windows/ and enable the Python launcher / PATH
option. Reopen Command Prompt afterwards. No Python coding is needed to run this.

## 3. Start the app

Double-click `start_windows.bat`. It creates a private `.venv`, installs the
dependencies, and opens Streamlit at http://localhost:8501. Keep the command
window open while working. Initial installation and the model download may
take several minutes, depending on the connection. Subsequent runs reuse them.

If you prefer commands, open Command Prompt in this folder and run:

```bat
py -3 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

Mac/Linux equivalent: `python3 -m venv .venv`, then
`.venv/bin/python -m pip install -r requirements.txt`, then
`.venv/bin/python -m streamlit run app.py`.

## 4. Build the local database

In the app sidebar, click **Build / rebuild document index**. First use downloads
the free BAAI/bge-small-en-v1.5 embedding model. The app converts the included
documents into 384-dimensional dense vectors and stores them in
`.runtime/qdrant/`. Wait for the stored-chunks success message.

Ask `What should a 40-minute lesson plan contain?`, then click **1. Search
documents**. You should see PLAN-01 among the retrieved passages with similarity
scores. These are real vector search results, not generated answers.

## 5. Obtain LLM API access — the one required external dependency

Check your course Resources / DIAL access instructions for an API key and a
chat-completions deployment endpoint. Signing into the DIAL chat website alone
does not establish that you have API access. If the course does not provide
details, ask the course mentor for:

* An API key authorised for a chat model.
* The **full HTTPS chat-completions URL**, including deployment name and any
  required API version query parameter.
* Whether the deployment accepts the standard `temperature` and `max_tokens`
  fields used in this project.

The normal DIAL endpoint shape is:
`https://YOUR-HOST/openai/deployments/YOUR-DEPLOYMENT/chat/completions`.
This is a pattern, not a working URL. Do not guess your organisation's host,
deployment identifier, or key. Do not use the DIAL chat webpage URL.

Enter the full URL and key in the app sidebar, choose **dial** authentication,
and leave Model name blank unless instructed otherwise. Click **Test LLM
connection**. A successful reply proves the live API client works.

If you already have access to another provider offering a compatible
chat-completions API, the assignment allows it. Enter that provider's exact
endpoint, select **bearer** if required, and enter its model identifier.
This is optional; there is no need to buy a separate subscription first.

**Keep the key private.** The sidebar key field masks it. The app does not save
sidebar keys into project files. For optional repeat-use configuration, copy
`.env.example` to `.env` and fill it locally; `.env` is excluded from Git.

## 6. Demonstrate complete RAG

Click **2. Search and generate answer** for each of these:

1. `What should a 40-minute lesson plan contain?`
2. `How do I calculate current stock from opening stock and transactions?`
3. `When is the fictional term project due?`
4. `What is the school tuition fee?`

For the first three, check that the answer agrees with the displayed excerpts
and cites the matching document IDs. For tuition fees, the assistant should
explain that the handbook lacks the information. A model can still make
mistakes; if it invents a fee or ignores evidence, do not claim that test passed.

## 7. Run checks and save evidence

Stop the app with Ctrl+C before command-line database evaluation. Only one
process should open the persistent Qdrant folder at once.

```bat
.venv\Scripts\python.exe -m pytest -q tests
.venv\Scripts\python.exe evaluate.py
```

The second command uses **the real embedding model** and writes
`evidence/retrieval_results.json` with ten source-retrieval checks. Unit tests
use explicitly labelled small test vectors and mocked HTTP replies to check
database persistence and the LLM request format without credentials; these do
not prove that a real provider was contacted.

Fill `evidence/MANUAL_CHECKS.md` after checking live answers. Include a screenshot
of a cited answer if desired. Keep keys and private endpoints out of evidence.

## 8. Put the source in Git

Create a dedicated repository named `teacher-handbook-rag`, or a separate folder
in your existing course repository. A GitHub personal account is suitable unless
the course specifies another Git service. Upload all source files including
`data/`, `tests/`, `evidence/`, and the documentation, then commit.

**Do not upload** `.venv/`, `.runtime/`, `.env`, model weights, cached packages,
or student information. If your browser upload dialog hides `.gitignore`, add
it using the repository's Create new file button and copy its provided content.
Git command-line users can run `git status --short` before committing to check
what will be included. Make the repository public or grant the reviewer access.

## 9. Record a 2–3 minute video

Use `DEMO_SCRIPT.md`. Show the project description, dataset annotations, index
success, model/vector details, live LLM connection, a question with a cited
answer, and the retrieved passages. Hide the API key sidebar and notifications
before recording. Use any screen recorder you already have.

Upload the recording where your reviewer can view it. Check the link in a
signed-out browser or verify that the reviewer is explicitly granted access.
Paste the video link into the Video section of `PROJECT.md`, then commit again.

## 10. Submit once, after checking links

Edit `Module_3_RAG_Ferizad_Kanafina.txt` and replace the three placeholders with
your EPAM email, Git repository URL, and video URL. Open the text file to ensure
all three values are present. In the course choose **Upload your assignment**,
upload this text file, then **Submit**. The assignment says only one upload
attempt is available; do not upload a file containing placeholders.

## Troubleshooting

* **Python not found:** reopen Command Prompt after installation; use Python
  3.11/3.12. If multiple versions exist, replace `py -3` with `py -3.12` in the
  launcher.
* **Embedding download fails:** this needs access to the model host. Check your
  connection, corporate proxy, or VPN with your IT team. Do not switch to keyword
  search and describe it as embeddings.
* **Database already locked:** close another app/terminal using this project;
  stop Streamlit before running `evaluate.py`.
* **HTTP 401/403:** check API key validity and model permissions with the mentor.
* **HTTP 404:** verify the full deployment endpoint. A chat webpage is not an API.
* **HTTP 400:** check provider-specific parameters/API version. Ask for a
  chat-completions deployment compatible with the payload in `rag.py`.
* **HTTP 429:** wait or ask the course owner about quota; repeated clicking does
  not increase the available quota.
* **No matching answer:** inspect the passages, then ask a question covered by
  the handbook. The assistant should admit missing knowledge.

## What is included

`PROJECT.md` maps every assignment requirement to an artifact. `rag.py` contains
the embedding client, local database, chunking, retrieval, prompt assembly, and
LLM client. `app.py` provides the Streamlit interface. `data/` contains 12
original annotated fictional sources. `evaluate.py` runs real retrieval checks.
`DEMO_SCRIPT.md` and the submission template cover the final handoff.
